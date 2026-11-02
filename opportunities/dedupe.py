from datetime import timedelta
from difflib import SequenceMatcher

from django.db.models import Q
from django.utils import timezone

from .models import Opportunity


ACTIVE_STATUSES = [
    Opportunity.Status.DISCOVERED,
    Opportunity.Status.VERIFIED,
    Opportunity.Status.PUBLISHED,
]


def find_duplicate(opportunity):
    if not opportunity.fingerprint:
        opportunity.prepare_for_save()

    exact_match = (
        Opportunity.objects.exclude(pk=opportunity.pk)
        .filter(fingerprint=opportunity.fingerprint, status__in=ACTIVE_STATUSES)
        .first()
    )
    if exact_match:
        return exact_match

    cutoff = timezone.now() - timedelta(days=90)
    candidates = (
        Opportunity.objects.exclude(pk=opportunity.pk)
        .filter(status__in=ACTIVE_STATUSES, first_seen_at__gte=cutoff)
        .filter(
            Q(organization_normalized=opportunity.organization_normalized)
            | Q(title_normalized=opportunity.title_normalized)
        )[:500]
    )

    for candidate in candidates:
        title_ratio = SequenceMatcher(
            None,
            opportunity.title_normalized,
            candidate.title_normalized,
        ).ratio()
        organization_ratio = SequenceMatcher(
            None,
            opportunity.organization_normalized,
            candidate.organization_normalized,
        ).ratio()

        same_organization = (
            opportunity.organization_normalized
            and opportunity.organization_normalized
            == candidate.organization_normalized
        )
        if title_ratio >= 0.9 and (same_organization or organization_ratio >= 0.8):
            if opportunity.deadline and candidate.deadline:
                if abs((opportunity.deadline - candidate.deadline).days) > 45:
                    continue
            return candidate

    return None
