"""Tests for the maintenance management commands."""

from io import StringIO

from django.core.management import call_command
from django.db import connection
from django.db.migrations.recorder import MigrationRecorder
from django.test import TestCase
from djangoplugins.models import Plugin

TOKENS_0001 = ("tokens", "0001_rename_plugin")


class TestRepairTokensMigrationHistory(TestCase):
    """Databases migrated on sodar-core 1.0.6 have knox migrations but no ``tokens`` ones."""

    def setUp(self):
        self.recorder = MigrationRecorder(connection)
        self.plugin = Plugin.objects.get(name="tokens")

    def _run(self):
        out = StringIO()
        call_command("repair_tokens_migration_history", stdout=out)
        return out.getvalue()

    def test_repairs_database_migrated_on_sodar_core_1_0_6(self):
        self.recorder.record_unapplied(*TOKENS_0001)
        self.plugin.pythonpath = "tokens.plugins.ProjectAppPlugin"
        self.plugin.save()

        self._run()

        self.assertIn(TOKENS_0001, self.recorder.applied_migrations())
        self.plugin.refresh_from_db()
        self.assertEqual(self.plugin.pythonpath, "tokens.plugins.SiteAppPlugin")

    def test_leaves_consistent_database_unchanged(self):
        applied_before = self.recorder.applied_migrations()[TOKENS_0001].applied
        self.plugin.pythonpath = "unchanged"
        self.plugin.save()

        self._run()

        self.assertEqual(self.recorder.applied_migrations()[TOKENS_0001].applied, applied_before)
        self.plugin.refresh_from_db()
        self.assertEqual(self.plugin.pythonpath, "unchanged")
