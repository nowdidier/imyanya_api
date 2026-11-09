from .base import CollectedOpportunity, CollectorError
from .job_in_rwanda import JobInRwandaCollector
from .mifotra import MifotraCollector
from .reliefweb import ReliefWebCollector
from .rss import RssCollector
from .un_rwanda import UnRwandaCollector
from .generic_html import GenericHtmlCollector


COLLECTORS = {
    "job_in_rwanda": JobInRwandaCollector,
    "mifotra": MifotraCollector,
    "un_rwanda": UnRwandaCollector,
    "reliefweb": ReliefWebCollector,
    "rss": RssCollector,
    "generic_html": GenericHtmlCollector,
}


def build_collector(source):
    collector_class = COLLECTORS.get(source.source_type)
    if collector_class is None:
        raise CollectorError(f"Unsupported source type: {source.source_type}")
    return collector_class(source)
