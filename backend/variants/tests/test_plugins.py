"""Tests for the plugins of the ``variants`` app."""

import uuid

from django.test import TestCase
from projectroles.plugins import PluginObjectLink

from variants.plugins import ProjectAppPlugin
from variants.tests.factories import (
    CaseCommentsFactory,
    CaseFactory,
    SmallVariantCommentFactory,
    SmallVariantFlagsFactory,
)


class TestProjectAppPluginGetObjectLink(TestCase):
    """Tests for ``ProjectAppPlugin.get_object_link()``."""

    def setUp(self):
        self.plugin = ProjectAppPlugin()

    def assertObjectLink(self, link, url, name):
        self.assertIsInstance(link, PluginObjectLink)
        self.assertEqual(link.url, url)
        self.assertEqual(link.name, name)
        self.assertFalse(link.blank)

    def test_small_variant_comment(self):
        comment = SmallVariantCommentFactory()
        self.assertObjectLink(
            self.plugin.get_object_link("SmallVariantComment", comment.sodar_uuid),
            comment.get_absolute_url(),
            comment.shortened_text(),
        )

    def test_small_variant_flags(self):
        flags = SmallVariantFlagsFactory()
        self.assertObjectLink(
            self.plugin.get_object_link("SmallVariantFlags", flags.sodar_uuid),
            flags.get_absolute_url(),
            flags.human_readable(),
        )

    def test_case_comments(self):
        comments = CaseCommentsFactory()
        self.assertObjectLink(
            self.plugin.get_object_link("CaseComments", comments.sodar_uuid),
            comments.get_absolute_url(),
            comments.shortened_text(),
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
