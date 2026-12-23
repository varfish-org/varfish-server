from django.urls import reverse
from test_plus.test import TestCase

from ..admin import MyUserCreationForm


class TestMyUserCreationForm(TestCase):
    def setUp(self):
        self.superuser = self.make_user("notalamode", "notalamodespassword")

    def test_clean_username_success(self):
        # Instantiate the form with a new username
        form = MyUserCreationForm(
            {
                "username": "alamode",
                "password1": "7jefB#f@Cc7YJB]2v",
                "password2": "7jefB#f@Cc7YJB]2v",
            }
        )
        # Run is_valid() to trigger the validation
        valid = form.is_valid()
        self.assertTrue(valid)

        # Run the actual clean_username method
        username = form.clean_username()
        self.assertEqual("alamode", username)

    def test_clean_username_false(self):
        # Instantiate the form with the same username as self.superuser
        form = MyUserCreationForm(
            {
                "username": self.superuser.username,
                "password1": "notalamodespassword",
                "password2": "notalamodespassword",
            }
        )
        # Run is_valid() to trigger the validation, which is going to fail
        # because the username is already taken
        valid = form.is_valid()
        self.assertFalse(valid)

        # The form.errors dict should contain a single error called 'username'
        self.assertTrue(len(form.errors) == 1)
        self.assertTrue("username" in form.errors)


class TestMyUserAdmin(TestCase):
    def test_change_page_shows_sodar_user_fields(self):
        superuser = self.make_user("superuser")
        superuser.is_superuser = superuser.is_staff = True
        superuser.save()
        self.client.force_login(superuser)
        response = self.client.get(reverse("admin:users_user_change", args=[superuser.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertIn("enable_update", response.context["adminform"].form.fields)
