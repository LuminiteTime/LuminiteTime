"""Run: python3 -m unittest discover scripts"""
import re
import unittest
from datetime import date, timedelta
from xml.etree import ElementTree

from cards import all_cards, bar_segments, relative_date, waffle_cells
from github_stats import Day, Stats, current_streak, language_shares, longest_streak
from svg_kit import CYCLE, DARK, LIGHT

TODAY = date(2026, 12, 23)


def days(*counts):
    first = TODAY - timedelta(days=len(counts) - 1)
    return [Day(first + timedelta(days=i), count, min(count, 4), i % 7) for i, count in enumerate(counts)]


class StreakTest(unittest.TestCase):
    def test_empty_today_does_not_break_current_streak(self):
        self.assertEqual(2, len(current_streak(days(1, 0, 3, 1, 0))))

    def test_empty_yesterday_breaks_current_streak(self):
        self.assertEqual([], current_streak(days(1, 1, 0, 0)))

    def test_longest_streak(self):
        self.assertEqual(3, len(longest_streak(days(1, 0, 1, 2, 3, 0, 1))))
        self.assertEqual([], longest_streak([]))


class NumbersTest(unittest.TestCase):
    def test_waffle_always_fills_the_square(self):
        self.assertEqual(100, len(waffle_cells([1 / 3, 1 / 3, 1 / 3])))

    def test_vendored_repo_does_not_dominate_languages(self):
        shares = dict(language_shares([{"Python": 10**9}, {"Java": 10}, {"Java": 20}, {}]))
        self.assertAlmostEqual(2 / 3, shares["Java"])

    def test_languages_beyond_top_become_other(self):
        shares = language_shares([{name: 1} for name in "abcdefg"], top=5)
        self.assertEqual("Other", shares[-1][0])
        self.assertAlmostEqual(1, sum(share for _, share in shares))

    def test_bar_segments(self):
        self.assertEqual([0, 14], [bar_segments(0, 50), bar_segments(50, 50)])
        self.assertGreaterEqual(bar_segments(1, 10**6), 1)

    def test_relative_date(self):
        ages = [0, 6, 13, 40, 800]
        labels = [relative_date(TODAY - timedelta(days=age), TODAY) for age in ages]
        self.assertEqual(["today", "this week", "last week", "Nov 2026", "2024"], labels)


class CardsTest(unittest.TestCase):
    def test_every_element_clears_before_the_next_cycle(self):
        calendar = days(*[1] * 371)
        busy = Stats([("commits", 9)], [("Java", 1.0)], [calendar[i:i + 7] for i in range(0, 371, 7)], 371)
        for name, svg in all_cards(DARK, busy, TODAY).items():
            delays = [float(delay) for delay in re.findall(r"animation-delay:(-?[\d.]+)s", svg)]
            self.assertLessEqual(max(delays, default=0), CYCLE * .25, name)

    def test_every_card_is_valid_xml_even_without_activity(self):
        calendar = days(*[0] * 371)
        empty = Stats([("commits", 0), ("PRs", 0)], [], [calendar[i:i + 7] for i in range(0, 371, 7)], 0)
        for theme in (DARK, LIGHT):
            for svg in all_cards(theme, empty, TODAY).values():
                ElementTree.fromstring(svg)


if __name__ == "__main__":
    unittest.main()
