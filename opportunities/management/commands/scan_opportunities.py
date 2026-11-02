from django.core.management.base import BaseCommand, CommandError

from opportunities.models import OpportunitySource, ScanRun
from opportunities.pipeline import expire_overdue_opportunities, scan_source


class Command(BaseCommand):
    help = "Scan enabled opportunity sources and publish verified opportunities."

    def add_arguments(self, parser):
        parser.add_argument(
            "--source",
            action="append",
            dest="sources",
            help="Source slug to scan. Can be repeated. Defaults to all enabled sources.",
        )
        parser.add_argument(
            "--max-items",
            type=int,
            default=None,
            help="Maximum number of new items to collect from each source.",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Validate collected items without saving opportunities or publishing.",
        )
        parser.add_argument(
            "--skip-expire",
            action="store_true",
            help="Do not mark overdue opportunities as expired.",
        )

    def handle(self, *args, **options):
        if not options["skip_expire"]:
            expired = expire_overdue_opportunities()
            self.stdout.write(f"Marked {expired} overdue opportunities as expired.")

        queryset = OpportunitySource.objects.all()
        if options["sources"]:
            queryset = queryset.filter(slug__in=options["sources"])
        else:
            queryset = queryset.filter(is_enabled=True)

        sources = list(queryset)
        if not sources:
            raise CommandError("No matching opportunity sources found.")

        for source in sources:
            self.stdout.write(f"Scanning {source.name}...")
            run = scan_source(
                source,
                trigger=ScanRun.Trigger.MANUAL,
                max_items=options["max_items"],
                dry_run=options["dry_run"],
            )
            self.stdout.write(
                self.style.SUCCESS(
                    f"  {run.status}: discovered={run.discovered_count}, "
                    f"created={run.created_count}, published={run.published_count}, "
                    f"duplicates={run.duplicate_count}, rejected={run.rejected_count}, "
                    f"errors={run.error_count}"
                )
            )
            if run.message:
                self.stdout.write(f"  {run.message}")
