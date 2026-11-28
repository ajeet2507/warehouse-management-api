
from django.shortcuts import get_object_or_404

from rest_framework.generics import RetrieveAPIView
from rest_framework.permissions import IsAuthenticated

from apps.shuttle.models import Shuttle
from apps.shuttle.serializers import ShuttleSerializer


class ShuttleStatusView(RetrieveAPIView):

    queryset = Shuttle.objects.all()

    serializer_class = ShuttleSerializer

    permission_classes = [IsAuthenticated]

    def get_object(self):
        return get_object_or_404(
            self.get_queryset(),
            shuttle_id='SHUTTLE-001'
        )
