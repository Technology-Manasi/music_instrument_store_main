from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import CustomUser, Address
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit

class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ('username', 'email', 'phone_number')

class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'phone_number', 'first_name', 'last_name')

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'email', 'phone_number']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            'first_name',
            'last_name',
            'email',
            'phone_number',
            Submit('submit', 'Update Profile', css_class='btn btn-primary mt-3')
        )

class AddressForm(forms.ModelForm):
    class Meta:
        model = Address
        # Change the order of the fields here
        fields = ['country', 'zip_code', 'state', 'city', 'street_address','is_default',]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        # Change the order of the layout elements here
        self.helper.layout = Layout(
            'country',
            'zip_code',
            'state',
            'city',
            'street_address',
            'is_default',
            Submit('submit', 'Save Address', css_class='btn btn-primary mt-3')
        )