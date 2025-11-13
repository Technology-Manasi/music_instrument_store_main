# users/models.py
from django.db import models
from django.contrib.auth.models import AbstractUser
from django_countries.fields import CountryField
from django.core.validators import RegexValidator # Correct import statement

class CustomUser(AbstractUser):
    # Regex for a pattern like: characters_and_numbers@gmail.com
    # This pattern checks for one or more word characters (alphanumeric and underscore),
    # followed by '@', then 'gmail', then '.', and finally 'com'.
    email_regex = RegexValidator(
        regex=r'^\w+@gmail\.com$',
        message="Email must be in the format 'username@gmail.com'."
    )
    
    email = models.EmailField(
        unique=True,
        blank=True,
        null=True,
        validators=[email_regex]  # Apply the validator here
    )
    phone_number = models.CharField(max_length=15, blank=True, null=True)

    def __str__(self):
        return self.username

class Address(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='addresses')
    street_address = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    zip_code = models.CharField(max_length=20)
    # Change this line
    country = CountryField()
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    is_default = models.BooleanField(default=False)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    class Meta:
        verbose_name_plural = "Addresses"

    def __str__(self):
        return f"{self.street_address}, {self.city}, {self.zip_code}"

    def save(self, *args, **kwargs):
        if self.is_default:
            Address.objects.filter(user=self.user).exclude(pk=self.pk).update(is_default=False)
        super().save(*args, **kwargs)