"""Tests for the KDP pricing calculator."""

import json
import os
import subprocess
import sys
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


class TestCLI(unittest.TestCase):
    def run_cli(self, args, env_extra=None):
        env = os.environ.copy()
        if env_extra:
            env.update(env_extra)
        result = subprocess.run(
            [sys.executable, "kdp_cli.py"] + args,
            capture_output=True,
            text=True,
            env=env,
        )
        return result

    def test_cli_ebook(self):
        result = self.run_cli(["ebook", "7.99", "--size-mb", "3", "--option", "70"])
        self.assertEqual(result.returncode, 0)
        data = json.loads(result.stdout)
        self.assertEqual(data["kind"], "ebook")
        self.assertEqual(data["royalty"], 5.28)
        self.assertEqual(data["delivery_cost"], 0.45)

    def test_cli_print(self):
        result = self.run_cli(["print", "13.99", "200", "--ink", "bw"])
        self.assertEqual(result.returncode, 0)
        data = json.loads(result.stdout)
        self.assertEqual(data["kind"], "print")
        self.assertEqual(data["printing_cost"], 5.15)
        self.assertEqual(data["royalty"], 3.24)

    def test_cli_break_even_print(self):
        result = self.run_cli(["break-even", "print", "200", "--ink", "bw"])
        self.assertEqual(result.returncode, 0)
        data = json.loads(result.stdout)
        self.assertEqual(data["break_even_price"], 8.58)

    def test_cli_scenario_roundtrip(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env_extra = {"KDP_DATA_DIR": tmp.name}
        self.run_cli(
            ["scenario", "save", "cli-book", "ebook", "7.99", "--size-mb", "3",
             "--option", "70"],
            env_extra=env_extra,
        )
        result = self.run_cli(["scenario", "list"], env_extra=env_extra)
        self.assertIn("cli-book", result.stdout)
        result = self.run_cli(["scenario", "show", "cli-book"], env_extra=env_extra)
        data = json.loads(result.stdout)
        self.assertEqual(data["name"], "cli-book")


class TestRoyaltyEdgeCases(unittest.TestCase):
    def test_ebook_royalty_at_70_tier_boundaries(self):
        # Exactly 2.99 is eligible; exactly 9.99 is eligible.
        royalty, _ = ebook_royalty(2.99, royalty_option=70)
        self.assertIsNotNone(royalty)
        royalty, _ = ebook_royalty(9.99, royalty_option=70)
        self.assertIsNotNone(royalty)

    def test_ebook_royalty_70_just_outside_bounds(self):
        royalty, _ = ebook_royalty(2.98, royalty_option=70)
        self.assertIsNone(royalty)
        royalty, _ = ebook_royalty(10.00, royalty_option=70)
        self.assertIsNone(royalty)

    def test_print_royalty_negative_floors(self):
        # Price below printing cost -> royalty floors at 0.
        royalty, cost = print_royalty(5.00, 500, "bw")
        self.assertEqual(royalty, 0.0)
        self.assertGreater(cost, 0.0)

    def test_print_cost_single_page(self):
        self.assertAlmostEqual(print_cost(1, "bw"), 2.15 + 0.015, places=2)

    def test_ebook_delivery_scales_with_size(self):
        self.assertAlmostEqual(ebook_delivery(10.0), 1.50, places=2)
        self.assertAlmostEqual(ebook_delivery(0.0), 0.01, places=2)


if __name__ == "__main__":
    unittest.main()
