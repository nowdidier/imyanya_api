from celery import shared_task

from .models import OpportunitySource, ScanRun
from .pipeline import scan_source
from .services.scanner import run_scheduled_scan


@shared_task
def scan_all_sources(trigger=ScanRun.Trigger.SCHEDULED, dry_run=False, max_items=None):
    """Scan every due source inside the global scan lock.

    Used by Celery Beat (scheduled path) and the automation endpoint.
    Safe to retry: a running campaign is detected and reported instead of
    a duplicate scan being executed.
    """
    campaign, results = run_scheduled_scan(
        trigger=trigger,
        dry_run=dry_run,
        max_items=max_items,
    )
    return {
        "campaignRunId": campaign.pk if campaign else None,
        "dryRun": dry_run,
        **results,
    }


@shared_task
def scan_source_task(source_id, trigger=ScanRun.Trigger.SCHEDULED, max_items=None):
    source = OpportunitySource.objects.get(pk=source_id)
    run = scan_source(source, trigger=trigger, max_items=max_items)
    return run.pk
