from rest_framework import serializers


class DashboardSummarySerializer(serializers.Serializer):
    total_locations = serializers.IntegerField()
    occupied_locations = serializers.IntegerField()
    free_locations = serializers.IntegerField()
    occupancy_percentage = serializers.FloatField()

class DashboardHistorySerializer(serializers.Serializer):
    snapshot_date = serializers.DateField()
    total_locations = serializers.IntegerField()
    occupied_locations = serializers.IntegerField()
    free_locations = serializers.IntegerField()