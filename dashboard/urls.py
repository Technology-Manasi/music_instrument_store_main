
from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard_home, name='dashboard_home'),

    # Product Management
    path('products/', views.product_list_admin, name='product_list_admin'),
    path('products/add/', views.product_create_admin, name='product_create_admin'),
    path('products/<int:pk>/edit/', views.product_update_admin, name='product_update_admin'),
    path('products/<int:pk>/delete/', views.product_delete_admin, name='product_delete_admin'),

    # Order Management
    path('orders/', views.order_list_admin, name='order_list_admin'),
    path('orders/<int:pk>/', views.order_detail_admin, name='order_detail_admin'),
    # REMOVED: path('orders/<int:pk>/update_status/', views.order_update_status_admin, name='order_update_status_admin'),
    # The 'order_detail_admin' view now handles both GET (display) and POST (update) for the order status form.

    # User Management
    path('users/', views.user_list_admin, name='user_list_admin'),
    path('users/<int:pk>/', views.user_detail_admin, name='user_detail_admin'),

   

    # Category Management
    path('categories/', views.category_list_admin, name='category_list_admin'),
    path('categories/add/', views.category_create_admin, name='category_create_admin'),
    path('categories/<int:pk>/edit/', views.category_update_admin, name='category_update_admin'),
    path('categories/<int:pk>/delete/', views.category_delete_admin, name='category_delete_admin'),

    # Brand Management
    path('brands/', views.brand_list_admin, name='brand_list_admin'),
    path('brands/add/', views.brand_create_admin, name='brand_create_admin'),
    path('brands/<int:pk>/edit/', views.brand_update_admin, name='brand_update_admin'),
    path('brands/<int:pk>/delete/', views.brand_delete_admin, name='brand_delete_admin'),
]