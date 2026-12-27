"""Prints PASS/FAIL for what email sign-up and sign-in need. Never prints secrets."""
from django.conf import settings
from django.core.mail import get_connection
from django.core.management.base import BaseCommand
from django.db import connection
from django.db.migrations.executor import MigrationExecutor


class Command(BaseCommand):
    help = "Check the live configuration for email sign-up and sign-in"

    def handle(self, *args, **options):
        def check(name, test):
            try:
                ok, note = test()
            except Exception as ex:
                ok, note = False, f"{type(ex).__name__}: {str(ex)[:200]}"
            self.stdout.write(f"AUTHCHECK {'PASS' if ok else 'FAIL'} {name}: {note}")

        def migrations():
            executor = MigrationExecutor(connection)
            pending = executor.migration_plan(executor.loader.graph.leaf_nodes())
            return not pending, f"{len(pending)} pending"

        def oauth_app():
            from oauth2_provider.models import Application
            ids = [a.client_id[:6] + "..." for a in
                   Application.objects.filter(authorization_grant_type="password")]
            return bool(ids), f"password-grant client IDs: {ids or 'NONE'}"

        def smtp():
            mail = get_connection()
            mail.open()
            mail.close()
            return True, f"logged in to {settings.EMAIL_HOST}:{settings.EMAIL_PORT}"

        check("migrations", migrations)
        check("oauth application", oauth_app)
        check("email", smtp)
        self.stdout.write(f"AUTHCHECK INFO allowed hosts: {settings.ALLOWED_HOSTS}")
