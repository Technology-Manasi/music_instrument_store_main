# feedback/urls.py

from django.urls import path
from . import views

app_name = 'feedback' # Namespace for URLs, e.g., {% url 'feedback:feedback_form' %}

urlpatterns = [
    path('', views.feedback_view, name='feedback_form'),
    path('success/', views.feedback_success_view, name='feedback_success'),
]

