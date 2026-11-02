import re
import xml.etree.ElementTree as ET

from .base import (
    BaseCollector,
    CollectedOpportunity,
    CollectorError,
    clean_text,
    parse_date,
    strip_html,
)


ATOM_NAMESPACE = "{http://www.w3.org/2005/Atom}"


def element_text(element, names):
    for name in names:
        child = element.find(name)
        if child is not None and child.text:
            return clean_text(child.text)
    return ""


def find_deadline(text):
    if not text:
        return None
    match = re.search(
        r"(?:deadline|closing date|apply (?:before|by)|due date)\s*[:\-]?\s*"
        r"([A-Za-z0-9,./' -]{6,40})",
        text,
        re.I,
    )
    if match:
        deadline = parse_date(match.group(1).strip(" .,;:"))
        if deadline:
            return deadline
    return None


def parse_feed(xml_text):
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as error:
        raise CollectorError(f"Invalid RSS/Atom feed: {error}") from error

    records = []
    if root.tag.lower().endswith("rss"):
        channel = root.find("channel")
        if channel is None:
            return records
        for item in channel.findall("item"):
            records.append(
                {
                    "title": element_text(item, ["title"]),
                    "link": element_text(item, ["link"]),
                    "description": element_text(
                        item, ["description", "content:encoded", "summary"]
                    ),
                    "published": element_text(item, ["pubDate", "published", "updated"]),
                    "guid": element_text(item, ["guid"]),
                }
            )
        return records

    if root.tag == f"{ATOM_NAMESPACE}feed" or root.tag.lower().endswith("feed"):
        for entry in root.findall(f"{ATOM_NAMESPACE}entry") or root.findall("entry"):
            link = entry.find(f"{ATOM_NAMESPACE}link")
            if link is None:
                link = entry.find("link")
            records.append(
                {
                    "title": element_text(
                        entry, [f"{ATOM_NAMESPACE}title", "title"]
                    ),
                    "link": (link.get("href") if link is not None else "") or "",
                    "description": element_text(
                        entry,
                        [
                            f"{ATOM_NAMESPACE}summary",
                            f"{ATOM_NAMESPACE}content",
                            "summary",
                            "content",
                        ],
                    ),
                    "published": element_text(
                        entry,
                        [
                            f"{ATOM_NAMESPACE}published",
                            f"{ATOM_NAMESPACE}updated",
                            "published",
                            "updated",
                        ],
                    ),
                    "guid": element_text(entry, [f"{ATOM_NAMESPACE}id", "id"]),
                }
            )
        return records

    raise CollectorError("Unsupported feed format; expected RSS or Atom")


class RssCollector(BaseCollector):
    def collect(self, known_external_ids=None, max_items=None):
        known_external_ids = set(known_external_ids or [])
        max_items = max_items or int(self.config.get("max_items_per_scan", 25))
        feed_url = self.config.get("feed_url")
        if not feed_url:
            raise CollectorError("RSS source is missing config.feed_url")

        feed_text = self.http.get_text(feed_url)
        records = parse_feed(feed_text)

        organization = self.config.get("organization") or self.source.name
        kind = self.config.get("kind", "job")
        results = []

        for record in records:
            link = clean_text(record.get("link"))
            title = clean_text(record.get("title"))
            if not link or not title:
                continue

            external_id = clean_text(record.get("guid")) or link
            if external_id in known_external_ids:
                continue

            description = strip_html(record.get("description"))
            deadline = find_deadline(f"{title}\n{description}")
            if not deadline:
                deadline = find_deadline(link)

            results.append(
                CollectedOpportunity(
                    external_id=external_id,
                    title=title,
                    organization=organization,
                    source_url=link,
                    apply_url=link,
                    description=description,
                    kind=kind,
                    deadline=deadline,
                    posted_at=parse_date(record.get("published")),
                    raw=record,
                )
            )
            if len(results) >= max_items:
                break

        return results
