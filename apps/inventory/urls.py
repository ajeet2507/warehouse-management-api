from django.urls import path

from apps.inventory.views import (LoadPalletView,UnloadPalletView,InventoryListView,)

urlpatterns = [
    path('load/', LoadPalletView.as_view(), name='load-pallet'),
    path('unload/', UnloadPalletView.as_view(), name='unload-pallet'),
    path('', InventoryListView.as_view(), name='inventory-list'),
]