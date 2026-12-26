from contextlib import chdir
from datetime import date, timedelta
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree

import generate as g


class ThemeTests(unittest.TestCase):
    def test_daily_range_and_unique_styles(self):
        counts = set()
        for i in range(366):
            day = date(2026, 1, 1) + timedelta(days=i)
            styles = g.daily_styles(day)
            self.assertEqual(styles, g.daily_styles(day))
            self.assertTrue(g.STYLES.keys() <= set(styles))
            self.assertEqual(len(styles), len(set(styles)))
            counts.add(len(styles))
        self.assertEqual(counts, {4, 5, 6, 7, 8})

    def test_outputs_agree_and_labels_are_legible(self):
        for style in g.STYLES | g.EXTRAS:
            for i in range(90):
                day = date(2026, 1, 1) + timedelta(days=i)
                colors = g.palette(day, style)
                svg = ElementTree.fromstring(g.render(day, style))
                css = g.stylesheet(day, style, colors)
                self.assertEqual([el.text for el in svg.findall("{*}text")], colors)
                for color in colors:
                    self.assertIn(color, css)
                    a, b = sorted([g.luminance(color), g.luminance(g.ink(color))])
                    self.assertGreaterEqual((b + 0.05) / (a + 0.05), 4.5)

    def test_partial_and_repeat(self):
        with TemporaryDirectory() as folder, chdir(folder):
            day = date(2026, 1, 1)
            paths = g.write_theme(day, "Square")
            self.assertEqual(len(paths), 2)
            self.assertEqual(g.write_theme(day, "Square"), [])
            paths[1].unlink()
            self.assertEqual(g.write_theme(day, "Square"), paths[1:])
            self.assertEqual(len(g.write_theme(day + timedelta(days=1), "Square")), 2)
