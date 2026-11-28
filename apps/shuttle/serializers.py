
from rest_framework import serializers

from apps.shuttle.models import Shuttle


class ShuttleSerializer(serializers.ModelSerializer):

    class Meta:
        model = Shuttle

        fields = [
            'id',
            'shuttle_id',
            'status',
            'battery_level',
            'updated_at',
        ]

        read_only_fields = fields
