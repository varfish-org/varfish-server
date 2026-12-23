"""Tests for the ``initdev`` management command."""

from io import StringIO

from test_plus.test import TestCase

from varfish.users.management.commands.initdev import Command


class TestCreateProject(TestCase):
    def setUp(self):
        self.owner = self.make_user("owner")
        self.command = Command(stdout=StringIO(), stderr=StringIO())
        self.category = self.command._create_project(
            title="Category", owner=self.owner, project_type="CATEGORY"
        )

    def test_second_run_leaves_configured_settings_alone(self):
        self.command._create_project(title="Project", owner=self.owner, parent=self.category)
        self.command.stderr = StringIO()

        self.command._create_project(title="Project", owner=self.owner, parent=self.category)

        self.assertNotIn("Set project setting", self.command.stderr.getvalue())
