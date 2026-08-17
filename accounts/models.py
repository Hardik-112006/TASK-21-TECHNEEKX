from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    email = models.EmailField(unique=True, verbose_name="email address")

    def __str__(self):
        return f"{self.username} ({self.get_full_name() or self.email})"
