"""Tests for the plugins of the ``svs`` app."""

import uuid

from django.test import TestCase
from projectroles.plugins import PluginObjectLink

from svs.plugins import ProjectAppPlugin
from svs.tests.factories import StructuralVariantCommentFactory, StructuralVariantFlagsFactory
from variants.tests.factories import CaseFactory


class TestProjectAppPluginGetObjectLink(TestCase):
    """Tests for ``ProjectAppPlugin.get_object_link()``."""

    def setUp(self):
        self.plugin = ProjectAppPlugin()

    def assertObjectLink(self, link, url, name):
        self.assertIsInstance(link, PluginObjectLink)
        self.assertEqual(link.url, url)
        self.assertEqual(link.name, name)
        self.assertFalse(link.blank)

    def test_structural_variant_comment(self):
        comment = StructuralVariantCommentFactory()
        self.assertObjectLink(
            self.plugin.get_object_link("StructuralVariantComment", comment.sodar_uuid),
            comment.get_absolute_url(),
            comment.shortened_text(),
        )

    def test_structural_variant_flags(self):
        flags = StructuralVariantFlagsFactory()
        self.assertObjectLink(
            self.plugin.get_object_link("StructuralVariantFlags", flags.sodar_uuid),
            flags.get_absolute_url(),
            flags.human_readable(),
        )

    def test_case(self):
        case = CaseFactory()
        self.assertObjectLink(
            self.plugin.get_object_link("Case", case.sodar_uuid),
            case.get_absolute_url(),
            case.name,
        )

    def test_unknown_uuid(self):
        self.assertIsNone(self.plugin.get_object_link("Case", uuid.uuid4()))
