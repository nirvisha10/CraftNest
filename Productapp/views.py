from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.hashers import make_password, check_password
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404
from django.utils import timezone
from .forms import UserProfileForm
from django.db import transaction
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal
from .models import SellerProfile
from .models import CustomizationRequest, HandmadeProduct

from .models import (
    User, Country, State, City, UserProfile,
    ProductCategory, HandmadeProduct, ProductImage,
    ProductCart, WishList, Order, Payment, Review, ContactUs
)

from functools import wraps

def customer_required(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        user = User.objects.filter(
            id=request.session.get("customer_id")
        ).first()

        if not user:
            return redirect("customer_login")

        return view(request, user, *args, **kwargs)

    return wrapper

def register(request):
    if request.method == "POST":
        first = request.POST.get("firstName", "").strip()
        last = request.POST.get("lastName", "").strip()
        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("password", "")
        confirm = request.POST.get("confirm_password", "")
        image = request.FILES.get("profile_image")
        role = request.POST.get("role", "")

        if role not in ("customer", "seller"):
            messages.error(request, "Please select a valid role.")

        elif not first or not last or not email:
            messages.error(request, "Please fill all required fields.")

        elif len(first) > 100 or len(last) > 100 or len(email) > 254:
            messages.error(request, "Name or email is too long.")

        elif User.objects.filter(email__iexact=email).exists():
            messages.error(request, "Email already registered.")

        elif password != confirm:
            messages.error(request, "Passwords do not match.")

        else:
            try:
                validate_email(email)
                validate_password(password)
            except ValidationError as e:
                messages.error(request, " ".join(e.messages))
                return render(request, "Productapp/register.html")

            with transaction.atomic():
                user = User.objects.create(
                    firstName=first,
                    lastName=last,
                    email=email,
                    password=make_password(password),
                    profile_image=image
                )

                if role == "seller":
                    SellerProfile.objects.create(user=user)

            request.session.flush()

            if role == "seller":
                request.session["seller_id"] = user.id
                messages.success(request, "Welcome to your Seller Dashboard!")
                return redirect("seller_dashboard")

            request.session["customer_id"] = user.id
            messages.success(request, "Welcome to CraftNest!")
            return redirect("customer_home")

    return render(request, "Productapp/register.html")
def customer_login(request):
    if request.method == "POST":
        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("password", "")

        user = User.objects.filter(email__iexact=email).first()

        if user and check_password(password, user.password):
            request.session.flush()

            if SellerProfile.objects.filter(user=user).exists():
                request.session["seller_id"] = user.id
                return redirect("seller_dashboard")

            request.session["customer_id"] = user.id
            return redirect("customer_home")

        messages.error(request, "Invalid email or password.")

    return render(request, "Productapp/login.html")

@customer_required
def customer_home(request, user):
    categories = ProductCategory.objects.all()
    products = HandmadeProduct.objects.filter(
        stock__gt=0,
        is_available=True
    )

    selected_category = request.GET.get("category", "")
    search = request.GET.get("q", "").strip()

    if selected_category:
        products = products.filter(category_id=selected_category)

    if search:
        products = products.filter(product_name__icontains=search)

    return render(request, "Productapp/home.html", {
        "user": user,
        "products": products,
        "categories": categories,
        "selected_category": selected_category,
        "search": search,
    })

@require_POST
def customer_logout(request):
    request.session.flush()
    return redirect("customer_login")


from django.shortcuts import render

# Create your views here.
from django.shortcuts import get_object_or_404

@customer_required
def product_details(request, user, product_id):
    product = get_object_or_404(
        HandmadeProduct,
        id=product_id
    )

    reviews = Review.objects.filter(
        product=product
    ).select_related("user").order_by("-id")

    return render(request, "Productapp/product_details.html", {
        "user": user,
        "product": product,
        "reviews": reviews,
    })
@require_POST
@customer_required
def add_to_cart(request, user, product_id):
    product = get_object_or_404(
        HandmadeProduct, id=product_id
    )

    cart = ProductCart.objects.filter(
        user=user, product=product
    ).first()

    if product.stock <= 0:
        messages.error(request, "Product out of stock.")
    elif cart:
        if cart.quantity < product.stock:
            cart.quantity += 1
            cart.price = product.price
            cart.save()
            messages.success(request, "Cart quantity updated.")
        else:
            messages.error(request, "Available stock limit reached.")
    else:
        ProductCart.objects.create(
            user=user,
            product=product,
            quantity=1,
            price=product.price
        )
        messages.success(request, "Product added to cart!")

    return redirect("product_details", product_id=product.id)


@require_POST
@customer_required
def add_to_wishlist(request, user, product_id):
    product = get_object_or_404(HandmadeProduct, id=product_id)

    wishlist, created = WishList.objects.get_or_create(
        user=user,
        product=product,
        defaults={"created_at": timezone.now()}
    )

    if created:
        messages.success(request, "Added to wishlist!")
    else:
        messages.info(request, "Already in your wishlist.")

    return redirect("product_details", product_id=product.id)
@customer_required
def customer_cart(request, user):
    items = ProductCart.objects.filter(user=user).select_related("product")

    cart_items = []
    total = 0

    for item in items:
        subtotal = item.price * item.quantity
        cart_items.append({
            "item": item,
            "subtotal": subtotal,
        })
        total += subtotal

    return render(request, "Productapp/cart.html", {
        "user": user,
        "cart_items": cart_items,
        "total": total,
    })


@customer_required
def customer_wishlist(request, user):
    items = WishList.objects.filter(
        user=user
    ).select_related("product")

    return render(request, "Productapp/wishlist.html", {
        "user": user,
        "items": items,
    })
@require_POST
@customer_required
def update_cart(request, user, cart_id):
    item = get_object_or_404(
        ProductCart, id=cart_id, user=user
    )
    action = request.POST.get("action")

    if action == "increase":
        if item.quantity < item.product.stock:
            item.quantity += 1
            item.save()
        else:
            messages.error(request, "Stock limit reached.")

    elif action == "decrease":
        if item.quantity > 1:
            item.quantity -= 1
            item.save()

    elif action == "remove":
        item.delete()
        messages.success(request, "Product removed from cart.")

    return redirect("customer_cart")


@require_POST
@customer_required
def remove_wishlist(request, user, wishlist_id):
    item = get_object_or_404(
        WishList, id=wishlist_id, user=user
    )
    item.delete()
    messages.success(request, "Removed from wishlist.")
    return redirect("customer_wishlist")

@customer_required
def customer_profile(request, user):
    profile = UserProfile.objects.filter(
        user=user
    ).order_by("-id").first()

    if request.method == "POST":
        form = UserProfileForm(
            request.POST,
            request.FILES,
            instance=profile
        )

        if form.is_valid():
            profile = form.save(commit=False)
            profile.user = user
            profile.save()

            messages.success(request, "Profile saved successfully!")
            return redirect("customer_profile")

    else:
        form = UserProfileForm(instance=profile)

    return render(request, "Productapp/profile.html", {
        "user": user,
        "profile": profile,
        "form": form,
    })
@customer_required
def checkout(request, user):
    profile = UserProfile.objects.filter(
        user=user
    ).order_by("-id").first()

    items = ProductCart.objects.filter(
        user=user
    ).select_related("product")

    if not profile:
        messages.error(request, "Please save your shipping profile first.")
        return redirect("customer_profile")

    if not items.exists():
        messages.error(request, "Your cart is empty.")
        return redirect("customer_cart")

    total = sum(
        Decimal(str(item.product.price)) * item.quantity
        for item in items
    )

    if request.method == "POST":
        method = request.POST.get("payment_method", "")

        if method not in ("cash on delivery", "demo online"):
            messages.error(request, "Please select a valid payment method.")
            return redirect("checkout")

        payment_status = (
            "completed" if method == "demo online" else "pending"
        )

        try:
            with transaction.atomic():
                cart = list(
                    ProductCart.objects.select_for_update()
                    .filter(user=user)
                    .order_by("id")
                )

                if not cart:
                    raise ValueError("Your cart is empty.")

                today = timezone.localdate()

                for item in cart:
                    product = HandmadeProduct.objects.select_for_update().get(
                        id=item.product_id
                    )

                    if item.quantity < 1 or item.quantity > product.stock:
                        raise ValueError(
                            f"Not enough stock for {product.product_name}."
                        )

                    amount = Decimal(str(product.price)) * item.quantity

                    if amount != amount.to_integral_value():
                        raise ValueError(
                            "This order needs a decimal total_price field."
                        )

                    order = Order.objects.create(
                        user=user,
                        product=product,
                        quantity=item.quantity,
                        total_price=int(amount),
                        shipping_address=profile,
                        order_date=today,
                        delivery_date=today + timedelta(days=7),
                        status="pending"
                    )

                    Payment.objects.create(
                        user=user,
                        order=order,
                        amount=amount,
                        payment_method=method,
                        status=payment_status,
                        payment_date=today
                    )

                    product.stock -= item.quantity
                    product.save(update_fields=["stock"])

                ProductCart.objects.filter(
                    id__in=[item.id for item in cart],
                    user=user
                ).delete()

        except ValueError as e:
            messages.error(request, str(e))
            return redirect("customer_cart")

        messages.success(request, "Order placed successfully!")
        return redirect("customer_orders")

    return render(request, "Productapp/checkout.html", {
        "user": user,
        "profile": profile,
        "items": items,
        "total": total,
    })
@customer_required
def customer_orders(request, user):
    orders = Order.objects.filter(
        user=user
    ).select_related("product").order_by("-id")

    return render(request, "Productapp/orders.html", {
        "user": user,
        "orders": orders,
    })
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.utils import timezone
from .models import HandmadeProduct, Review

@require_POST
@customer_required
def add_review(request, user, product_id):
    product = get_object_or_404(
        HandmadeProduct,
        id=product_id
    )

    comment = request.POST.get("comment", "").strip()

    if not comment:
        messages.error(request, "Please write a review.")
        return redirect("product_details", product_id=product.id)

    Review.objects.create(
        user=user,
        product=product,
        comment=comment,
        review_date=timezone.now()
    )

    messages.success(request, "Review submitted successfully!")
    return redirect("product_details", product_id=product.id)
def contact_us(request):
    if request.method == "POST":
        name = request.POST.get("Name", "").strip()
        email = request.POST.get("email", "").strip()
        subject = request.POST.get("subject", "").strip()
        message = request.POST.get("message", "").strip()
        phone = request.POST.get("phone", "").strip()

        if not all([name, email, subject, message, phone]):
            messages.error(request, "Please fill in all fields.")
        else:
            ContactUs.objects.create(
                Name=name,
                email=email,
                subject=subject,
                message=message,
                phone=phone,
                created_at=timezone.now()
            )

            messages.success(request, "Your message has been sent!")
            return redirect("contact_us")

    return render(request, "Productapp/contact.html")

def seller_dashboard(request):
    print("SELLER DASHBOARD VIEW CHECK")
    user = User.objects.filter(
        id=request.session.get("seller_id")
    ).first()

    if not user:
        return redirect("customer_login")

    seller = SellerProfile.objects.filter(user=user).first()

    if not seller:
        return redirect("customer_login")

    products = HandmadeProduct.objects.filter(
        user=user,
        is_available=True
    ).order_by("-id")

    return render(request, "Productapp/seller_dashboard.html", {
        "user": user,
        "seller": seller,
        "products": products,
        "product_count": products.count(),
    })

def seller_add_product(request):
    seller_id = request.session.get("seller_id")

    if not seller_id:
        return redirect("customer_login")

    user = get_object_or_404(User, id=seller_id)
    seller = get_object_or_404(SellerProfile, user=user)
    categories = ProductCategory.objects.all()

    if request.method == "POST":
        product_name = request.POST.get("product_name", "").strip()
        category_id = request.POST.get("category")
        description = request.POST.get("description", "").strip()
        price = request.POST.get("price", "")
        stock = request.POST.get("stock", "")
        material = request.POST.get("material", "").strip()
        image = request.FILES.get("image")

        category = ProductCategory.objects.filter(id=category_id).first()

        try:
            price = Decimal(price)
            stock = int(stock)

            if not price.is_finite() or price < 0 or stock < 0:
                raise ValueError

        except (ValueError, ArithmeticError):
            messages.error(request, "Enter a valid price and stock.")
        else:
            if not all([product_name, category, description, material, image]):
                messages.error(request, "Please fill all product details.")
            else:
                HandmadeProduct.objects.create(
                    user=user,
                    category=category,
                    product_name=product_name,
                    description=description,
                    price=price,
                    stock=stock,
                    material=material,
                    image=image,
                    created_at=timezone.now()
                )

                messages.success(request, "Product added successfully!")
                return redirect("seller_dashboard")

    return render(request, "Productapp/seller_add_product.html", {
        "user": user,
        "seller": seller,
        "categories": categories,
    })
@require_POST
def seller_delete_product(request, product_id):
    seller_id = request.session.get("seller_id")

    if not seller_id:
        return redirect("customer_login")

    seller = get_object_or_404(
        SellerProfile,
        user_id=seller_id
    )

    product = get_object_or_404(
        HandmadeProduct,
        id=product_id,
        user_id=seller.user_id,
        is_available=True
    )

    product.is_available = False
    product.save(update_fields=["is_available"])

    messages.success(
        request,
        "Product removed successfully!"
    )

    return redirect("seller_dashboard")
@require_POST
def seller_logout(request):
    request.session.flush()
    return redirect("customer_login")

def seller_orders(request):
    seller_id = request.session.get("seller_id")

    if not seller_id:
        return redirect("customer_login")

    seller = User.objects.filter(id=seller_id).first()

    if not seller or not SellerProfile.objects.filter(user=seller).exists():
        return redirect("customer_login")

    orders = Order.objects.filter(
        product__user=seller
    ).select_related("product", "user").order_by("-id")

    payments = Payment.objects.filter(
        order__product__user=seller
    ).order_by("-id")

    payment_by_order = {}
    for payment in payments:
        payment_by_order.setdefault(payment.order_id, payment)

    for order in orders:
        order.seller_payment = payment_by_order.get(order.id)

    return render(request, "Productapp/seller_orders.html", {
        "seller": seller,
        "orders": orders,
    })
@require_POST
def seller_update_order_status(request, order_id):
    seller_id = request.session.get("seller_id")

    if not seller_id or not SellerProfile.objects.filter(
        user_id=seller_id
    ).exists():
        return redirect("customer_login")

    order = get_object_or_404(
        Order,
        id=order_id,
        product__user_id=seller_id
    )

    new_status = request.POST.get("status")

    if new_status in ["pending", "shipped", "delivered"]:
        order.status = new_status
        order.save(update_fields=["status"])
        messages.success(request, "Order status updated successfully.")
    else:
        messages.error(request, "Invalid order status.")

    return redirect("seller_orders")
@require_POST
def seller_mark_cod_paid(request, order_id):
    seller_id = request.session.get("seller_id")

    if not seller_id or not SellerProfile.objects.filter(
        user_id=seller_id
    ).exists():
        return redirect("customer_login")

    order = get_object_or_404(
        Order,
        id=order_id,
        product__user_id=seller_id
    )

    payment = Payment.objects.filter(
        order=order,
        payment_method="cash on delivery",
        status="pending"
    ).order_by("-id").first()

    if order.status != "delivered" or not payment:
        messages.error(
            request,
            "Order must be delivered and payment must be pending COD."
        )
        return redirect("seller_orders")

    payment.status = "completed"
    payment.save(update_fields=["status"])
    messages.success(request, "COD payment marked as completed.")

    return redirect("seller_orders")
from .models import Review, SellerProfile

def seller_reviews(request):
    seller_id = request.session.get("seller_id")

    if not seller_id:
        return redirect("customer_login")

    seller_profile = get_object_or_404(
        SellerProfile,
        user_id=seller_id
    )

    reviews = Review.objects.filter(
        product__user_id=seller_id
    ).select_related(
        "user", "product"
    ).order_by("-timestamp")

    return render(
        request,
        "Productapp/seller_reviews.html",
        {
            "seller": seller_profile.user,
            "reviews": reviews
        }
    )
def customize_product(request, product_id):

    customer_id = request.session.get("customer_id")

    if not customer_id:
        return redirect("customer_login")

    product = get_object_or_404(
        HandmadeProduct,
        id=product_id
    )

    if request.method == "POST":

        details = request.POST.get("customization_details", "").strip()

        if not details:
            messages.error(request, "Please enter customization details.")
            return render(
                request,
                "Productapp/customize_product.html",
                {"product": product}
            )

        CustomizationRequest.objects.create(
            customer_id=customer_id,
            product=product,
            customization_details=details
        )

        messages.success(request, "Customization request submitted successfully!")
        return redirect("customer_home")

    return render(
        request,
        "Productapp/customize_product.html",
        {"product": product}
    )
def seller_customization_requests(request):

    seller_id = request.session.get("seller_id")

    if not seller_id:
        return redirect("customer_login")

    seller_profile = get_object_or_404(
        SellerProfile,
        user_id=seller_id
    )

    customization_requests = CustomizationRequest.objects.filter(
        product__user_id=seller_id
    ).select_related(
        "customer", "product"
    ).order_by("-created_at")

    return render(
        request,
        "Productapp/seller_customization_requests.html",
        {
            "seller": seller_profile.user,
            "customization_requests": customization_requests
        }
    )
def seller_update_customization_request(request, request_id):
    seller_id = request.session.get("seller_id")

    if not seller_id:
        return redirect("customer_login")

    customization = get_object_or_404(
        CustomizationRequest,
        id=request_id,
        product__user_id=seller_id
    )

    if request.method == "POST":
        status = request.POST.get("status")
        response = request.POST.get("seller_response", "").strip()

        if status not in ["accepted", "rejected"]:
            messages.error(request, "Invalid request status.")
        else:
            customization.status = status
            customization.seller_response = response
            customization.save()

            messages.success(
                request,
                "Customization request updated successfully!"
            )

    return redirect("seller_customization_requests")
def customer_customization_requests(request):
    customer_id = request.session.get("customer_id")

    if not customer_id:
        return redirect("customer_login")

    customization_requests = CustomizationRequest.objects.filter(
        customer_id=customer_id
    ).select_related("product").order_by("-created_at")

    return render(
        request,
        "Productapp/customer_customization_requests.html",
        {
            "customization_requests": customization_requests
        }
    )