
from datetime import timedelta

from django.utils import timezone

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from common.permissions import IsAdminOrAuditor

from apps.warehouse.models import Location
from apps.inventory.models import Pallet
from apps.dashboard.models import DailyWarehouseSnapshot
from apps.dashboard.serializers import (
    DashboardSummarySerializer,
    DashboardHistorySerializer,
)


class DashboardSummaryView(APIView):

    permission_classes = [IsAuthenticated,IsAdminOrAuditor]

    def get(self, request):

        # Total storage locations (excluding A1)
        total_locations = Location.objects.filter(
            location_type=Location.LocationType.STORAGE
        ).count()

        # Count occupied storage locations
        occupied_locations = (
            Pallet.objects.filter(
                is_active=True,
                location__location_type=Location.LocationType.STORAGE
            )
            .values('location_id')
            .distinct()
            .count()
        )

        # Calculate free locations
        free_locations = total_locations - occupied_locations

        # Calculate occupancy percentage
        occupancy_percentage = (
            round((occupied_locations / total_locations) * 100, 2)
            if total_locations > 0 else 0
        )

        data = {
            'total_locations': total_locations,
            'occupied_locations': occupied_locations,
            'free_locations': free_locations,
            'occupancy_percentage': occupancy_percentage,
        }

        serializer = DashboardSummarySerializer(data)

        return Response(serializer.data)


class DashboardHistoryView(APIView):

    permission_classes = [IsAuthenticated,IsAdminOrAuditor]

    def get(self, request):

        today = timezone.localdate()
        start_date = today - timedelta(days=6)

        snapshots = DailyWarehouseSnapshot.objects.filter(
            snapshot_date__range=(start_date, today)
        ).order_by('snapshot_date')

        serializer = DashboardHistorySerializer(
            snapshots,
            many=True
        )

        return Response(serializer.data)
