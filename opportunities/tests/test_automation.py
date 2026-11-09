from datetime import date, timedelta
from types import SimpleNamespace
from unittest.mock import patch

from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from job.models import JobPost
from opportunities.models import Opportunity, OpportunitySource, ScanRun
from opportunities.tests.test_pipeline import make_item, make_source

AUTOMATION_URL = "/api/opportunities/automation/scan/"
LEGACY_URL = "/api/opportunities/cron/scan/"

TOKEN_SETTINGS = {
    "OPPORTUNITY_AUTOMATION_TOKEN": "test-automation-token",
    "OPPORTUNITY_CRON_TOKEN": "",
    "OPPORTUNITY_LINK_VALIDATION": False,
    "OPPORTUNITY_AUTO_PUBLISH": True,
    "OPPORTUNITY_AI_PROVIDER": "none",
}


def auth_header(token):
    return {"HTTP_AUTHORIZATION": f"Bearer {token}"}


def disable_network_sources(keep_pk=None):
    """Keep tests hermetic: the production migrations seed real sources
    (job-in-rwanda, MIFOTRA, ...). Disable everything except the given
    test source so no test can hit the network via the Celery eager
    mode.
    """
    queryset = OpportunitySource.objects.all()
    if keep_pk is not None:
        queryset = queryset.exclude(pk=keep_pk)
    queryset.update(is_enabled=False)


class AutomationBehaviorTestCase(TestCase):
    def disable_network_sources(self):
        disable_network_sources(keep_pk=getattr(self, "source", None) and self.source.pk)

    def setUp(self):
        self.client = APIClient(raise_exceptions=False)


@override_settings(**TOKEN_SETTINGS)
class AutomationAuthTests(AutomationBehaviorTestCase):
    def setUp(self):
        super().setUp()
        self.disable_network_sources()

    def test_unconfigured_token_returns_503(self):
        with override_settings(OPPORTUNITY_AUTOMATION_TOKEN="", OPPORTUNITY_CRON_TOKEN=""):
            response = self.client.post(
                AUTOMATION_URL, {}, format="json", **auth_header("anything")
            )
        self.assertEqual(response.status_code, 503)

    def test_missing_token_returns_403(self):
        response = self.client.post(AUTOMATION_URL, {}, format="json")
        self.assertEqual(response.status_code, 403)

    def test_invalid_token_returns_403(self):
        response = self.client.post(
            AUTOMATION_URL, {}, format="json", **auth_header("wrong-token")
        )
        self.assertEqual(response.status_code, 403)

    def test_get_method_rejected(self):
        response = self.client.get(AUTOMATION_URL, **auth_header("test-automation-token"))
        self.assertIn(response.status_code, (405, 404))

    def test_bearer_token_accepted_and_route_registered(self):
        response = self.client.post(
            AUTOMATION_URL, {}, format="json", **auth_header("test-automation-token")
        )
        self.assertEqual(response.status_code, 202)
        self.assertTrue(response.data["success"])

    def test_cron_token_backwards_compatible(self):
        with override_settings(OPPORTUNITY_AUTOMATION_TOKEN="", OPPORTUNITY_CRON_TOKEN="legacy-cron"):
            response = self.client.post(
                LEGACY_URL,
                {},
                format="json",
                **{"HTTP_X_CRON_TOKEN": "legacy-cron"},
            )
        self.assertEqual(response.status_code, 202)


@override_settings(**TOKEN_SETTINGS)
class AutomationScanBehaviorTests(AutomationBehaviorTestCase):
    def setUp(self):
        super().setUp()
        self.source = make_source()
        self.disable_network_sources()

    @patch("opportunities.pipeline.build_collector")
    def test_dry_run_does_not_save_or_publish(self, mock_build):
        mock_build.return_value.collect.return_value = [make_item()]

        response = self.client.post(
            AUTOMATION_URL,
            {"dry_run": True},
            format="json",
            **auth_header("test-automation-token"),
        )

        self.assertEqual(response.status_code, 202)
        self.assertEqual(Opportunity.objects.count(), 0)
        self.assertEqual(JobPost.objects.count(), 0)

    @patch("opportunities.pipeline.build_collector")
    def test_sync_scan_publishes_and_returns_stats(self, mock_build):
        mock_build.return_value.collect.return_value = [make_item()]

        response = self.client.post(
            AUTOMATION_URL,
            {"sync": True},
            format="json",
            **auth_header("test-automation-token"),
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data["success"])
        self.assertEqual(response.data["results"]["published"], 1)
        self.assertEqual(JobPost.objects.count(), 1)
        self.assertEqual(
            Opportunity.objects.filter(status=Opportunity.Status.PUBLISHED).count(), 1
        )
        campaign = ScanRun.objects.filter(source__isnull=True).latest("started_at")
        self.assertEqual(campaign.status, ScanRun.Status.SUCCESS)
        self.assertIsNotNone(campaign.finished_at)

    @override_settings(OPPORTUNITY_SCAN_LOCK_MINUTES=60)
    @patch("opportunities.pipeline.build_collector")
    def test_retry_while_running_never_double_scans(self, mock_build):
        mock_build.return_value.collect.return_value = [make_item()]

        # First request inline: campaign finishes and holds stats.
        first = self.client.post(
            AUTOMATION_URL,
            {"sync": True},
            format="json",
            **auth_header("test-automation-token"),
        )
        self.assertEqual(first.status_code, 200)

        # A GitHub retry right after: source is no longer due, nothing
        # is published twice and the request still succeeds.
        second = self.client.post(
            AUTOMATION_URL,
            {"sync": True},
            format="json",
            **auth_header("test-automation-token"),
        )
        self.assertEqual(second.status_code, 200)
        self.assertTrue(second.data["success"])
        self.assertEqual(JobPost.objects.count(), 1)

    @patch("opportunities.tasks.scan_all_sources.delay")
    def test_in_flight_lock_reports_already_running(self, mock_delay):
        ScanRun.objects.create(
            source=None,
            status=ScanRun.Status.RUNNING,
            trigger=ScanRun.Trigger.CRON,
        )

        with patch("opportunities.views.scan_all_sources") as mock_task:
            mock_task.delay.side_effect = AssertionError("must not enqueue")
            response = self.client.post(
                AUTOMATION_URL, {}, format="json", **auth_header("test-automation-token")
            )

        self.assertEqual(response.status_code, 202)
        self.assertTrue(response.data["alreadyRunning"])
        self.assertFalse(response.data["queued"])
        self.assertEqual(mock_task.delay.call_count, 0)

    def test_stale_running_campaign_does_not_block_new_scan(self):
        stale = ScanRun.objects.create(
            source=None,
            status=ScanRun.Status.RUNNING,
            trigger=ScanRun.Trigger.SCHEDULED,
        )
        ScanRun.objects.filter(pk=stale.pk).update(
            started_at=date.today() - timedelta(days=3)
        )

        response = self.client.post(
            AUTOMATION_URL, {}, format="json", **auth_header("test-automation-token")
        )
        self.assertEqual(response.status_code, 202)
        self.assertFalse(response.data["alreadyRunning"])

    @override_settings(OPPORTUNITY_DAILY_PUBLISH_TARGET=10)
    @patch("opportunities.services.scanner.scan_source")
    def test_scheduled_scan_stops_after_daily_publish_target(self, mock_scan):
        self.disable_network_sources()
        self.source.is_enabled = True
        self.source.save(update_fields=["is_enabled"])
        second_source = make_source(
            name="Second source",
            slug="second-source",
            is_enabled=True,
        )
        mock_scan.side_effect = [
            SimpleNamespace(
                status=ScanRun.Status.SUCCESS,
                discovered_count=6,
                created_count=6,
                published_count=6,
                duplicate_count=0,
                rejected_count=0,
                error_count=0,
            ),
            SimpleNamespace(
                status=ScanRun.Status.SUCCESS,
                discovered_count=4,
                created_count=4,
                published_count=4,
                duplicate_count=0,
                rejected_count=0,
                error_count=0,
            ),
        ]

        from opportunities.services.scanner import run_scheduled_scan

        _, results = run_scheduled_scan()

        self.assertEqual(results["published"], 10)
        self.assertEqual(mock_scan.call_count, 2)
        self.assertEqual(mock_scan.call_args_list[0].kwargs["max_items"], 10)
        self.assertEqual(mock_scan.call_args_list[1].kwargs["max_items"], 4)
