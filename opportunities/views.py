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
from .services.scanner import find_live_campaign_lock, run_scheduled_scan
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
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    queryset = OpportunitySource.objects.all()
    serializer_class = OpportunitySourceSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ("source_type", "source_tier", "is_enabled", "auto_publish")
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


class AutomationScanAPIView(APIView):
    """Token-protected scan trigger for external schedulers (GitHub Actions).

    Accepts a Bearer token (or X-Automation-Token / X-Cron-Token header)
    matched against OPPORTUNITY_AUTOMATION_TOKEN / OPPORTUNITY_CRON_TOKEN.

    Body (all optional, JSON):
        {"dry_run": bool, "sync": bool, "max_items": int}

    Default behaviour enqueues the scan on Celery and answers 202. When
    Celery is unavailable -- or when "sync" is requested -- the scan runs
    inline behind the database-backed campaign lock so at most one scan
    ever runs at a time.
    """

    authentication_classes = []
    permission_classes = [permissions.AllowAny]
    renderer_classes = [renderers.MyJSONRenderer]

    def _authorized(self, request):
        configured_tokens = [
            token
            for token in (
                getattr(settings, "OPPORTUNITY_AUTOMATION_TOKEN", ""),
                getattr(settings, "OPPORTUNITY_CRON_TOKEN", ""),
            )
            if token
        ]
        if not configured_tokens:
            return False, "OPPORTUNITY_AUTOMATION_TOKEN is not configured."

        authorization = request.headers.get("Authorization", "")
        provided_tokens = [
            request.headers.get("X-Automation-Token", ""),
            request.headers.get("X-Cron-Token", ""),
        ]
        if authorization.lower().startswith("bearer "):
            provided_tokens.insert(0, authorization[7:].strip())

        for provided in provided_tokens:
            if not provided:
                continue
            for configured in configured_tokens:
                if secrets.compare_digest(configured, provided):
                    return True, None
        return False, "Invalid automation token."

    def _payload(self, request):
        data = request.data if isinstance(request.data, dict) else {}
        return {
            "dry_run": bool(data.get("dry_run", False)),
            "sync": bool(data.get("sync", False)),
            "max_items": max(int(data.get("max_items") or 0), 0) or None,
        }

    def _recent_stats(self):
        from .services.scanner import recent_run_stats

        stats = recent_run_stats()
        return {key: stats[key] for key in
                ("discovered", "created", "published", "duplicates",
                 "rejected", "errors")}

    def post(self, request):
        allowed, error = self._authorized(request)
        if not allowed:
            if "not configured" in (error or ""):
                return Response(
                    {"detail": error},
                    status=status.HTTP_503_SERVICE_UNAVAILABLE,
                )
            return Response(
                {"detail": error},
                status=status.HTTP_403_FORBIDDEN,
            )

        options = self._payload(request)

        live = find_live_campaign_lock()
        if live is not None:
            return Response(
                self._scan_response(
                    success=True,
                    message="A scan is already running; no new scan queued.",
                    queued=False,
                    dry_run=options["dry_run"],
                    already_running=True,
                    results=self._recent_stats(),
                ),
                status=status.HTTP_202_ACCEPTED,
            )

        if not options["sync"]:
            try:
                task = scan_all_sources.delay(
                    trigger=ScanRun.Trigger.CRON,
                    dry_run=options["dry_run"],
                    max_items=options["max_items"],
                )
                return Response(
                    self._scan_response(
                        success=True,
                        message="Scan queued; results appear in Scan runs.",
                        queued=True,
                        dry_run=options["dry_run"],
                        already_running=False,
                        results=self._recent_stats(),
                        extra={"taskId": task.id},
                    ),
                    status=status.HTTP_202_ACCEPTED,
                )
            except Exception as error:
                request._automation_fallback_reason = str(error)

        campaign, results = run_scheduled_scan(
            trigger=ScanRun.Trigger.CRON,
            dry_run=options["dry_run"],
            max_items=options["max_items"],
        )
        success = bool(results.get("success"))
        message = (
            "Scan completed." if success else "Scan failed; check Scan runs for details."
        )
        return Response(
            self._scan_response(
                success=success,
                message=message,
                queued=False,
                dry_run=options["dry_run"],
                already_running=False,
                results=results,
                extra={"campaignRunId": campaign.pk if campaign else None},
            ),
            status=status.HTTP_200_OK if success else status.HTTP_502_BAD_GATEWAY,
        )

    def _scan_response(self, success, message, queued, dry_run, already_running, results, extra=None):
        payload = {
            "success": success,
            "message": message,
            "queued": queued,
            "dryRun": dry_run,
            "alreadyRunning": already_running,
            "results": {
                key: results.get(key, 0)
                for key in (
                    "discovered", "created", "published", "duplicates",
                    "rejected", "errors", "verified", "wouldPublish",
                    "skipped",
                )
            },
        }
        if extra:
            payload.update(extra)
        return payload


# Backwards-compatible alias: the cron path used to expose this view.
CronScanAPIView = AutomationScanAPIView
