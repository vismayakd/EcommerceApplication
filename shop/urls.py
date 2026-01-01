from django.urls import path
from . import views

urlpatterns = [
    # Authentication URLs
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Product URLs
    path('', views.home_view, name='home'),
    path('products/', views.product_list_view, name='product_list'),
    path('products/<int:product_id>/', views.product_detail_view, name='product_detail'),
    
    # Wishlist URLs
    path('wishlist/', views.wishlist_view, name='wishlist'),
    path('wishlist/add/<int:product_id>/', views.add_to_wishlist, name='add_to_wishlist'),
    path('wishlist/remove/<int:product_id>/', views.remove_from_wishlist, name='remove_from_wishlist'),
    
    # Cart URLs
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/<int:cart_item_id>/', views.update_cart_quantity, name='update_cart_quantity'),
    path('cart/remove/<int:cart_item_id>/', views.remove_from_cart, name='remove_from_cart'),
    
    # Order URLs
    path('checkout/', views.checkout_view, name='checkout'),
    path('place-order/', views.place_order, name='place_order'),
    path('order-success/<int:order_id>/', views.order_success_view, name='order_success'),
    path('order-history/', views.order_history_view, name='order_history'),
    
    # Admin Category URLs
    path('admin-panel/categories/', views.admin_category_list, name='admin_category_list'),
    path('admin-panel/categories/create/', views.admin_category_create, name='admin_category_create'),
    path('admin-panel/categories/<int:category_id>/edit/', views.admin_category_update, name='admin_category_update'),
    path('admin-panel/categories/<int:category_id>/delete/', views.admin_category_delete, name='admin_category_delete'),
    
    # Admin Product URLs
    path('admin-panel/products/', views.admin_product_list, name='admin_product_list'),
    path('admin-panel/products/create/', views.admin_product_create, name='admin_product_create'),
    path('admin-panel/products/<int:product_id>/edit/', views.admin_product_update, name='admin_product_update'),
    path('admin-panel/products/<int:product_id>/delete/', views.admin_product_delete, name='admin_product_delete'),
    
    # Admin Order URLs
    path('admin-panel/orders/', views.admin_order_list, name='admin_order_list'),
]
