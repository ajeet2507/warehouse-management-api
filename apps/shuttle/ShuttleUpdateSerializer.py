
from apps.warehouse.models import Location


class ShuttleUpdateSerializer(serializers.ModelSerializer):
    current_location = serializers.SlugRelatedField(
        slug_field='code',
        queryset=Location.objects.filter(location_type='STORAGE'),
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
