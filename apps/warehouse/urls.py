from django.urls import path

from apps.warehouse.views import LocationListView

urlpatterns = [
    path('locations/', LocationListView.as_view(), name='location-list'),
]