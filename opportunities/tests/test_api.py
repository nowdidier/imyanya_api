from datetime import date, timedelta
from unittest.mock import Mock, patch

from django.test import override_settings
from rest_framework.test import APITestCase

from authentication.models import User
from job.models import JobPost
from opportunities.models import Opportunity, OpportunitySource, ScanRun


class OpportunityAPITests(APITestCase):
    def setUp(self):
        self.staff = User.objects.create_user(
            email="staff@example.com",
            full_name="Staff User",
            password="password",
            is_staff=True,
        )
        self.non_staff = User.objects.create_user(
            email="user@example.com",
            full_name="Normal User",
            password="password",
        )
        self.source = OpportunitySource.objects.create(
            name="API source",
            slug="api-source",
            source_type=OpportunitySource.SourceType.MANUAL,
            config={},
        )
        self.opportunity = Opportunity.objects.create(
            source=self.source,
            external_id="api-item-1",
            title="API Test Officer",
            organization="Example Organization",
            apply_url="https://example.com/apply",
            source_url="https://example.com/job",
            description="A long enough description for the API test.",
            deadline=date.today() + timedelta(days=20),
        )

    def authenticate(self, user=None):
        self.client.force_authenticate(user=user or self.staff)

    def test_sources_require_staff(self):
        response = self.client.get("/api/opportunities/sources/")
        self.assertIn(response.status_code, (401, 403))

        self.authenticate(self.non_staff)
        response = self.client.get("/api/opportunities/sources/")
        self.assertEqual(response.status_code, 403)

    def test_list_sources(self):
        self.authenticate()
        response = self.client.get("/api/opportunities/sources/")
        self.assertEqual(response.status_code, 200)
        payload = response.json()["data"]
        slugs = [source["slug"] for source in payload["results"]]
        self.assertIn("api-source", slugs)

    def test_patch_source(self):
        self.authenticate()
        response = self.client.patch(
            f"/api/opportunities/sources/{self.source.pk}/",
            {
                "isEnabled": False,
                "scanIntervalMinutes": 1440,
                "sourceTier": "primary",
                "autoPublish": True,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.source.refresh_from_db()
        self.assertFalse(self.source.is_enabled)
        self.assertEqual(self.source.scan_interval_minutes, 1440)
        self.assertEqual(self.source.source_tier, "primary")
        self.assertTrue(self.source.auto_publish)

    def test_create_source_defaults_to_automatic_publishing(self):
        self.authenticate()
        response = self.client.post(
            "/api/opportunities/sources/",
            {
                "name": "Example board",
                "slug": "example-board",
                "sourceType": "rss",
                "sourceTier": "discovery",
                "base_url": "https://example.com",
                "config": {"feed_url": "https://example.com/feed"},
                "isEnabled": False,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        source = OpportunitySource.objects.get(slug="example-board")
        self.assertTrue(source.auto_publish)

    @patch("opportunities.views.scan_source_task.delay")
    def test_scan_source_queues_task(self, mock_delay):
        mock_delay.return_value = Mock(id="task-1")
        self.authenticate()

        response = self.client.post(
            f"/api/opportunities/sources/{self.source.pk}/scan/"
        )

        self.assertEqual(response.status_code, 202)
        self.assertTrue(response.json()["data"]["queued"])
        mock_delay.assert_called_once()

    @patch("opportunities.views.scan_source")
    @patch("opportunities.views.scan_source_task.delay")
    def test_scan_source_falls_back_when_celery_is_down(
        self, mock_delay, mock_scan
    ):
        mock_delay.side_effect = RuntimeError("broker unavailable")
        mock_scan.return_value = Mock(id=99)
        self.authenticate()

        response = self.client.post(
            f"/api/opportunities/sources/{self.source.pk}/scan/"
        )

        self.assertEqual(response.status_code, 202)
        payload = response.json()["data"]
        self.assertFalse(payload["queued"])
        self.assertEqual(payload["runId"], 99)
        mock_scan.assert_called_once()

    @patch("opportunities.views.scan_all_sources.delay")
    def test_scan_all_endpoint(self, mock_delay):
        mock_delay.return_value = Mock(id="task-all")
        self.authenticate()

        response = self.client.post("/api/opportunities/scan/")

        self.assertEqual(response.status_code, 202)
        self.assertTrue(response.json()["data"]["queued"])
        mock_delay.assert_called_once()

    @patch("opportunities.views.scan_all_sources.delay")
    def test_source_scan_all_action(self, mock_delay):
        mock_delay.return_value = Mock(id="task-all")
        self.authenticate()

        response = self.client.post("/api/opportunities/sources/scan-all/")

        self.assertEqual(response.status_code, 202)
        self.assertTrue(response.json()["data"]["queued"])

    @override_settings(OPPORTUNITY_CRON_TOKEN="secret-token")
    @patch("opportunities.views.scan_all_sources.delay")
    def test_cron_endpoint_requires_correct_token(self, mock_delay):
        mock_delay.return_value = Mock(id="cron-task")

        response = self.client.post("/api/opportunities/cron/scan/")
        self.assertEqual(response.status_code, 403)

        response = self.client.post(
            "/api/opportunities/cron/scan/",
            HTTP_X_CRON_TOKEN="wrong-token",
        )
        self.assertEqual(response.status_code, 403)

        response = self.client.post(
            "/api/opportunities/cron/scan/",
            HTTP_X_CRON_TOKEN="secret-token",
        )
        self.assertEqual(response.status_code, 202)
        self.assertTrue(response.json()["data"]["queued"])

    @override_settings(OPPORTUNITY_CRON_TOKEN="")
    def test_cron_endpoint_rejects_when_not_configured(self):
        response = self.client.post("/api/opportunities/cron/scan/")
        self.assertEqual(response.status_code, 503)

    def test_stats_endpoint(self):
        ScanRun.objects.create(
            source=self.source,
            status=ScanRun.Status.SUCCESS,
            discovered_count=1,
            published_count=1,
        )
        self.authenticate()

        response = self.client.get("/api/opportunities/stats/")

        self.assertEqual(response.status_code, 200)
        payload = response.json()["data"]
        self.assertEqual(payload["sources"]["total"], OpportunitySource.objects.count())
        self.assertEqual(payload["opportunities"]["total"], 1)
        self.assertEqual(payload["opportunities"]["byStatus"]["discovered"], 1)
        self.assertEqual(len(payload["recentRuns"]), 1)

    def test_publish_action(self):
        self.authenticate()

        response = self.client.post(
            f"/api/opportunities/items/{self.opportunity.pk}/publish/"
        )

        self.assertEqual(response.status_code, 200)
        self.opportunity.refresh_from_db()
        self.assertIsNotNone(self.opportunity.job_post_id)
        self.assertEqual(self.opportunity.status, Opportunity.Status.PUBLISHED)
        self.assertEqual(JobPost.objects.count(), 1)

    def test_reject_action(self):
        self.authenticate()

        response = self.client.post(
            f"/api/opportunities/items/{self.opportunity.pk}/reject/"
        )

        self.assertEqual(response.status_code, 200)
        self.opportunity.refresh_from_db()
        self.assertEqual(self.opportunity.status, Opportunity.Status.REJECTED)

    def test_list_runs(self):
        ScanRun.objects.create(source=self.source)
        self.authenticate()

        response = self.client.get("/api/opportunities/runs/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["data"]["count"], 1)
