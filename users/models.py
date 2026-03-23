from django.contrib.auth.models import AbstractUser
from django.db import models

class Voter(AbstractUser):
    has_voted = models.BooleanField(default=False)
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    otp = models.CharField(max_length=6, blank=True, null=True)
    otp_created_at = models.DateTimeField(blank=True, null=True)
    face_photo = models.ImageField(upload_to='face_photos/', blank=True, null=True)
    
    def __str__(self):
        return self.username

