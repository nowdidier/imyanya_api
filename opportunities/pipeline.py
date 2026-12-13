import hashlib
import json
from datetime import date

from django.conf import settings
from django.utils import timezone

from .collectors import build_collector
from .collectors.base import CollectorError
from .dedupe import find_duplicate
from .models import Opportunity, OpportunitySource, ScanRun
from .publishing import publish_opportunity
from .validation import (
    AUTO_PUBLISH_MIN_QUALITY_SCORE,
    score_opportunity_quality,
    validate_opportunity,
)


def _truncate(value, length):
    return (value or "").strip()[:length]


def _external_id(item):
    external_id = _truncate(item.external_id, 255)
    if not external_id:
        external_id = hashlib.sha256(
            f"{item.title}|{item.source_url}".encode("utf-8")
        ).hexdigest()
    return external_id


def _json_safe(value):
    try:
        return json.loads(json.dumps(value, default=str))
    except (TypeError, ValueError):
        return {}


def expire_overdue_opportunities():
    return Opportunity.objects.filter(
        deadline__lt=date.today(),
        status__in=[
            Opportunity.Status.DISCOVERED,
            Opportunity.Status.VERIFIED,
            Opportunity.Status.PUBLISHED,
        ],
    ).update(status=Opportunity.Status.EXPIRED)


def _create_opportunity(source, item):
    external_id = _external_id(item)

    opportunity = Opportunity(
        source=source,
        external_id=external_id,
        title=_truncate(item.title, 500),
        organization=_truncate(item.organization, 255),
        kind=item.kind if item.kind in Opportunity.Kind.values else Opportunity.Kind.JOB,
        location=_truncate(item.location, 255),
        description=item.description or "",
        requirements=item.requirements or "",
        deadline=item.deadline,
        posted_at=item.posted_at,
        apply_url=_truncate(item.apply_url, 1000),
        source_url=_truncate(item.source_url, 1000),
        quantity=max(int(item.quantity or 1), 1),
        raw_data=_json_safe(item.raw),
        status=Opportunity.Status.DISCOVERED,
    )
    opportunity.prepare_for_save()
    return opportunity


def _process_item(source, item, run, dry_run=False):
    existing = Opportunity.objects.filter(
        source=source,
        external_id=_external_id(item),
    ).first()
    if existing:
        Opportunity.objects.filter(pk=existing.pk).update(last_seen_at=timezone.now())
        return "skipped"

    opportunity = _create_opportunity(source, item)
    errors, notes = validate_opportunity(opportunity)

    if dry_run:
        if errors:
            return "expired" if "Expired deadline" in errors else "rejected"
        auto_publish_enabled = settings.OPPORTUNITY_AUTO_PUBLISH and source.auto_publish
        quality_ready = (
            score_opportunity_quality(opportunity) >= AUTO_PUBLISH_MIN_QUALITY_SCORE
        )
        return "would_publish" if auto_publish_enabled and quality_ready else "would_verify"

    if errors:
        opportunity.status = (
            Opportunity.Status.EXPIRED
            if "Expired deadline" in errors
            else Opportunity.Status.REJECTED
        )
        opportunity.validation_notes = "; ".join(errors + notes)
        opportunity.save()
        return (
            "expired"
            if opportunity.status == Opportunity.Status.EXPIRED
            else "rejected"
        )

    duplicate = find_duplicate(opportunity)
    if duplicate:
        opportunity.status = Opportunity.Status.DUPLICATE
        opportunity.duplicate_of = duplicate
        opportunity.validation_notes = (
            f"Possible duplicate of opportunity #{duplicate.pk}. "
            + "; ".join(notes)
        ).strip()
        opportunity.save()
        return "duplicate"

    opportunity.status = Opportunity.Status.VERIFIED
    opportunity.validation_notes = "; ".join(notes)
    opportunity.save()

    if not settings.OPPORTUNITY_AUTO_PUBLISH or not source.auto_publish:
        return "verified"

    quality_score = score_opportunity_quality(opportunity)
    if quality_score < AUTO_PUBLISH_MIN_QUALITY_SCORE:
        review_note = (
            f"Quality review required: score {quality_score}/100; "
            f"automatic publishing requires {AUTO_PUBLISH_MIN_QUALITY_SCORE}/100."
        )
        opportunity.validation_notes = "; ".join(
            filter(None, [opportunity.validation_notes, review_note])
        )
        opportunity.save(update_fields=["validation_notes"])
        return "verified"

    try:
        publish_opportunity(opportunity)
    except Exception as error:
        run.message = f"{run.message}\nPublish failed for {opportunity.pk}: {error}".strip()
        return "failed"

    return "published"


def scan_source(source, trigger=ScanRun.Trigger.SCHEDULED, max_items=None, dry_run=False):
    run = ScanRun.objects.create(source=source, trigger=trigger)
    source.last_scanned_at = timezone.now()
    source.save(update_fields=["last_scanned_at"])

    try:
        collector = build_collector(source)
        known_ids = set(
            Opportunity.objects.filter(source=source).values_list(
                "external_id", flat=True
            )
        )
        items = collector.collect(
            known_external_ids=known_ids,
            max_items=max_items,
        )
        run.discovered_count = len(items)

        for item in items:
            try:
                outcome = _process_item(source, item, run, dry_run=dry_run)
            except Exception as error:
                run.error_count += 1
                run.message = (
                    f"{run.message}\nItem failed: {item.title}: {error}".strip()
                )
                continue

            if outcome in ("rejected", "expired"):
                run.rejected_count += 1
            elif outcome == "duplicate":
                run.duplicate_count += 1
            elif outcome == "published":
                run.published_count += 1
            elif outcome == "failed":
                run.error_count += 1

            if not dry_run and outcome != "skipped":
                run.created_count += 1

        run.status = (
            ScanRun.Status.PARTIAL
            if run.error_count
            else ScanRun.Status.SUCCESS
        )
        source.last_success_at = timezone.now()
        source.last_error = ""
    except Exception as error:
        run.status = ScanRun.Status.FAILED
        run.message = f"{run.message}\n{error}".strip()
        source.last_error = str(error)
    finally:
        run.finished_at = timezone.now()
        run.save()
        source.save(update_fields=["last_success_at", "last_error"])

    return run
