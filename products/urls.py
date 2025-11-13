# products/urls.py

from django.urls import path
from . import views

# This is important for namespacing your URLs
app_name = 'products'

urlpatterns = [
    # URLs for instrument listing
    path('', views.instrument_list, name='instrument_list'),
    path('search/', views.instrument_search, name='instrument_search'),
    path('<slug:category_slug>/', views.instrument_list_by_category, name='instrument_list_by_category'),
    path('brand/<slug:brand_slug>/', views.instrument_list_by_brand, name='instrument_list_by_brand'),
    
    # URL for handling rating submission
    path('<int:id>/rate/', views.rate_product, name='rate_product'),

    # URL for the instrument detail page
    path('<int:id>/<slug:slug>/', views.instrument_detail, name='instrument_detail'),

 
]