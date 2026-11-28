from django.contrib.auth.models import AbstractUser
from django.db import models

from apps.core.models import TimeStampedModel


class User(AbstractUser):
    class UserType(models.TextChoices):
        TRAVELER = "traveler", "Voyageur"
        AGENCY_STAFF = "agency_staff", "Employé agence"
        PLATFORM_ADMIN = "platform_admin", "Superadmin"

    user_type = models.CharField(
        max_length=32,
        choices=UserType.choices,
        default=UserType.TRAVELER,
    )
    phone = models.CharField(max_length=32, blank=True)
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)

    @property
    def is_platform_admin(self):
        return self.user_type == self.UserType.PLATFORM_ADMIN or self.is_superuser

    @property
    def is_traveler(self):
        return self.user_type == self.UserType.TRAVELER

    def __str__(self):
        return self.get_full_name() or self.username


class TravelerProfile(TimeStampedModel):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="traveler_profile")
    document_id = models.CharField(max_length=64, blank=True)
    nationality = models.CharField(max_length=64, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    emergency_contact = models.CharField(max_length=128, blank=True)

    def __str__(self):
        return f"Profil {self.user}"