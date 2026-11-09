import json
import zlib
from datetime import date
from unittest.mock import patch

from django.test import SimpleTestCase, override_settings

from opportunities.collectors.base import (
    CollectedOpportunity,
    CollectorError,
    absolute_url,
    clean_text,
    excerpt,
    parse_date,
    strip_html,
)
from opportunities.collectors.job_in_rwanda import (
    JobInRwandaCollector,
    kind_from_category,
    parse_detail_page,
    parse_listing_page,
)
from opportunities.collectors.mifotra import (
    MifotraCollector,
    decode_payload,
    kind_from_employee_group,
    with_query,
)
from opportunities.collectors.reliefweb import ReliefWebCollector
from opportunities.collectors.rss import find_deadline, parse_feed
from opportunities.collectors.un_rwanda import parse_jobs_page
from opportunities.collectors.generic_html import parse_listing_page as parse_generic_listing_page
from opportunities.models import OpportunitySource


class FakeResponse:
    def __init__(self, content=b"", status_code=200, payload=None):
        self.content = content
        self.status_code = status_code
        self._payload = payload

    def raise_for_status(self):
        if self.status_code >= 400:
            raise AssertionError(f"HTTP {self.status_code}")

    def json(self):
        return self._payload


def make_source(source_type, config=None):
    return OpportunitySource(
        name="Test source",
        slug="test-source",
        source_type=source_type,
        config=config or {},
    )


class TextHelperTests(SimpleTestCase):
    def test_clean_text_unescapes_and_normalizes_whitespace(self):
        self.assertEqual(
            clean_text("  A&amp;B\u00a0  test\n\n\nnext  "),
            "A&B test\n\nnext",
        )

    def test_strip_html_removes_tags_and_scripts(self):
        value = "<p>Hello<br>world</p><script>bad()</script>"
        self.assertEqual(strip_html(value), "Hello\nworld")

    def test_excerpt_shortens_long_text(self):
        value = "word " * 1000
        result = excerpt(value, max_chars=50)
        self.assertLessEqual(len(result), 53)
        self.assertTrue(result.endswith("..."))

    def test_absolute_url(self):
        self.assertEqual(
            absolute_url("https://example.com/jobs", "/job/1"),
            "https://example.com/job/1",
        )
        self.assertEqual(absolute_url("https://example.com", ""), "")

    def test_parse_date_accepts_common_formats(self):
        self.assertEqual(parse_date("2026-12-31"), date(2026, 12, 31))
        self.assertEqual(parse_date("31/12/2026"), date(2026, 12, 31))
        self.assertEqual(parse_date("31 December 2026"), date(2026, 12, 31))
        self.assertIsNone(parse_date("not a date"))


class JobInRwandaParserTests(SimpleTestCase):
    LISTING_HTML = """
    <article class="node--type-job" data-history-node-id="123">
        <h5 class="card-title">
            <a href="/job/programme-officer">
                <span class="field--name-title">Programme Officer</span>
            </a>
        </h5>
        <p class="card-text">
            <a href="/employer/example-org">Example Org</a> |
            Kigali |
            Deadline 31/12/2026 |
            Job
        </p>
        <time datetime="2026-12-31"></time>
        <span class="badge">Job</span>
    </article>
    """

    DETAIL_HTML = """
    <div class="field--name-field-job-full-description">
        <p>Lead the programme and coordinate with partners across Rwanda.</p>
    </div>
    <div id="block-jobsummaryblock">
        <ul>
            <li><b>Deadline:</b> 31/12/2026</li>
            <li><b>Location:</b> Kigali</li>
            <li><b>Number of positions:</b> 2</li>
            <li><b>Education level:</b> Bachelor</li>
        </ul>
    </div>
    <div class="job-apply-btn"><a href="/apply/123">Apply now</a></div>
    """

    def test_parse_listing_page(self):
        items = parse_listing_page(self.LISTING_HTML, "https://www.jobinrwanda.com")
        self.assertEqual(len(items), 1)
        item = items[0]
        self.assertEqual(item["external_id"], "123")
        self.assertEqual(item["title"], "Programme Officer")
        self.assertEqual(item["organization"], "Example Org")
        self.assertEqual(item["source_url"], "https://www.jobinrwanda.com/job/programme-officer")
        self.assertEqual(item["location"], "Kigali")
        self.assertEqual(item["deadline"], date(2026, 12, 31))
        self.assertEqual(item["kind"], "job")

    def test_parse_detail_page(self):
        detail = parse_detail_page(self.DETAIL_HTML, "https://www.jobinrwanda.com")
        self.assertIn("Lead the programme", detail["description"])
        self.assertEqual(detail["quantity"], 2)
        self.assertEqual(detail["deadline"], date(2026, 12, 31))
        self.assertEqual(detail["location"], "Kigali")
        self.assertIn("Education Level: Bachelor", detail["requirements"])
        self.assertEqual(
            detail["apply_url"],
            "https://www.jobinrwanda.com/apply/123",
        )

    def test_kind_from_category(self):
        self.assertEqual(kind_from_category("Tender"), "tender")
        self.assertEqual(kind_from_category("Internship"), "internship")
        self.assertEqual(kind_from_category("Job"), "job")

    @patch("opportunities.collectors.base.HttpClient.get")
    def test_collector_returns_items_without_detail_fetch(self, mock_get):
        mock_get.return_value = FakeResponse(content=self.LISTING_HTML.encode())
        source = make_source(
            OpportunitySource.SourceType.JOB_IN_RWANDA,
            {
                "listing_urls": ["https://www.jobinrwanda.com/jobs/all"],
                "fetch_details": False,
                "max_items_per_scan": 5,
            },
        )
        items = JobInRwandaCollector(source).collect()
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0].title, "Programme Officer")
        self.assertEqual(items[0].kind, "job")
        self.assertEqual(items[0].apply_url, items[0].source_url)


class MifotraTests(SimpleTestCase):
    ADVERTISEMENTS = [
        {
            "id": 10,
            "requisitionId": 99,
            "positionName": "ICT Officer",
            "entityName": "Ministry of ICT",
            "entityAcronym": "MINICT",
            "employeeGroupName": "Regular",
            "numberOfPosts": 3,
            "reason": "Recruitment for the digital programme.",
            "jobDescriptions": "Support government digital services.",
            "openingDate": "2026-01-01",
            "closingDate": "2026-12-31",
            "dutyStation": "Kigali",
        }
    ]

    def test_decode_payload_from_zlib_map(self):
        compressed = zlib.compress(json.dumps(self.ADVERTISEMENTS).encode("utf-8"))
        payload = {"_data_": {str(index): value for index, value in enumerate(compressed)}}
        self.assertEqual(decode_payload(payload), self.ADVERTISEMENTS)

    def test_decode_payload_from_plain_bytes(self):
        compressed = zlib.compress(json.dumps(self.ADVERTISEMENTS).encode("utf-8"))
        self.assertEqual(decode_payload(compressed), self.ADVERTISEMENTS)

    def test_with_query(self):
        self.assertEqual(
            with_query("https://example.com/jobs", advertisementId="10"),
            "https://example.com/jobs?advertisementId=10",
        )

    def test_kind_from_employee_group(self):
        self.assertEqual(kind_from_employee_group("Internship"), "internship")
        self.assertEqual(kind_from_employee_group("Regular"), "job")

    @patch.object(MifotraCollector, "_get_payload")
    def test_collector_maps_advertisement_and_requirements(self, mock_payload):
        mock_payload.side_effect = [
            self.ADVERTISEMENTS,
            [{"qualificationName": "Bachelor's degree in ICT"}],
            [{"competency": {"name": "Digital service delivery"}}],
        ]
        source = make_source(
            OpportunitySource.SourceType.MIFOTRA,
            {
                "api_url": "https://example.com/open-advertisements",
                "portal_url": "https://example.com/advertisements",
                "fetch_requirements": True,
                "max_items_per_scan": 5,
            },
        )
        items = MifotraCollector(source).collect()
        self.assertEqual(len(items), 1)
        item = items[0]
        self.assertEqual(item.title, "ICT Officer")
        self.assertEqual(item.organization, "Ministry of ICT (MINICT)")
        self.assertEqual(item.quantity, 3)
        self.assertEqual(item.deadline, date(2026, 12, 31))
        self.assertIn("advertisementId=10", item.source_url)
        self.assertIn("Bachelor's degree in ICT", item.requirements)
        self.assertIn("Digital service delivery", item.requirements)


class UnRwandaParserTests(SimpleTestCase):
    HTML = """
    <article class="node--type-job-vacancy">
        <div class="text-2xl">
            <a href="/en/jobs/123" title="Programme Officer">Programme Officer</a>
        </div>
        <div class="text-un-gray-dark text-lg">UNDP Rwanda</div>
        <p>Published 1 January 2026</p>
        <p>Closing date 31 December 2026</p>
    </article>
    """

    def test_parse_jobs_page(self):
        items = parse_jobs_page(self.HTML, "https://rwanda.un.org/en/jobs")
        self.assertEqual(len(items), 1)
        item = items[0]
        self.assertEqual(item.title, "Programme Officer")
        self.assertEqual(item.organization, "UNDP Rwanda")
        self.assertEqual(item.posted_at, date(2026, 1, 1))
        self.assertEqual(item.deadline, date(2026, 12, 31))
        self.assertEqual(item.source_url, "https://rwanda.un.org/en/jobs/123")


class ReliefWebTests(SimpleTestCase):
    @override_settings(RELIEFWEB_APPNAME="")
    def test_requires_appname(self):
        source = make_source(OpportunitySource.SourceType.RELIEFWEB, {})
        with self.assertRaises(CollectorError):
            ReliefWebCollector(source).collect()

    @override_settings(RELIEFWEB_APPNAME="test-app")
    @patch("opportunities.collectors.base.HttpClient.get")
    def test_maps_api_response(self, mock_get):
        mock_get.return_value = FakeResponse(
            payload={
                "data": [
                    {
                        "id": "rw-1",
                        "fields": {
                            "title": "Shelter Officer",
                            "url": "https://reliefweb.int/job/1",
                            "body": "Coordinate shelter programmes in Rwanda.",
                            "source": [{"name": "Example NGO"}],
                            "country": [{"name": "Rwanda"}],
                            "date": {"closing": "2026-12-31", "created": "2026-01-01"},
                        },
                    }
                ]
            }
        )
        source = make_source(OpportunitySource.SourceType.RELIEFWEB, {"endpoint": "jobs"})
        items = ReliefWebCollector(source).collect()
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0].title, "Shelter Officer")
        self.assertEqual(items[0].organization, "Example NGO")
        self.assertEqual(items[0].deadline, date(2026, 12, 31))


class RssTests(SimpleTestCase):
    RSS = """<?xml version="1.0"?>
    <rss version="2.0"><channel>
        <item>
            <title>Finance Intern</title>
            <link>https://example.com/finance-intern</link>
            <description>Apply before 31 December 2026.</description>
            <guid>finance-intern</guid>
            <pubDate>Mon, 01 Jan 2026 00:00:00 GMT</pubDate>
        </item>
    </channel></rss>
    """

    ATOM = """<?xml version="1.0" encoding="utf-8"?>
    <feed xmlns="http://www.w3.org/2005/Atom">
        <entry>
            <title>Data Fellowship</title>
            <link href="https://example.com/fellowship"/>
            <summary>Deadline: 2026-12-31</summary>
            <id>fellowship-1</id>
            <published>2026-01-01T00:00:00Z</published>
        </entry>
    </feed>
    """

    def test_parse_rss(self):
        records = parse_feed(self.RSS)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["title"], "Finance Intern")
        self.assertEqual(find_deadline(records[0]["description"]), date(2026, 12, 31))

    def test_parse_atom(self):
        records = parse_feed(self.ATOM)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["title"], "Data Fellowship")
        self.assertEqual(records[0]["link"], "https://example.com/fellowship")

    def test_invalid_feed_raises(self):
        with self.assertRaises(CollectorError):
            parse_feed("<not-a-feed>")


class GenericHtmlCollectorTests(SimpleTestCase):
    HTML = """
    <article class="vacancy" data-id="programme-1">
      <a class="title" href="/jobs/programme-officer">Programme Officer</a>
      <span class="organization">Example NGO</span>
      <span class="location">Kigali</span>
      <time class="deadline" datetime="2026-12-31">31 December 2026</time>
      <p class="summary">Coordinate programme delivery with local partners.</p>
      <a class="apply" href="https://careers.example.org/apply/1">Apply</a>
    </article>
    """

    def test_parses_configured_card_fields(self):
        items = parse_generic_listing_page(
            self.HTML,
            "https://example.org/jobs",
            {
                "card_selector": "article.vacancy",
                "fields": {
                    "external_id": {"attribute": "data-id"},
                    "title": "a.title",
                    "source_url": {"selector": "a.title", "attribute": "href"},
                    "apply_url": {"selector": "a.apply", "attribute": "href"},
                    "organization": ".organization",
                    "location": ".location",
                    "deadline": {"selector": "time.deadline", "attribute": "datetime"},
                    "description": ".summary",
                },
            },
        )
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["external_id"], "programme-1")
        self.assertEqual(items[0]["source_url"], "https://example.org/jobs/programme-officer")
        self.assertEqual(items[0]["apply_url"], "https://careers.example.org/apply/1")
        self.assertEqual(items[0]["deadline"], date(2026, 12, 31))


class CollectedOpportunityTests(SimpleTestCase):
    def test_defaults(self):
        item = CollectedOpportunity(
            external_id="1",
            title="Title",
            organization="Org",
            source_url="https://example.com/1",
            apply_url="https://example.com/1",
            description="Description",
        )
        self.assertEqual(item.kind, "job")
        self.assertEqual(item.quantity, 1)
        self.assertEqual(item.raw, {})
