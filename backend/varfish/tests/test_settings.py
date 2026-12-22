"""Tests for the Django settings modules in ``config.settings``."""

import json
import os
import pathlib
import subprocess
import sys

from django.test import SimpleTestCase

#: The ``backend`` directory, from which settings modules are importable.
BACKEND_DIR = pathlib.Path(__file__).resolve().parents[2]

#: Loads a settings module with Django deprecation warnings turned into errors and prints
#: the configured storage backends as JSON.
STORAGES_SCRIPT = """
import json
import warnings

from django.utils.deprecation import RemovedInDjango51Warning

warnings.simplefilter("error", RemovedInDjango51Warning)

from django.conf import settings

print(json.dumps({alias: conf["BACKEND"] for alias, conf in settings.STORAGES.items()}))
"""


def configured_storage_backends(settings_module: str, **env: str) -> dict[str, str]:
    """Return the storage backend per alias as configured by ``settings_module``.

    The settings are loaded in a fresh interpreter, as they are evaluated from the
    environment at import time.
    """
    result = subprocess.run(
        [sys.executable, "-c", STORAGES_SCRIPT],
        cwd=BACKEND_DIR,
        env={**os.environ, "DJANGO_SETTINGS_MODULE": settings_module, **env},
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    # The settings themselves print to stdout, the backends are on the last line.
    return json.loads(result.stdout.splitlines()[-1])


class TestStoragesSetting(SimpleTestCase):
    """The storage backends are configured through ``STORAGES`` and not through the
    ``DEFAULT_FILE_STORAGE``/``STATICFILES_STORAGE`` settings removed in Django 5.1."""

    production_env = {"DJANGO_SECRET_KEY": "x" * 50}
    no_s3_env = {"VARFISH_USE_S3": "0"}
    s3_env = {
        "VARFISH_USE_S3": "1",
        "AWS_ACCESS_KEY_ID": "access-key",
        "AWS_SECRET_ACCESS_KEY": "secret-key",
        "AWS_STORAGE_BUCKET_NAME": "bucket",
    }

    def test_local(self):
        self.assertEqual(
            configured_storage_backends("config.settings.local", **self.no_s3_env),
            {
                "default": "django.core.files.storage.FileSystemStorage",
                "staticfiles": "django.contrib.staticfiles.storage.StaticFilesStorage",
            },
        )

    def test_local_s3(self):
        self.assertEqual(
            configured_storage_backends("config.settings.local", **self.s3_env),
            {
                "default": "storages.backends.s3boto3.S3Boto3Storage",
                "staticfiles": "django.contrib.staticfiles.storage.StaticFilesStorage",
            },
        )

    def test_production(self):
        self.assertEqual(
            configured_storage_backends(
                "config.settings.production", **self.production_env, **self.no_s3_env
            ),
            {
                "default": "django.core.files.storage.FileSystemStorage",
                "staticfiles": "whitenoise.storage.CompressedManifestStaticFilesStorage",
            },
        )

    def test_production_s3(self):
        self.assertEqual(
            configured_storage_backends(
                "config.settings.production", **self.production_env, **self.s3_env
            ),
            {
                "default": "storages.backends.s3boto3.S3Boto3Storage",
                "staticfiles": "whitenoise.storage.CompressedManifestStaticFilesStorage",
            },
        )
