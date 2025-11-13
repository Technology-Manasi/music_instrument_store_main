from django.urls import path
from . import views

app_name = 'cart'

urlpatterns = [
    # Changed 'cart_detail' to 'view_cart' to match cart/views.py
    path('', views.view_cart, name='view_cart'),
    # This is the line that defines the 'add_to_cart' name
    path('add/<int:instrument_id>/', views.add_to_cart, name='add_to_cart'),
    # Changed 'cart_remove' to 'remove_from_cart' to match cart/views.py
    path('remove/<int:instrument_id>/', views.remove_from_cart, name='remove_from_cart'),
    # Changed 'cart_update' to 'update_cart_quantity' to match cart/views.py
    #path('update/<int:item_id>/', views.update_cart_quantity, name='update_cart_quantity'),
    path('update/<int:instrument_id>/', views.update_cart_quantity, name='update_cart_quantity'),
]