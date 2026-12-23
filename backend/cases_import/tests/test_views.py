from django.urls import reverse
from projectroles.tests.base import ProjectPermissionTestBase


class TestIndexView(ProjectPermissionTestBase):
    def test_render(self):
        url = reverse("cases_import:index", kwargs={"project": self.project.sodar_uuid})
        with self.login(self.user_contributor):
            response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
