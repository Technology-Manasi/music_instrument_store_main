

from django import forms
from products.models import Instrument, Category, Brand
from orders.models import Order
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit
from products.validators import validate_instrument_image_size, validate_instrument_image_dimensions, validate_image_content_type

class InstrumentForm(forms.ModelForm):
    class Meta:
        model = Instrument
        fields = ['category', 'brand', 'name', 'slug', 'image', 'description', 'price', 'stock', 'available']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            'category',
            'brand',
            'name',
            'slug',
            'image',
            'description',
            'price',
            'stock',
            'available',
            Submit('submit', 'Save Instrument', css_class='btn btn-primary mt-3')
        )
    
    def clean_image(self):
        image = self.cleaned_data.get('image')

        if not image:
            return image

        validate_image_content_type(image)
        validate_instrument_image_size(image)
        validate_instrument_image_dimensions(image)
        
        return image

class OrderUpdateForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['order_status', 'payment_status']
        widgets = {
            'order_status': forms.Select(attrs={
                'class': 'form-select',
                'onchange': 'handleStatusChange(this)'
            }),
            'payment_status': forms.Select(attrs={
                'class': 'form-select'
            })
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            'order_status',
            'payment_status',
            Submit('submit', 'Update Order Status', css_class='btn btn-primary mt-3')
        )

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'slug']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            'name',
            'slug',
            Submit('submit', 'Save Category', css_class='btn btn-primary mt-3')
        )

class BrandForm(forms.ModelForm):
    class Meta:
        model = Brand
        fields = ['name', 'slug']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            'name',
            'slug',
            Submit('submit', 'Save Brand', css_class='btn btn-primary mt-3')
        )