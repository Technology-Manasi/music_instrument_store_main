from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from products.models import Instrument
from .cart import Cart
from .forms import CartAddProductForm
from django.contrib import messages
from django.http import JsonResponse


# Display the cart
def view_cart(request):
    cart = Cart(request)
    for item in cart:
        item['update_quantity_form'] = CartAddProductForm(
            initial={'quantity': item['quantity'], 'override': True}
        )
    return render(request, 'cart/cart.html', {'cart': cart})


# Add to cart
@require_POST
def add_to_cart(request, instrument_id):
    cart = Cart(request)
    product = get_object_or_404(Instrument, id=instrument_id)
    form = CartAddProductForm(request.POST)

    # Check if AJAX request
    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'

    if form.is_valid():
        cd = form.cleaned_data
        quantity_to_add = cd['quantity']

        # Current quantity in cart
        current_quantity = cart.get_item_quantity(product.id)
        total_quantity = current_quantity + quantity_to_add

        # Stock validation
        if total_quantity > product.stock:
            error_message = (
                f"You cannot add {quantity_to_add} more of '{product.name}'. "
                f"Only {product.stock} items are available."
            )
            if is_ajax:
                return JsonResponse({'status': 'error', 'message': error_message}, status=400)
            messages.error(request, error_message)
        else:
            # Add product
            cart.add(product=product, quantity=quantity_to_add, override_quantity=False)
            success_message = f"Added {quantity_to_add} of '{product.name}' to your cart."

            if is_ajax:
                return JsonResponse({
                    'status': 'success',
                    'message': success_message,
                    'cart_count': len(cart)
                })
            messages.success(request, success_message)

    # Non-AJAX → redirect back to same page
    if not is_ajax:
        return redirect(request.META.get('HTTP_REFERER', 'products:instrument_list'))

    # Invalid form (AJAX)
    return JsonResponse({'status': 'error', 'message': 'Invalid form data.'}, status=400)


# Remove from cart
@require_POST
def remove_from_cart(request, instrument_id):
    cart = Cart(request)
    product = get_object_or_404(Instrument, id=instrument_id)
    cart.remove(product)
    messages.info(request, f"{product.name} removed from your cart.")
    return redirect('cart:view_cart')


# Update quantity
@require_POST
def update_cart_quantity(request, instrument_id):
    cart = Cart(request)
    product = get_object_or_404(Instrument, id=instrument_id)
    form = CartAddProductForm(request.POST)

    if form.is_valid():
        cd = form.cleaned_data
        quantity_to_update = cd['quantity']

        if quantity_to_update > product.stock:
            messages.error(
                request,
                f"Cannot update quantity to {quantity_to_update}. "
                f"Only {product.stock} of '{product.name}' available."
            )
        else:
            cart.add(product=product, quantity=quantity_to_update, override_quantity=True)
            messages.success(request, f"Quantity for {product.name} updated to {quantity_to_update}.")

    return redirect('cart:view_cart')
