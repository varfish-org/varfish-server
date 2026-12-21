from projectroles.tests.test_permissions_api import ProjectAPIPermissionTestBase

from varfish.api_utils import VARFISH_API_DEFAULT_VERSION, VARFISH_API_MEDIA_TYPE


class VarfishApiPermissionTestBase(ProjectAPIPermissionTestBase):
    """Base class for tests of VarFish API views; requests accept the VarFish media type."""

    media_type = VARFISH_API_MEDIA_TYPE
    api_version = VARFISH_API_DEFAULT_VERSION
