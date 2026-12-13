from datetime import date, timedelta
from unittest.mock import Mock, patch

from django.test import TestCase, override_settings

from authentication.models import User
from configs import variable_system as var_sys
from info.models import Company
from job.models import JobPost
from opportunities.collectors.base import CollectedOpportunity, CollectorError
from opportunities.models import Opportunity, OpportunitySource, ScanRun
from opportunities.pipeline import (
    expire_overdue_opportunities,
    scan_source,
)
from opportunities.publishing import AUTOMATION_EMAIL, publish_opportunity


def make_source(**overrides):
    values = {
        "name": "Test opportunities",
        "slug": "test-opportunities",
        "source_type": OpportunitySource.SourceType.MANUAL,
        "config": {},
        "auto_publish": True,
    }
    values.update(overrides)
    return OpportunitySource.objects.create(**values)


def make_item(**overrides):
    values = {
        "external_id": "item-1",
        "title": "Programme Officer",
        "organization": "Example Organization",
        "source_url": "https://example.com/jobs/1",
        "apply_url": "https://example.com/apply/1",
        "description": (
            "Lead programme delivery and coordinate with partners in Rwanda. "
            "Prepare implementation plans, monitor project milestones, maintain "
            "accurate programme records, coordinate stakeholder meetings, and "
            "support reporting against agreed outcomes. Work with local partners "
            "to identify delivery risks, document progress, and ensure activities "
            "are completed according to the approved workplan. "
        ) * 4,
        "kind": "job",
        "location": "Kigali",
        "deadline": date.today() + timedelta(days=30),
        "posted_at": date.today(),
        "requirements": "Bachelor's degree and three years of experience.",
        "quantity": 1,
    }
    values.update(overrides)
    return CollectedOpportunity(**values)


@override_settings(
    OPPORTUNITY_LINK_VALIDATION=False,
    OPPORTUNITY_AUTO_PUBLISH=True,
    OPPORTUNITY_AI_PROVIDER="none",
)
class ScanPipelineTests(TestCase):
    def setUp(self):
        self.source = make_source()

    @patch("opportunities.pipeline.build_collector")
    def test_scan_publishes_new_opportunity(self, mock_build):
        collector = Mock()
        collector.collect.return_value = [make_item()]
        mock_build.return_value = collector

        run = scan_source(self.source, max_items=10)

        self.assertEqual(run.status, ScanRun.Status.SUCCESS)
        self.assertEqual(run.discovered_count, 1)
        self.assertEqual(run.created_count, 1)
        self.assertEqual(run.published_count, 1)
        self.assertEqual(run.error_count, 0)

        opportunity = Opportunity.objects.get()
        self.assertEqual(opportunity.status, Opportunity.Status.PUBLISHED)
        self.assertIsNotNone(opportunity.job_post_id)
        self.assertIsNotNone(opportunity.published_at)

        job_post = opportunity.job_post
        self.assertEqual(job_post.status, var_sys.JOB_POST_STATUS[2][0])
        self.assertEqual(job_post.job_name, "Programme Officer")
        self.assertIn("Example Organization", job_post.job_description)
        self.assertIn("example.com/apply/1", job_post.job_description)
        self.assertIn("Test opportunities", job_post.job_description)

        company = Company.objects.get()
        self.assertEqual(company.company_name, "Imyanya Opportunities")
        self.assertEqual(company.user.email, AUTOMATION_EMAIL)
        self.assertTrue(User.objects.get(email=AUTOMATION_EMAIL).has_company)

    @patch("opportunities.pipeline.build_collector")
    def test_valid_but_thin_description_is_held_for_editorial_review(self, mock_build):
        collector = Mock()
        collector.collect.return_value = [
            make_item(
                description="A short but technically valid opportunity description.",
                requirements="",
                location="",
            )
        ]
        mock_build.return_value = collector

        run = scan_source(self.source)

        self.assertEqual(run.published_count, 0)
        self.assertEqual(run.error_count, 0)
        opportunity = Opportunity.objects.get()
        self.assertEqual(opportunity.status, Opportunity.Status.VERIFIED)
        self.assertIsNone(opportunity.job_post_id)
        self.assertIn("Quality review required", opportunity.validation_notes)

    @patch("opportunities.pipeline.build_collector")
    def test_scan_skips_known_external_id(self, mock_build):
        Opportunity.objects.create(
            source=self.source,
            external_id="item-1",
            title="Existing",
            organization="Example Organization",
            apply_url="https://example.com/apply/1",
            source_url="https://example.com/jobs/1",
            description="Existing opportunity description for testing.",
            deadline=date.today() + timedelta(days=10),
        )
        collector = Mock()
        collector.collect.return_value = [make_item()]
        mock_build.return_value = collector

        run = scan_source(self.source)

        self.assertEqual(run.created_count, 0)
        self.assertEqual(run.published_count, 0)
        self.assertEqual(Opportunity.objects.count(), 1)
        self.assertEqual(JobPost.objects.count(), 0)

    @patch("opportunities.pipeline.build_collector")
    def test_dry_run_does_not_save_opportunities_or_job_posts(self, mock_build):
        collector = Mock()
        collector.collect.return_value = [make_item()]
        mock_build.return_value = collector

        run = scan_source(self.source, dry_run=True)

        self.assertEqual(run.discovered_count, 1)
        self.assertEqual(run.created_count, 0)
        self.assertEqual(run.published_count, 0)
        self.assertEqual(Opportunity.objects.count(), 0)
        self.assertEqual(JobPost.objects.count(), 0)

    @patch("opportunities.pipeline.build_collector")
    def test_expired_deadline_is_rejected(self, mock_build):
        collector = Mock()
        collector.collect.return_value = [
            make_item(deadline=date.today() - timedelta(days=1))
        ]
        mock_build.return_value = collector

        run = scan_source(self.source)

        self.assertEqual(run.rejected_count, 1)
        opportunity = Opportunity.objects.get()
        self.assertEqual(opportunity.status, Opportunity.Status.EXPIRED)
        self.assertIsNone(opportunity.job_post_id)
        self.assertIn("Expired deadline", opportunity.validation_notes)

    @patch("opportunities.pipeline.build_collector")
    def test_short_description_is_rejected(self, mock_build):
        collector = Mock()
        collector.collect.return_value = [make_item(description="Too short")]
        mock_build.return_value = collector

        run = scan_source(self.source)

        self.assertEqual(run.rejected_count, 1)
        opportunity = Opportunity.objects.get()
        self.assertEqual(opportunity.status, Opportunity.Status.REJECTED)
        self.assertIn("Description is too short", opportunity.validation_notes)

    @patch("opportunities.pipeline.build_collector")
    def test_duplicate_item_is_marked(self, mock_build):
        first = make_item(external_id="item-1")
        second = make_item(external_id="item-2")
        collector = Mock()
        collector.collect.return_value = [first, second]
        mock_build.return_value = collector

        run = scan_source(self.source)

        self.assertEqual(run.published_count, 1)
        self.assertEqual(run.duplicate_count, 1)
        self.assertEqual(Opportunity.objects.count(), 2)
        duplicate = Opportunity.objects.get(status=Opportunity.Status.DUPLICATE)
        self.assertEqual(duplicate.external_id, "item-2")
        self.assertEqual(duplicate.duplicate_of.external_id, "item-1")

    @override_settings(OPPORTUNITY_AUTO_PUBLISH=False)
    @patch("opportunities.pipeline.build_collector")
    def test_auto_publish_disabled_leaves_item_verified(self, mock_build):
        collector = Mock()
        collector.collect.return_value = [make_item()]
        mock_build.return_value = collector

        run = scan_source(self.source)

        self.assertEqual(run.published_count, 0)
        opportunity = Opportunity.objects.get()
        self.assertEqual(opportunity.status, Opportunity.Status.VERIFIED)
        self.assertIsNone(opportunity.job_post_id)

    def test_discovery_source_requires_review_even_when_global_auto_publish_is_on(self):
        self.source.auto_publish = False
        self.source.source_tier = OpportunitySource.SourceTier.DISCOVERY
        self.source.save(update_fields=["auto_publish", "source_tier"])
        collector = Mock()
        collector.collect.return_value = [make_item()]
        with patch("opportunities.pipeline.build_collector", return_value=collector):
            run = scan_source(self.source)

        self.assertEqual(run.published_count, 0)
        opportunity = Opportunity.objects.get()
        self.assertEqual(opportunity.status, Opportunity.Status.VERIFIED)
        self.assertIsNone(opportunity.job_post_id)

    @patch("opportunities.pipeline.build_collector")
    def test_collector_failure_marks_run_failed(self, mock_build):
        collector = Mock()
        collector.collect.side_effect = CollectorError("Source unavailable")
        mock_build.return_value = collector

        run = scan_source(self.source)

        self.assertEqual(run.status, ScanRun.Status.FAILED)
        self.assertIn("Source unavailable", run.message)
        self.source.refresh_from_db()
        self.assertIn("Source unavailable", self.source.last_error)

    @patch("opportunities.pipeline.build_collector")
    def test_item_error_marks_run_partial(self, mock_build):
        collector = Mock()
        collector.collect.return_value = [make_item()]
        mock_build.return_value = collector

        with patch(
            "opportunities.pipeline._process_item",
            side_effect=RuntimeError("Processing failed"),
        ):
            run = scan_source(self.source)

        self.assertEqual(run.status, ScanRun.Status.PARTIAL)
        self.assertEqual(run.error_count, 1)
        self.assertIn("Processing failed", run.message)


@override_settings(
    OPPORTUNITY_LINK_VALIDATION=False,
    OPPORTUNITY_AUTO_PUBLISH=True,
    OPPORTUNITY_AI_PROVIDER="none",
)
class PublishingTests(TestCase):
    def setUp(self):
        self.source = make_source()
        self.opportunity = Opportunity.objects.create(
            source=self.source,
            external_id="publish-1",
            title="Finance Officer",
            organization="Example Organization",
            apply_url="https://example.com/apply/finance",
            source_url="https://example.com/jobs/finance",
            description="Manage finance and reporting for the Rwanda programme.",
            deadline=date.today() + timedelta(days=14),
            status=Opportunity.Status.VERIFIED,
        )

    def test_publish_creates_approved_job_post(self):
        job_post = publish_opportunity(self.opportunity)

        self.assertIsInstance(job_post, JobPost)
        self.assertEqual(job_post.status, var_sys.JOB_POST_STATUS[2][0])
        self.assertEqual(job_post.job_name, "Finance Officer")
        self.assertEqual(job_post.company.company_name, "Imyanya Opportunities")
        self.assertEqual(self.opportunity.status, Opportunity.Status.PUBLISHED)

    def test_publish_is_idempotent(self):
        first = publish_opportunity(self.opportunity)
        second = publish_opportunity(self.opportunity)

        self.assertEqual(first.pk, second.pk)
        self.assertEqual(JobPost.objects.count(), 1)

    def test_expire_overdue_opportunities(self):
        self.opportunity.deadline = date.today() - timedelta(days=1)
        self.opportunity.status = Opportunity.Status.PUBLISHED
        self.opportunity.save()

        updated = expire_overdue_opportunities()

        self.assertEqual(updated, 1)
        self.opportunity.refresh_from_db()
        self.assertEqual(self.opportunity.status, Opportunity.Status.EXPIRED)


@override_settings(OPPORTUNITY_LINK_VALIDATION=False)
class SeededSourceTests(TestCase):
    def test_expected_sources_are_seeded(self):
        self.assertTrue(
            OpportunitySource.objects.filter(slug="job-in-rwanda").exists()
        )
        self.assertTrue(OpportunitySource.objects.filter(slug="mifotra").exists())
        self.assertTrue(
            OpportunitySource.objects.filter(slug="un-rwanda").exists()
        )
        self.assertFalse(
            OpportunitySource.objects.filter(
                slug__startswith="reliefweb-", is_enabled=True
            ).exists()
        )

    def test_seeded_sources_have_automatic_publishing_enabled(self):
        mifotra = OpportunitySource.objects.get(slug="mifotra")
        job_in_rwanda = OpportunitySource.objects.get(slug="job-in-rwanda")
        self.assertEqual(mifotra.source_tier, OpportunitySource.SourceTier.PRIMARY)
        self.assertTrue(mifotra.auto_publish)
        self.assertEqual(job_in_rwanda.source_tier, OpportunitySource.SourceTier.DISCOVERY)
        self.assertTrue(job_in_rwanda.auto_publish)
        self.assertTrue(
            OpportunitySource.objects.get(slug="reliefweb-jobs").auto_publish
        )
