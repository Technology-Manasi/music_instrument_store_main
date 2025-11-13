
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import user_passes_test, login_required
from django.contrib import messages
from django.template.loader import render_to_string
from django.core.mail import send_mail
from django.conf import settings
from django.http import JsonResponse # Note: This can be removed if not used elsewhere

from products.models import Instrument, Category, Brand
from orders.models import Order
from users.models import CustomUser
from .forms import InstrumentForm, OrderUpdateForm, CategoryForm, BrandForm

# Helper function to check if user is staff (admin/manager)
def is_staff_check(user):
    return user.is_staff

@login_required
@user_passes_test(is_staff_check)
def dashboard_home(request):
    total_products = Instrument.objects.count()
    total_orders = Order.objects.count()
    pending_orders = Order.objects.filter(order_status='PENDING').count()
    total_users = CustomUser.objects.count()
    return render(request, 'dashboard/dashboard_home.html', {
        'total_products': total_products,
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'total_users': total_users,
    })

# --- Product Management ---
@login_required
@user_passes_test(is_staff_check)
def product_list_admin(request):
    products = Instrument.objects.all().order_by('name')
    return render(request, 'dashboard/product_list_admin.html', {'products': products})

@login_required
@user_passes_test(is_staff_check)
def product_create_admin(request):
    if request.method == 'POST':
        form = InstrumentForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Instrument added successfully!')
            return redirect('dashboard:product_list_admin')
    else:
        form = InstrumentForm()
    return render(request, 'dashboard/product_form_admin.html', {'form': form, 'title': 'Add New Instrument'})

@login_required
@user_passes_test(is_staff_check)
def product_update_admin(request, pk):
    product = get_object_or_404(Instrument, pk=pk)
    if request.method == 'POST':
        form = InstrumentForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'Instrument updated successfully!')
            return redirect('dashboard:product_list_admin')
    else:
        form = InstrumentForm(instance=product)
    return render(request, 'dashboard/product_form_admin.html', {'form': form, 'title': f'Edit Instrument: {product.name}'})

@login_required
@user_passes_test(is_staff_check)
def product_delete_admin(request, pk):
    product = get_object_or_404(Instrument, pk=pk)
    if request.method == 'POST':
        product.delete()
        messages.success(request, 'Instrument deleted successfully!')
        return redirect('dashboard:product_list_admin')
    messages.error(request, 'Invalid request to delete product.')
    return redirect('dashboard:product_list_admin')

# --- Order Management ---
@login_required
@user_passes_test(is_staff_check)
def order_list_admin(request):
    orders = Order.objects.all().order_by('-created')
    return render(request, 'dashboard/order_list_admin.html', {'orders': orders})

@login_required
@user_passes_test(is_staff_check)
def order_detail_admin(request, pk):
    order = get_object_or_404(Order, pk=pk)

    if request.method == 'POST':
        form = OrderUpdateForm(request.POST, instance=order)
        if form.is_valid():
            previous_status = order.order_status
            updated_order = form.save()
            
            messages.success(request, f'Order {order.id} status updated to {updated_order.order_status}.')

            if previous_status != updated_order.order_status and updated_order.order_status != 'PENDING':
                subject = f"Order Status Update - Order #{updated_order.id}"
                html_message = render_to_string('emails/order_status_update.html', {'order': updated_order, 'user': updated_order.user})
                plain_message = f"Your order #{updated_order.id} status has been updated to {updated_order.order_status}. For more details, visit our website."
                send_mail(subject, plain_message, settings.DEFAULT_FROM_EMAIL, [updated_order.user.email], html_message=html_message)
                messages.info(request, f'Order status update email sent to {updated_order.user.email}.')

            return redirect('dashboard:order_detail_admin', pk=pk)
        else:
            messages.error(request, 'There was an error updating the order status. Please check the form.')
    else:
        form = OrderUpdateForm(instance=order)

    context = {
        'order': order,
        'form': form,
    }
    return render(request, 'dashboard/order_detail_admin.html', context)

# --- User Management ---
@login_required
@user_passes_test(is_staff_check)
def user_list_admin(request):
    users = CustomUser.objects.all().order_by('username')
    return render(request, 'dashboard/user_list_admin.html', {'users': users})

@login_required
@user_passes_test(is_staff_check)
def user_detail_admin(request, pk):
    user = get_object_or_404(CustomUser, pk=pk)
    return render(request, 'dashboard/user_detail_admin.html', {'user': user})

# --- Category Management (Optional) ---
@login_required
@user_passes_test(is_staff_check)
def category_list_admin(request):
    categories = Category.objects.all().order_by('name')
    return render(request, 'dashboard/category_list_admin.html', {'categories': categories})

@login_required
@user_passes_test(is_staff_check)
def category_create_admin(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category added successfully!')
            return redirect('dashboard:category_list_admin')
    else:
        form = CategoryForm()
    return render(request, 'dashboard/category_form_admin.html', {'form': form, 'title': 'Add New Category'})

@login_required
@user_passes_test(is_staff_check)
def category_update_admin(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category updated successfully!')
            return redirect('dashboard:category_list_admin')
    else:
        form = CategoryForm(instance=category)
    return render(request, 'dashboard/category_form_admin.html', {'form': form, 'title': f'Edit Category: {category.name}'})

@login_required
@user_passes_test(is_staff_check)
def category_delete_admin(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        category.delete()
        messages.success(request, 'Category deleted successfully!')
        return redirect('dashboard:category_list_admin')
    messages.error(request, 'Invalid request to delete category.')
    return redirect('dashboard:category_list_admin')

# --- Brand Management (Optional) ---
@login_required
@user_passes_test(is_staff_check)
def brand_list_admin(request):
    brands = Brand.objects.all().order_by('name')
    return render(request, 'dashboard/brand_list_admin.html', {'brands': brands})

@login_required
@user_passes_test(is_staff_check)
def brand_create_admin(request):
    if request.method == 'POST':
        form = BrandForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Brand added successfully!')
            return redirect('dashboard:brand_list_admin')
    else:
        form = BrandForm()
    return render(request, 'dashboard/brand_form_admin.html', {'form': form, 'title': 'Add New Brand'})

@login_required
@user_passes_test(is_staff_check)
def brand_update_admin(request, pk):
    brand = get_object_or_404(Brand, pk=pk)
    if request.method == 'POST':
        form = BrandForm(request.POST, instance=brand)
        if form.is_valid():
            form.save()
            messages.success(request, 'Brand updated successfully!')
            return redirect('dashboard:brand_list_admin')
    else:
        form = BrandForm(instance=brand)
    return render(request, 'dashboard/brand_form_admin.html', {'form': form, 'title': f'Edit Brand: {brand.name}'})

@login_required
@user_passes_test(is_staff_check)
def brand_delete_admin(request, pk):
    brand = get_object_or_404(Brand, pk=pk)
    if request.method == 'POST':
        brand.delete()
        messages.success(request, 'Brand deleted successfully!')
        return redirect('dashboard:brand_list_admin')
    messages.error(request, 'Invalid request to delete brand.')
    return redirect('dashboard:brand_list_admin')