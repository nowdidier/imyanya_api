from celery import shared_task

from .models import OpportunitySource, ScanRun
from .pipeline import expire_overdue_opportunities, scan_source


@shared_task
def scan_all_sources(trigger=ScanRun.Trigger.SCHEDULED):
    expire_overdue_opportunities()
    queued = 0
    for source in OpportunitySource.objects.filter(is_enabled=True):
        if source.is_due:
            scan_source_task.delay(source.pk, trigger=trigger)
            queued += 1
    return queued


@shared_task
def scan_source_task(source_id, trigger=ScanRun.Trigger.SCHEDULED, max_items=None):
    source = OpportunitySource.objects.get(pk=source_id)
    run = scan_source(source, trigger=trigger, max_items=max_items)
    return run.pk
