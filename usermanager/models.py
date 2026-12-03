from django.db import models
from django.contrib.auth.models import User


class AppUser(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    indexed_username = models.CharField(max_length=255, unique=True)
    indexed_email = models.EmailField(max_length=255, unique=True)

    def save(self, *args, **kwargs):
        self.indexed_email = self.indexed_email.strip().lower()
        self.indexed_username = self.indexed_username.strip().lower()
        super().save(*args, **kwargs)
