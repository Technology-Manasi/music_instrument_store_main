from django.test import TestCase

# Create your tests here.
music_instrument_store/products/urls.py
Python

from django.urls import path
from . import views

app_name = 'products'

urlpatterns = [
    path('', views.instrument_list, name='instrument_list'),
    path('category/<slug:category_slug>/', views.instrument_list, name='instrument_list_by_category'),
    path('brand/<slug:brand_slug>/', views.instrument_list, name='instrument_list_by_brand'),
    path('<int:id>/<slug:slug>/', views.instrument_detail, name='instrument_detail'),
    path('search/', views.instrument_search, name='instrument_search'),
]