from django.urls import path
from apps.dashboard.views import (
    DashboardSummaryView,
    DashboardHistoryView,
)

urlpatterns = [
    path('summary/', DashboardSummaryView.as_view(), name='dashboard-summary'),
    path('history/', DashboardHistoryView.as_view(), name='dashboard-history'),
]