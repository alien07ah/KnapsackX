"""Tests for knapsack.py. Run from the repo root:

    python -m unittest discover -s tests -v
"""

import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from knapsack import clever_maze, greedy_01, quick_guess, smart_chart, super_hero


def check_packing(case, sizes, points, capacity, total, picked):
    case.assertEqual(len(picked), len(sizes))
    case.assertTrue(all(p in (0, 1) for p in picked))
    case.assertLessEqual(sum(s * p for s, p in zip(sizes, picked)), capacity)
    case.assertEqual(sum(v * p for v, p in zip(points, picked)), total)


class TestKnownOptimum(unittest.TestCase):
    # Classic textbook instance: sizes 10/20/30, points 60/100/120, cap 50.
    # 0/1 optimum is 220 (items 2+3); fractional optimum is 240
    # (items 1+2 whole, 2/3 of item 3); 0/1 greedy gets 160 (items 1+2).
    sizes = [10, 20, 30]
    points = [60, 100, 120]
    capacity = 50

    def test_dp_optimum(self):
        total, picked, _, _ = smart_chart(self.sizes, self.points, self.capacity)
        self.assertEqual(total, 220)
        self.assertEqual(picked, [0, 1, 1])

    def test_branch_and_bound_optimum(self):
        total, picked, _, _ = clever_maze(self.sizes, self.points, self.capacity)
        self.assertEqual(total, 220)
        check_packing(self, self.sizes, self.points, self.capacity, total, picked)

    def test_fractional_greedy_exceeds_01_optimum(self):
        total, picked = quick_guess(self.sizes, self.points, self.capacity)
        self.assertAlmostEqual(total, 240.0)
        self.assertAlmostEqual(picked[2], 2 / 3)
        self.assertGreater(total, 220)  # upper bound, not a real packing

    def test_greedy_01_is_feasible_but_suboptimal(self):
        total, picked = greedy_01(self.sizes, self.points, self.capacity)
        self.assertEqual(total, 160)
        check_packing(self, self.sizes, self.points, self.capacity, total, picked)


class TestAgreementOnRandomInstances(unittest.TestCase):
    def test_dp_and_bb_agree_and_bounds_hold(self):
        rng = random.Random(1234)
        for _ in range(60):
            n = rng.randint(0, 16)
            sizes = [rng.randint(1, 30) for _ in range(n)]
            points = [rng.randint(0, 100) for _ in range(n)]
            capacity = rng.randint(0, 80)
            dp_total, dp_picked, _, _ = smart_chart(sizes, points, capacity)
            bb_total, bb_picked, _, _ = clever_maze(sizes, points, capacity)
            greedy_total, greedy_picked = greedy_01(sizes, points, capacity)
            fractional_total, _ = quick_guess(sizes, points, capacity)
            self.assertEqual(dp_total, bb_total)
            check_packing(self, sizes, points, capacity, dp_total, dp_picked)
            check_packing(self, sizes, points, capacity, bb_total, bb_picked)
            self.assertLessEqual(greedy_total, dp_total)
            self.assertGreaterEqual(fractional_total + 1e-9, dp_total)


class TestEdgeCases(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(smart_chart([], [], 10)[:2], (0, []))
        self.assertEqual(clever_maze([], [], 10)[:2], (0, []))
        self.assertEqual(quick_guess([], [], 10), (0.0, []))
        self.assertEqual(greedy_01([], [], 10), (0, []))

    def test_zero_capacity(self):
        self.assertEqual(smart_chart([5], [10], 0)[:2], (0, [0]))
        self.assertEqual(clever_maze([5], [10], 0)[:2], (0, [0]))
        self.assertEqual(quick_guess([5], [10], 0), (0.0, [0.0]))

    def test_item_too_big(self):
        self.assertEqual(smart_chart([100], [10], 50)[:2], (0, [0]))
        self.assertEqual(clever_maze([100], [10], 50)[:2], (0, [0]))
        total, picked = quick_guess([100], [10], 50)
        self.assertAlmostEqual(total, 5.0)  # half the item, fractionally
        self.assertAlmostEqual(picked[0], 0.5)

    def test_everything_fits(self):
        sizes, points = [1, 2, 3], [10, 20, 30]
        self.assertEqual(smart_chart(sizes, points, 100)[:2], (60, [1, 1, 1]))
        self.assertEqual(clever_maze(sizes, points, 100)[:2], (60, [1, 1, 1]))

    def test_super_hero_small_is_exact(self):
        total, picked = super_hero([10, 20, 30], [60, 100, 120], 50)
        self.assertEqual(total, 220)
        self.assertEqual(picked, [0, 1, 1])


class TestValidation(unittest.TestCase):
    def test_mismatched_lengths(self):
        with self.assertRaises(ValueError):
            smart_chart([1, 2], [10], 10)

    def test_negative_capacity(self):
        with self.assertRaises(ValueError):
            clever_maze([1], [10], -1)

    def test_zero_or_negative_size(self):
        with self.assertRaises(ValueError):
            quick_guess([0], [10], 10)
        with self.assertRaises(ValueError):
            greedy_01([-3], [10], 10)

    def test_negative_points(self):
        with self.assertRaises(ValueError):
            smart_chart([1], [-10], 10)

    def test_non_integer_inputs(self):
        with self.assertRaises(TypeError):
            smart_chart([1.5], [10], 10)
        with self.assertRaises(TypeError):
            smart_chart([1], [10], 10.5)


if __name__ == "__main__":
    unittest.main()
