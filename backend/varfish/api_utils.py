"""Constants and utility code for the VarFish REST API."""

from rest_framework.pagination import PageNumberPagination
from rest_framework.renderers import JSONRenderer
from rest_framework.versioning import AcceptHeaderVersioning

from varfish import __version__ as varfish_version

#: Media type of the VarFish REST API.
VARFISH_API_MEDIA_TYPE = "application/vnd.bihealth.varfish+json"
#: Version of the VarFish REST API when the request does not ask for one: the VarFish release.
VARFISH_API_DEFAULT_VERSION = varfish_version.split("-")[0]
#: Further API versions accepted besides the default version.
VARFISH_API_ALLOWED_VERSIONS = [
    "0.23.9",
]


class VarfishApiRenderer(JSONRenderer):
    media_type = VARFISH_API_MEDIA_TYPE


class VarfishApiVersioning(AcceptHeaderVersioning):
    allowed_versions = VARFISH_API_ALLOWED_VERSIONS
    default_version = VARFISH_API_DEFAULT_VERSION


class StandardResultsSetPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 100
