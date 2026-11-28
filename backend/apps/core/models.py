import uuid

from django.db import models


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class UUIDModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    class Meta:
        abstract = True


class AgencyScopedQuerySet(models.QuerySet):
    def for_agency(self, agency):
        if agency is None:
            return self.none()
        return self.filter(agency=agency)


class AgencyScopedManager(models.Manager):
    def get_queryset(self):
        return AgencyScopedQuerySet(self.model, using=self._db)

    def for_agency(self, agency):
        return self.get_queryset().for_agency(agency)


class AgencyScopedModel(TimeStampedModel):
    """Abstract model enforcing agency ownership."""

    agency = models.ForeignKey(
        "agencies.Agency",
        on_delete=models.CASCADE,
        related_name="%(class)ss",
    )

    objects = AgencyScopedManager()

    class Meta:
        abstract = True