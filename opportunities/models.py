import hashlib
import re
import unicodedata

from django.db import models
from django.utils import timezone
from django.utils.text import slugify

from job.models import JobPost


def normalize_text(value):
    value = unicodedata.normalize("NFKC", value or "").lower()
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()


class OpportunitySource(models.Model):
    class SourceTier(models.TextChoices):
        PRIMARY = "primary", "Primary / official"
        INTERNATIONAL = "international", "International / development"
        DISCOVERY = "discovery", "Discovery / aggregator"

    class SourceType(models.TextChoices):
        JOB_IN_RWANDA = "job_in_rwanda", "Job in Rwanda"
        MIFOTRA = "mifotra", "MIFOTRA e-Recruitment"
        UN_RWANDA = "un_rwanda", "United Nations Rwanda"
        RELIEFWEB = "reliefweb", "ReliefWeb"
        RSS = "rss", "RSS / Atom feed"
        GENERIC_HTML = "generic_html", "Configurable HTML board"
        MANUAL = "manual", "Manual"

    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=150, unique=True)
    source_type = models.CharField(max_length=30, choices=SourceType.choices)
    source_tier = models.CharField(
        max_length=20,
        choices=SourceTier.choices,
        default=SourceTier.DISCOVERY,
        help_text="Controls the trust label shown to reviewers.",
    )
    base_url = models.URLField(max_length=500, blank=True)
    config = models.JSONField(default=dict, blank=True)
    is_enabled = models.BooleanField(default=True)
    auto_publish = models.BooleanField(
        default=True,
        help_text="Publish validated results without a staff review.",
    )
    scan_interval_minutes = models.PositiveIntegerField(default=60)
    last_scanned_at = models.DateTimeField(null=True, blank=True)
    last_success_at = models.DateTimeField(null=True, blank=True)
    last_error = models.TextField(blank=True)
    create_at = models.DateTimeField(auto_now_add=True)
    update_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Opportunity source"
        verbose_name_plural = "Opportunity sources"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)[:150]
        super().save(*args, **kwargs)

    @property
    def is_due(self):
        if not self.last_scanned_at:
            return True
        interval = max(self.scan_interval_minutes or 60, 1)
        return (timezone.now() - self.last_scanned_at).total_seconds() >= interval * 60


class Opportunity(models.Model):
    class Kind(models.TextChoices):
        JOB = "job", "Job"
        INTERNSHIP = "internship", "Internship"
        SCHOLARSHIP = "scholarship", "Scholarship"
        TENDER = "tender", "Tender"
        FELLOWSHIP = "fellowship", "Fellowship"
        TRAINING = "training", "Training"

    class Status(models.TextChoices):
        DISCOVERED = "discovered", "Discovered"
        VERIFIED = "verified", "Verified"
        PUBLISHED = "published", "Published"
        REJECTED = "rejected", "Rejected"
        DUPLICATE = "duplicate", "Duplicate"
        EXPIRED = "expired", "Expired"
        FAILED = "failed", "Failed"

    source = models.ForeignKey(
        OpportunitySource,
        on_delete=models.CASCADE,
        related_name="opportunities",
    )
    external_id = models.CharField(max_length=255)
    title = models.CharField(max_length=500)
    title_normalized = models.CharField(max_length=500, db_index=True, blank=True)
    organization = models.CharField(max_length=255)
    organization_normalized = models.CharField(max_length=255, db_index=True, blank=True)
    kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.JOB)
    location = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)
    requirements = models.TextField(blank=True)
    deadline = models.DateField(null=True, blank=True, db_index=True)
    posted_at = models.DateField(null=True, blank=True)
    apply_url = models.URLField(max_length=1000)
    source_url = models.URLField(max_length=1000)
    quantity = models.PositiveIntegerField(default=1)
    fingerprint = models.CharField(max_length=64, db_index=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DISCOVERED,
        db_index=True,
    )
    duplicate_of = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="duplicates",
    )
    validation_notes = models.TextField(blank=True)
    raw_data = models.JSONField(default=dict, blank=True)
    ai_formatted = models.BooleanField(default=False)
    first_seen_at = models.DateTimeField(auto_now_add=True)
    last_seen_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)
    job_post = models.OneToOneField(
        JobPost,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="opportunity",
    )

    class Meta:
        ordering = ["-first_seen_at"]
        verbose_name = "Opportunity"
        verbose_name_plural = "Opportunities"
        constraints = [
            models.UniqueConstraint(
                fields=["source", "external_id"],
                name="unique_opportunity_per_source_external_id",
            )
        ]
        indexes = [
            models.Index(fields=["status", "deadline"]),
            models.Index(fields=["source", "status"]),
        ]

    def __str__(self):
        return f"{self.title} ({self.organization})"

    def compute_fingerprint(self):
        payload = "|".join(
            [
                normalize_text(self.title),
                normalize_text(self.organization),
                normalize_text(self.apply_url),
            ]
        )
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def prepare_for_save(self):
        self.title_normalized = normalize_text(self.title)
        self.organization_normalized = normalize_text(self.organization)
        self.fingerprint = self.compute_fingerprint()

    def save(self, *args, **kwargs):
        self.prepare_for_save()
        super().save(*args, **kwargs)


class ScanRun(models.Model):
    class Status(models.TextChoices):
        RUNNING = "running", "Running"
        SUCCESS = "success", "Success"
        PARTIAL = "partial", "Partial"
        FAILED = "failed", "Failed"

    class Trigger(models.TextChoices):
        SCHEDULED = "scheduled", "Scheduled"
        MANUAL = "manual", "Manual"
        CRON = "cron", "Cron endpoint"

    source = models.ForeignKey(
        OpportunitySource,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="runs",
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.RUNNING,
        db_index=True,
    )
    trigger = models.CharField(
        max_length=20,
        choices=Trigger.choices,
        default=Trigger.SCHEDULED,
    )
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    discovered_count = models.PositiveIntegerField(default=0)
    created_count = models.PositiveIntegerField(default=0)
    published_count = models.PositiveIntegerField(default=0)
    duplicate_count = models.PositiveIntegerField(default=0)
    rejected_count = models.PositiveIntegerField(default=0)
    error_count = models.PositiveIntegerField(default=0)
    message = models.TextField(blank=True)

    class Meta:
        ordering = ["-started_at"]
        verbose_name = "Scan run"
        verbose_name_plural = "Scan runs"

    def __str__(self):
        source_name = self.source.name if self.source else "All sources"
        return f"{source_name} - {self.started_at:%Y-%m-%d %H:%M} ({self.status})"
