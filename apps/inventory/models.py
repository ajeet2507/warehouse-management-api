
from django.db import models
from apps.warehouse.models import Location
from django.conf import settings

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

class InventoryTransaction(models.Model):

    class TransactionType(models.TextChoices):
        LOAD = "LOAD", "Load"
        UNLOAD = "UNLOAD", "Unload"

    pallet = models.ForeignKey(
        Pallet,
        on_delete=models.PROTECT,
        related_name="transactions"
    )

    transaction_type = models.CharField(
        max_length=10,
        choices=TransactionType.choices
    )

    source_location = models.CharField(
        max_length=10,
        null=True,
        blank=True
    )

    destination_location = models.CharField(
        max_length=10
    )

    performed_by = models.ForeignKey(
    settings.AUTH_USER_MODEL,
    on_delete=models.PROTECT,
    related_name="inventory_transactions"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return (
            f"{self.transaction_type} - "
            f"{self.pallet.pallet_number}"
        )