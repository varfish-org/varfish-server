from django.test import RequestFactory
from test_plus import TestCase

from varfish.tests.helpers import VarfishApiPermissionTestBase
from variants.tests.factories import ProjectFactory

#: A known invalid MIME type.
VARFISH_INVALID_MIMETYPE = "application/vnd.bihealth.invalid+json"
#: A known invalid version.
VARFISH_INVALID_VERSION = "0.0.0"


class ViewTestBase(TestCase):
    def setUp(self):
        super().setUp()
        self.superuser = self.make_user("superuser")
        self.superuser.is_superuser = True
        self.superuser.is_staff = True
        self.superuser.save()

        self.project = ProjectFactory()


class ViewTestBaseMixin:
    def setUp(self):
        super().setUp()
        self.request_factory = RequestFactory()


class ApiViewTestBase(ViewTestBaseMixin, VarfishApiPermissionTestBase):
    """Base class for API view testing (and file export)"""

    def setUp(self):
        super().setUp()

        self.knox_token = self.get_token(self.superuser)
