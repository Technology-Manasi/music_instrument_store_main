import razorpay
from decimal import Decimal
from datetime import timedelta

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.db.models import F
from django.http import JsonResponse, HttpResponseBadRequest
from django.shortcuts import render, redirect, get_object_or_404
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils.html import strip_tags
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from cart.cart import Cart
from .models import Order, OrderItem
from users.models import Address


# ================== CHECKOUT VIEW ==================
@login_required
def checkout_view(request):
    cart = Cart(request)
    if not cart:
        messages.warning(request, "Your cart is empty. Please add items before checking out.")
        return redirect('products:instrument_list')

    # --- STOCK VALIDATION BEFORE CHECKOUT ---
    for item in cart:
        if item['quantity'] > item['product'].stock:
            messages.error(
                request,
                f"Not enough stock for {item['product'].name}. Only {item['product'].stock} units are available."
            )
            return redirect('cart:view_cart')
    # ------------------------------------------

    addresses = request.user.addresses.all()
    default_address = addresses.filter(is_default=True).first()

    subtotal = cart.get_total_price()
    total_items = sum(item['quantity'] for item in cart)
    shipping_cost = Decimal('0.00')
    if total_items < 3:
        shipping_cost = Decimal('50.00')

    final_total = subtotal + shipping_cost

    context = {
        'cart': cart,
        'addresses': addresses,
        'default_address': default_address,
        'razorpay_key_id': settings.RAZORPAY_KEY_ID,
        'order': None,
        'subtotal': subtotal,
        'shipping_cost': shipping_cost,
        'final_total': final_total,
    }

    if request.method == 'POST':
        selected_address_id = request.POST.get('address')
        payment_method = request.POST.get('payment_method', 'ONLINE')

        if not selected_address_id:
            messages.error(request, "Please select a shipping address.")
            return render(request, 'orders/checkout.html', context)

        try:
            selected_address = get_object_or_404(Address, id=selected_address_id, user=request.user)
        except Exception as e:
            messages.error(request, f"Invalid address selected: {e}")
            return render(request, 'orders/checkout.html', context)

        # ================== CASH ON DELIVERY ==================
        if payment_method == 'COD':
            order = Order.objects.create(
                user=request.user,
                address=selected_address,
                total_amount=final_total,
                shipping_cost=shipping_cost,
                payment_method='COD',
                payment_status='PENDING',   # Will remain pending until delivery
                order_status='PENDING',
                paid=False
            )

            for item in cart:
                OrderItem.objects.create(
                    order=order,
                    product=item['product'],
                    price=item['price'],
                    quantity=item['quantity']
                )

            cart.clear()

            # Send confirmation email for COD
            send_order_confirmation_email(order, request)

            context.update({'order': order})
            messages.success(request, "Your order has been placed with Cash on Delivery!")
            return render(request, 'orders/checkout.html', context)

        # ================== RAZORPAY ONLINE PAYMENT ==================
        total_amount_for_razorpay = int(final_total * 100)
        client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

        try:
            razorpay_order = client.order.create({
                "amount": total_amount_for_razorpay,
                "currency": "INR",
                "receipt": f"order_rcptid_{request.user.id}_{cart.db_cart.id}",
                "notes": {
                    "user_id": request.user.id,
                    "cart_id": cart.db_cart.id,
                    "address_id": selected_address.id,
                }
            })

            order = Order.objects.create(
                user=request.user,
                address=selected_address,
                total_amount=final_total,
                shipping_cost=shipping_cost,
                razorpay_order_id=razorpay_order['id'],
                payment_method='ONLINE',
                payment_status='PENDING',
                order_status='PENDING',
                paid=False
            )

            for item in cart:
                OrderItem.objects.create(
                    order=order,
                    product=item['product'],
                    price=item['price'],
                    quantity=item['quantity']
                )

            cart.clear()

            context.update({
                'order': order,
                'razorpay_key_id': settings.RAZORPAY_KEY_ID,
                'razorpay_order_id': razorpay_order['id'],
                'razorpay_amount': total_amount_for_razorpay,
                'customer_name': request.user.get_full_name() or request.user.username,
                'customer_email': request.user.email,
                'customer_phone': selected_address.phone_number,
                'callback_url': request.build_absolute_uri(reverse('orders:payment_success')),
            })

            return render(request, 'orders/checkout.html', context)

        except Exception as e:
            messages.error(request, f"Error initiating payment: {e}")
            return redirect('cart:view_cart')

    return render(request, 'orders/checkout.html', context)


# ================== PAYMENT SUCCESS ==================
@csrf_exempt
def payment_success_view(request):
    order = None  # ✅ Prevents UnboundLocalError in all branches

    if request.method != "POST":
        messages.error(request, "Invalid request method for payment callback.")
        return render(request, 'orders/payment_failed.html', {
            'message': "Invalid request method.",
            'order': order
        })

    razorpay_client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

    payment_id = request.POST.get('razorpay_payment_id')
    order_id = request.POST.get('razorpay_order_id')
    signature = request.POST.get('razorpay_signature')

    if not (payment_id and order_id and signature):
        if order_id:
            order = Order.objects.filter(razorpay_order_id=order_id).first()
            if order:
                order.payment_status = 'FAILED'
                order.order_status = 'CANCELLED'
                order.paid = False
                order.save()
        messages.error(request, "Missing payment parameters from gateway.")
        return render(request, 'orders/payment_failed.html', {
            'message': "Missing payment parameters.",
            'order': order
        })

    try:
        razorpay_client.utility.verify_payment_signature({
            'razorpay_order_id': order_id,
            'razorpay_payment_id': payment_id,
            'razorpay_signature': signature
        })
    except razorpay.errors.SignatureVerificationError as e:
        order = Order.objects.filter(razorpay_order_id=order_id).first()
        if order:
            order.payment_status = 'FAILED'
            order.order_status = 'CANCELLED'
            order.paid = False
            order.save()
        messages.error(request, f"Payment signature verification failed: {e}")
        return render(request, 'orders/payment_failed.html', {
            'message': f"Payment security verification failed: {e}",
            'order': order
        })

    order = Order.objects.filter(razorpay_order_id=order_id).first()
    if not order:
        messages.error(request, "Order not found after payment. Please contact support.")
        return render(request, 'orders/payment_failed.html', {
            'message': "Associated order not found.",
            'order': None
        })

    # --- Deduct stock safely ---
    for item in order.items.select_related('product').all():
        item.product.stock = F('stock') - item.quantity
        item.product.save(update_fields=['stock'])

    order.razorpay_payment_id = payment_id
    order.razorpay_signature = signature
    order.payment_status = 'SUCCESS'
    order.order_status = 'PROCESSING'
    order.paid = True
    order.save()

    send_order_confirmation_email(order, request)

    messages.success(request, f"Payment successful for Order ID: {order.id}! Your order is being processed.")
    return render(request, 'orders/payment_success.html', {'order': order})


# ================== PAYMENT FAILED ==================
@csrf_exempt
@require_POST
def payment_failed_view(request):
    razorpay_order_id = request.POST.get('razorpay_order_id')
    error_description = request.POST.get('error[description]', 'Payment was cancelled or failed.')

    order = None
    if razorpay_order_id:
        order = Order.objects.filter(razorpay_order_id=razorpay_order_id).first()
        if order:
            order.payment_status = 'FAILED'
            order.order_status = 'CANCELLED'
            order.paid = False
            order.save()
            messages.error(request, f"Payment failed for Order ID: {order.id}. Reason: {error_description}")
        else:
            messages.error(request, f"Payment failed. Order not found for Razorpay Order ID: {razorpay_order_id}. Reason: {error_description}")
    else:
        messages.error(request, f"Payment failed. No Razorpay Order ID provided. Reason: {error_description}")

    return render(request, 'orders/payment_failed.html', {'order': order, 'message': error_description})


# ================== ORDER HISTORY ==================
@login_required
def order_history_view(request):
    orders = Order.objects.filter(user=request.user).order_by('-created')
    return render(request, 'orders/order_history.html', {'orders': orders})


# ================== ORDER DETAIL ==================
@login_required
def order_detail_view(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    estimated_delivery_date = order.created + timedelta(days=7)

    context = {
        'order': order,
        'estimated_delivery_date': estimated_delivery_date,
    }
    return render(request, 'orders/order_detail.html', context)


# ================== EMAIL SENDER ==================
def send_order_confirmation_email(order, request):
    subject = f'Order Confirmation - Music Instrument Store - Order #{order.id}'
    estimated_delivery_date = order.created + timedelta(days=7)

    html_message = render_to_string(
        'emails/order_confirmation.html',
        {
            'order': order,
            'user': order.user,
            'request': request,
            'estimated_delivery_date': estimated_delivery_date,
        },
        request=request
    )

    plain_message = strip_tags(html_message)
    from_email = settings.DEFAULT_FROM_EMAIL
    to_email = order.user.email

    try:
        send_mail(subject, plain_message, from_email, [to_email], html_message=html_message)
        print(f"Order confirmation email sent to {to_email} for order {order.id}")
    except Exception as e:
        print(f"Error sending order confirmation email to {to_email}: {e}")
