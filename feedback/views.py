from django.shortcuts import render, redirect
from django.urls import reverse
from django.contrib import messages
from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags

from .forms import FeedbackForm
from .models import Feedback


def feedback_view(request):
    """
    Handles displaying and processing the feedback form.
    Shows a login-required box if the user is not authenticated.
    """
    if not request.user.is_authenticated:
        # No form processing, just show template (your template will handle login box)
        return render(request, 'feedback/feedback_form.html', {
            'form': None,
            'page_title': 'Provide Feedback'
        })

    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.user = request.user
            feedback.save()

            # ✅ Optional: Send an HTML email notification to the store admin
            try:
                user_name = request.user.get_full_name() or request.user.username
                user_email = request.user.email

                # Render the HTML email template
                html_message = render_to_string('feedback/feedback_email.html', {
                    'name': user_name,
                    'email': user_email,
                    'rating': feedback.rating,
                    'subject': feedback.subject,
                    'message': feedback.message,
                    'submitted_at': feedback.submitted_at,
                })

                # Plain text fallback
                text_message = strip_tags(html_message)

                subject = f"New Customer Feedback: {feedback.subject or 'No Subject'}"
                from_email = settings.EMAIL_HOST_USER
                recipient_list = [settings.DEFAULT_FROM_EMAIL]

                email = EmailMultiAlternatives(
                    subject,
                    text_message,
                    from_email,
                    recipient_list,
                )
                email.attach_alternative(html_message, "text/html")
                email.send()

                messages.success(request, '✅ Thank you for your feedback! We appreciate it.')
            except Exception as e:
                print(f"Error sending feedback email: {e}")
                messages.warning(request, '⚠️ Feedback saved, but email notification failed.')

            return redirect(reverse('feedback:feedback_success'))
        else:
            messages.error(request, '❌ Please correct the errors below.')
    else:
        # Pre-fill form for authenticated users
        initial_data = {
            "name": request.user.get_full_name() or request.user.username,
            "email": request.user.email,
        }
        form = FeedbackForm(initial=initial_data)

    return render(request, 'feedback/feedback_form.html', {
        'form': form,
        'page_title': 'Provide Feedback'
    })


def feedback_success_view(request):
    """
    Displays a success message after feedback submission.
    """
    return render(request, 'feedback/feedback_success.html', {
        'page_title': 'Feedback Submitted Successfully'
    })
