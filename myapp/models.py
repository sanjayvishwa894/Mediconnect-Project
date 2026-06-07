from django.db import models
import datetime
# Create your models here.
class AadhaarUser(models.Model):
    aadhaar_number = models.CharField(max_length=14, unique=True)
    enrollment_number = models.CharField(max_length=16)
    mobile_number = models.CharField(max_length=10)
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    email2 = models.EmailField(blank=True, null=True)
    marital_status = models.CharField(max_length=20, choices=[('Single', 'Single'), ('Married', 'Married')])
    address = models.TextField()

    # New Fields
    profile_image = models.ImageField(upload_to='profile_pics/', blank=True, null=True)  # Stores Profile Image
    aadhaar_image = models.ImageField(upload_to='aadhaar_images/', blank=True, null=True)  # Stores Aadhaar Image
    dob = models.DateField(null=True, blank=True)
    def __str__(self):
        return self.name

    

from django.core.validators import RegexValidator
from django.db import models
import datetime
from django.utils import timezone

# Regex validator for mobile numbers (adjust the pattern as needed)
phone_number_validator = RegexValidator(
    regex=r'^\+?[1-9]\d{1,14}$',  # Matches international phone numbers, with optional "+" and 1-15 digits
    message="Enter a valid phone number, including country code if necessary."
)

class Prescription(models.Model):
    aadhaar_number = models.CharField(max_length=14)  # Aadhaar number (not unique)
    doctor_name = models.CharField(max_length=100)
    doctor_number = models.CharField(
        max_length=15, 
        blank=True, 
        null=True, 
        validators=[phone_number_validator]  # Apply the phone number validation
    )
    hospital_name = models.CharField(max_length=100)
    hospital_address = models.TextField()  # Hospital address field
    issue = models.TextField()  # Medical issues
    date_of_prescription = models.DateField(default=datetime.date.today)
    age = models.IntegerField()
    captured_image = models.ImageField(upload_to='prescriptions/', blank=True, null=True)
    uploaded_date = models.DateTimeField(default=timezone.now)  # Use timezone.now to ensure it's aware

    def __str__(self):
        return f"Prescription for {self.aadhaar_number}"



class FamilyConnection(models.Model):
    sender = models.ForeignKey(
        AadhaarUser, 
        related_name="sent_requests", 
        on_delete=models.CASCADE,
        to_field="id"  # Explicitly specify the field to reference
    )
    receiver = models.ForeignKey(
        AadhaarUser, 
        related_name="received_requests", 
        on_delete=models.CASCADE,
        to_field="id"  # Explicitly specify the field to reference
    )
    status = models.CharField(
        max_length=10,
        choices=[('pending', 'Pending'), ('accepted', 'Accepted'), ('rejected', 'Rejected')],
        default='pending'
    )
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.sender.name} -> {self.receiver.name} ({self.status})"



from django.db import models

class ALogin(models.Model):
    username = models.CharField(max_length=100)
    password = models.CharField(max_length=100)

    def __str__(self):
        return self.username
