import re
from wsgiref.handlers import format_date_time

import cattr
from django.shortcuts import reverse
from django.test import RequestFactory, SimpleTestCase
from django.utils import timezone
import requests
from requests_http_signature import HTTPSignatureAuth

from variants.tests.factories import SmallVariantFactory
from variants.tests.helpers import ApiViewTestBase

from ..models import Site
from ..models_api import BeaconAlleleRequest
from ..views_api import _header_canonical, _SignedSiteAuthentication
from .factories import (
    ConsortiumAssignmentFactory,
    ConsortiumWithLocalAndRemoteSiteFactory,
    SiteFactory,
)
from .test_permissions_api import AcceptHeaderMixin


class TestBeaconInfoApiView(AcceptHeaderMixin, ApiViewTestBase):
    def setUp(self):
        super().setUp()
        self.consortium = ConsortiumWithLocalAndRemoteSiteFactory()
        self.local_site = Site.objects.get(role=Site.LOCAL)
        self.remote_site = Site.objects.get(role=Site.REMOTE)
        ConsortiumAssignmentFactory(
            consortium=self.consortium,
            project=self.project,
        )

    def test_get_info(self):
        with self.login(self.superuser):
            extra = self.get_accept_header(None, None)
            response = self.client.get(reverse("beaconsite:beacon-api-info"), **extra)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "id": self.local_site.identifier,
                "name": self.local_site.title,
                "apiVersion": "v1.0.0",
                "organisation": {
                    "id": str(self.local_site.sodar_uuid),
                    "name": self.local_site.title,
                    "description": self.local_site.description,
                },
                "datasets": [
                    {
                        "id": str(self.project.sodar_uuid),
                        "name": self.project.title,
                        "assembly": "GRCh37",
                        "description": str(self.project.description),
                    }
                ],
            },
        )


class TestBeaconQueryApiView(AcceptHeaderMixin, ApiViewTestBase):
    def setUp(self):
        super().setUp()
        self.consortium = ConsortiumWithLocalAndRemoteSiteFactory()
        self.local_site = Site.objects.get(role=Site.LOCAL)
        self.remote_site = Site.objects.get(role=Site.REMOTE)
        ConsortiumAssignmentFactory(
            consortium=self.consortium,
            project=self.project,
        )
        self.small_variant = SmallVariantFactory(case__project=self.project)
        self.beacon_allele_request = BeaconAlleleRequest(
            assemblyId=self.small_variant.release,
            referenceName=self.small_variant.chromosome,
            start=self.small_variant.start,
            referenceBases=self.small_variant.reference,
            alternateBases=self.small_variant.alternative,
        )

    def test_query(self):
        url = reverse("beaconsite:beacon-api-query")
        url += "?" + "&".join(
            "%s=%s" % (k, v) for k, v in cattr.unstructure(self.beacon_allele_request).items()
        )

        with self.login(self.superuser):
            extra = self.get_accept_header(None, None)
            response = self.client.get(url, **extra)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "alleleRequest": cattr.unstructure(self.beacon_allele_request),
                "apiVersion": "v1.0.0",
                "beaconId": self.local_site.identifier,
                "datasetAlleleResponse": None,
                "error": None,
                "exists": False,
            },
        )


class TestSignedSiteAuthentication(SimpleTestCase):
    """Signature verification of requests as signed by ``BeaconInfoAjaxView``/``BeaconQueryAjaxView``."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.remote_site = SiteFactory.build(role=Site.REMOTE)
        cls.other_site = SiteFactory.build(role=Site.REMOTE)

    def _signed_request(self, *, key, algorithm, user="jdoe", headers=("date", "x-beacon-user")):
        prepared = requests.Request(
            "GET",
            "https://beacon.example.com/beaconsite/endpoint/",
            headers={"X-Beacon-User": user, "Date": format_date_time(timezone.now().timestamp())},
        ).prepare()
        HTTPSignatureAuth(
            key=key.encode("utf-8"),
            key_id=self.remote_site.identifier,
            algorithm=algorithm,
            headers=list(headers),
        )(prepared)
        return RequestFactory().get(
            "/beaconsite/endpoint/",
            **{_header_canonical(k): v for k, v in prepared.headers.items()},
        )

    def _is_valid(self, request):
        return _SignedSiteAuthentication().is_signature_valid(self.remote_site, request)

    def test_rsa_sha256_valid(self):
        request = self._signed_request(key=self.remote_site.private_key, algorithm="rsa-sha256")
        self.assertTrue(self._is_valid(request))

    def test_rsa_sha512_valid(self):
        request = self._signed_request(key=self.remote_site.private_key, algorithm="rsa-sha512")
        self.assertTrue(self._is_valid(request))

    def test_tampered_header_invalid(self):
        request = self._signed_request(key=self.remote_site.private_key, algorithm="rsa-sha256")
        request.META[_header_canonical("X-Beacon-User")] = "mallory"
        self.assertFalse(self._is_valid(request))

    def test_other_key_invalid(self):
        request = self._signed_request(key=self.other_site.private_key, algorithm="rsa-sha256")
        self.assertFalse(self._is_valid(request))

    def test_hmac_with_public_key_invalid(self):
        request = self._signed_request(key=self.remote_site.public_key, algorithm="hmac-sha256")
        self.assertFalse(self._is_valid(request))

    def test_missing_signature_parameter_invalid(self):
        request = self._signed_request(key=self.remote_site.private_key, algorithm="rsa-sha256")
        authorization = _header_canonical("Authorization")
        request.META[authorization] = re.sub(
            r',?signature="[^"]*"', "", request.META[authorization]
        )
        self.assertFalse(self._is_valid(request))

    def test_signed_request_target_invalid(self):
        request = self._signed_request(
            key=self.remote_site.private_key,
            algorithm="rsa-sha256",
            headers=("(request-target)", "date", "x-beacon-user"),
        )
        self.assertFalse(self._is_valid(request))
