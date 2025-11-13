from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from .forms import ContactForm
from .models import ContactMessage

def contact_us(request):
    """
    Handle the contact form submission.
    Only logged-in users can submit the form.
    """
    if request.method == 'POST':
        # ✅ Validation: Prevent submission if user is not logged in
        if not request.user.is_authenticated:
            messages.error(request, "Please log in before submitting the contact form.")
            return redirect('login')  # Update 'login' to your login URL name

        form = ContactForm(request.POST)
        if form.is_valid():
            # Save the message in the database
            ContactMessage.objects.create(
                name=form.cleaned_data['name'],
                email=form.cleaned_data['email'],
                subject=form.cleaned_data['subject'],
                message=form.cleaned_data['message']
            )

            # Context for the email template
            context = {
                'name': form.cleaned_data['name'],
                'email': form.cleaned_data['email'],
                'subject': form.cleaned_data['subject'],
                'message': form.cleaned_data['message']
            }
            
            # Render the HTML and plain text versions of the email
            html_content = render_to_string('emails/contact_message_template.html', context)
            plain_message = (
                f"From: {context['name']} <{context['email']}>\n\n"
                f"Subject: {context['subject']}\n\n"
                f"Message:\n{context['message']}"
            )
            
            subject = f"New Contact Form Submission: {context['subject']}"
            from_email = settings.EMAIL_HOST_USER
            recipient_list = [settings.EMAIL_HOST_USER]

            try:
                msg = EmailMultiAlternatives(subject, plain_message, from_email, recipient_list)
                msg.attach_alternative(html_content, "text/html")
                msg.send(fail_silently=False)
                messages.success(request, "Your message has been sent successfully! We will get back to you shortly.")
                return redirect('contact:contact_us')
            except Exception as e:
                messages.error(request, f"There was an error sending your message. Please try again. Error: {e}")
    else:
        # Pre-fill form fields for logged-in users
        if request.user.is_authenticated:
            initial_data = {
                'name': request.user.get_full_name() or request.user.username,
                'email': request.user.email,
            }
            form = ContactForm(initial=initial_data)
        else:
            form = ContactForm()
    
    return render(request, 'contact/contact.html', {'form': form})
