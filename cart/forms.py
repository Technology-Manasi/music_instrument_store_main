
from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Hidden

class CartAddProductForm(forms.Form):
    quantity = forms.IntegerField(
        min_value=1,
        widget=forms.NumberInput(attrs={
            'class': 'form-control form-control-sm text-center',
            'style': 'width: 70px;',
            'aria-label': 'Quantity'
        })
    )
    override = forms.BooleanField(
        required=False,
        initial=False,
        widget=forms.HiddenInput
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_show_labels = False # Often useful for inline forms
        self.helper.layout = Layout(
            'quantity',
            Hidden('override', 'True'), # Explicitly set override to True for update form
        )
        # If you want to keep the submit button separate as you have it,
        # you don't need to add it to the form.helper.layout