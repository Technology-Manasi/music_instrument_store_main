from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Order, OrderItem
from products.models import Instrument

@receiver(post_save, sender=Order)
def update_product_stock(sender, instance, created, **kwargs):
    if instance.payment_status == 'SUCCESS' and instance.order_status == 'PROCESSING':
        # Ensure this logic runs only once per successful order
        # You might need a more robust check if order status can change back and forth
        for item in instance.items.all():
            product = item.product
            if product.stock >= item.quantity:
                product.stock -= item.quantity
                product.save()
            else:
                # Handle insufficient stock (e.g., log, notify admin, cancel order)
                print(f"Warning: Insufficient stock for {product.name} (Order {instance.id})")
                # You might want to revert the order status to "PENDING" or "FAILED"
                # or send a notification to admin.
