from django.urls import path
from apps.shuttle.views import ShuttleStatusView, ShuttleUpdateView

urlpatterns = [
    path('', ShuttleStatusView.as_view(), name='shuttle-status'),
    path('update/', ShuttleUpdateView.as_view(), name='shuttle-update'),
]