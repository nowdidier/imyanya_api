import re

from bs4 import BeautifulSoup

from .base import (
    BaseCollector,
    CollectedOpportunity,
    absolute_url,
    clean_text,
    parse_date,
)


DEFAULT_LISTING_URLS = [
    "https://www.jobinrwanda.com/jobs/all",
    "https://www.jobinrwanda.com/jobs/internships",
    "https://www.jobinrwanda.com/jobs/tender",
    "https://www.jobinrwanda.com/jobs/consultancy",
    "https://www.jobinrwanda.com/jobs/others",
]


def kind_from_category(category, url=""):
    value = f"{category or ''} {url or ''}".lower()
    if "tender" in value:
        return "tender"
    if "intern" in value:
        return "internship"
    return "job"


def parse_listing_page(html, base_url):
    soup = BeautifulSoup(html, "html.parser")
    items = []

    for article in soup.select("article.node--type-job"):
        title_link = article.select_one("h5.card-title a[href]")
        if not title_link:
            title_link = article.select_one("a[href^='/job/']")
        if not title_link:
            continue

        title_element = article.select_one("h5.card-title span.field--name-title") or title_link
        title = clean_text(title_element.get_text(" ", strip=True))
        source_url = absolute_url(base_url, title_link.get("href"))
        if not title or not source_url:
            continue

        card_text_element = article.select_one("p.card-text")
        card_text = clean_text(
            card_text_element.get_text(" ", strip=True) if card_text_element else ""
        )

        organization_element = article.select_one("p.card-text a[href^='/employer/']")
        organization = (
            clean_text(organization_element.get_text(" ", strip=True))
            if organization_element
            else ""
        )

        parts = [part.strip() for part in card_text.split("|")]
        location = parts[1] if len(parts) > 1 else ""

        deadline_element = article.select_one("time[datetime]")
        deadline = (
            parse_date(deadline_element.get("datetime"))
            if deadline_element
            else None
        )
        if not deadline:
            deadline_match = re.search(
                r"Deadline\s+(\d{1,2}[/.-]\d{1,2}[/.-]\d{4})",
                card_text,
                re.I,
            )
            if deadline_match:
                deadline = parse_date(deadline_match.group(1))

        posted_match = re.search(
            r"Published on\s+(\d{1,2}[/.-]\d{1,2}[/.-]\d{4})",
            card_text,
            re.I,
        )
        posted_at = parse_date(posted_match.group(1)) if posted_match else None

        badge_element = article.select_one(".badge")
        category = clean_text(badge_element.get_text(" ", strip=True)) if badge_element else ""

        experience_match = re.search(
            r"Deadline\s+\S+\s+(.*?)\s+(Job|Tender|Internship|Consultancy|Others)\s*$",
            card_text,
            re.I,
        )
        experience = clean_text(experience_match.group(1)) if experience_match else ""

        external_id = article.get("data-history-node-id")
        if not external_id:
            external_id = BaseCollector.external_id_from_url(source_url)

        items.append(
            {
                "external_id": str(external_id),
                "title": title,
                "organization": organization,
                "source_url": source_url,
                "location": location,
                "deadline": deadline,
                "posted_at": posted_at,
                "category": category,
                "experience": experience,
                "kind": kind_from_category(category, source_url),
            }
        )

    return items


def parse_detail_page(html, base_url):
    soup = BeautifulSoup(html, "html.parser")

    description_element = soup.select_one(
        ".field--name-field-job-full-description"
    ) or soup.select_one(".field--name-body")
    description = (
        clean_text(description_element.get_text("\n", strip=True))
        if description_element
        else ""
    )

    summary = {}
    summary_block = soup.select_one("#block-jobsummaryblock")
    if summary_block:
        for list_item in summary_block.select("li"):
            label_element = list_item.find("b")
            if not label_element:
                continue
            label = clean_text(label_element.get_text(" ", strip=True)).rstrip(":").lower()
            value = clean_text(list_item.get_text(" ", strip=True))
            value = value.replace(clean_text(label_element.get_text(" ", strip=True)), "", 1)
            summary[label] = value.lstrip(": ").strip()

    apply_element = soup.select_one(".job-apply-btn a[href]")
    apply_url = (
        absolute_url(base_url, apply_element.get("href"))
        if apply_element
        else ""
    )

    quantity = 1
    quantity_value = summary.get("number of positions", "")
    quantity_match = re.search(r"\d+", quantity_value)
    if quantity_match:
        quantity = max(int(quantity_match.group(0)), 1)

    requirement_parts = []
    for label in ("education level", "desired experience", "sector", "contract type"):
        value = summary.get(label)
        if value:
            requirement_parts.append(f"{label.title()}: {value}")

    return {
        "description": description,
        "requirements": "\n".join(requirement_parts),
        "apply_url": apply_url,
        "quantity": quantity,
        "summary": summary,
        "deadline": parse_date(summary.get("deadline")),
        "location": summary.get("location", ""),
    }


class JobInRwandaCollector(BaseCollector):
    def collect(self, known_external_ids=None, max_items=None):
        known_external_ids = set(known_external_ids or [])
        max_items = max_items or int(self.config.get("max_items_per_scan", 20))
        listing_urls = self.config.get("listing_urls") or DEFAULT_LISTING_URLS
        fetch_details = self.config.get("fetch_details", True)

        candidates = []
        seen = set()

        for listing_url in listing_urls:
            if len(candidates) >= max_items:
                break

            response = self.http.get(listing_url)
            response.raise_for_status()

            for item in parse_listing_page(response.content, listing_url):
                if item["external_id"] in known_external_ids:
                    continue
                if item["external_id"] in seen:
                    continue
                seen.add(item["external_id"])
                candidates.append(item)
                if len(candidates) >= max_items:
                    break

        results = []
        for item in candidates:
            detail = {}
            if fetch_details:
                try:
                    response = self.http.get(item["source_url"])
                    response.raise_for_status()
                    detail = parse_detail_page(response.content, item["source_url"])
                except Exception:
                    detail = {}

            deadline = detail.get("deadline") or item.get("deadline")
            location = detail.get("location") or item.get("location")
            description = detail.get("description") or (
                f"{item['title']} at {item['organization']}.\n\n"
                f"Location: {location or 'Rwanda'}\n"
                f"Closing date: {deadline.isoformat() if deadline else 'see original advert'}\n\n"
                "Read the full advert and apply through the official Job in Rwanda link."
            )

            results.append(
                CollectedOpportunity(
                    external_id=item["external_id"],
                    title=item["title"],
                    organization=item["organization"] or "Job in Rwanda",
                    source_url=item["source_url"],
                    apply_url=detail.get("apply_url") or item["source_url"],
                    description=description,
                    kind=item["kind"],
                    location=location,
                    deadline=deadline,
                    posted_at=item.get("posted_at"),
                    requirements=detail.get("requirements", ""),
                    quantity=detail.get("quantity", 1),
                    raw={
                        "listing": {
                            key: value.isoformat() if hasattr(value, "isoformat") else value
                            for key, value in item.items()
                        },
                        "summary": detail.get("summary", {}),
                    },
                )
            )

        return results
