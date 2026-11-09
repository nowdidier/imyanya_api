"""A configuration-first collector for simple public job-board pages.

Each source supplies CSS selectors in ``OpportunitySource.config``. This keeps
site-specific markup out of application code while retaining the shared robots,
rate-limit, validation, deduplication, and expiry controls.
"""

from bs4 import BeautifulSoup

from .base import (
    BaseCollector,
    CollectedOpportunity,
    CollectorError,
    absolute_url,
    clean_text,
    parse_date,
)


def _value(card, rule):
    """Get text or an attribute from a selector rule.

    A rule is either ``"a.job"`` for text or
    ``{"selector": "a.job", "attribute": "href"}`` for an attribute.
    """
    if not rule:
        return ""
    if isinstance(rule, str):
        selector, attribute = rule, None
    elif isinstance(rule, dict):
        selector = rule.get("selector", "")
        attribute = rule.get("attribute")
    else:
        return ""

    element = card.select_one(selector) if selector else card
    if not element:
        return ""
    return clean_text(element.get(attribute, "")) if attribute else clean_text(
        element.get_text(" ", strip=True)
    )


def parse_listing_page(html, listing_url, config):
    soup = BeautifulSoup(html, "html.parser")
    card_selector = config.get("card_selector")
    if not card_selector:
        raise CollectorError("Generic HTML source is missing config.card_selector")

    fields = config.get("fields") or {}
    results = []
    for card in soup.select(card_selector):
        title = _value(card, fields.get("title"))
        source_url = absolute_url(listing_url, _value(card, fields.get("source_url")))
        if not title or not source_url:
            continue

        apply_url = absolute_url(
            listing_url, _value(card, fields.get("apply_url"))
        ) or source_url
        external_id = _value(card, fields.get("external_id")) or BaseCollector.external_id_from_url(source_url)
        results.append(
            {
                "external_id": external_id,
                "title": title,
                "organization": _value(card, fields.get("organization")),
                "source_url": source_url,
                "apply_url": apply_url,
                "description": _value(card, fields.get("description")),
                "requirements": _value(card, fields.get("requirements")),
                "location": _value(card, fields.get("location")),
                "deadline": parse_date(_value(card, fields.get("deadline"))),
                "posted_at": parse_date(_value(card, fields.get("posted_at"))),
            }
        )
    return results


class GenericHtmlCollector(BaseCollector):
    def collect(self, known_external_ids=None, max_items=None):
        known_external_ids = set(known_external_ids or [])
        max_items = max_items or int(self.config.get("max_items_per_scan", 25))
        listing_urls = self.config.get("listing_urls") or []
        if not listing_urls:
            raise CollectorError("Generic HTML source is missing config.listing_urls")

        results = []
        seen = set()
        for listing_url in listing_urls:
            if len(results) >= max_items:
                break
            html = self.http.get_text(listing_url)
            for item in parse_listing_page(html, listing_url, self.config):
                external_id = item["external_id"]
                if external_id in known_external_ids or external_id in seen:
                    continue
                seen.add(external_id)

                description = item["description"] or (
                    f"{item['title']} at "
                    f"{item['organization'] or self.source.name}. "
                    "Read the original advert for full details and application instructions."
                )
                normalized_item = {
                    **item,
                    "organization": item["organization"] or self.source.name,
                    "description": description,
                    "kind": self.config.get("kind", "job"),
                    "raw": {"listing_url": listing_url},
                }
                results.append(CollectedOpportunity(**normalized_item))
                if len(results) >= max_items:
                    break
        return results
