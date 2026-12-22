"""Tests for ``variants.models``."""

from datetime import datetime, timedelta

from test_plus.test import TestCase

from variants.tests.factories import (
    CaseGeneAnnotationEntryFactory,
    CaseWithVariantSetFactory,
    SmallVariantFlagsFactory,
)

from ..models import (
    SmallVariantFlags,
    SmallVariantSet,
    cleanup_variant_sets,
)


class TestSmallVariantFlags(TestCase):
    """Basic tests for the ``SmallVariantFlags`` class."""

    def testCreate(self):
        self.assertEquals(SmallVariantFlags.objects.count(), 0)
        SmallVariantFlagsFactory()
        self.assertEquals(SmallVariantFlags.objects.count(), 1)


class TestCleanupVariantSets(TestCase):
    def setUp(self):
        self.superuser = self.make_user("superuser")
        _, self.variant_set_active_above_thres, _ = CaseWithVariantSetFactory.get(
            "small", state="active"
        )
        self.variant_set_active_above_thres.date_created = datetime.now() - timedelta(hours=1)
        self.variant_set_active_above_thres.save()
        _, self.variant_set_inactive_above_thres, _ = CaseWithVariantSetFactory.get(
            "small", state="importing"
        )
        self.variant_set_inactive_above_thres.date_created = datetime.now() - timedelta(hours=2)
        self.variant_set_inactive_above_thres.save()
        _, self.variant_set_active_below_thres, _ = CaseWithVariantSetFactory.get(
            "small", state="active"
        )
        self.variant_set_active_below_thres.date_created = datetime.now() - timedelta(hours=13)
        self.variant_set_active_below_thres.save()
        _, self.variant_set_inactive_below_thres, _ = CaseWithVariantSetFactory.get(
            "small", state="importing"
        )
        self.variant_set_inactive_below_thres.date_created = datetime.now() - timedelta(hours=14)
        self.variant_set_inactive_below_thres.save()

    def test_cleanup_variant_sets(self):
        self.assertEqual(SmallVariantSet.objects.all().count(), 4)
        cleanup_variant_sets()
        variant_sets = SmallVariantSet.objects.all().order_by("-date_created")
        self.assertEqual(variant_sets.count(), 3)
        self.assertEqual(variant_sets[0].id, self.variant_set_active_above_thres.id)
        self.assertEqual(variant_sets[1].id, self.variant_set_inactive_above_thres.id)
        self.assertEqual(variant_sets[2].id, self.variant_set_active_below_thres.id)


class TestCaseGeneAnnotationEntry(TestCase):
    def test_instantiate_smoke_test(self):
        CaseGeneAnnotationEntryFactory()
