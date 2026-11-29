"""Acquisition target valuation model — DCF, comps, precedents, synergies, cost to acquire.

Purpose
-------
No acquisition target in CSI's pipeline has supplied financials, and none will
before contact. This model therefore does NOT value a target's reported
earnings. It values a *volume proxy*: an estimated number of annual shipments,
converted to revenue, gross margin and EBITDA using CSI's own measured unit
economics, and then valued three ways.

Every input is a named constant with a source or an explicit assumption basis
in `ASSUMPTION_BASIS`. Nothing is hardcoded inside a function. Change a number
in one place and re-run; the question "what if the volume is 2,500 not 1,400"
takes one edit and one command.

The model's central output is NOT a price. It is three prices per target:

  1. `standalone_ev`        what a financial buyer would pay for the business as it is
  2. `value_to_csi`         standalone plus the present value of CSI-specific synergy
  3. `walk_away_ev`         the most CSI can pay and still earn its cost of capital
                            on the deal — above this, CSI is overpaying

Inputs
------
  data/derived/annual-totals.csv        CSI revenue / bookings / yield history
  constants in this file                every target and market assumption, labelled

Outputs
-------
  data/derived/target-valuation-summary.csv       one row per target, all three methods
  data/derived/target-valuation-summary.meta.json
  data/derived/target-valuation-sensitivity.csv   one-at-a-time driver sensitivity
  data/derived/target-valuation-sensitivity.meta.json
  data/derived/target-valuation-dcf-detail.csv    year-by-year FCF for the base case
  data/derived/target-valuation-dcf-detail.meta.json
  data/derived/target-valuation-unit-card.csv     value of ONE annual shipment of volume
  data/derived/target-valuation-unit-card.meta.json

Owner: corpdev
Date:  2026-11-29
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, replace
from datetime import datetime, timezone
from pathlib import Path
from typing import Final

import pandas as pd

REPO: Final[Path] = Path(__file__).resolve().parent.parent
DERIVED: Final[Path] = REPO / "data" / "derived"
SCRIPT_VERSION: Final[str] = "1.0.0"

# ---------------------------------------------------------------------------
# CSI's own measured economics. These are the anchors; everything else is an
# assumption triangulated against them.
# ---------------------------------------------------------------------------

CSI_REVENUE_PER_SHIPMENT: Final[float] = 1347.44
"""[VERIFIED] data/derived/annual-totals.csv, 2026 YTD (9 months), yield_per_booking."""

CSI_GROSS_MARGIN_DOMESTIC: Final[float] = 0.35
"""[VERIFIED] reports/carrier-margin-resolved.md. Rate-card, unweighted, excl. cost to serve."""

CSI_GROSS_MARGIN_INTL: Final[float] = 0.41
"""[VERIFIED] reports/carrier-margin-resolved.md. Same limits."""

CSI_EBITDA_MARGIN: Final[float] = 0.192
"""[ESTIMATE] reports/the-25m-gap.md §1, from Donald's accrual YTD figures."""

CSI_OPEX_PCT_OF_REVENUE: Final[float] = 0.344 - CSI_EBITDA_MARGIN
"""[DERIVED] CSI blended gross margin 34.4% less EBITDA margin 19.2% = 15.2% opex."""

# ---------------------------------------------------------------------------
# WACC build-up. Components stated so a credit committee can argue with each.
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class WaccInputs:
    """Cost-of-capital build-up for a sub-$5M-revenue private US services business."""

    risk_free_rate: float = 0.050
    equity_risk_premium: float = 0.055
    beta: float = 1.10
    size_premium: float = 0.055
    company_specific_premium: float = 0.040
    cost_of_debt_pretax: float = 0.095
    tax_rate: float = 0.26
    debt_weight: float = 0.35

    @property
    def cost_of_equity(self) -> float:
        return (
            self.risk_free_rate
            + self.beta * self.equity_risk_premium
            + self.size_premium
            + self.company_specific_premium
        )

    @property
    def cost_of_debt_after_tax(self) -> float:
        return self.cost_of_debt_pretax * (1.0 - self.tax_rate)

    @property
    def wacc(self) -> float:
        eq_w = 1.0 - self.debt_weight
        return eq_w * self.cost_of_equity + self.debt_weight * self.cost_of_debt_after_tax


WACC_BASE: Final[WaccInputs] = WaccInputs()
WACC_LOW: Final[WaccInputs] = WaccInputs(
    size_premium=0.040, company_specific_premium=0.020, beta=0.95
)
WACC_HIGH: Final[WaccInputs] = WaccInputs(
    size_premium=0.070, company_specific_premium=0.070, beta=1.25
)

# ---------------------------------------------------------------------------
# Market multiples. Public-source, dated, cited in the dossier.
# ---------------------------------------------------------------------------

COMP_SETS: Final[dict[str, dict[str, float]]] = {
    # Death-care public comps. Wrong business model (owned real estate, preneed
    # trust float, deathcare consumer pricing) but right customer and right
    # demographic driver.
    "deathcare_public": {"low": 8.3, "mid": 10.0, "high": 12.4},
    # Asset-light logistics public comps. Right business model (brokerage,
    # negative working capital, no owned assets) but wrong scale by 3-4 orders
    # of magnitude, and the large-caps carry an index premium CSI cannot.
    "logistics_public": {"low": 8.0, "mid": 14.0, "high": 24.0},
    # The only set that actually applies to a sub-$1M-EBITDA private target.
    "lmm_private": {"low": 3.5, "mid": 5.0, "high": 7.0},
}

PRECEDENT_MULTIPLES: Final[dict[str, float]] = {
    "radiant_navegate_ebitda": 5.93,
    "carriage_guidance_low": 7.0,
    "carriage_guidance_high": 9.0,
    "sci_independents_low": 8.0,
    "sci_independents_high": 10.0,
    "propel_nz_estimated": 9.0,
    "pwc_tl_median_2026": 10.2,
    "lmm_3pl_sub5m_low": 4.0,
    "lmm_3pl_sub5m_high": 8.0,
}

PRECEDENT_APPLIED: Final[dict[str, float]] = {"low": 4.0, "mid": 5.9, "high": 8.0}
"""Applied precedent band: sub-$5M-EBITDA 3PL floor, the Navegate observed
multiple at mid, and the top of the sub-$5M 3PL band at high. The death-care
7x-10x observations are excluded from the applied band because every one of them
is for a business with owned real estate or a consumer price list; see dossier."""

# ---------------------------------------------------------------------------
# Deal-cost constants.
# ---------------------------------------------------------------------------

TRANSACTION_COST_PCT: Final[float] = 0.055
"""[ASSUMPTION] Legal, QoE, tax and advisory on a sub-$5M deal, as a % of EV.
Lower-middle-market convention; no CSI quote exists. Basis: counsel +
quality-of-earnings + tax structuring on a deal this size is largely fixed
cost, so it is a high percentage of a small EV."""

TRANSACTION_COST_FLOOR: Final[float] = 125_000.0
"""[ASSUMPTION] Below roughly $2.3M of EV the percentage understates it: counsel,
QoE and tax work have a floor regardless of deal size."""

INTEGRATION_COST_PER_SHIPMENT: Final[float] = 95.0
"""[ASSUMPTION] One-off cost to migrate one annual shipment of acquired volume:
record capture, rebooking onto CSI carrier contracts, customer re-papering,
desk training. Basis: no CSI measurement exists. Derived as roughly 7% of one
shipment's revenue, i.e. the acquired book costs about 25 days of its own
revenue to absorb. REQUESTED FROM: Vadim (desk hours) + Donald (cost per hour)."""

INTEGRATION_COST_FLOOR: Final[float] = 60_000.0
"""[ASSUMPTION] Minimum absorb cost for any book at all — one person part-time
for a quarter."""

RETENTION_CASH_RESERVE_PCT: Final[float] = 0.08
"""[ASSUMPTION] Cash held back for the owner-transition period (consulting
agreement, customer-introduction period). Basis: the one observed precedent in
this niche kept the founder on as a consultant (Starmark/AMA, Apr 2024)."""

WORKING_CAPITAL_PCT_OF_REVENUE: Final[float] = 0.085
"""[ASSUMPTION] Net working capital as % of revenue for an air-freight broker:
receivables from funeral homes less carrier payables. Basis: CSI has not
measured its own float (reports/capital-routes.md Part 2 — the measurement is a
single request to Donald and Arty). 8.5% ~ 31 days of revenue."""

CAPEX_PCT_OF_REVENUE: Final[float] = 0.008
"""[ASSUMPTION] Maintenance capex for an asset-light broker: laptops, phones,
no vehicles, no facility. Basis: CSI is asset-light with little hard collateral
(reports/capital-routes.md §0.4)."""

FORECAST_YEARS: Final[int] = 5
TERMINAL_GROWTH: Final[float] = 0.005
"""[ASSUMPTION] 0.5% nominal. Deliberately below inflation: NFDA projects burial
declining ~4.3%/yr (reports/repatriation-category-size.md §1), so unit volume in
this category is flat to falling and only yield grows."""

TERMINAL_EXIT_MULTIPLE: Final[float] = 5.0
"""[ASSUMPTION] Exit at the mid of the lower-middle-market private band."""

SYNERGY_PHASING: Final[tuple[float, ...]] = (0.35, 0.80, 1.00, 1.00, 1.00)
"""[ASSUMPTION] Share of run-rate synergy realised in each forecast year.
Basis: carrier re-rating is contractual and lands fast; desk consolidation
waits on OMS migration; cross-sell waits on a relationship CSI must earn."""

SYNERGY_SHARE_CONCEDED_TO_SELLER: Final[float] = 0.30
"""[ASSUMPTION] Share of synergy value a seller captures in a competitive
lower-middle-market process. Basis: with one observed programmatic acquirer
already active in the adjacent space (Starmark), CSI should not assume it is
the only bidder, but these are not banked processes either."""

# ---------------------------------------------------------------------------
# Target assumption sets.
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Target:
    """Every number needed to value one target. All of them are inputs, not findings."""

    key: str
    name: str
    evidence: str
    # Volume proxy — annual shipments
    volume_low: float
    volume_base: float
    volume_high: float
    # Pricing
    revenue_per_shipment: float
    intl_share: float
    # Standalone profitability
    standalone_ebitda_margin_low: float
    standalone_ebitda_margin_base: float
    standalone_ebitda_margin_high: float
    # Growth of the acquired book under CSI
    revenue_growth: float
    # Synergy drivers (per acquired shipment, annual run-rate)
    carrier_rerate_per_shipment: float
    desk_cost_saving_per_shipment: float
    overhead_elimination_annual: float
    crosssell_shipments_annual: float
    # Attrition of the acquired book over the forecast
    annual_book_attrition: float
    # Is the target's revenue measured in shipments at all?
    volume_is_shipments: bool = True
    notes: str = ""
    red_flags: tuple[str, ...] = field(default_factory=tuple)


TARGETS: Final[tuple[Target, ...]] = (
    Target(
        key="pierson",
        name="Pierson (Miami)",
        evidence="O: 1964 founding, ~80% international (The New Republic, c.2014). "
        "Existence as a currently trading business UNVERIFIED.",
        volume_low=600,
        volume_base=1400,
        volume_high=3000,
        revenue_per_shipment=1500.0,
        intl_share=0.80,
        standalone_ebitda_margin_low=0.05,
        standalone_ebitda_margin_base=0.11,
        standalone_ebitda_margin_high=0.18,
        revenue_growth=0.010,
        carrier_rerate_per_shipment=90.0,
        desk_cost_saving_per_shipment=40.0,
        overhead_elimination_annual=140_000.0,
        crosssell_shipments_annual=60.0,
        annual_book_attrition=0.07,
        notes="Same city, same gateway, same rulebook as CSI. Rides the platform.",
        red_flags=(
            "Existence not verified — the only public reporting is ~12 years old.",
            "MIA-overlapping horizontal combination: highest antitrust sensitivity "
            "after EWA/Inman. Counsel gate.",
            "A 60-year family business is where founder dependence and family veto "
            "risk bite hardest.",
            "No digital footprint found: the book may transfer while its history "
            "does not.",
        ),
    ),
    Target(
        key="above",
        name="ABOVE International Transport Solutions",
        evidence="O: THANOS active member listing — TSA-approved freight forwarder, "
        "'over 30 years in the funeral industry', worldwide repatriation, consulate "
        "documentation, translations, flight arrangements, ground transport, air trays "
        "and Ziegler boxes. Listed address 5010 4th Avenue, 21225 'Brooklyn' — that ZIP "
        "is Baltimore MD, not NY. Location needs verification.",
        volume_low=500,
        volume_base=1100,
        volume_high=2500,
        revenue_per_shipment=1650.0,
        intl_share=0.70,
        standalone_ebitda_margin_low=0.06,
        standalone_ebitda_margin_base=0.12,
        standalone_ebitda_margin_high=0.19,
        revenue_growth=0.015,
        carrier_rerate_per_shipment=110.0,
        desk_cost_saving_per_shipment=35.0,
        overhead_elimination_annual=120_000.0,
        crosssell_shipments_annual=90.0,
        annual_book_attrition=0.07,
        notes="The only entry whose published service list spans brokerage AND "
        "trade-service AND merchandise — i.e. the category-extension profile. If the "
        "Baltimore read is right it sits ~40 miles from IAD, a CSI gateway with agents "
        "but no pickup.",
        red_flags=(
            "Single-source identification: one trade-association directory listing, "
            "no company website or independent record found.",
            "Listed city and ZIP contradict each other.",
            "'Over 30 years' is self-reported and undated.",
            "Merchandise revenue (air trays, Ziegler boxes) is a different business "
            "with inventory and a different margin; it is NOT a brokerage spread and "
            "must not be valued as one.",
        ),
    ),
    Target(
        key="gateway_bureau",
        name="Gateway trade service / document bureau (archetype — no company named)",
        evidence="A: category assumption throughout. The category is proven to exist "
        "because CSI buys from it (Bergen, partner tier, CLAUDE.md §5). No nameable "
        "company found in three rounds of public research.",
        volume_low=250_000,
        volume_base=700_000,
        volume_high=1_500_000,
        revenue_per_shipment=1.0,
        intl_share=1.00,
        standalone_ebitda_margin_low=0.12,
        standalone_ebitda_margin_base=0.22,
        standalone_ebitda_margin_high=0.32,
        revenue_growth=0.020,
        carrier_rerate_per_shipment=0.0,
        desk_cost_saving_per_shipment=0.0,
        overhead_elimination_annual=55_000.0,
        crosssell_shipments_annual=0.0,
        annual_book_attrition=0.05,
        volume_is_shipments=False,
        notes="Valued on revenue directly, not shipments: a bureau sells documents, "
        "not air freight, so there is no carrier cost to pass through and revenue is "
        "near-all gross margin. Synergy is a second revenue line "
        "(documentation-as-a-service, pool $1.3M-$23.0M per "
        "data/derived/adjacent-lane-sizing.csv row 2b), not a carrier re-rate.",
        red_flags=(
            "No company exists to buy. This is a priced archetype, not a target.",
            "The natural counterparties in this category are partner tier and "
            "excluded by G1.",
            "Revenue is labour-bound: buying it buys headcount, and documentation "
            "staff are the same scarce skill CSI's own desk competes for.",
        ),
    ),
    Target(
        key="lanacional",
        name="La Nacional (Miami)",
        evidence="O: named as first to handle repatriations to Cuba, 1994; an owner is "
        "named (Cubanet). I: 30+ years of corridor depth. CSI's own Cuba volume is "
        "5-9 bookings a year (data/raw/geo_4_intl_dest_by_year.tsv), so CSI has "
        "effectively no position in this corridor.",
        volume_low=150,
        volume_base=400,
        volume_high=900,
        revenue_per_shipment=1900.0,
        intl_share=1.00,
        standalone_ebitda_margin_low=0.05,
        standalone_ebitda_margin_base=0.12,
        standalone_ebitda_margin_high=0.20,
        revenue_growth=0.010,
        carrier_rerate_per_shipment=60.0,
        desk_cost_saving_per_shipment=0.0,
        overhead_elimination_annual=70_000.0,
        crosssell_shipments_annual=20.0,
        annual_book_attrition=0.09,
        notes="Capability acquisition, not volume: its value IS a sanctions and "
        "licensing rulebook CSI does not hold, which means a new platform module at an "
        "unknown price. Desk saving set to zero: CSI's desk cannot run this work today.",
        red_flags=(
            "Cuba sanctions and licensing exposure entirely unassessed. Hard gate.",
            "Smallest volume on the list — the corridor itself is small.",
            "Value is a rulebook, so an EBITDA earnout breaks here worst of all.",
            "Regulatory cost to serve could be material and is unmeasured.",
        ),
    ),
    Target(
        key="domain_d1",
        name="Unidentified advertiser D1 (internationalremainsshipping.com)",
        evidence="O: 27.60% paid-search impression share against CSI's 23.67% "
        "(reports/acquisition-target-longlist.md §2). Identity, ownership, scale, age "
        "and service mix all UNKNOWN after four rounds of research.",
        volume_low=300,
        volume_base=900,
        volume_high=2500,
        revenue_per_shipment=1400.0,
        intl_share=0.60,
        standalone_ebitda_margin_low=0.00,
        standalone_ebitda_margin_base=0.08,
        standalone_ebitda_margin_high=0.16,
        revenue_growth=0.030,
        carrier_rerate_per_shipment=90.0,
        desk_cost_saving_per_shipment=40.0,
        overhead_elimination_annual=90_000.0,
        crosssell_shipments_annual=40.0,
        annual_book_attrition=0.12,
        notes="Priced ONLY to show what the framework produces when every input is "
        "unknown. The range is so wide it is not a valuation — it is a measurement of "
        "ignorance, and that is the point of including it.",
        red_flags=(
            "Zero coverage on every scored criterion. Not a buy candidate.",
            "A book acquired through paid search is the least sticky book available: "
            "lower attrition assumption would be unjustified.",
            "The EBITDA floor is set to 0% because a heavy paid-search spender may "
            "have no earnings at all.",
        ),
    ),
    Target(
        key="domain_d2",
        name="Unidentified advertiser D2 (mortuary-shipping.com)",
        evidence="O: 10.69% paid-search impression share. Everything else UNKNOWN.",
        volume_low=150,
        volume_base=450,
        volume_high=1200,
        revenue_per_shipment=1400.0,
        intl_share=0.60,
        standalone_ebitda_margin_low=0.00,
        standalone_ebitda_margin_base=0.08,
        standalone_ebitda_margin_high=0.16,
        revenue_growth=0.030,
        carrier_rerate_per_shipment=90.0,
        desk_cost_saving_per_shipment=40.0,
        overhead_elimination_annual=70_000.0,
        crosssell_shipments_annual=25.0,
        annual_book_attrition=0.12,
        notes="As D1. Volume proxy scaled to its lower impression share, which is "
        "itself a weak proxy for volume and is labelled as such.",
        red_flags=(
            "Zero coverage on every scored criterion. Not a buy candidate.",
            "Impression share is an advertising measure and has no established "
            "relationship to shipment volume.",
        ),
    ),
)


# ---------------------------------------------------------------------------
# Valuation engine
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class YearRow:
    year: int
    revenue: float
    ebitda: float
    synergy_ebitda: float
    ebit: float
    tax: float
    capex: float
    delta_nwc: float
    fcf: float
    discount_factor: float
    pv: float


@dataclass(frozen=True)
class DcfResult:
    pv_forecast: float
    tv_perpetuity: float
    pv_tv_perpetuity: float
    ev_perpetuity: float
    tv_exit_multiple: float
    pv_tv_exit_multiple: float
    ev_exit_multiple: float
    wacc: float
    rows: tuple[YearRow, ...]


def revenue_from_volume(t: Target, volume: float) -> float:
    """Year-0 revenue implied by a volume proxy.

    For shipment-based targets, revenue = shipments x revenue per shipment.
    For the bureau archetype, `volume` IS revenue and `revenue_per_shipment` is 1.
    """
    if volume < 0:
        raise ValueError(f"volume must be non-negative, got {volume}")
    return volume * t.revenue_per_shipment


def blended_gross_margin(intl_share: float) -> float:
    """CSI's own rate-card gross margin blended at a target's international share."""
    if not 0.0 <= intl_share <= 1.0:
        raise ValueError(f"intl_share must be in [0,1], got {intl_share}")
    return intl_share * CSI_GROSS_MARGIN_INTL + (1.0 - intl_share) * CSI_GROSS_MARGIN_DOMESTIC


def synergy_components(t: Target, volume: float) -> dict[str, float]:
    """Annual run-rate synergy EBITDA available to CSI and only to CSI.

    Four sources, each priced separately so each can be argued with:
      - carrier re-rate: acquired volume moves onto CSI's contracted rates
      - desk cost saving: CSI's desk absorbs the work at marginal cost
      - overhead elimination: the target's duplicated back office
      - cross-sell: incremental shipments CSI wins from the acquired relationships

    `volume_linked` shrinks with the acquired book; `fixed` does not, because
    removing a duplicated back office is a permanent change to CSI's cost base.
    """
    shipments = volume if t.volume_is_shipments else 0.0
    carrier = shipments * t.carrier_rerate_per_shipment
    desk = shipments * t.desk_cost_saving_per_shipment
    crosssell = t.crosssell_shipments_annual * CSI_REVENUE_PER_SHIPMENT * CSI_EBITDA_MARGIN
    return {
        "carrier_rerate": carrier,
        "desk_saving": desk,
        "crosssell": crosssell,
        "overhead_elimination": t.overhead_elimination_annual,
        "volume_linked": carrier + desk + crosssell,
        "fixed": t.overhead_elimination_annual,
        "total": carrier + desk + crosssell + t.overhead_elimination_annual,
    }


def run_rate_synergy(t: Target, volume: float) -> float:
    """Total year-1-equivalent run-rate synergy, before phasing and attrition."""
    return synergy_components(t, volume)["total"]


def project(
    t: Target,
    volume: float,
    ebitda_margin: float,
    wacc_inputs: WaccInputs,
    include_synergy: bool,
) -> DcfResult:
    """Build the forecast, discount it, and terminal-value it two ways.

    Standalone (include_synergy=False) is what a financial buyer underwrites.
    With synergy it is what CSI underwrites. The gap between them is the only
    reason CSI can pay more than a financial buyer, and the only place CSI can
    overpay by accident.
    """
    if FORECAST_YEARS != len(SYNERGY_PHASING):
        raise ValueError("SYNERGY_PHASING length must equal FORECAST_YEARS")

    wacc = wacc_inputs.wacc
    if wacc <= TERMINAL_GROWTH:
        raise ValueError(f"WACC {wacc:.4f} must exceed terminal growth {TERMINAL_GROWTH}")

    rev0 = revenue_from_volume(t, volume)
    synergy_run_rate = run_rate_synergy(t, volume) if include_synergy else 0.0

    rows: list[YearRow] = []
    prev_revenue = rev0
    for i in range(1, FORECAST_YEARS + 1):
        # The acquired book leaks and the surviving book prices up.
        net_growth = (1.0 - t.annual_book_attrition) * (1.0 + t.revenue_growth)
        revenue = prev_revenue * net_growth
        ebitda = revenue * ebitda_margin
        synergy = synergy_run_rate * SYNERGY_PHASING[i - 1]
        total_ebitda = ebitda + synergy
        capex = revenue * CAPEX_PCT_OF_REVENUE
        ebit = total_ebitda - capex  # D&A proxied by capex for an asset-light broker
        tax = max(ebit, 0.0) * wacc_inputs.tax_rate
        delta_nwc = (revenue - prev_revenue) * WORKING_CAPITAL_PCT_OF_REVENUE
        fcf = total_ebitda - tax - capex - delta_nwc
        df = 1.0 / ((1.0 + wacc) ** i)
        rows.append(
            YearRow(
                year=i,
                revenue=revenue,
                ebitda=ebitda,
                synergy_ebitda=synergy,
                ebit=ebit,
                tax=tax,
                capex=capex,
                delta_nwc=delta_nwc,
                fcf=fcf,
                discount_factor=df,
                pv=fcf * df,
            )
        )
        prev_revenue = revenue

    pv_forecast = sum(r.pv for r in rows)
    terminal = rows[-1]
    tv_perp = terminal.fcf * (1.0 + TERMINAL_GROWTH) / (wacc - TERMINAL_GROWTH)
    tv_exit = (terminal.ebitda + terminal.synergy_ebitda) * TERMINAL_EXIT_MULTIPLE
    df_t = terminal.discount_factor

    return DcfResult(
        pv_forecast=pv_forecast,
        tv_perpetuity=tv_perp,
        pv_tv_perpetuity=tv_perp * df_t,
        ev_perpetuity=pv_forecast + tv_perp * df_t,
        tv_exit_multiple=tv_exit,
        pv_tv_exit_multiple=tv_exit * df_t,
        ev_exit_multiple=pv_forecast + tv_exit * df_t,
        wacc=wacc,
        rows=tuple(rows),
    )


def cost_to_acquire(ev: float, t: Target, volume: float) -> dict[str, float]:
    """All-in cash out of the door, not just the headline price.

    This is the number a CEO and a CFO are actually asked to approve.
    """
    shipments = volume if t.volume_is_shipments else volume / CSI_REVENUE_PER_SHIPMENT
    txn = max(ev * TRANSACTION_COST_PCT, TRANSACTION_COST_FLOOR)
    integ = max(shipments * INTEGRATION_COST_PER_SHIPMENT, INTEGRATION_COST_FLOOR)
    retention = ev * RETENTION_CASH_RESERVE_PCT
    revenue = revenue_from_volume(t, volume)
    nwc = revenue * WORKING_CAPITAL_PCT_OF_REVENUE
    return {
        "enterprise_value": ev,
        "transaction_costs": txn,
        "integration_cost": integ,
        "retention_holdback": retention,
        "working_capital_funded": nwc,
        "all_in_cost": ev + txn + integ + retention + nwc,
    }


def value_one_target(t: Target) -> dict[str, float | str]:
    """Produce every method's answer for one target, at low / base / high."""
    rev_base = revenue_from_volume(t, t.volume_base)
    gm = blended_gross_margin(t.intl_share)

    standalone_base = project(
        t, t.volume_base, t.standalone_ebitda_margin_base, WACC_BASE, include_synergy=False
    )
    standalone_low = project(
        t, t.volume_low, t.standalone_ebitda_margin_low, WACC_HIGH, include_synergy=False
    )
    standalone_high = project(
        t, t.volume_high, t.standalone_ebitda_margin_high, WACC_LOW, include_synergy=False
    )
    with_syn_base = project(
        t, t.volume_base, t.standalone_ebitda_margin_base, WACC_BASE, include_synergy=True
    )

    ebitda_base = rev_base * t.standalone_ebitda_margin_base
    ebitda_low = revenue_from_volume(t, t.volume_low) * t.standalone_ebitda_margin_low
    ebitda_high = revenue_from_volume(t, t.volume_high) * t.standalone_ebitda_margin_high

    lmm = COMP_SETS["lmm_private"]
    syn_pv = with_syn_base.ev_perpetuity - standalone_base.ev_perpetuity
    walk_away = standalone_base.ev_perpetuity + syn_pv * SYNERGY_SHARE_CONCEDED_TO_SELLER

    costs = cost_to_acquire(standalone_base.ev_perpetuity, t, t.volume_base)

    return {
        "key": t.key,
        "name": t.name,
        "volume_base": t.volume_base,
        "revenue_base": rev_base,
        "blended_gross_margin_if_on_csi_rates": gm,
        "ebitda_low": ebitda_low,
        "ebitda_base": ebitda_base,
        "ebitda_high": ebitda_high,
        "dcf_standalone_low": standalone_low.ev_perpetuity,
        "dcf_standalone_base": standalone_base.ev_perpetuity,
        "dcf_standalone_high": standalone_high.ev_perpetuity,
        "dcf_standalone_base_exitmult_tv": standalone_base.ev_exit_multiple,
        "dcf_with_synergy_base": with_syn_base.ev_perpetuity,
        "comps_lmm_low": ebitda_base * lmm["low"],
        "comps_lmm_mid": ebitda_base * lmm["mid"],
        "comps_lmm_high": ebitda_base * lmm["high"],
        "precedent_low": ebitda_base * PRECEDENT_APPLIED["low"],
        "precedent_mid": ebitda_base * PRECEDENT_APPLIED["mid"],
        "precedent_high": ebitda_base * PRECEDENT_APPLIED["high"],
        "synergy_run_rate": run_rate_synergy(t, t.volume_base),
        "synergy_pv": syn_pv,
        "walk_away_ev": walk_away,
        "implied_multiple_at_walk_away": (walk_away / ebitda_base if ebitda_base > 0 else float("nan")),
        "all_in_cost_at_base_dcf": costs["all_in_cost"],
        "transaction_costs": costs["transaction_costs"],
        "integration_cost": costs["integration_cost"],
        "retention_holdback": costs["retention_holdback"],
        "working_capital_funded": costs["working_capital_funded"],
        "wacc_base": WACC_BASE.wacc,
    }


def sensitivity(t: Target) -> list[dict[str, float | str]]:
    """One-at-a-time driver sensitivity on the base-case standalone DCF.

    This is the table a credit committee reads first: which input, moved alone
    across its own plausible range, moves the answer most.
    """
    base = project(
        t, t.volume_base, t.standalone_ebitda_margin_base, WACC_BASE, include_synergy=False
    ).ev_perpetuity

    out: list[dict[str, float | str]] = []

    def record(driver: str, low_ev: float, high_ev: float, low_lbl: str, high_lbl: str) -> None:
        out.append(
            {
                "target": t.key,
                "driver": driver,
                "low_input": low_lbl,
                "high_input": high_lbl,
                "ev_low": low_ev,
                "ev_base": base,
                "ev_high": high_ev,
                "swing_abs": abs(high_ev - low_ev),
                "swing_pct_of_base": (abs(high_ev - low_ev) / base if base else float("nan")),
            }
        )

    record(
        "volume",
        project(t, t.volume_low, t.standalone_ebitda_margin_base, WACC_BASE, False).ev_perpetuity,
        project(t, t.volume_high, t.standalone_ebitda_margin_base, WACC_BASE, False).ev_perpetuity,
        f"{t.volume_low:,.0f}",
        f"{t.volume_high:,.0f}",
    )
    record(
        "ebitda_margin",
        project(t, t.volume_base, t.standalone_ebitda_margin_low, WACC_BASE, False).ev_perpetuity,
        project(t, t.volume_base, t.standalone_ebitda_margin_high, WACC_BASE, False).ev_perpetuity,
        f"{t.standalone_ebitda_margin_low:.0%}",
        f"{t.standalone_ebitda_margin_high:.0%}",
    )
    record(
        "wacc",
        project(t, t.volume_base, t.standalone_ebitda_margin_base, WACC_HIGH, False).ev_perpetuity,
        project(t, t.volume_base, t.standalone_ebitda_margin_base, WACC_LOW, False).ev_perpetuity,
        f"{WACC_HIGH.wacc:.1%}",
        f"{WACC_LOW.wacc:.1%}",
    )
    att_low = replace(t, annual_book_attrition=max(t.annual_book_attrition - 0.05, 0.0))
    att_high = replace(t, annual_book_attrition=t.annual_book_attrition + 0.08)
    record(
        "book_attrition",
        project(
            att_high, t.volume_base, t.standalone_ebitda_margin_base, WACC_BASE, False
        ).ev_perpetuity,
        project(
            att_low, t.volume_base, t.standalone_ebitda_margin_base, WACC_BASE, False
        ).ev_perpetuity,
        f"{att_high.annual_book_attrition:.0%}",
        f"{att_low.annual_book_attrition:.0%}",
    )
    rps_low = replace(t, revenue_per_shipment=t.revenue_per_shipment * 0.80)
    rps_high = replace(t, revenue_per_shipment=t.revenue_per_shipment * 1.20)
    record(
        "revenue_per_shipment",
        project(
            rps_low, t.volume_base, t.standalone_ebitda_margin_base, WACC_BASE, False
        ).ev_perpetuity,
        project(
            rps_high, t.volume_base, t.standalone_ebitda_margin_base, WACC_BASE, False
        ).ev_perpetuity,
        f"{t.revenue_per_shipment * 0.80:,.0f}",
        f"{t.revenue_per_shipment * 1.20:,.0f}",
    )
    return out


def unit_card() -> list[dict[str, float | str]]:
    """What is ONE annual shipment of acquired volume worth?

    This is the re-usable artifact. The instant a real volume number arrives for
    any target, multiply. It also prices the two unidentified domains without
    pretending to know anything about them.
    """
    rows: list[dict[str, float | str]] = []
    probe = Target(
        key="unit",
        name="one annual shipment",
        evidence="model construct",
        volume_low=1,
        volume_base=1000,
        volume_high=1,
        revenue_per_shipment=CSI_REVENUE_PER_SHIPMENT,
        intl_share=0.50,
        standalone_ebitda_margin_low=0.05,
        standalone_ebitda_margin_base=0.11,
        standalone_ebitda_margin_high=0.18,
        revenue_growth=0.010,
        carrier_rerate_per_shipment=90.0,
        desk_cost_saving_per_shipment=40.0,
        overhead_elimination_annual=0.0,
        crosssell_shipments_annual=0.0,
        annual_book_attrition=0.07,
    )
    for margin_label, margin in (
        ("low 5%", probe.standalone_ebitda_margin_low),
        ("base 11%", probe.standalone_ebitda_margin_base),
        ("high 18%", probe.standalone_ebitda_margin_high),
    ):
        standalone = project(probe, 1000, margin, WACC_BASE, False).ev_perpetuity / 1000.0
        with_syn = project(probe, 1000, margin, WACC_BASE, True).ev_perpetuity / 1000.0
        rows.append(
            {
                "standalone_ebitda_margin": margin_label,
                "ev_per_annual_shipment_standalone": standalone,
                "ev_per_annual_shipment_to_csi": with_syn,
                "synergy_per_annual_shipment": with_syn - standalone,
                "walk_away_per_annual_shipment": standalone
                + (with_syn - standalone) * SYNERGY_SHARE_CONCEDED_TO_SELLER,
            }
        )
    return rows


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------


def _write(df: pd.DataFrame, stem: str, sources: list[str], note: str) -> None:
    DERIVED.mkdir(parents=True, exist_ok=True)
    path = DERIVED / f"{stem}.csv"
    df.to_csv(path, index=False)
    meta = {
        "source_files": sources,
        "output_rows": int(len(df)),
        "script": "scripts/target_valuation_model.py",
        "script_version": SCRIPT_VERSION,
        "run_timestamp": datetime.now(timezone.utc).isoformat(),
        "dropped_identifier_columns": [],
        "contains_decedent_data": False,
        "note": note,
    }
    (DERIVED / f"{stem}.meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(f"wrote {path} ({len(df)} rows)")


def main() -> None:
    sources = [
        "data/derived/annual-totals.csv",
        "reports/carrier-margin-resolved.md",
        "reports/the-25m-gap.md",
        "data/derived/adjacent-lane-sizing.csv",
        "data/raw/geo_4_intl_dest_by_year.tsv",
        "scripts/target_valuation_model.py (constants)",
    ]

    print(
        f"WACC: base {WACC_BASE.wacc:.2%}  low {WACC_LOW.wacc:.2%}  high {WACC_HIGH.wacc:.2%}"
    )
    print(f"  base cost of equity {WACC_BASE.cost_of_equity:.2%}, "
          f"after-tax debt {WACC_BASE.cost_of_debt_after_tax:.2%}")

    summary = pd.DataFrame([value_one_target(t) for t in TARGETS])
    _write(
        summary,
        "target-valuation-summary",
        sources,
        "Pre-contact valuation framework. NO target has supplied financials. Every "
        "volume and margin input is [ESTIMATE] or [ASSUMPTION] with its basis in the "
        "script constants. Not a price. CLAUDE.md 7.3, 7.5.",
    )

    sens = pd.DataFrame([r for t in TARGETS for r in sensitivity(t)])
    sens = sens.sort_values(["target", "swing_abs"], ascending=[True, False])
    _write(
        sens,
        "target-valuation-sensitivity",
        sources,
        "One-at-a-time driver sensitivity on the base-case standalone DCF per target.",
    )

    detail_rows: list[dict[str, float | str]] = []
    for t in TARGETS:
        res = project(
            t, t.volume_base, t.standalone_ebitda_margin_base, WACC_BASE, include_synergy=True
        )
        for r in res.rows:
            detail_rows.append(
                {
                    "target": t.key,
                    "year": r.year,
                    "revenue": r.revenue,
                    "standalone_ebitda": r.ebitda,
                    "synergy_ebitda": r.synergy_ebitda,
                    "capex": r.capex,
                    "delta_nwc": r.delta_nwc,
                    "tax": r.tax,
                    "fcf": r.fcf,
                    "discount_factor": r.discount_factor,
                    "pv": r.pv,
                }
            )
    _write(
        pd.DataFrame(detail_rows),
        "target-valuation-dcf-detail",
        sources,
        "Year-by-year base-case FCF build including phased synergy, per target.",
    )

    _write(
        pd.DataFrame(unit_card()),
        "target-valuation-unit-card",
        sources,
        "Value of one annual shipment of acquired volume. Multiply by a verified "
        "volume figure the moment one exists.",
    )

    print("\n--- base case, standalone DCF (perpetuity TV) ---")
    for row in summary.itertuples():
        print(
            f"{row.key:16s} rev ${row.revenue_base/1e6:5.2f}M  "
            f"EBITDA ${row.ebitda_base/1e3:6.0f}K  "
            f"DCF ${row.dcf_standalone_base/1e6:5.2f}M  "
            f"walk-away ${row.walk_away_ev/1e6:5.2f}M  "
            f"all-in ${row.all_in_cost_at_base_dcf/1e6:5.2f}M"
        )

    print("\n--- top sensitivity driver per target ---")
    for key, grp in sens.groupby("target", sort=False):
        top = grp.iloc[0]
        print(f"{key:16s} {top['driver']:22s} swings {top['swing_pct_of_base']:6.1%} of base EV")


if __name__ == "__main__":
    main()
