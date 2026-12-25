"""Regression checks for the analytical thermal model."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/thermal"))

try:
    import analytic
except ImportError as exc:  # pragma: no cover
    raise unittest.SkipTest(f"thermal model dependencies unavailable: {exc}")


class TestThermalModel(unittest.TestCase):
    def test_inline_model_has_plausible_operating_point(self) -> None:
        result = analytic.inline(2, 5.0, 20.0 * analytic.CFM)
        self.assertGreater(result["dp"], 0)
        self.assertGreater(result["Tmax"], 35.0)
        self.assertLess(result["Tmax"], 100.0)
        self.assertEqual(len(result["T"]), 2)

    def test_required_cfm_reaches_target_temperature(self) -> None:
        cfm = analytic.required_cfm(4, 5.0, 70.0, "inline")
        self.assertGreater(cfm, 1.0)
        self.assertLess(cfm, 100.0)
        check = analytic.inline(4, 5.0, cfm * analytic.CFM)
        self.assertAlmostEqual(check["Tmax"], 70.0, delta=1.0)

    def test_fan_operating_point_respects_flow_and_pressure(self) -> None:
        result = analytic.operating_point(2, 5.0, analytic.FANS[2], "inline")
        self.assertGreater(result["CFM"], 0)
        self.assertGreater(result["dp"], 0)
        self.assertLess(result["dp"], analytic.FANS[2][2] + 1e-6)
        self.assertLess(result["Tmax"], 100.0)

    def test_fan_curve_is_monotonic(self) -> None:
        values = [analytic.fan_dp(q * analytic.CFM, 75.0, 150.0) for q in (0, 10, 30, 75)]
        self.assertEqual(values, sorted(values, reverse=True))
        self.assertEqual(values[0], 150.0)
        self.assertEqual(values[-1], 0.0)


if __name__ == "__main__":
    unittest.main()
