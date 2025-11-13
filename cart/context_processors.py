

from .cart import Cart

def cart_count(request):
    """
    Context processor to make the total number of items in the cart
    available globally in templates.
    """
    cart = Cart(request)
    # Change 'cart.count' to 'len(cart)'
    return {'cart_item_count': len(cart)}