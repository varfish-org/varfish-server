"""Tests for the tasks module.

We do glass-box-tests here and mock out the called functions only.  The functionality itself must then be tested
separately but that's fine.
"""

from unittest.mock import Mock, patch

from bgjobs.models import BackgroundJob
from projectroles.models import Project
from test_plus.test import TestCase

from variants.tests.factories import CaseWithVariantSetFactory

from .. import tasks
from ..models import ExportFileBgJob


class ExportFileTaskTest(TestCase):
    def setUp(self):
        self.superuser = self.make_user("superuser")
        case, variant_set, _ = CaseWithVariantSetFactory.get("small")
        self.bg_job = BackgroundJob.objects.create(
            name="job name",
            project=Project.objects.first(),
            job_type="variants.export_file_bg_job",
            user=self.superuser,
        )
        self.export_job = ExportFileBgJob.objects.create(
            project=self.bg_job.project,
            bg_job=self.bg_job,
            case=case,
            query_args={"some": "args"},
            file_type="xlsx",
        )

    @patch("variants.file_export.export_case")
    def test_correct_function_call(self, mock_export_case):
        tasks.export_file_task(self.export_job.pk)
        mock_export_case.assert_called_once_with(self.export_job)


class ClearExpiredExportedFilesTest(TestCase):
    @patch("variants.file_export.clear_expired_exported_files")
    def test_calls_correct_function(self, mock_clear_expired_exported_files):
        tasks.clear_expired_exported_files()
        mock_clear_expired_exported_files.assert_called_once_with()


class ClearInactiveVariantSetsTest(TestCase):
    @patch("variants.models.cleanup_variant_sets")
    def test_calls_correct_function(self, mock_clear_inactive_variant_sets):
        tasks.clear_inactive_variant_sets()
        mock_clear_inactive_variant_sets.assert_called_once_with()


class RefreshVariantsSmallVariantSummaryTest(TestCase):
    @patch("variants.models.refresh_variants_smallvariantsummary")
    def test_calls_correct_function(self, mock_refresh_variants_smallvariantsummary):
        tasks.refresh_variants_smallvariantsummary()
        mock_refresh_variants_smallvariantsummary.assert_called_once_with()


class SetupPeriodicTasksTest(TestCase):
    def test_calls_correct_function(self):
        sender = Mock()
        tasks.setup_periodic_tasks(sender)
        self.assertEqual(
            [c.kwargs["sig"].task for c in sender.add_periodic_task.call_args_list],
            [
                "variants.tasks.clear_expired_exported_files",
                "variants.tasks.clear_inactive_variant_sets",
                "variants.tasks.refresh_variants_smallvariantsummary",
            ],
        )
