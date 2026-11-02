import json
import zlib
from urllib.parse import urlencode, urlsplit, urlunsplit

from .base import (
    BaseCollector,
    CollectedOpportunity,
    CollectorError,
    clean_text,
    parse_date,
)


DEFAULT_API_URL = (
    "https://recruitment.mifotra.gov.rw/api/recruitment/open-advertisements"
)
DEFAULT_PORTAL_URL = "https://recruitment.mifotra.gov.rw/applicant/advertisements"


def decode_payload(payload):
    if isinstance(payload, (bytes, bytearray)):
        payload = bytes(payload)
        try:
            return json.loads(zlib.decompress(payload))
        except (zlib.error, UnicodeDecodeError):
            return json.loads(payload)

    if isinstance(payload, dict) and "_data_" in payload:
        data = payload["_data_"]
        if isinstance(data, dict):
            data = bytes(data[str(index)] for index in range(len(data)))
        elif isinstance(data, list):
            data = bytes(data)
        if not isinstance(data, (bytes, bytearray)):
            return data
        try:
            return json.loads(zlib.decompress(bytes(data)))
        except (zlib.error, UnicodeDecodeError):
            return json.loads(bytes(data))

    return payload


def with_query(url, **params):
    parts = urlsplit(url)
    query = parts.query
    extra = urlencode(params)
    query = f"{query}&{extra}" if query else extra
    return urlunsplit((parts.scheme, parts.netloc, parts.path, query, parts.fragment))


def kind_from_employee_group(value):
    value = (value or "").lower()
    if "intern" in value:
        return "internship"
    return "job"


class MifotraCollector(BaseCollector):
    def _get_payload(self, url):
        response = self.http.get(url)
        if response.status_code == 404:
            return []
        response.raise_for_status()
        return decode_payload(response.json())

    def _fetch_requirements(self, requisition_id):
        if not requisition_id:
            return "", []

        base = self.config.get(
            "api_base_url",
            "https://recruitment.mifotra.gov.rw/api/recruitment",
        ).rstrip("/")

        qualifications = []
        competencies = []
        notes = []

        try:
            qualifications = self._get_payload(
                f"{base}/requisition-qualifications/{requisition_id}/0"
            )
        except Exception as error:
            notes.append(f"Could not load qualifications: {error}")

        try:
            competencies = self._get_payload(
                f"{base}/requisition-competencies/{requisition_id}"
            )
        except Exception as error:
            notes.append(f"Could not load competencies: {error}")

        parts = []
        qualification_names = [
            clean_text(item.get("qualificationName"))
            for item in qualifications or []
            if isinstance(item, dict) and item.get("qualificationName")
        ]
        competency_names = [
            clean_text(item.get("competency", {}).get("name"))
            for item in competencies or []
            if isinstance(item, dict)
            and isinstance(item.get("competency"), dict)
            and item["competency"].get("name")
        ]

        if qualification_names:
            parts.append(
                "Required qualifications:\n"
                + "\n".join(f"- {name}" for name in qualification_names)
            )
        if competency_names:
            parts.append(
                "Competencies:\n"
                + "\n".join(f"- {name}" for name in competency_names)
            )

        return "\n\n".join(parts), notes

    def collect(self, known_external_ids=None, max_items=None):
        known_external_ids = set(known_external_ids or [])
        max_items = max_items or int(self.config.get("max_items_per_scan", 25))
        api_url = self.config.get("api_url", DEFAULT_API_URL)
        portal_url = self.config.get("portal_url", DEFAULT_PORTAL_URL)
        fetch_requirements = self.config.get("fetch_requirements", True)

        advertisements = self._get_payload(api_url)
        if not isinstance(advertisements, list):
            raise CollectorError("MIFOTRA returned an unexpected payload")

        candidates = []
        for advertisement in advertisements:
            if not isinstance(advertisement, dict):
                continue
            external_id = str(advertisement.get("id") or "").strip()
            if not external_id or external_id in known_external_ids:
                continue
            candidates.append(advertisement)
            if len(candidates) >= max_items:
                break

        results = []
        for advertisement in candidates:
            external_id = str(advertisement.get("id")).strip()
            requisition_id = str(advertisement.get("requisitionId") or "").strip()
            deadline = parse_date(advertisement.get("closingDate"))
            posted_at = parse_date(advertisement.get("openingDate"))

            requirements = ""
            requirement_notes = []
            if fetch_requirements:
                requirements, requirement_notes = self._fetch_requirements(requisition_id)

            description = "\n\n".join(
                part
                for part in (
                    clean_text(advertisement.get("reason")),
                    clean_text(advertisement.get("jobDescriptions")),
                )
                if part
            )

            organization = clean_text(advertisement.get("entityName"))
            acronym = clean_text(advertisement.get("entityAcronym"))
            if acronym and acronym.lower() not in organization.lower():
                organization = f"{organization} ({acronym})"

            results.append(
                CollectedOpportunity(
                    external_id=external_id,
                    title=clean_text(advertisement.get("positionName")),
                    organization=organization or "Government of Rwanda",
                    source_url=with_query(portal_url, advertisementId=external_id),
                    apply_url=portal_url,
                    description=description,
                    kind=kind_from_employee_group(
                        advertisement.get("employeeGroupName")
                    ),
                    location=clean_text(advertisement.get("dutyStation")) or "Rwanda",
                    deadline=deadline,
                    posted_at=posted_at,
                    requirements=requirements,
                    quantity=max(int(advertisement.get("numberOfPosts") or 1), 1),
                    raw={
                        **advertisement,
                        "_collector_notes": requirement_notes,
                    },
                )
            )

        return results
