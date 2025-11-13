

from django.db import models

class ContactMessage(models.Model):
    """
    A model to store messages submitted through the contact form.
    """
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Message from {self.name} about '{self.subject}'"