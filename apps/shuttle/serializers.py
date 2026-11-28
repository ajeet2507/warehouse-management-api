
from rest_framework import serializers

from apps.shuttle.models import Shuttle
from apps.warehouse.models import Location


class ShuttleSerializer(serializers.ModelSerializer):

    current_location = serializers.CharField(
        source='current_location.code',
        read_only=True,
        allow_null=True
    )

    destination = serializers.CharField(
        source='destination.code',
        read_only=True,
        allow_null=True
    )

    class Meta:
        model = Shuttle

        fields = [
            'id',
            'shuttle_id',
            'status',
            'battery_level',
            'current_location',
            'destination',
            'current_task',
            'is_charging',
            'last_maintenance_at',
            'next_maintenance_at',
            'updated_at',
        ]

        read_only_fields = fields


class ShuttleUpdateSerializer(serializers.ModelSerializer):

    current_location = serializers.SlugRelatedField(
        slug_field='code',
        queryset=Location.objects.filter(
            location_type='STORAGE'
        ),
        required=False,
        allow_null=True
    )

    destination = serializers.SlugRelatedField(
        slug_field='code',
        queryset=Location.objects.all(),
        required=False,
        allow_null=True
    )

    class Meta:
        model = Shuttle

        fields = [
            'status',
            'battery_level',
            'current_location',
            'destination',
            'current_task',
            'is_charging',
            'last_maintenance_at',
            'next_maintenance_at',
        ]
