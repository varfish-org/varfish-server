from django.test import SimpleTestCase
from rest_framework.response import Response
from rest_framework.test import APIRequestFactory
from rest_framework.views import APIView

from varfish import __version__ as varfish_version
from varfish.api_utils import (
    VARFISH_API_DEFAULT_VERSION,
    VARFISH_API_MEDIA_TYPE,
    VarfishApiRenderer,
    VarfishApiVersioning,
)


class _VersionView(APIView):
    """Minimal view that returns the API version DRF determined for the request."""

    authentication_classes = []
    permission_classes = []
    renderer_classes = [VarfishApiRenderer]
    versioning_class = VarfishApiVersioning

    def get(self, request):
        return Response({"version": request.version})


class TestVarfishApiRendererAndVersioning(SimpleTestCase):
    def _get(self, accept):
        response = _VersionView.as_view()(APIRequestFactory().get("/", HTTP_ACCEPT=accept))
        response.render()
        return response

    def test_media_type(self):
        self.assertEqual(VARFISH_API_MEDIA_TYPE, "application/vnd.bihealth.varfish+json")
        response = self._get(VARFISH_API_MEDIA_TYPE)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response["Content-Type"].startswith(VARFISH_API_MEDIA_TYPE))

    def test_other_media_type_rejected(self):
        self.assertEqual(self._get("application/vnd.bihealth.sodar-core+json").status_code, 406)

    def test_default_version_is_varfish_release(self):
        self.assertEqual(VARFISH_API_DEFAULT_VERSION, varfish_version.split("-")[0])

    def test_without_version_uses_default(self):
        response = self._get(VARFISH_API_MEDIA_TYPE)
        self.assertEqual(response.data, {"version": VARFISH_API_DEFAULT_VERSION})

    def test_default_version_accepted(self):
        response = self._get(f"{VARFISH_API_MEDIA_TYPE}; version={VARFISH_API_DEFAULT_VERSION}")
        self.assertEqual(response.data, {"version": VARFISH_API_DEFAULT_VERSION})

    def test_version_0_23_9_accepted(self):
        response = self._get(f"{VARFISH_API_MEDIA_TYPE}; version=0.23.9")
        self.assertEqual(response.data, {"version": "0.23.9"})

    def test_other_version_rejected(self):
        self.assertEqual(self._get(f"{VARFISH_API_MEDIA_TYPE}; version=0.0.1").status_code, 406)
