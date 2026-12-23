"""Checks for the profile skyline: ``python -m unittest tests.test_skyline``."""

from __future__ import annotations

import re
import unittest
import xml.etree.ElementTree as ET

from skyline.buildings import build_city, fit_city
from skyline.contributions import Week, parse_weeks
from skyline.render import LAYOUTS, THEMES, render

CASES = {
    "empty year": [0] * 53,
    "one contribution": [0] * 52 + [1],
    "steady year": [35] * 53,
    "one huge week": [0] * 20 + [417] + [3] * 32,
    "very busy year": [900] * 53,
    "new account": [4],
}


def make_weeks(counts: list[int]) -> list[Week]:
    """Weeks with the given counts and distinct, valid dates."""
    return [
        Week(f"2026-{i // 28 + 1:02}-{i % 28 + 1:02}", count)
        for i, count in enumerate(counts)
    ]


class SkylineTest(unittest.TestCase):
    """The picture must stay truthful and valid for any amount of activity."""

    def test_one_lit_window_per_contribution(self) -> None:
        for name, counts in CASES.items():
            with self.subTest(name):
                city = build_city(make_weeks(counts))
                self.assertEqual([len(set(b.lit)) for b in city], counts)
                for building in city:
                    for column, floor in building.lit:
                        self.assertLess(floor, building.columns[column])

    def test_city_fits_its_space(self) -> None:
        for name, counts in CASES.items():
            with self.subTest(name):
                city, cell = fit_city(make_weeks(counts), 1184, 300)
                right = (city[-1].x + city[-1].width) * cell
                self.assertLessEqual(right, 1184.01)
                self.assertLessEqual(max(b.height for b in city) * cell, 300)

    def test_every_picture_is_valid_and_complete(self) -> None:
        for name, counts in CASES.items():
            for shape, layout in LAYOUTS.items():
                for theme in THEMES.values():
                    with self.subTest(name, shape=shape):
                        svg = render(make_weeks(counts), theme, layout)
                        ET.fromstring(svg)
                        lights = "".join(re.findall(r'<g class="on".*?</g>', svg))
                        shown = sum(counts[-layout.weeks :])
                        self.assertEqual(lights.count("M"), shown)
                        self.assertIn(f"{shown:,} contribution", svg)

    def test_api_errors_are_not_drawn(self) -> None:
        empty = {"contributionCalendar": {"weeks": []}}
        for payload in (
            {"message": "Bad credentials"},
            {"errors": [{"message": "limit"}], "data": None},
            {"data": {"user": None}},
            {"data": {"user": {"contributionsCollection": empty}}},
        ):
            with self.subTest(payload), self.assertRaises(RuntimeError):
                parse_weeks(payload)


if __name__ == "__main__":
    unittest.main()
