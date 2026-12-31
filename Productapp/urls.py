from django.urls import path
from . import views

urlpatterns = [
    path("register/", views.register, name="customer_register"),
    path("login/", views.customer_login, name="customer_login"),
    path("customer-home/", views.customer_home, name="customer_home"),
    path("logout/", views.customer_logout, name="customer_logout"),

    path("product/<int:product_id>/",
         views.product_details, name="product_details"),

    path("cart/add/<int:product_id>/",
         views.add_to_cart, name="add_to_cart"),

    path("wishlist/add/<int:product_id>/",
         views.add_to_wishlist, name="add_to_wishlist"),
    path("cart/", views.customer_cart, name="customer_cart"),
    path("wishlist/", views.customer_wishlist, name="customer_wishlist"),
    path("cart/update/<int:cart_id>/",
         views.update_cart, name="update_cart"),
    path("wishlist/remove/<int:wishlist_id>/",
         views.remove_wishlist, name="remove_wishlist"),
    path("profile/", views.customer_profile,
        name="customer_profile"),
    path("checkout/", views.checkout, name="checkout"),
    path("orders/", views.customer_orders, name="customer_orders"),
    path("add-review/<int:product_id>/", views.add_review, name="add_review"),
    path("contact-us/", views.contact_us, name="contact_us"),
    path("seller-dashboard/", views.seller_dashboard, name="seller_dashboard"),
    path("seller/add-product/", views.seller_add_product, name="seller_add_product"),
path(
    "seller/delete-product/<int:product_id>/",
    views.seller_delete_product,
    name="seller_delete_product"
),
    path("seller/logout/", views.seller_logout, name="seller_logout"),
    path("seller/orders/", views.seller_orders, name="seller_orders"),
    path("seller/orders/<int:order_id>/update/",views.seller_update_order_status,name="seller_update_order_status"),
path(
    "seller/orders/<int:order_id>/mark-paid/",
    views.seller_mark_cod_paid,
    name="seller_mark_cod_paid"
),
path("seller/reviews/", views.seller_reviews, name="seller_reviews"),
path(
    "customize-product/<int:product_id>/",
    views.customize_product,
    name="customize_product"
),
path(
    "seller/customization-requests/",
    views.seller_customization_requests,
    name="seller_customization_requests"
),
path(
    "seller/update-customization/<int:request_id>/",
    views.seller_update_customization_request,
    name="seller_update_customization_request"
),
path(
    "my-customization-requests/",
    views.customer_customization_requests,
    name="customer_customization_requests"
),
]