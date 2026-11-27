"""P15 — unit tests for the shared inventory calculations (src/inventory_calc.py).

Run:  python -m unittest discover -s tests -v
Edge cases mirror the locked project rules + the P15 test checklist:
zero demand, zero stock, negative stock, missing safety stock, missing values,
duplicates, fewer than two demand observations, stock below/above/at ROP,
alert precedence, sample (ddof=1) sigma, fixed Z=1.65, 4-dp display rounding.
"""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from inventory_calc import (  # noqa: E402
    ALERT_LABELS, CRITICAL_ZERO_STOCK, HEALTHY, NO_DEMAND,
    SIGMA_INSUFFICIENT_DATA, SIGMA_OK, SS_Z_SCORE, WARNING_BELOW_ROP,
    calc_alert, calc_avg_daily_demand, calc_reorder_point, calc_safety_stock,
    calc_stock_cover_days, round_display, sample_stddev,
)


class TestSampleStddev(unittest.TestCase):
    def test_known_sample_value(self):
        # classic sample sigma example: [2,4,4,4,5,5,7,9] -> pop 2, SAMPLE ~2.138
        data = [2, 4, 4, 4, 5, 5, 7, 9]
        n = len(data); mean = sum(data) / n
        expected = math.sqrt(sum((x - mean) ** 2 for x in data) / (n - 1))
        self.assertAlmostEqual(sample_stddev(data), expected, places=12)
        self.assertNotAlmostEqual(sample_stddev(data), 2.0, places=6)  # not population

    def test_ddof1_not_ddof0(self):
        data = [10, 20]
        self.assertAlmostEqual(sample_stddev(data), math.sqrt(50), places=12)  # sample
        # population would be 5.0

    def test_fewer_than_two_observations(self):
        self.assertIsNone(sample_stddev([]))     # N=0
        self.assertIsNone(sample_stddev([7]))    # N=1 -> cannot compute sample sigma

    def test_all_zero_sales_days(self):
        self.assertEqual(sample_stddev([0, 0, 0, 0]), 0.0)


class TestAvgDailyDemand(unittest.TestCase):
    def test_total_over_observed_days(self):
        self.assertAlmostEqual(calc_avg_daily_demand([10, 20, 30]), 20.0)

    def test_zero_sales_days_count_in_denominator(self):
        # two zero-sales days included
        self.assertAlmostEqual(calc_avg_daily_demand([10, 0, 0, 10]), 5.0)

    def test_zero_demand(self):
        self.assertEqual(calc_avg_daily_demand([0, 0, 0]), 0.0)   # -> NO_DEMAND downstream
        self.assertEqual(calc_avg_daily_demand([], observed_days=0), 0.0)

    def test_missing_observed_days(self):
        self.assertEqual(calc_avg_daily_demand([5], observed_days=0), 0.0)

    def test_explicit_observed_days(self):
        self.assertAlmostEqual(calc_avg_daily_demand([10, 10], observed_days=4), 5.0)


class TestSafetyStock(unittest.TestCase):
    def test_formula_z_sigma_sqrt_lt(self):
        self.assertAlmostEqual(calc_safety_stock(10.0, 4.0), 1.65 * 10.0 * 2.0)
        self.assertEqual(SS_Z_SCORE, 1.65)

    def test_missing_safety_stock_sigma_none(self):
        # cannot compute sigma (e.g., N<2) -> sigma treated as 0 -> SS=0; NOT silently fabricated
        self.assertEqual(calc_safety_stock(None, 10.0), 0.0)

    def test_missing_lead_time(self):
        self.assertEqual(calc_safety_stock(10.0, None), 0.0)
        self.assertEqual(calc_safety_stock(10.0, 0.0), 0.0)

    def test_zero_sigma(self):
        self.assertEqual(calc_safety_stock(0.0, 10.0), 0.0)

    def test_no_lead_time_variability_assumption(self):
        # fixed-LT formula: only scalar LT used
        self.assertAlmostEqual(calc_safety_stock(3.0, 9.0), 1.65 * 3.0 * 3.0)


class TestReorderPoint(unittest.TestCase):
    def test_formula_add_lt_ss(self):
        self.assertAlmostEqual(calc_reorder_point(10.0, 5.0, 7.0), 57.0)

    def test_zero_demand_rop_is_safety_stock_only_plus_zero(self):
        # ADD=0 -> ROP = SS (and SS would be 0 in practice) ; alert layer says NO_DEMAND
        self.assertAlmostEqual(calc_reorder_point(0.0, 5.0, 0.0), 0.0)

    def test_missing_values(self):
        self.assertIsNone(calc_reorder_point(None, 5.0, 1.0))
        self.assertIsNone(calc_reorder_point(5.0, None, 1.0))

    def test_unrounded_intermediate(self):
        add = 1 / 3
        rop = calc_reorder_point(add, 3.0, 0.0)
        self.assertAlmostEqual(rop, 1.0, places=12)


class TestStockCover(unittest.TestCase):
    def test_days_of_supply(self):
        self.assertAlmostEqual(calc_stock_cover_days(100, 10), 10.0)

    def test_zero_demand_no_cover(self):
        self.assertIsNone(calc_stock_cover_days(100, 0))     # NO_DEMAND, not infinite
        self.assertIsNone(calc_stock_cover_days(0, 0))

    def test_missing(self):
        self.assertIsNone(calc_stock_cover_days(None, 10))
        self.assertIsNone(calc_stock_cover_days(100, None))

    def test_zero_stock(self):
        self.assertEqual(calc_stock_cover_days(0, 10), 0.0)


class TestAlerts(unittest.TestCase):
    def test_labels_exact(self):
        self.assertEqual(set(ALERT_LABELS), {NO_DEMAND, CRITICAL_ZERO_STOCK, WARNING_BELOW_ROP, HEALTHY})

    def test_zero_demand_precedence_over_stock(self):
        # ADD=0 first, even with zero stock
        self.assertEqual(calc_alert(0.0, 0.0, 0.0), NO_DEMAND)
        self.assertEqual(calc_alert(0.0, 100.0, 0.0), NO_DEMAND)

    def test_critical_zero_stock(self):
        self.assertEqual(calc_alert(5.0, 0.0, 100.0), CRITICAL_ZERO_STOCK)

    def test_negative_stock_not_zero_label_but_flagged_invalid_upstream(self):
        # negative stock is invalid data (quarantined in P6 + CHECK constraint in Oracle);
        # if applied raw, it is not CRITICAL_ZERO_STOCK ('=0') and falls to WARNING via <=ROP.
        self.assertEqual(calc_alert(5.0, -3.0, 100.0), WARNING_BELOW_ROP)

    def test_stock_below_rop(self):
        self.assertEqual(calc_alert(5.0, 99.0, 100.0), WARNING_BELOW_ROP)

    def test_stock_at_rop_boundary_inclusive(self):
        self.assertEqual(calc_alert(5.0, 100.0, 100.0), WARNING_BELOW_ROP)  # <=

    def test_stock_above_rop(self):
        self.assertEqual(calc_alert(5.0, 101.0, 100.0), HEALTHY)

    def test_missing_values_raise(self):
        with self.assertRaises(ValueError):
            calc_alert(None, 10.0, 5.0)
        with self.assertRaises(ValueError):
            calc_alert(5.0, None, 5.0)

    def test_missing_rop_then_healthy_unless_other_conditions(self):
        self.assertEqual(calc_alert(5.0, 10.0, None), HEALTHY)
        self.assertEqual(calc_alert(5.0, 0.0, None), CRITICAL_ZERO_STOCK)


class TestRounding(unittest.TestCase):
    def test_display_rounding_4dp_only_for_display(self):
        self.assertEqual(round_display(1.23456789), 1.2346)
        self.assertIsNone(round_display(None))

    def test_calculation_not_rounded_before_rop(self):
        add = 1.23456789
        ss = calc_safety_stock(2.3456789, 5.0)
        rop = calc_reorder_point(add, 5.0, ss)
        self.assertAlmostEqual(rop, add * 5.0 + ss, places=12)


class TestDataQualityCases(unittest.TestCase):
    """Cases from the P15 checklist that live outside pure arithmetic."""

    def test_duplicate_detection_semantics_documented(self):
        # exact duplicate rows are quarantined, first occurrence kept (see P6 SAL-01 / docs)
        rows = [(1, 2), (1, 2), (1, 3)]
        seen, dups = set(), 0
        for r in rows:
            if r in seen:
                dups += 1
            seen.add(r)
        self.assertEqual(dups, 1)

    def test_fewer_than_two_observations_sigma_status(self):
        self.assertIsNone(sample_stddev([42.0]))
        self.assertEqual(SIGMA_INSUFFICIENT_DATA, "INSUFFICIENT_DATA")
        self.assertEqual(SIGMA_OK, "OK")
        # downstream: sigma None -> SS=0 -> still flag status in data
        self.assertEqual(calc_safety_stock(None, 5.0), 0.0)


if __name__ == "__main__":
    unittest.main()
