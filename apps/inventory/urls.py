from django.urls import path

from apps.inventory.views import (
    LoadPalletView,
    UnloadPalletView,
    InventoryListView,
    InventoryTransactionListView,
)

urlpatterns = [
    path('load/', LoadPalletView.as_view(), name='load-pallet'),
    path('unload/', UnloadPalletView.as_view(), name='unload-pallet'),
    path('transactions/', InventoryTransactionListView.as_view(), name='inventory-transactions'),
    path('', InventoryListView.as_view(), name='inventory-list'),
]