from datetime import date
import unittest
from grow import START, districts, island, progress, ASSETS, next_unlock, stats
from xml.etree import ElementTree
from PIL import Image


class Growth(unittest.TestCase):
    def test_year_boundary_and_no_shrinkage(self):
        spans = []
        def fetch(start, end):
            spans.append((start, end))
            return 3
        self.assertEqual(progress({"2026": 17}, date(2027,1,3), fetch),
                         {"2026": 17, "2027": 3})
        self.assertEqual(spans, [(START, date(2026,12,31)),
                                 (date(2027,1,1), date(2027,1,3))])

    def test_milestones(self):
        self.assertEqual(districts(0), [])
        self.assertEqual(districts(500), [500])
        self.assertEqual(districts(501), [500, 1])
        self.assertEqual(sum(districts(8011)), 8011)
        atlas = Image.open(ASSETS / "harbor.png").convert("RGBA")
        frames = [island(atlas, n, 106).tobytes() for n in (1, 2, 9, 10, 40, 480, 490, 500)]
        self.assertEqual(len(set(frames)), len(frames))

    def test_repeat(self):
        before = {"2026": 4}
        self.assertEqual(progress(before, START, lambda *_: 4), before)
        with self.assertRaises(ValueError):
            progress(before, START, lambda *_: None)

    def test_stats(self):
        self.assertEqual(next_unlock(9), ("Townhouse", 1))
        self.assertEqual(next_unlock(10), ("Mage tower", 10))
        self.assertEqual(next_unlock(39), ("Cottage", 1))
        self.assertEqual(next_unlock(499), ("Royal keep", 1))
        self.assertEqual(next_unlock(500), ("New island", 1))
        card = stats(3, 11, 1239)
        ElementTree.fromstring(card)
        self.assertIn("1 more commit</text>", card)
        self.assertIn("1,239", card)
