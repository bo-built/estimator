from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class AppUser(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    indexed_username = models.CharField(max_length=255, unique=True)
    indexed_email = models.EmailField(max_length=255, unique=True)
    is_demo = models.BooleanField(default=False)
    expiration = models.DateTimeField(blank=True, null=True)

    def save(self, *args, **kwargs):
        self.indexed_email = self.indexed_email.strip().lower()
        self.indexed_username = self.indexed_username.strip().lower()
        super().save(*args, **kwargs)

    @property
    def hours_until_expiration(self):
        if not self.expiration:
            return None

        remaining_time = self.expiration - timezone.now()
        hours = int(remaining_time.total_seconds() / 3600)  # round to nearest hour

        return max(0, hours)
