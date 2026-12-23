"""Django command to make the migration history of sodar-core 1.0.6 databases consistent.

From sodar-core 1.3 on, ``knox.0001_initial`` depends on the first ``tokens`` migration
(``KNOX_TOKEN_MODEL = "tokens.SODARAuthToken"``).  sodar-core 1.0.6 had no ``tokens``
migrations, so databases migrated with it have knox migrations recorded but not
``tokens.0001_rename_plugin``, and ``manage.py migrate`` refuses to run.  This command applies
``tokens.0001_rename_plugin`` (rename of the ``tokens`` plugin) and records it.  It does
nothing on databases that do not need it.  Run it before ``manage.py migrate``.
"""

from django.core.management.base import BaseCommand
from django.db import connection, transaction
from django.db.migrations.recorder import MigrationRecorder
from djangoplugins.models import Plugin

KNOX_0001 = ("knox", "0001_initial")
TOKENS_0001 = ("tokens", "0001_rename_plugin")


class Command(BaseCommand):
    help = "Record tokens.0001_rename_plugin on databases migrated with sodar-core 1.0.6"

    def handle(self, *args, **options):
        recorder = MigrationRecorder(connection)
        applied = recorder.applied_migrations()
        if KNOX_0001 not in applied or TOKENS_0001 in applied:
            self.stdout.write("Tokens migration history is consistent, nothing to do.")
            return
        with transaction.atomic():
            Plugin.objects.filter(name="tokens").update(pythonpath="tokens.plugins.SiteAppPlugin")
            recorder.record_applied(*TOKENS_0001)
        self.stdout.write("Applied and recorded tokens.0001_rename_plugin.")
