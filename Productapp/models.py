from django.db import models
from django.utils.safestring import mark_safe
from django.utils.html import format_html

class User(models.Model):
    firstName = models.CharField(max_length=100)
    lastName = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=128)
    profile_image = models.ImageField(
        upload_to="Profile",
        blank=True,
        null=True
    )
    date_joined = models.DateField(auto_now_add=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.firstName} {self.lastName}"

    def UserImage(self):
        if self.profile_image:
            return format_html(
                '<img src="{}" width="100">',
                self.profile_image.url
            )
        return "No Image"

class Country(models.Model):
    Name = models.CharField(max_length=100)
    timestamp = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.Name

class State(models.Model):
    County = models.ForeignKey(Country, on_delete=models.CASCADE)
    Name = models.CharField(max_length=100)
    timestamp = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.Name

class City(models.Model):
    State = models.ForeignKey(State, on_delete=models.CASCADE)
    Name = models.CharField(max_length=100)
    timestamp = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.Name

class UserProfile(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    address = models.TextField()
    phone_no = models.CharField(max_length=20)
    image = models.ImageField(upload_to="User")
    city = models.ForeignKey(City, on_delete=models.CASCADE)
    state = models.ForeignKey(State, on_delete=models.CASCADE)
    county = models.ForeignKey(Country, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.address

    def UserProfile(self):
        return mark_safe('<img src={} width="100px">'.format(self.image.url))

class ProductCategory(models.Model):
    category_name = models.CharField(max_length=100)
    description = models.TextField()
    image = models.ImageField(upload_to="Category")
    timestamp = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.category_name

    def CategoryImage(self):
        return mark_safe('<img src={} width="100px">'.format(self.image.url))

class HandmadeProduct(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    category = models.ForeignKey(ProductCategory, on_delete=models.CASCADE)
    product_name = models.CharField(max_length=100)
    description = models.TextField()
    price = models.FloatField()
    stock = models.IntegerField()
    is_available = models.BooleanField(default=True)
    material = models.CharField(max_length=100)
    image = models.ImageField(upload_to="HandmadeProduct")
    created_at = models.DateField()
    timestamp = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.product_name

    def HandmadeProductImage(self):
        return mark_safe('<img src={} width="100px">'.format(self.image.url))

class ProductImage(models.Model):
    product = models.ForeignKey(HandmadeProduct, on_delete=models.CASCADE)
    image = models.ImageField(upload_to="Product")
    timestamp = models.DateTimeField(auto_now_add=True)

    def ProductImage(self):
        return mark_safe('<img src={} width="100px">'.format(self.image.url))

class ProductCart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(HandmadeProduct, on_delete=models.CASCADE)
    price = models.FloatField()
    quantity = models.IntegerField()
    order_id = models.CharField(max_length=100)
    order_status = models.CharField(max_length=100)
    timestamp = models.DateTimeField(auto_now_add=True)

class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(HandmadeProduct, on_delete=models.CASCADE)
    quantity = models.IntegerField()
    total_price = models.IntegerField()
    shipping_address = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    order_date = models.DateField()
    delivery_date = models.DateField()
    status = models.CharField(max_length=100, choices = [("pending", "Pending"), ("shipped", "Shipped"), ("delivered", "Delivered")])
    timestamp = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"{self.id}"

class Payment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    amount = models.FloatField()

    payment_method = models.CharField(
        max_length=100,
        choices=[
            ("cash on delivery", "Cash on Delivery"),
            ("demo online", "Demo Online Payment"),
            ("credit card", "Credit Card"),
            ("debit card", "Debit Card"),
            ("paypal", "PayPal"),
            ("other", "Other"),
        ]
    )

    status = models.CharField(
        max_length=100,
        choices=[
            ("pending", "Pending"),
            ("completed", "Completed"),
            ("failed", "Failed"),
        ],
        default="pending"
    )

    payment_date = models.DateField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment #{self.id} - Order #{self.order_id}"
class WishList(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(HandmadeProduct, on_delete=models.CASCADE)
    created_at = models.DateField(auto_now_add=True)
    timestamp = models.DateTimeField(auto_now_add=True)

class Review(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(HandmadeProduct, on_delete=models.CASCADE)
    comment = models.TextField()
    review_date = models.DateField()
    timestamp = models.DateTimeField(auto_now_add=True)

class ContactUs(models.Model):
    Name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=100)
    message = models.TextField()
    phone = models.CharField(max_length=20)
    created_at = models.DateField()
    timestamp = models.DateTimeField(auto_now_add=True)

class SellerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    shop_name = models.CharField(max_length=150, blank=True)
    phone_no = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.shop_name or str(self.user)

class CustomizationRequest(models.Model):

    customer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="customization_requests"
    )

    product = models.ForeignKey(
        HandmadeProduct,
        on_delete=models.CASCADE,
        related_name="customization_requests"
    )

    customization_details = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=[
            ("pending", "Pending"),
            ("accepted", "Accepted"),
            ("rejected", "Rejected"),
        ],
        default="pending"
    )

    seller_response = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Customization #{self.id}"

