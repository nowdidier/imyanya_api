from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from opportunities.models import (
    Opportunity,
    OpportunitySource,
    ScanRun,
    normalize_text,
)


class NormalizeTextTests(TestCase):
    def test_normalizes_case_punctuation_and_whitespace(self):
        self.assertEqual(
            normalize_text("  Senior  Software-Engineer (Rwanda)  "),
            "senior software engineer rwanda",
        )

    def test_handles_empty_values(self):
        self.assertEqual(normalize_text(None), "")
        self.assertEqual(normalize_text(""), "")


class OpportunitySourceTests(TestCase):
    def test_slug_is_generated_when_missing(self):
        source = OpportunitySource.objects.create(
            name="Example Opportunities",
            source_type=OpportunitySource.SourceType.RSS,
        )
        self.assertEqual(source.slug, "example-opportunities")

    def test_source_is_due_when_never_scanned(self):
        source = OpportunitySource.objects.create(
            name="Due source",
            slug="due-source",
            source_type=OpportunitySource.SourceType.MANUAL,
        )
        self.assertTrue(source.is_due)

    def test_source_is_not_due_within_interval(self):
        source = OpportunitySource.objects.create(
            name="Recent source",
            slug="recent-source",
            source_type=OpportunitySource.SourceType.MANUAL,
            scan_interval_minutes=60,
            last_scanned_at=timezone.now(),
        )
        self.assertFalse(source.is_due)

    def test_source_is_due_after_interval(self):
        source = OpportunitySource.objects.create(
            name="Old source",
            slug="old-source",
            source_type=OpportunitySource.SourceType.MANUAL,
            scan_interval_minutes=60,
            last_scanned_at=timezone.now() - timedelta(minutes=61),
        )
        self.assertTrue(source.is_due)


class OpportunityModelTests(TestCase):
    def setUp(self):
        self.source = OpportunitySource.objects.create(
            name="Test source",
            slug="test-source",
            source_type=OpportunitySource.SourceType.MANUAL,
        )

    def make_opportunity(self, **overrides):
        values = {
            "source": self.source,
            "external_id": "external-1",
            "title": "Programme Officer",
            "organization": "Example Org",
            "apply_url": "https://example.com/apply",
            "source_url": "https://example.com/job",
            "description": "A sufficiently long description for testing.",
            "deadline": timezone.now().date() + timedelta(days=10),
        }
        values.update(overrides)
        return Opportunity.objects.create(**values)

    def test_prepare_for_save_builds_normalized_fields_and_fingerprint(self):
        opportunity = self.make_opportunity()
        self.assertEqual(opportunity.title_normalized, "programme officer")
        self.assertEqual(opportunity.organization_normalized, "example org")
        self.assertEqual(len(opportunity.fingerprint), 64)

    def test_fingerprint_changes_when_title_changes(self):
        first = self.make_opportunity(external_id="one")
        second = self.make_opportunity(
            external_id="two",
            title="Different Role",
            apply_url="https://example.com/apply-two",
        )
        self.assertNotEqual(first.fingerprint, second.fingerprint)

    def test_same_source_and_external_id_is_unique(self):
        self.make_opportunity()
        with self.assertRaises(Exception):
            self.make_opportunity(title="Another title")


class ScanRunTests(TestCase):
    def test_string_representation(self):
        run = ScanRun.objects.create()
        self.assertIn("All sources", str(run))
        self.assertIn("running", str(run))
