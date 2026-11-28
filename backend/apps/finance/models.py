from django.db import models

from apps.core.models import AgencyScopedModel


class Expense(AgencyScopedModel):
    category = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.TextField(blank=True)
    incurred_on = models.DateField()

    class Meta:
        ordering = ["-incurred_on"]

    def __str__(self):
        return f"{self.category}: {self.amount}"