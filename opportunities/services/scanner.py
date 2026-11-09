"""Shared opportunity scanning service.

The management command (`scan_opportunities`), the Celery task
(`opportunities.tasks.scan_all_sources`) and the automation API endpoint
all use `run_scheduled_scan` so there is exactly one implementation of the
scan orchestration logic.
"""

from datetime import timedelta

from django.conf import settings
from django.db.models import Sum
from django.utils import timezone

from ..models import OpportunitySource, ScanRun
from ..pipeline import expire_overdue_opportunities, scan_source

RESPONSE_KEYS = (
    "discovered",
    "created",
    "published",
    "duplicates",
    "rejected",
    "errors",
    "verified",
    "wouldPublish",
    "skipped",
)

OUTCOME_KEYS = {
    "skipped": "skipped",
    "expired": "rejected",
    "rejected": "rejected",
    "duplicate": "duplicates",
    "published": "published",
    "failed": "errors",
    "verified": "verified",
    "would_publish": "wouldPublish",
}

DEFAULT_LOCK_MINUTES = 180
DEFAULT_STATS_WINDOW_HOURS = 24
DEFAULT_DAILY_PUBLISH_TARGET = 10


def empty_results():
    return {key: 0 for key in RESPONSE_KEYS}


def merge_results(target, extra):
    for key in RESPONSE_KEYS:
        if key in extra:
            target[key] += extra[key]
    return target


def find_live_campaign_lock():
    """Return the ScanRun acting as the cross-instance scan lock, if any.

    A campaign run (source=None) in RUNNING state and younger than
    OPPORTUNITY_SCAN_LOCK_MINUTES holds the global scan lock. Older rows
    are treated as crashed and ignored so one wedged process can never
    block scheduling forever.
    """
    cutoff = timezone.now() - timedelta(
        minutes=getattr(
            settings,
            "OPPORTUNITY_SCAN_LOCK_MINUTES",
            DEFAULT_LOCK_MINUTES,
        )
    )
    return (
        ScanRun.objects.filter(
            source__isnull=True,
            status=ScanRun.Status.RUNNING,
            started_at__gte=cutoff,
        )
        .order_by("-started_at")
        .first()
    )


def recent_run_stats(window_hours=DEFAULT_STATS_WINDOW_HOURS):
    """Aggregate ScanRun counters over a recent time window."""
    cutoff = timezone.now() - timedelta(hours=window_hours)
    totals = ScanRun.objects.filter(started_at__gte=cutoff).aggregate(
        discovered=Sum("discovered_count"),
        created=Sum("created_count"),
        published=Sum("published_count"),
        duplicates=Sum("duplicate_count"),
        rejected=Sum("rejected_count"),
        errors=Sum("error_count"),
    )
    results = empty_results()
    for key in ("discovered", "created", "published", "duplicates", "rejected", "errors"):
        results[key] = totals.get(key) or 0
    return results


def run_scheduled_scan(
    trigger=ScanRun.Trigger.SCHEDULED,
    dry_run=False,
    max_items=None,
    expire=True,
):
    """Scan due sources inside the global lock.

    Scheduled scans have a global publishing target, rather than allowing
    every source to publish an unlimited batch at once. The target is an
    upper bound: only real, validated, non-duplicate opportunities count.

    The campaign run (source=None) stores only the overall status and a
    summary in `message`; its counters stay at zero because each source run
    already records its own counts. That keeps `recent_run_stats` free
    from double counting.

    Returns (campaign_run, results). `campaign_run` is None and
    `results["alreadyRunning"] == 1` when another scan holds the lock.
    """
    live = find_live_campaign_lock()
    if live is not None:
        results = empty_results()
        results["alreadyRunning"] = 1
        return None, results

    campaign = ScanRun.objects.create(
        source=None,
        status=ScanRun.Status.RUNNING,
        trigger=trigger,
        message="Scan started",
    )

    results = empty_results()
    results["success"] = True
    per_source = []
    publish_target = max_items
    if publish_target is None and trigger == ScanRun.Trigger.SCHEDULED:
        publish_target = max(
            int(
                getattr(
                    settings,
                    "OPPORTUNITY_DAILY_PUBLISH_TARGET",
                    DEFAULT_DAILY_PUBLISH_TARGET,
                )
            ),
            1,
        )
    try:
        if expire and not dry_run:
            results["expired"] = expire_overdue_opportunities()

        for source in OpportunitySource.objects.filter(is_enabled=True).order_by("name"):
            if publish_target is not None and results["published"] >= publish_target:
                per_source.append("daily publish target reached")
                break
            if not source.is_due:
                results["skipped"] += 1
                per_source.append(f"{source.slug}: skipped (not due)")
                continue

            source_max_items = max_items
            if publish_target is not None:
                source_max_items = max(publish_target - results["published"], 1)
            run = scan_source(
                source,
                trigger=trigger,
                max_items=source_max_items,
                dry_run=dry_run,
            )
            merge_results(
                results,
                {
                    "discovered": run.discovered_count,
                    "created": run.created_count,
                    "published": run.published_count,
                    "duplicates": run.duplicate_count,
                    "rejected": run.rejected_count,
                    "errors": run.error_count,
                },
            )
            per_source.append(
                f"{source.slug}: {run.status}"
                f" (discovered={run.discovered_count}, published={run.published_count},"
                f" duplicates={run.duplicate_count}, rejected={run.rejected_count},"
                f" errors={run.error_count})"
            )

        campaign.status = (
            ScanRun.Status.PARTIAL if results["errors"] else ScanRun.Status.SUCCESS
        )
    except Exception as error:
        campaign.status = ScanRun.Status.FAILED
        campaign.message = f"{campaign.message}\n{error}".strip()
        results["success"] = False
    finally:
        summary = ", ".join(
            f"{key}={results[key]}"
            for key in RESPONSE_KEYS
            if results.get(key)
        )
        campaign.message = " ".join(
            part.strip()
            for part in (
                campaign.message,
                "; ".join(per_source),
                f"Totals: {summary}" if summary else "",
            )
            if part
        )
        campaign.finished_at = timezone.now()
        campaign.save()

    return campaign, results
