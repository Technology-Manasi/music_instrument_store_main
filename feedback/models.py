# feedback/models.py

from django.db import models
from django.conf import settings # Import settings to link to User model
from django.utils import timezone

class Feedback(models.Model):
    """
    Model to store customer feedback.
    """
    # Link to the User model if the user is logged in.
    # This field is nullable, allowing anonymous feedback.
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="The user who submitted the feedback (optional if anonymous)."
    )
    name = models.CharField(
        max_length=100,
        blank=True,
        help_text="Name of the person submitting feedback (optional)."
    )
    email = models.EmailField(
        blank=True,
        help_text="Email address for contact (optional)."
    )
    subject = models.CharField(
        max_length=200,
        blank=True,
        help_text="Subject of the feedback (optional)."
    )
    message = models.TextField(
        help_text="The main feedback message."
    )
    rating = models.IntegerField(
        choices=[(i, str(i)) for i in range(1, 6)], # Rating from 1 to 5
        null=True,
        blank=True,
        help_text="Optional rating (1-5)."
    )
    submitted_at = models.DateTimeField(
        default=timezone.now,
        help_text="Timestamp when the feedback was submitted."
    )

    class Meta:
        verbose_name = "Customer Feedback"
        verbose_name_plural = "Customer Feedback"
        ordering = ['-submitted_at'] # Order by most recent feedback first

    def __str__(self):
        """
        String representation of the Feedback object.
        """
        if self.subject:
            return f"Feedback from {self.name or self.user or 'Anonymous'} - {self.subject} ({self.submitted_at.strftime('%Y-%m-%d')})"
        return f"Feedback from {self.name or self.user or 'Anonymous'} ({self.submitted_at.strftime('%Y-%m-%d')})"

