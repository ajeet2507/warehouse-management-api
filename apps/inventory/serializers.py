
from rest_framework import serializers

from apps.inventory.models import Pallet
from apps.inventory.models import Pallet, InventoryTransaction

class LoadPalletSerializer(serializers.Serializer):

    pallet_number = serializers.CharField(
        max_length=50,
        trim_whitespace=True
    )

    barcode = serializers.CharField(
        max_length=100,
        trim_whitespace=True
    )

    product_name = serializers.CharField(
        max_length=150,
        trim_whitespace=True
    )

    quantity = serializers.IntegerField(
        min_value=1
    )

    destination_code = serializers.CharField(
        max_length=2,
        trim_whitespace=True
    )

    def validate_pallet_number(self, value):
        if not value:
            raise serializers.ValidationError(
                "Pallet number cannot be empty."
            )
        return value

    def validate_barcode(self, value):
        if not value:
            raise serializers.ValidationError(
                "Barcode cannot be empty."
            )
        return value

    def validate_product_name(self, value):
        if not value:
            raise serializers.ValidationError(
                "Product name cannot be empty."
            )
        return value

    def validate_destination_code(self, value):
        value = value.upper()

        if value not in [
            f"{column}{row}"
            for row in range(1, 6)
            for column in ["A", "B", "C", "D", "E"]
        ]:
            raise serializers.ValidationError(
                "Invalid warehouse location."
            )

        return value


class UnloadPalletSerializer(serializers.Serializer):

    pallet_number = serializers.CharField(
        max_length=50,
        trim_whitespace=True
    )

    def validate_pallet_number(self, value):
        if not value:
            raise serializers.ValidationError(
                "Pallet number cannot be empty."
            )
        return value


class InventoryListSerializer(serializers.ModelSerializer):

    location_code = serializers.CharField(
        source="location.code",
        read_only=True
    )

    class Meta:
        model = Pallet

        fields = [
            "id",
            "pallet_number",
            "barcode",
            "product_name",
            "quantity",
            "location_code",
            "created_at",
            "updated_at",
        ]

class InventoryTransactionSerializer(serializers.ModelSerializer):

    pallet_number = serializers.CharField(
        source="pallet.pallet_number",
        read_only=True
    )

    product_name = serializers.CharField(
        source="pallet.product_name",
        read_only=True
    )

    performed_by_username = serializers.CharField(
        source="performed_by.username",
        read_only=True
    )

    class Meta:
        model = InventoryTransaction

        fields = [
            "id",
            "pallet_number",
            "product_name",
            "transaction_type",
            "source_location",
            "destination_location",
            "performed_by_username",
            "created_at",
        ]