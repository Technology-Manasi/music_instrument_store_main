from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('checkout/', views.checkout_view, name='checkout'),
    path('payment_success/', views.payment_success_view, name='payment_success'),
    path('payment_failed/', views.payment_failed_view, name='payment_failed'),
    path('history/', views.order_history_view, name='order_history'),
    path('detail/<int:order_id>/', views.order_detail_view, name='order_detail'),
]