from django.contrib import admin
from .models import *

@admin.register(User)
class ShowUser(admin.ModelAdmin):
    list_display = [
        "firstName", "lastName", "email",
        "profile_image", "UserImage",
        "date_joined", "timestamp"
    ]
    list_display_links = ["lastName"]
    search_fields = ["firstName", "lastName", "email"]

@admin.register(Country)
class ShowCounty(admin.ModelAdmin):
    list_display = ["Name", "timestamp"]

@admin.register(State)
class ShowState(admin.ModelAdmin):
    list_display = ["County", "Name", "timestamp"]
    list_display_links = ["Name"]

@admin.register(City)
class ShowCity(admin.ModelAdmin):
    list_display = ["State", "Name", "timestamp"]
    list_per_page = 1
    list_display_links = ["Name"]

@admin.register(UserProfile)
class ShowUserProfile(admin.ModelAdmin):
    list_display = ["user", "address", "phone_no", "image", "UserProfile", "city", "state", "county", "timestamp"]
    search_fields = ["user__firstName", "user__lastName"]

@admin.register(ProductCategory)
class ShowProductCategory(admin.ModelAdmin):
    list_display = ["category_name", "description", "image", "CategoryImage", "timestamp"]
    search_fields = ["category_name"]

@admin.register(HandmadeProduct)
class ShowHandmadeProduct(admin.ModelAdmin):
    list_display = ["user", "category", "product_name", "description", "price", "stock", "material", "image", "HandmadeProductImage", "created_at", "timestamp"]
    list_filter = ["category__category_name"]
    list_editable = ["stock"]

@admin.register(ProductImage)
class ShowProductImage(admin.ModelAdmin):
    list_display = ["product", "image", "ProductImage", "timestamp"]
    list_per_page = 2

@admin.register(ProductCart)
class ShowProductCart(admin.ModelAdmin):
    list_display = ["user", "product", "price", "quantity", "order_id", "order_status", "timestamp"]
    list_editable = ["quantity"]

@admin.register(Order)
class ShowOrder(admin.ModelAdmin):
    list_display = [
        "user", "product", "quantity", "total_price",
        "shipping_address", "order_date",
        "delivery_date", "status", "timestamp"
    ]
    list_display_links = ["product"]
    list_editable = ["status"]
    list_filter = ["status"]

@admin.register(Payment)
class ShowPayment(admin.ModelAdmin):
    list_display = [
        "user", "order", "amount", "payment_method",
        "status", "payment_date", "timestamp"
    ]
    list_editable = ["status"]
    list_filter = ["payment_method", "status"]

@admin.register(WishList)
class ShowWishList(admin.ModelAdmin):
    list_display = ["user", "product", "created_at", "timestamp"]
    list_editable = ["product"]

@admin.register(Review)
class ShowReview(admin.ModelAdmin):
    list_display = ["user", "product", "comment", "review_date", "timestamp"]
    list_filter = ["review_date"]

@admin.register(ContactUs)
class ShowContact(admin.ModelAdmin):
    list_display = ["Name", "email", "subject", "message", "phone", "created_at", "timestamp"]
    list_filter = ["timestamp"]








