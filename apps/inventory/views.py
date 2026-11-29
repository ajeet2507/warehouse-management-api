
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from apps.inventory.serializers import (
    LoadPalletSerializer,
    UnloadPalletSerializer,
    InventoryListSerializer,
)
from apps.inventory.services import InventoryService
from common.permissions import IsAdminOrTechnician
from apps.inventory.models import Pallet
from apps.inventory.models import Pallet, InventoryTransaction

from apps.inventory.serializers import (
    LoadPalletSerializer,
    UnloadPalletSerializer,
    InventoryListSerializer,
    InventoryTransactionSerializer,
)

class LoadPalletView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrTechnician]

    def post(self, request):
        serializer = LoadPalletSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            pallet = InventoryService.load_pallet(
                **serializer.validated_data,
                performed_by=request.user
            )

            return Response({
                'message': 'Pallet loaded successfully.',
                'pallet': {
                    'id': pallet.id,
                    'pallet_number': pallet.pallet_number,
                    'barcode': pallet.barcode,
                    'product_name': pallet.product_name,
                    'quantity': pallet.quantity,
                    'location': pallet.location.code,
                }
            }, status=status.HTTP_201_CREATED)

        except ValueError as error:
            return Response(
                {'error': str(error)},
                status=status.HTTP_400_BAD_REQUEST
            )


class UnloadPalletView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrTechnician]

    def post(self, request):
        serializer = UnloadPalletSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            result = InventoryService.unload_pallet(
                **serializer.validated_data,
                performed_by=request.user
            )

            pallet = result['pallet']

            return Response({
                'message': 'Pallet unloaded successfully.',
                'pallet_number': pallet.pallet_number,
                'previous_location': result['original_location'],
                'transfer_point': result['transfer_point'],
                'is_active': pallet.is_active,
            }, status=status.HTTP_200_OK)

        except ValueError as error:
            return Response(
                {'error': str(error)},
                status=status.HTTP_400_BAD_REQUEST
            )


class InventoryListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        pallets = (
            Pallet.objects
            .filter(is_active=True)
            .select_related('location')
            .order_by('-created_at')
        )

        serializer = InventoryListSerializer(pallets, many=True)

        return Response(serializer.data, status=status.HTTP_200_OK)

class InventoryTransactionListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        transactions = (
            InventoryTransaction.objects
            .select_related('pallet', 'performed_by')
            .order_by('-created_at')
        )

        serializer = InventoryTransactionSerializer(
            transactions,
            many=True
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )