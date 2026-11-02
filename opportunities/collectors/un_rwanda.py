import re

from bs4 import BeautifulSoup

from .base import (
    BaseCollector,
    CollectedOpportunity,
    absolute_url,
    clean_text,
    parse_date,
)


DEFAULT_LISTING_URL = "https://rwanda.un.org/en/jobs"


def parse_jobs_page(html, base_url):
    soup = BeautifulSoup(html, "html.parser")
    items = []

    for article in soup.select("article.node--type-job-vacancy"):
        link = article.select_one(".text-2xl a[href]")
        if not link:
            continue

        title = clean_text(link.get("title") or link.get_text(" ", strip=True))
        apply_url = absolute_url(base_url, link.get("href"))
        if not title or not apply_url:
            continue

        article_text = clean_text(article.get_text(" ", strip=True))

        posted_at = None
        deadline = None
        date_matches = re.findall(
            r"\b\d{1,2}\s+(?:January|February|March|April|May|June|July|August|"
            r"September|October|November|December)\s+\d{4}\b",
            article_text,
            re.I,
        )
        if date_matches:
            posted_at = parse_date(date_matches[0])
        if len(date_matches) > 1:
            deadline = parse_date(date_matches[1])

        if not deadline:
            deadline_match = re.search(
                r"Closing date\s+(\d{1,2}\s+\w+\s+\d{4})",
                article_text,
                re.I,
            )
            if deadline_match:
                deadline = parse_date(deadline_match.group(1))

        organization_elements = article.select(".text-un-gray-dark.text-lg")
        organization = (
            clean_text(organization_elements[-1].get_text(" ", strip=True))
            if organization_elements
            else "United Nations Rwanda"
        )

        location = "Kigali, Rwanda" if "kigali" in title.lower() else "Rwanda"

        external_id = BaseCollector.external_id_from_url(apply_url)
        description = (
            f"{title}\n\n"
            f"Organization: {organization}\n"
            f"Location: {location}\n"
            f"Published: {posted_at.isoformat() if posted_at else 'see original advert'}\n"
            f"Closing date: {deadline.isoformat() if deadline else 'see original advert'}\n\n"
            "This vacancy was announced on the United Nations Rwanda jobs page. "
            "Read the full advert and apply through the official link."
        )

        items.append(
            CollectedOpportunity(
                external_id=external_id,
                title=title,
                organization=organization,
                source_url=apply_url,
                apply_url=apply_url,
                description=description,
                kind="job",
                location=location,
                deadline=deadline,
                posted_at=posted_at,
                raw={
                    "listing_url": base_url,
                    "article_text": article_text[:2000],
                },
            )
        )

    return items


class UnRwandaCollector(BaseCollector):
    def collect(self, known_external_ids=None, max_items=None):
        known_external_ids = set(known_external_ids or [])
        max_items = max_items or int(self.config.get("max_items_per_scan", 20))
        listing_url = self.config.get("listing_url", DEFAULT_LISTING_URL)

        response = self.http.get(listing_url)
        response.raise_for_status()

        results = []
        for item in parse_jobs_page(response.content, listing_url):
            if item.external_id in known_external_ids:
                continue
            results.append(item)
            if len(results) >= max_items:
                break

        return results
