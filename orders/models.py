# orders/models.py
from django.db import models
from django.conf import settings
from products.models import Instrument
from users.models import Address

class Order(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='orders')
    address = models.ForeignKey(Address, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders')
    
    # Add this field to store the shipping cost
    shipping_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0.00) 

    # Razorpay fields (for online payments)
    razorpay_order_id = models.CharField(max_length=100, blank=True, null=True)
    razorpay_payment_id = models.CharField(max_length=100, blank=True, null=True)
    razorpay_signature = models.CharField(max_length=200, blank=True, null=True)

    paid = models.BooleanField(default=False)

    PAYMENT_METHOD_CHOICES = [
        ('ONLINE', 'Online Payment'),
        ('COD', 'Cash on Delivery'),
    ]
    payment_method = models.CharField(max_length=10, choices=PAYMENT_METHOD_CHOICES, default='ONLINE')

    PAYMENT_STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('SUCCESS', 'Success'),
        ('FAILED', 'Failed'),
    ]
    payment_status = models.CharField(max_length=10, choices=PAYMENT_STATUS_CHOICES, default='PENDING')

    ORDER_STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('PROCESSING', 'Processing'),
        ('SHIPPED', 'Shipped'),
        ('DELIVERED', 'Delivered'),
        ('CANCELLED', 'Cancelled'),
    ]
    order_status = models.CharField(max_length=15, choices=ORDER_STATUS_CHOICES, default='PENDING')

    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ('-created',)
        indexes = [
            models.Index(fields=['-created']),
        ]

    def __str__(self):
        return f'Order {self.id} by {self.user.username}'

    def get_total_cost(self):
        # This method can be used to calculate the final total including shipping
        subtotal = sum(item.get_cost() for item in self.items.all())
        return subtotal + self.shipping_cost


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Instrument, related_name='order_items', on_delete=models.CASCADE)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ('order', 'product')

    def __str__(self):
        return f'Item {self.id} for Order {self.order.id}'

    def get_cost(self):
        return self.price * self.quantity
