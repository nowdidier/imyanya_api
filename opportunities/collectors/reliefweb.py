from django.conf import settings

from .base import (
    BaseCollector,
    CollectedOpportunity,
    CollectorError,
    clean_text,
    parse_date,
)


DEFAULT_API_URL = "https://api.reliefweb.int/v2"


def first_value(value):
    if isinstance(value, list):
        return value[0] if value else None
    return value


def field_value(fields, *keys, default=None):
    for key in keys:
        if key in fields and fields[key] not in (None, "", []):
            return fields[key]
    return default


class ReliefWebCollector(BaseCollector):
    def collect(self, known_external_ids=None, max_items=None):
        known_external_ids = set(known_external_ids or [])
        max_items = max_items or int(self.config.get("max_items_per_scan", 20))
        appname = (
            self.config.get("appname")
            or getattr(settings, "RELIEFWEB_APPNAME", "")
            or ""
        ).strip()
        if not appname:
            raise CollectorError(
                "ReliefWeb requires an approved appname. Request one at "
                "https://apidoc.reliefweb.int/parameters#appname and set it "
                "in the source configuration or RELIEFWEB_APPNAME."
            )

        endpoint = self.config.get("endpoint", "jobs").strip("/")
        api_url = self.config.get("api_url", DEFAULT_API_URL).rstrip("/")
        kind = self.config.get("kind", "job")

        params = {
            "appname": appname,
            "limit": max_items,
            "filter[field]": "country",
            "filter[value]": "Rwanda",
            "fields[include][]": [
                "title",
                "source.name",
                "url",
                "body",
                "date.closing",
                "date.created",
                "country.name",
            ],
        }

        response = self.http.get(f"{api_url}/{endpoint}", params=params)
        if response.status_code == 403:
            raise CollectorError(
                "ReliefWeb rejected the appname. Use an approved appname from "
                "https://apidoc.reliefweb.int/parameters#appname."
            )
        response.raise_for_status()
        payload = response.json()

        records = payload.get("data", []) if isinstance(payload, dict) else payload
        results = []

        for record in records or []:
            fields = record.get("fields", record) if isinstance(record, dict) else {}
            external_id = str(
                record.get("id")
                or field_value(fields, "url")
                or ""
            ).strip()
            if not external_id or external_id in known_external_ids:
                continue

            title = clean_text(field_value(fields, "title", default=""))
            url = clean_text(field_value(fields, "url", default=""))
            if not title or not url:
                continue

            source = first_value(fields.get("source")) or {}
            organization = clean_text(
                source.get("name", "") if isinstance(source, dict) else str(source)
            ) or "ReliefWeb"

            date_data = fields.get("date") or {}
            deadline = parse_date(
                field_value(date_data, "closing", "end", default=None)
            )
            posted_at = parse_date(field_value(date_data, "created", default=None))

            country = first_value(fields.get("country")) or {}
            location = clean_text(
                country.get("name", "") if isinstance(country, dict) else str(country)
            ) or "Rwanda"

            description = clean_text(field_value(fields, "body", default=""))

            results.append(
                CollectedOpportunity(
                    external_id=external_id,
                    title=title,
                    organization=organization,
                    source_url=url,
                    apply_url=url,
                    description=description,
                    kind=kind,
                    location=location,
                    deadline=deadline,
                    posted_at=posted_at,
                    raw={"fields": fields},
                )
            )
            if len(results) >= max_items:
                break

        return results
