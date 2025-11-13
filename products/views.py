# products/views.py

from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.conf import settings
from .models import Category, Brand, Instrument, Rating
from .forms import RatingForm
from cart.forms import CartAddProductForm

# --- Product Catalog Views ---

def instrument_list(request):
    """
    Displays a list of all available musical instruments.
    """
    categories = Category.objects.all()
    brands = Brand.objects.all()
    instruments = Instrument.objects.filter(available=True)

    return render(request, 'products/instrument_list.html', {
        'category': None,
        'brand': None,
        'categories': categories,
        'brands': brands,
        'instruments': instruments
    })

def instrument_list_by_category(request, category_slug):
    """
    Displays a list of instruments filtered by a specific category.
    """
    category = get_object_or_404(Category, slug=category_slug)
    categories = Category.objects.all()
    brands = Brand.objects.all()
    instruments = Instrument.objects.filter(available=True, category=category)

    return render(request, 'products/instrument_list.html', {
        'category': category,
        'brand': None,
        'categories': categories,
        'brands': brands,
        'instruments': instruments
    })

def instrument_list_by_brand(request, brand_slug):
    """
    Displays a list of instruments filtered by a specific brand.
    """
    brand = get_object_or_404(Brand, slug=brand_slug)
    categories = Category.objects.all()
    brands = Brand.objects.all()
    instruments = Instrument.objects.filter(available=True, brand=brand)

    return render(request, 'products/instrument_list.html', {
        'category': None,
        'brand': brand,
        'categories': categories,
        'brands': brands,
        'instruments': instruments
    })

def instrument_search(request):
    """
    Handles product search functionality across name, description, category, and brand.
    """
    query = request.GET.get('q')
    instruments = Instrument.objects.filter(available=True)
    
    if query:
        instruments = instruments.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(category__name__icontains=query) |
            Q(brand__name__icontains=query)
        ).distinct()
    
    categories = Category.objects.all()
    brands = Brand.objects.all()

    return render(request, 'products/instrument_list.html', {
        'query': query,
        'instruments': instruments,
        'categories': categories,
        'brands': brands,
        'category': None,
        'brand': None,
    })

def instrument_detail(request, id, slug):
    """
    Displays the details of a single instrument, along with forms for adding to cart and rating.
    """
    instrument = get_object_or_404(Instrument, id=id, slug=slug, available=True)
    cart_product_form = CartAddProductForm()

    has_rated = False
    if request.user.is_authenticated:
        has_rated = Rating.objects.filter(user=request.user, product=instrument).exists()
    
    ratings = Rating.objects.filter(product=instrument)
    
    context = {
        'instrument': instrument,
        'cart_product_form': cart_product_form,
        'rating_form': RatingForm(),
        'has_rated': has_rated,
        'ratings': ratings,
    }
    return render(request, 'products/instrument_detail.html', context)


# --- Rating Views ---

@login_required
def rate_product(request, id):
    """
    Handles the submission of a user's rating for a product.
    """
    instrument = get_object_or_404(Instrument, id=id, available=True)
    
    if Rating.objects.filter(user=request.user, product=instrument).exists():
        messages.error(request, "You have already rated this product.")
        return redirect('products:instrument_detail', id=instrument.id, slug=instrument.slug)

    if request.method == 'POST':
        form = RatingForm(request.POST)
        if form.is_valid():
            rating = form.save(commit=False)
            rating.user = request.user
            rating.product = instrument
            rating.save()
            messages.success(request, "Thank you for your rating!")
        else:
            messages.error(request, "Invalid rating. Please enter a number between 1 and 5.")
    
    return redirect('products:instrument_detail', id=instrument.id, slug=instrument.slug)


