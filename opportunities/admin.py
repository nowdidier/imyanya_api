from django.contrib import admin, messages
from django.utils.html import format_html

from myjob_api.admin import custom_admin_site

from .models import Opportunity, OpportunitySource, ScanRun
from .publishing import publish_opportunity
from .tasks import scan_source_task
class OpportunitySourceAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "source_type",
        "source_tier",
        "is_enabled",
        "auto_publish",
        "scan_interval_minutes",
        "last_scanned_at",
        "last_success_at",
        "last_error_short",
    )
    list_editable = ("is_enabled", "auto_publish", "scan_interval_minutes")
    list_filter = ("source_type", "source_tier", "is_enabled", "auto_publish")
    search_fields = ("name", "slug", "base_url")
    readonly_fields = ("last_scanned_at", "last_success_at", "last_error")
    actions = ("enable_sources", "disable_sources", "scan_now")

    @admin.display(description="Last error")
    def last_error_short(self, source):
        if not source.last_error:
            return "-"
        return source.last_error[:120]

    @admin.action(description="Enable selected sources")
    def enable_sources(self, request, queryset):
        updated = queryset.update(is_enabled=True)
        self.message_user(request, f"Enabled {updated} source(s).", messages.SUCCESS)

    @admin.action(description="Disable selected sources")
    def disable_sources(self, request, queryset):
        updated = queryset.update(is_enabled=False)
        self.message_user(request, f"Disabled {updated} source(s).", messages.SUCCESS)

    @admin.action(description="Queue a scan for selected sources")
    def scan_now(self, request, queryset):
        queued = 0
        for source in queryset:
            scan_source_task.delay(source.pk, trigger=ScanRun.Trigger.MANUAL)
            queued += 1
        self.message_user(
            request,
            f"Queued {queued} source scan(s). Check Scan runs for progress.",
            messages.SUCCESS,
        )


class OpportunityAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "organization",
        "source",
        "kind",
        "status",
        "deadline",
        "published_job_link",
        "first_seen_at",
    )
    list_filter = ("status", "kind", "source")
    search_fields = ("title", "organization", "source_url", "apply_url")
    date_hierarchy = "first_seen_at"
    readonly_fields = (
        "external_id",
        "title_normalized",
        "organization_normalized",
        "fingerprint",
        "validation_notes",
        "raw_data",
        "first_seen_at",
        "last_seen_at",
        "published_at",
        "job_post",
    )
    actions = ("publish_selected", "reject_selected", "mark_expired")

    @admin.display(description="Published job")
    def published_job_link(self, opportunity):
        if not opportunity.job_post_id:
            return "-"
        url = f"/job/jobpost/{opportunity.job_post_id}/change/"
        return format_html('<a href="{}">Job post #{}</a>', url, opportunity.job_post_id)

    @admin.action(description="Publish selected opportunities now")
    def publish_selected(self, request, queryset):
        published = 0
        failed = 0
        for opportunity in queryset:
            if opportunity.job_post_id:
                continue
            try:
                publish_opportunity(opportunity)
                published += 1
            except Exception as error:
                failed += 1
                self.message_user(
                    request,
                    f"Failed to publish {opportunity}: {error}",
                    messages.ERROR,
                )
        if published:
            self.message_user(
                request,
                f"Published {published} opportunity(ies).",
                messages.SUCCESS,
            )
        if failed:
            self.message_user(
                request,
                f"{failed} opportunity(ies) failed to publish.",
                messages.WARNING,
            )

    @admin.action(description="Reject selected opportunities")
    def reject_selected(self, request, queryset):
        updated = queryset.exclude(status=Opportunity.Status.PUBLISHED).update(
            status=Opportunity.Status.REJECTED
        )
        self.message_user(request, f"Rejected {updated} opportunity(ies).", messages.SUCCESS)

    @admin.action(description="Mark selected opportunities as expired")
    def mark_expired(self, request, queryset):
        updated = queryset.update(status=Opportunity.Status.EXPIRED)
        self.message_user(request, f"Marked {updated} opportunity(ies) expired.", messages.SUCCESS)


class ScanRunAdmin(admin.ModelAdmin):
    list_display = (
        "started_at",
        "source",
        "status",
        "trigger",
        "discovered_count",
        "created_count",
        "published_count",
        "duplicate_count",
        "rejected_count",
        "error_count",
        "finished_at",
    )
    list_filter = ("status", "trigger", "source")
    search_fields = ("source__name", "message")
    readonly_fields = (
        "source",
        "status",
        "trigger",
        "started_at",
        "finished_at",
        "discovered_count",
        "created_count",
        "published_count",
        "duplicate_count",
        "rejected_count",
        "error_count",
        "message",
    )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


custom_admin_site.register(OpportunitySource, OpportunitySourceAdmin)
custom_admin_site.register(Opportunity, OpportunityAdmin)
custom_admin_site.register(ScanRun, ScanRunAdmin)
