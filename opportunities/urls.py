from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AutomationScanAPIView,
    OpportunitySourceViewSet,
    OpportunityViewSet,
    ScanAllAPIView,
    ScanRunViewSet,
    StatsAPIView,
)

router = DefaultRouter()
router.register("sources", OpportunitySourceViewSet, basename="opportunity-sources")
router.register("items", OpportunityViewSet, basename="opportunities")
router.register("runs", ScanRunViewSet, basename="opportunity-runs")

urlpatterns = [
    path("scan/", ScanAllAPIView.as_view(), name="opportunity-scan-all"),
    path("automation/scan/", AutomationScanAPIView.as_view(), name="opportunity-automation-scan"),
    # Legacy alias kept for backwards compatibility with existing schedulers.
    path("cron/scan/", AutomationScanAPIView.as_view(), name="opportunity-cron-scan"),
    path("stats/", StatsAPIView.as_view(), name="opportunity-stats"),
    path("", include(router.urls)),
]
