from django.db import models
from django.conf import settings
from products.models import Instrument

class Cart(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True)
    # If user is null, it's a session-based cart
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True) # Added from previous errors, ensuring it's here

    def __str__(self):
        return f"Cart {self.id} for {self.user.username if self.user else 'Anonymous'}"

    def get_total_price(self):
        return sum(item.get_total_price() for item in self.items.all())

class CartItem(models.Model):
    # Change Cart to 'Cart' (a string)
    cart = models.ForeignKey('Cart', related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Instrument, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2) # Price at the time of adding to cart

    class Meta:
        unique_together = ('cart', 'product') # One product per cart item

    def __str__(self):
        return f"{self.quantity} x {self.product.name} in Cart {self.cart.id}"

    def get_total_price(self):
        return self.price * self.quantity