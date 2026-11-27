"""Shared inventory / stock-out calculations.

Single source of truth for the project formulas.  The identical logic is
mirrored in Oracle SQL (``sql/07_create_views.sql``) and in Power BI DAX
(``docs/P12_powerbi_dax_measures.md``).  Keep all three in sync.

Locked project decisions (see ``docs/project_decisions.md``)
-------------------------------------------------------------
Safety stock   : SS  = Z * sigma_D * sqrt(LT)
Reorder point  : ROP = ADD * LT + SS
Z-score        : Z   = 1.65                     (fixed)
Sigma_D        : SAMPLE standard deviation of daily units sold
                 (Python ddof=1 / Oracle STDDEV_SAMP / Power BI STDEV.S),
                 zero-sales days included, N >= 2 required; if N < 2 the
                 sample sigma cannot be computed -> flag INSUFFICIENT_DATA,
                 sigma treated as 0 -> SS = 0.  ADD = 0 -> NO_DEMAND.
Lead time      : LT = assigned supplier lead_time_days (integer days).
                 Fixed-lead-time assumption; lead-time variability is NOT
                 modelled inside SS (it is analysed separately at P9).
Precision      : store ADD, SS, ROP unrounded; round only for display.
                 Convenience ``round_display`` rounds to 4 decimal places.

Alert precedence (exact labels, evaluated in this order)
--------------------------------------------------------
    ADD = 0                                        -> NO_DEMAND (informational)
    ADD > 0 AND current_stock = 0                  -> CRITICAL_ZERO_STOCK
    ADD > 0 AND current_stock <= ROP               -> WARNING_BELOW_ROP
    otherwise                                      -> HEALTHY
"""

from __future__ import annotations

import math
from typing import Iterable, Optional, Sequence

SS_Z_SCORE = 1.65
MIN_OBSERVATIONS_FOR_SIGMA = 2
DISPLAY_DECIMALS = 4

# Exact alert labels (locked).
NO_DEMAND = "NO_DEMAND"
CRITICAL_ZERO_STOCK = "CRITICAL_ZERO_STOCK"
WARNING_BELOW_ROP = "WARNING_BELOW_ROP"
HEALTHY = "HEALTHY"
ALERT_LABELS = (NO_DEMAND, CRITICAL_ZERO_STOCK, WARNING_BELOW_ROP, HEALTHY)

# Exact sigma-status labels.
SIGMA_OK = "OK"
SIGMA_INSUFFICIENT_DATA = "INSUFFICIENT_DATA"


def round_display(value: Optional[float], ndigits: int = DISPLAY_DECIMALS) -> Optional[float]:
    """Round only for display; never round intermediate values."""
    if value is None:
        return None
    return round(float(value), ndigits)


def sample_stddev(values: Sequence[float]) -> Optional[float]:
    """Sample standard deviation (ddof=1).  Returns None if N < 2."""
    n = len(values)
    if n < MIN_OBSERVATIONS_FOR_SIGMA:
        return None
    mean = sum(values) / n
    var = sum((x - mean) ** 2 for x in values) / (n - 1)
    return math.sqrt(var)


def calc_avg_daily_demand(daily_units_sold: Sequence[float], observed_days: Optional[int] = None) -> float:
    """ADD = total units sold / observed days.

    Zero-sales days count as observed days with 0 units.
    Empty input (no observed days) -> 0.0 (treated as NO_DEMAND downstream).
    """
    if observed_days is None:
        observed_days = len(daily_units_sold)
    if not observed_days or observed_days <= 0:
        return 0.0
    return sum(daily_units_sold) / observed_days


def calc_safety_stock(sigma_d: Optional[float], lead_time_days: Optional[float],
                      z_score: float = SS_Z_SCORE) -> float:
    """SS = Z * sigma_D * sqrt(LT).

    sigma_d is None (cannot be computed, N < 2) -> sigma treated as 0 -> SS = 0.
    Missing/non-positive lead time -> SS = 0 (cannot compute; flagged upstream).
    """
    if sigma_d is None or lead_time_days is None or lead_time_days <= 0:
        return 0.0
    return z_score * sigma_d * math.sqrt(lead_time_days)


def calc_reorder_point(avg_daily_demand: Optional[float], lead_time_days: Optional[float],
                       safety_stock: float) -> Optional[float]:
    """ROP = ADD * LT + SS.  Returns None if ADD or LT is missing."""
    if avg_daily_demand is None or lead_time_days is None:
        return None
    return avg_daily_demand * lead_time_days + safety_stock


def calc_stock_cover_days(current_stock: Optional[float], avg_daily_demand: Optional[float]) -> Optional[float]:
    """Stock cover in days = current_stock / ADD.  ADD = 0 -> None (NO_DEMAND)."""
    if current_stock is None or avg_daily_demand is None or avg_daily_demand == 0:
        return None
    return current_stock / avg_daily_demand


def calc_alert(avg_daily_demand: Optional[float], current_stock: Optional[float],
               reorder_point: Optional[float]) -> str:
    """Apply the locked 4-label alert precedence."""
    if avg_daily_demand is None or current_stock is None:
        # Cannot evaluate without demand + stock; data-quality issue upstream.
        raise ValueError("avg_daily_demand and current_stock are required")
    if avg_daily_demand == 0:
        return NO_DEMAND
    if current_stock == 0:
        return CRITICAL_ZERO_STOCK
    if reorder_point is not None and current_stock <= reorder_point:
        return WARNING_BELOW_ROP
    return HEALTHY
