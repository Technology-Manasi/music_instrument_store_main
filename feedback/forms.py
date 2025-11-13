# feedback/forms.py

from django import forms
from .models import Feedback

class FeedbackForm(forms.ModelForm):
    """
    Form for submitting customer feedback.
    """
    # Override fields to make them required or add custom widgets if needed
    name = forms.CharField(
        max_length=100,
        required=False, # Optional field
        widget=forms.TextInput(attrs={'placeholder': 'Your Name (optional)'}),
        help_text="Enter your name."
    )
    email = forms.EmailField(
        required=False, # Optional field
        widget=forms.EmailInput(attrs={'placeholder': 'Your Email (optional)'}),
        help_text="Enter your email address."
    )
    subject = forms.CharField(
        max_length=200,
        required=False, # Optional field
        widget=forms.TextInput(attrs={'placeholder': 'Subject (optional)'}),
        help_text="Briefly describe the topic of your feedback."
    )
    message = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 5, 'placeholder': 'Your feedback message...'}),
        help_text="Please provide your feedback here."
    )
    rating = forms.ChoiceField(
        choices=[('', 'Select a rating (optional)')] + [(i, str(i)) for i in range(1, 6)],
        required=False,
        widget=forms.Select(),
        help_text="Rate your experience (1-5, 5 being best)."
    )

    class Meta:
        model = Feedback
        fields = ['name', 'email', 'subject', 'message', 'rating']

    def __init__(self, *args, **kwargs):
        """
        Initialize the form. If a user is provided, pre-fill name and email.
        """
        user = kwargs.pop('user', None) # Pop user from kwargs
        super().__init__(*args, **kwargs)

        # Apply Tailwind CSS classes to all fields for consistent styling
        for field_name, field in self.fields.items():
            field.widget.attrs.update({
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500'
            })

        # If a user is logged in, pre-fill name and email, and make them read-only
        if user and user.is_authenticated:
            if not self.instance.pk: # Only pre-fill if it's a new feedback object
                self.fields['name'].initial = user.get_full_name() or user.username
                self.fields['email'].initial = user.email
            # Optionally make them read-only if pre-filled by authenticated user
            self.fields['name'].widget.attrs['readonly'] = True
            self.fields['email'].widget.attrs['readonly'] = True
            self.fields['name'].widget.attrs['class'] += ' bg-gray-100 cursor-not-allowed'
            self.fields['email'].widget.attrs['class'] += ' bg-gray-100 cursor-not-allowed'

