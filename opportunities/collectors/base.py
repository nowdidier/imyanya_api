import html
import re
import time
from dataclasses import dataclass, field
from datetime import date, datetime
from email.utils import parsedate_to_datetime
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

import requests
from django.conf import settings
from django.utils.dateparse import parse_date as django_parse_date


class CollectorError(Exception):
    pass


class RobotsDisallowed(CollectorError):
    pass


@dataclass
class CollectedOpportunity:
    external_id: str
    title: str
    organization: str
    source_url: str
    apply_url: str
    description: str
    kind: str = "job"
    location: str = ""
    deadline: date | None = None
    posted_at: date | None = None
    requirements: str = ""
    quantity: int = 1
    raw: dict = field(default_factory=dict)


def clean_text(value):
    if value is None:
        return ""
    if isinstance(value, bytes):
        value = value.decode("utf-8", errors="replace")
    value = html.unescape(str(value))
    value = value.replace("\xa0", " ").replace("\u200b", "")
    value = re.sub(r"[ \t\r\f\v]+", " ", value)
    value = re.sub(r"\n{3,}", "\n\n", value)
    return value.strip()


def strip_html(value):
    if not value:
        return ""
    value = re.sub(r"<(script|style)\b.*?</\1>", " ", value, flags=re.I | re.S)
    value = re.sub(r"<br\s*/?>", "\n", value, flags=re.I)
    value = re.sub(r"</p\s*>", "\n\n", value, flags=re.I)
    value = re.sub(r"<[^>]+>", " ", value)
    return clean_text(value)


def excerpt(value, max_chars=2500):
    text = strip_html(value)
    if len(text) <= max_chars:
        return text
    shortened = text[:max_chars]
    cut = max(shortened.rfind(". "), shortened.rfind("\n"), shortened.rfind("! "))
    if cut > max_chars * 0.6:
        shortened = shortened[: cut + 1]
    return shortened.rstrip() + "..."


def absolute_url(base_url, href):
    if not href:
        return ""
    return urljoin(base_url, href.strip())


def parse_date(value):
    if not value:
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    text = clean_text(value)
    if not text:
        return None

    iso_value = text[:10] if re.match(r"^\d{4}-\d{2}-\d{2}", text) else text
    parsed = django_parse_date(iso_value)
    if parsed:
        return parsed

    try:
        return parsedate_to_datetime(text).date()
    except (TypeError, ValueError, IndexError):
        pass

    text_without_weekday = re.sub(
        r"^(monday|tuesday|wednesday|thursday|friday|saturday|sunday),?\s+",
        "",
        text,
        flags=re.I,
    )
    text_without_time = re.sub(r"\s+\d{1,2}:\d{2}.*$", "", text_without_weekday).strip()

    for candidate in (text_without_time, text_without_weekday, text):
        for pattern in (
            "%d/%m/%Y",
            "%d-%m-%Y",
            "%d.%m.%Y",
            "%d %B %Y",
            "%d %b %Y",
            "%B %d, %Y",
            "%b %d, %Y",
            "%B %d %Y",
            "%b %d %Y",
            "%Y/%m/%d",
        ):
            try:
                return datetime.strptime(candidate, pattern).date()
            except ValueError:
                continue

    match = re.search(r"(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})", text)
    if match:
        day, month, year = (int(part) for part in match.groups())
        try:
            return date(year, month, day)
        except ValueError:
            return None

    match = re.search(r"(\d{4})-(\d{2})-(\d{2})", text)
    if match:
        try:
            return date(*(int(part) for part in match.groups()))
        except ValueError:
            return None

    return None


class HttpClient:
    def __init__(self, source):
        self.source = source
        self.config = source.config or {}
        self.timeout = int(
            self.config.get(
                "request_timeout",
                getattr(settings, "OPPORTUNITY_REQUEST_TIMEOUT", 25),
            )
        )
        self.retries = int(self.config.get("request_retries", 2))
        self.rate_limit_seconds = float(
            self.config.get(
                "rate_limit_seconds",
                getattr(settings, "OPPORTUNITY_RATE_LIMIT_SECONDS", 1.0),
            )
        )
        self.user_agent = self.config.get(
            "user_agent",
            getattr(
                settings,
                "OPPORTUNITY_USER_AGENT",
                "ImyanyaOpportunityBot/1.0 (+https://imyanya.rw; opportunities@imyanya.rw)",
            ),
        )
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": self.user_agent,
                "Accept": "text/html,application/xhtml+xml,application/json;q=0.9,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.9,fr;q=0.8",
            }
        )
        self._robots = {}
        self._last_request = {}

    def _robots_allowed(self, url):
        if not self.config.get("respect_robots", True):
            return True

        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            return False

        origin = f"{parsed.scheme}://{parsed.netloc}"
        if origin not in self._robots:
            parser = RobotFileParser()
            robots_url = f"{origin}/robots.txt"
            try:
                response = self.session.get(
                    robots_url,
                    timeout=min(self.timeout, 15),
                    headers={"User-Agent": self.user_agent},
                )
                if response.status_code == 200:
                    parser.parse(response.text.splitlines())
                elif response.status_code in (401, 403):
                    parser.disallow_all = True
                else:
                    parser.allow_all = True
            except requests.RequestException:
                parser.allow_all = True
            self._robots[origin] = parser

        return self._robots[origin].can_fetch(self.user_agent, url)

    def _wait_for_host(self, url):
        host = urlparse(url).netloc
        last_request = self._last_request.get(host, 0)
        wait_for = self.rate_limit_seconds - (time.monotonic() - last_request)
        if wait_for > 0:
            time.sleep(wait_for)
        self._last_request[host] = time.monotonic()

    def get(self, url, **kwargs):
        if not self._robots_allowed(url):
            raise RobotsDisallowed(f"robots.txt disallows fetching {url}")

        kwargs.setdefault("timeout", self.timeout)
        kwargs.setdefault("allow_redirects", True)

        last_error = None
        for attempt in range(self.retries + 1):
            self._wait_for_host(url)
            try:
                response = self.session.get(url, **kwargs)
            except requests.RequestException as error:
                last_error = error
                if attempt < self.retries:
                    time.sleep(2**attempt)
                    continue
                raise CollectorError(f"Request failed for {url}: {error}") from error

            if response.status_code == 429 or 500 <= response.status_code < 600:
                if attempt < self.retries:
                    retry_after = response.headers.get("Retry-After", "")
                    try:
                        delay = int(retry_after)
                    except (TypeError, ValueError):
                        delay = 2**attempt
                    response.close()
                    time.sleep(max(delay, 1))
                    continue

            return response

        raise CollectorError(f"Request failed for {url}: {last_error}")

    def get_text(self, url, **kwargs):
        response = self.get(url, **kwargs)
        response.raise_for_status()
        if not response.encoding or response.encoding.lower() == "iso-8859-1":
            response.encoding = response.apparent_encoding or "utf-8"
        return response.text

    def get_json(self, url, **kwargs):
        response = self.get(url, **kwargs)
        response.raise_for_status()
        return response.json()

    def check_url(self, url):
        if not url:
            return "broken", "missing URL"
        try:
            response = self.get(url, stream=True, timeout=min(self.timeout, 15))
            status_code = response.status_code
            response.close()
        except CollectorError as error:
            return "unverified", str(error)

        if status_code < 400:
            return "ok", ""
        if status_code in (401, 403, 405, 429):
            return "blocked", f"HTTP {status_code}"
        if status_code in (404, 410):
            return "broken", f"HTTP {status_code}"
        return "unverified", f"HTTP {status_code}"


class BaseCollector:
    def __init__(self, source):
        self.source = source
        self.config = source.config or {}
        self.http = HttpClient(source)

    def collect(self, known_external_ids=None, max_items=None):
        raise NotImplementedError

    @staticmethod
    def external_id_from_url(url):
        parsed = urlparse(url)
        path = parsed.path.strip("/")
        if path:
            return path
        return url
