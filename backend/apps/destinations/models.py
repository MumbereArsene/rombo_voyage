from django.db import models
from django.utils.text import slugify

from apps.core.models import TimeStampedModel


class Destination(TimeStampedModel):
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=160, unique=True, blank=True)
    province = models.CharField(max_length=120, blank=True)
    country = models.CharField(max_length=100, default="RD Congo")
    city = models.ForeignKey(
        "geography.City",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="destinations",
    )
    locality = models.CharField(max_length=120, blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]
        unique_together = ("name", "province", "country")

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(f"{self.name}-{self.province or 'rdc'}")
            slug = base
            i = 1
            while Destination.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                i += 1
                slug = f"{base}-{i}"
            self.slug = slug
        if self.city_id:
            self.province = self.city.province.name
            self.country = self.city.province.country.name
        return super().save(*args, **kwargs)

    def __str__(self):
        if self.province:
            return f"{self.name} ({self.province})"
        return self.name