from datetime import date

from django.conf import settings

from .collectors.base import HttpClient, strip_html


MIN_DESCRIPTION_LENGTH = 30


def is_expired(deadline):
    return bool(deadline and deadline < date.today())


def validate_opportunity(opportunity, http_client=None):
    errors = []
    notes = []

    title = (opportunity.title or "").strip()
    organization = (opportunity.organization or "").strip()
    description = strip_html(opportunity.description or "")

    if not title:
        errors.append("Missing title")
    if not organization:
        errors.append("Missing organization")
    if not opportunity.deadline:
        errors.append("Missing deadline")
    elif opportunity.deadline < date.today():
        errors.append("Expired deadline")
    if not opportunity.apply_url:
        errors.append("Missing application link")
    if not opportunity.source_url:
        errors.append("Missing source link")
    if len(description) < MIN_DESCRIPTION_LENGTH:
        errors.append("Description is too short")

    for label, url in (
        ("application link", opportunity.apply_url),
        ("source link", opportunity.source_url),
    ):
        if url and not url.lower().startswith(("http://", "https://")):
            errors.append(f"Invalid {label}")

    if getattr(settings, "OPPORTUNITY_LINK_VALIDATION", True):
        client = http_client or HttpClient(opportunity.source)
        checked = set()
        for label, url in (
            ("application link", opportunity.apply_url),
            ("source link", opportunity.source_url),
        ):
            if not url or url in checked:
                continue
            checked.add(url)
            status, note = client.check_url(url)
            if status == "broken":
                errors.append(f"Broken {label}: {note}")
            elif status in ("blocked", "unverified"):
                notes.append(f"{label} could not be verified: {note}")

    return errors, notes
