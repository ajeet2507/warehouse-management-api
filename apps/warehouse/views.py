
from django.db.models import Prefetch

from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated

from apps.warehouse.models import Location
from apps.inventory.models import Pallet
from apps.warehouse.serializers import LocationSerializer


class LocationListView(ListAPIView):

    serializer_class = LocationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        active_pallets = (
            Pallet.objects
            .filter(is_active=True)
            .only(
                'id',
                'pallet_number',
                'barcode',
                'product_name',
                'quantity',
                'location_id',
            )
        )

        return (
            Location.objects
            .only(
                'id',
                'code',
                'row_number',
                'column_letter',
                'location_type',
            )
            .prefetch_related(
                Prefetch(
                    'pallets',
                    queryset=active_pallets,
                    to_attr='active_pallets',
                )
            )
        )
