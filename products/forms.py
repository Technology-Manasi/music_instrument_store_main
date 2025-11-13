# products/forms.py

from django import forms
from .models import Rating

class RatingForm(forms.ModelForm):
    class Meta:
        model = Rating
        fields = ('score',)
        labels = {
            'score': 'Your Rating (1-5)'
        }
        widgets = {
            'score': forms.NumberInput(attrs={
                'min': 1,
                'max': 5,
                'class': 'form-control',
                'placeholder': 'Enter your rating (1-5)'
            })
        }

