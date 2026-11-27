
from django.db import models
from apps.warehouse.models import Location


class Pallet(models.Model):

    pallet_number = models.CharField(
        max_length=50,
        unique=True
    )

    barcode = models.CharField(
        max_length=100,
        unique=True
    )

    product_name = models.CharField(
        max_length=150
    )

    quantity = models.PositiveIntegerField()

    location = models.ForeignKey(
        Location,
        on_delete=models.PROTECT,
        related_name='pallets',
        null=True,
        blank=True
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    
    class Meta:
        ordering = ['-created_at']

        constraints = [
            models.CheckConstraint(
                condition=models.Q(quantity__gt=0),
                name='pallet_quantity_must_be_positive'
            ),
            models.UniqueConstraint(
                fields=['location'],
                condition=models.Q(
                    is_active=True,
                    location__isnull=False
                ),
                name='unique_active_pallet_per_location'
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(is_active=True, location__isnull=False)
                    | models.Q(is_active=False, location__isnull=True)
                ),
                name='active_pallet_must_have_location'
            )
        ]


    def __str__(self):
        return self.pallet_number
