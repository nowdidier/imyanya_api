from rest_framework import serializers

from .models import Opportunity, OpportunitySource, ScanRun


class OpportunitySourceSerializer(serializers.ModelSerializer):
    sourceType = serializers.ChoiceField(
        source="source_type", choices=OpportunitySource.SourceType.choices
    )
    sourceTier = serializers.ChoiceField(
        source="source_tier", choices=OpportunitySource.SourceTier.choices,
        required=False,
    )
    isEnabled = serializers.BooleanField(source="is_enabled", required=False)
    autoPublish = serializers.BooleanField(source="auto_publish", required=False)
    scanIntervalMinutes = serializers.IntegerField(
        source="scan_interval_minutes", required=False, min_value=1
    )
    lastScannedAt = serializers.DateTimeField(source="last_scanned_at", read_only=True)
    lastSuccessAt = serializers.DateTimeField(source="last_success_at", read_only=True)
    lastError = serializers.CharField(source="last_error", read_only=True)

    class Meta:
        model = OpportunitySource
        fields = (
            "id",
            "name",
            "slug",
            "sourceType",
            "sourceTier",
            "base_url",
            "config",
            "isEnabled",
            "autoPublish",
            "scanIntervalMinutes",
            "lastScannedAt",
            "lastSuccessAt",
            "lastError",
        )


class OpportunitySerializer(serializers.ModelSerializer):
    sourceName = serializers.CharField(source="source.name", read_only=True)
    sourceType = serializers.CharField(source="source.source_type", read_only=True)
    kindDisplay = serializers.CharField(source="get_kind_display", read_only=True)
    statusDisplay = serializers.CharField(source="get_status_display", read_only=True)
    jobPostId = serializers.IntegerField(source="job_post_id", read_only=True)
    firstSeenAt = serializers.DateTimeField(source="first_seen_at", read_only=True)
    lastSeenAt = serializers.DateTimeField(source="last_seen_at", read_only=True)
    publishedAt = serializers.DateTimeField(source="published_at", read_only=True)
    duplicateOf = serializers.IntegerField(source="duplicate_of_id", read_only=True)

    class Meta:
        model = Opportunity
        fields = (
            "id",
            "source",
            "sourceName",
            "sourceType",
            "external_id",
            "title",
            "organization",
            "kind",
            "kindDisplay",
            "location",
            "description",
            "requirements",
            "deadline",
            "posted_at",
            "apply_url",
            "source_url",
            "quantity",
            "status",
            "statusDisplay",
            "duplicateOf",
            "validation_notes",
            "ai_formatted",
            "firstSeenAt",
            "lastSeenAt",
            "publishedAt",
            "jobPostId",
        )


class ScanRunSerializer(serializers.ModelSerializer):
    sourceName = serializers.CharField(source="source.name", read_only=True)
    startedAt = serializers.DateTimeField(source="started_at", read_only=True)
    finishedAt = serializers.DateTimeField(source="finished_at", read_only=True)
    discoveredCount = serializers.IntegerField(source="discovered_count", read_only=True)
    createdCount = serializers.IntegerField(source="created_count", read_only=True)
    publishedCount = serializers.IntegerField(source="published_count", read_only=True)
    duplicateCount = serializers.IntegerField(source="duplicate_count", read_only=True)
    rejectedCount = serializers.IntegerField(source="rejected_count", read_only=True)
    errorCount = serializers.IntegerField(source="error_count", read_only=True)

    class Meta:
        model = ScanRun
        fields = (
            "id",
            "source",
            "sourceName",
            "status",
            "trigger",
            "startedAt",
            "finishedAt",
            "discoveredCount",
            "createdCount",
            "publishedCount",
            "duplicateCount",
            "rejectedCount",
            "errorCount",
            "message",
        )
