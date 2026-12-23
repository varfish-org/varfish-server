"""Tests for the login/logout views and error pages of the site."""

from django.urls import reverse
from test_plus.test import TestCase


class TestLogoutView(TestCase):
    """Logout only happens on ``POST`` (Django 5 ``LogoutView``)."""

    def setUp(self):
        self.user = self.make_user("user")
        self.client.force_login(self.user)

    def test_post_logs_out_and_redirects_to_login(self):
        response = self.client.post(reverse("logout"))
        self.assertRedirects(response, reverse("login"), fetch_redirect_response=False)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_get_does_not_log_out(self):
        self.client.get(reverse("logout"))
        self.assertEqual(self.client.session["_auth_user_id"], str(self.user.pk))


class TestErrorPages(TestCase):
    def test_unknown_url_logged_in_returns_404(self):
        self.client.force_login(self.make_user("user"))
        response = self.client.get("/this/url/does/not/exist/")
        self.assertEqual(response.status_code, 404)
