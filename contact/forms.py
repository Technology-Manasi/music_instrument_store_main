

from django import forms

class ContactForm(forms.Form):
    """
    Form for users to send a message to the store.
    """
    name = forms.CharField(
        max_length=100, 
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg border-0 bg-light rounded-3 ps-3', 
            'placeholder': 'Your Name',
            'required': 'required'
        })
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control form-control-lg border-0 bg-light rounded-3 ps-3', 
            'placeholder': 'Your Email',
            'required': 'required'
        })
    )
    subject = forms.CharField(
        max_length=200, 
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg border-0 bg-light rounded-3 ps-3', 
            'placeholder': 'Subject',
            'required': 'required'
        })
    )
    message = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control border-0 bg-light rounded-3 ps-3', 
            'placeholder': 'Your Message',
            'required': 'required'
        }),
        max_length=1000
    )