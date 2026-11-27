
from rest_framework.generics import (
    ListCreateAPIView,
    RetrieveUpdateAPIView,
)
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import ValidationError

from apps.accounts.models import User
from apps.accounts.serializers import UserManagementSerializer
from common.permissions import IsAdmin


class UserListCreateView(ListCreateAPIView):

    queryset = User.objects.all().order_by('id')
    serializer_class = UserManagementSerializer
    permission_classes = [IsAuthenticated, IsAdmin]


class UserDetailUpdateView(RetrieveUpdateAPIView):

    queryset = User.objects.all()
    serializer_class = UserManagementSerializer
    permission_classes = [IsAuthenticated, IsAdmin]

    def perform_update(self, serializer):

        target_user = self.get_object()

        # Prevent admin from deactivating their own account
        if (
            target_user.id == self.request.user.id
            and serializer.validated_data.get('is_active') is False
        ):
            raise ValidationError({
                'is_active': 'You cannot deactivate your own account.'
            })

        serializer.save()
