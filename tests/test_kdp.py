"""Tests for the KDP pricing calculator."""

import json
import os
import tempfile
import unittest

from kdp_calc import (
    ebook_break_even,
    ebook_delivery,
    ebook_royalty,
    print_break_even,
    print_cost,
    print_royalty,
)
import kdp_storage


class TestPrintMath(unittest.TestCase):
    def test_print_cost_bw(self):
        # 2.15 + 0.015 * 200 = 5.15
        self.assertAlmostEqual(print_cost(200, "bw"), 5.15, places=2)

    def test_print_cost_color(self):
        # 3.85 + 0.07 * 200 = 17.85
        self.assertAlmostEqual(print_cost(200, "color"), 17.85, places=2)

    def test_print_royalty(self):
        # 13.99 * 0.60 - 5.15 = 8.394 - 5.15 = 3.244
        royalty, cost = print_royalty(13.99, 200, "bw")
        self.assertAlmostEqual(cost, 5.15, places=2)
        self.assertAlmostEqual(royalty, 3.244, places=2)

    def test_print_royalty_floors_at_zero(self):
        royalty, _ = print_royalty(1.00, 200, "bw")
        self.assertEqual(royalty, 0.0)

    def test_print_break_even(self):
        # 5.15 / 0.60 = 8.58333...
        self.assertAlmostEqual(print_break_even(200, "bw"), 5.15 / 0.60, places=2)

    def test_invalid_ink_raises(self):
        with self.assertRaises(ValueError):
            print_cost(100, "glitter")


class TestEbookMath(unittest.TestCase):
    def test_ebook_royalty_70(self):
        # (7.99 - 0.45) * 0.70 = 5.278
        royalty, delivery = ebook_royalty(7.99, file_size_mb=3.0, royalty_option=70)
        self.assertAlmostEqual(delivery, 0.45, places=2)
        self.assertAlmostEqual(royalty, 5.278, places=2)

    def test_ebook_royalty_35(self):
        # 4.99 * 0.35 = 1.7465
        royalty, delivery = ebook_royalty(4.99, file_size_mb=3.0, royalty_option=35)
        self.assertAlmostEqual(royalty, 1.7465, places=4)
        self.assertAlmostEqual(delivery, 0.45, places=2)

    def test_ebook_delivery_minimum(self):
        self.assertEqual(ebook_delivery(0.0), 0.01)

    def test_ebook_ineligible_outside_70_tier(self):
        royalty, _ = ebook_royalty(1.99, royalty_option=70)
        self.assertIsNone(royalty)
        royalty, _ = ebook_royalty(19.99, royalty_option=70)
        self.assertIsNone(royalty)

    def test_ebook_break_even_70(self):
        # max(2.99, 0.45) = 2.99
        self.assertEqual(ebook_break_even(file_size_mb=3.0, royalty_option=70), 2.99)
        # huge file: delivery 15.0 -> break even 15.0
        self.assertEqual(ebook_break_even(file_size_mb=100.0, royalty_option=70), 15.0)

    def test_ebook_break_even_35(self):
        self.assertEqual(ebook_break_even(royalty_option=35), 0.01)


class TestStorage(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ["KDP_DATA_DIR"] = self.tmp.name
        kdp_storage.save_scenarios([])

    def tearDown(self):
        self.tmp.cleanup()
        os.environ.pop("KDP_DATA_DIR", None)

    def test_save_and_load_roundtrip(self):
        entry = kdp_storage.add_scenario(
            "my-book", "ebook",
            {"price": 7.99, "size_mb": 3.0, "royalty_option": 70},
            {"royalty": 5.28, "delivery_cost": 0.45},
        )
        self.assertEqual(entry["name"], "my-book")
        found = kdp_storage.find_scenario("my-book")
        self.assertIsNotNone(found)
        self.assertEqual(found["kind"], "ebook")
        self.assertEqual(kdp_storage.find_scenario("missing"), None)

    def test_scenario_file_is_json(self):
        kdp_storage.add_scenario("x", "ebook", {}, {})
        path = kdp_storage.scenario_path()
        self.assertTrue(path.exists())
        with path.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["name"], "x")


if __name__ == "__main__":
    unittest.main()
