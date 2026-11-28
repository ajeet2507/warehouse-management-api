from django.shortcuts import get_object_or_404
from rest_framework.generics import RetrieveAPIView, UpdateAPIView
from rest_framework.permissions import IsAuthenticated

from apps.shuttle.models import Shuttle
from apps.shuttle.serializers import (
    ShuttleSerializer,
    ShuttleUpdateSerializer,
)
from apps.accounts.permissions import IsAdmin


class ShuttleStatusView(RetrieveAPIView):
    queryset = Shuttle.objects.all()
    serializer_class = ShuttleSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return get_object_or_404(
            self.get_queryset(),
            shuttle_id='SHUTTLE-001'
        )


class ShuttleUpdateView(UpdateAPIView):
    queryset = Shuttle.objects.all()
    serializer_class = ShuttleUpdateSerializer
    permission_classes = [IsAdmin]
    http_method_names = ['patch', 'options']

    def get_object(self):
        return get_object_or_404(
            self.get_queryset(),
            shuttle_id='SHUTTLE-001'
        )