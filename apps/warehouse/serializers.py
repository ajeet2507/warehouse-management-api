
from rest_framework import serializers

from apps.warehouse.models import Location
from apps.inventory.models import Pallet


class PalletSummarySerializer(serializers.ModelSerializer):

    class Meta:
        model = Pallet
        fields = [
            'id',
            'pallet_number',
            'barcode',
            'product_name',
            'quantity',
        ]


class LocationSerializer(serializers.ModelSerializer):

    is_occupied = serializers.SerializerMethodField()
    pallet = serializers.SerializerMethodField()

    class Meta:
        model = Location

        fields = [
            'id',
            'code',
            'row_number',
            'column_letter',
            'location_type',
            'is_occupied',
            'pallet',
        ]

    def get_is_occupied(self, obj):
        active_pallets = getattr(obj, 'active_pallets', [])
        return bool(active_pallets)

    def get_pallet(self, obj):
        active_pallets = getattr(obj, 'active_pallets', [])

        if not active_pallets:
            return None

        return PalletSummarySerializer(
            active_pallets[0]
        ).data
