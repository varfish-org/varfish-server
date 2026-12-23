"""Tests for the executors in ``seqvars.models.executors``."""

import pathlib
import tempfile

from django.conf import settings
from test_plus.test import TestCase

from cases_files.tests.factories import PedigreeInternalFileFactory
from seqvars.models.base import SeqvarsInhouseDbBuildBackgroundJob
from seqvars.models.executors import InhouseDbBuildBackgroundJobExecutor
from variants.tests.factories import CaseFactory


class TestInhouseDbBuildBackgroundJobExecutor(TestCase):
    def setUp(self):
        self.make_user(settings.PROJECTROLES_ADMIN_OWNER)
        job = SeqvarsInhouseDbBuildBackgroundJob.objects.create_full()
        self.executor = InhouseDbBuildBackgroundJobExecutor(job.pk)

    def test_prepare_paths_lists_ingested_vcf_of_v2_cases(self):
        case = CaseFactory(case_version=2)
        seqvars_file = PedigreeInternalFileFactory(
            case=case,
            designation="variant_calls/seqvars/ingested-vcf",
            genomebuild="grch38",
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = pathlib.Path(tmpdir)
            count = self.executor.prepare_paths_for_genome_release(
                genome_release="grch38", output_path=output_path
            )
            paths = (output_path / "paths.txt").read_text()

        self.assertEqual(count, 1)
        bucket = settings.VARFISH_CASE_IMPORT_INTERNAL_STORAGE.bucket
        self.assertEqual(paths, f"{bucket}/{seqvars_file.path}\n")
