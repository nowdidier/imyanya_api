import secrets

from django.conf import settings
from django.db.models import Count
from django_filters.rest_framework import DjangoFilterBackend
from drf_social_oauth2.authentication import SocialAuthentication
from oauth2_provider.contrib.rest_framework import OAuth2Authentication
from rest_framework import mixins, permissions, status, viewsets
from rest_framework.authentication import SessionAuthentication
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.response import Response
from rest_framework.views import APIView

from configs import paginations, renderers

from .models import Opportunity, OpportunitySource, ScanRun
from .pipeline import scan_source
from .publishing import publish_opportunity
from .serializers import (
    OpportunitySerializer,
    OpportunitySourceSerializer,
    ScanRunSerializer,
)
from .tasks import scan_all_sources, scan_source_task


class IsStaffUser(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_staff
        )


class StaffAPIViewMixin:
    authentication_classes = [
        SessionAuthentication,
        OAuth2Authentication,
        SocialAuthentication,
    ]
    permission_classes = [IsStaffUser]
    renderer_classes = [renderers.MyJSONRenderer]
    pagination_class = paginations.CustomPagination


def queue_source_scan(source):
    try:
        task = scan_source_task.delay(
            source.pk,
            trigger=ScanRun.Trigger.MANUAL,
        )
        return {"queued": True, "taskId": task.id}
    except Exception as error:
        run = scan_source(source, trigger=ScanRun.Trigger.MANUAL)
        return {
            "queued": False,
            "runId": run.id,
            "warning": f"Celery was unavailable; the scan ran synchronously: {error}",
        }


class OpportunitySourceViewSet(
    StaffAPIViewMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    queryset = OpportunitySource.objects.all()
    serializer_class = OpportunitySourceSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ("source_type", "is_enabled")
    search_fields = ("name", "slug", "base_url")
    ordering_fields = ("name", "last_scanned_at", "last_success_at")
    http_method_names = ["get", "post", "patch", "head", "options"]

    @action(detail=True, methods=["post"], url_path="scan")
    def scan(self, request, pk=None):
        source = self.get_object()
        return Response(queue_source_scan(source), status=status.HTTP_202_ACCEPTED)

    @action(detail=False, methods=["post"], url_path="scan-all")
    def scan_all(self, request):
        return _queue_all_sources(request)


class OpportunityViewSet(
    StaffAPIViewMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    queryset = Opportunity.objects.select_related("source", "job_post")
    serializer_class = OpportunitySerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ("status", "kind", "source")
    search_fields = ("title", "organization", "source_url", "apply_url")
    ordering_fields = ("first_seen_at", "deadline", "published_at", "title")
    http_method_names = ["get", "post", "head", "options"]

    @action(detail=True, methods=["post"])
    def publish(self, request, pk=None):
        opportunity = self.get_object()
        try:
            publish_opportunity(opportunity)
        except Exception as error:
            return Response(
                {"detail": str(error)},
                status=status.HTTP_400_BAD_REQUEST,
            )
        opportunity.refresh_from_db()
        return Response(self.get_serializer(opportunity).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        opportunity = self.get_object()
        opportunity.status = Opportunity.Status.REJECTED
        opportunity.save(update_fields=["status"])
        return Response(self.get_serializer(opportunity).data)

    @action(detail=True, methods=["post"])
    def expire(self, request, pk=None):
        opportunity = self.get_object()
        opportunity.status = Opportunity.Status.EXPIRED
        opportunity.save(update_fields=["status"])
        return Response(self.get_serializer(opportunity).data)


class ScanRunViewSet(
    StaffAPIViewMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    queryset = ScanRun.objects.select_related("source")
    serializer_class = ScanRunSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ("status", "trigger", "source")
    search_fields = ("source__name", "message")
    ordering_fields = ("started_at", "finished_at")
    http_method_names = ["get", "head", "options"]


def _queue_all_sources(request=None):
    try:
        task = scan_all_sources.delay(trigger=ScanRun.Trigger.MANUAL)
        return Response(
            {"queued": True, "taskId": task.id},
            status=status.HTTP_202_ACCEPTED,
        )
    except Exception as error:
        runs = []
        for source in OpportunitySource.objects.filter(is_enabled=True):
            run = scan_source(source, trigger=ScanRun.Trigger.MANUAL)
            runs.append({"source": source.slug, "runId": run.id, "status": run.status})
        return Response(
            {
                "queued": False,
                "runs": runs,
                "warning": f"Celery was unavailable; scans ran synchronously: {error}",
            },
            status=status.HTTP_202_ACCEPTED,
        )


class ScanAllAPIView(StaffAPIViewMixin, APIView):
    def post(self, request):
        return _queue_all_sources(request)


class StatsAPIView(StaffAPIViewMixin, APIView):
    def get(self, request):
        by_status = {
            row["status"]: row["count"]
            for row in Opportunity.objects.values("status").annotate(count=Count("id"))
        }
        by_kind = {
            row["kind"]: row["count"]
            for row in Opportunity.objects.values("kind").annotate(count=Count("id"))
        }
        recent_runs = ScanRun.objects.select_related("source")[:10]
        return Response(
            {
                "sources": {
                    "total": OpportunitySource.objects.count(),
                    "enabled": OpportunitySource.objects.filter(is_enabled=True).count(),
                },
                "opportunities": {
                    "total": Opportunity.objects.count(),
                    "byStatus": by_status,
                    "byKind": by_kind,
                },
                "recentRuns": ScanRunSerializer(recent_runs, many=True).data,
            }
        )


class CronScanAPIView(APIView):
    authentication_classes = []
    permission_classes = [permissions.AllowAny]
    renderer_classes = [renderers.MyJSONRenderer]

    def post(self, request):
        configured_token = getattr(settings, "OPPORTUNITY_CRON_TOKEN", "")
        provided_token = request.headers.get("X-Cron-Token", "")
        authorization = request.headers.get("Authorization", "")
        if authorization.lower().startswith("bearer "):
            provided_token = authorization[7:].strip()

        if not configured_token:
            return Response(
                {"detail": "OPPORTUNITY_CRON_TOKEN is not configured."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        if not provided_token or not secrets.compare_digest(
            configured_token, provided_token
        ):
            return Response(
                {"detail": "Invalid cron token."},
                status=status.HTTP_403_FORBIDDEN,
            )

        try:
            task = scan_all_sources.delay(trigger=ScanRun.Trigger.CRON)
            return Response(
                {"queued": True, "taskId": task.id},
                status=status.HTTP_202_ACCEPTED,
            )
        except Exception as error:
            runs = []
            for source in OpportunitySource.objects.filter(is_enabled=True):
                run = scan_source(source, trigger=ScanRun.Trigger.CRON)
                runs.append({"source": source.slug, "runId": run.id})
            return Response(
                {
                    "queued": False,
                    "runs": runs,
                    "warning": f"Celery was unavailable; scans ran synchronously: {error}",
                },
                status=status.HTTP_202_ACCEPTED,
            )
