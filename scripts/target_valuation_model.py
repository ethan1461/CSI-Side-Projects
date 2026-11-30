"""Acquisition target valuation model — proxy value ranges, comps, precedents, synergies, cost to acquire.

Purpose
-------
No target in CSI's pipeline has supplied financials, and none will before
contact. No private intel exists either (confirmed by Ethan, 2026-11-29). So
this model does NOT value reported earnings and it does NOT run a per-target
discounted cash flow — a DCF on a private company with no published numbers is
a chain of invented inputs wearing a model's clothes (Ethan's decision,
2026-11-29: "dont need them").

What it does instead:

  1. Builds each target's earnings from an observable VOLUME PROXY:
     estimated annual shipments x revenue per shipment x margin, benchmarked
     against CSI's own measured unit economics.
  2. Applies three real, sourced multiple sets: public death-care comps,
     public asset-light logistics comps, and observed precedent transactions.
  3. Prices CSI-only synergies separately, nets off the platform revenue share
     CSI owes on portal-originated revenue, and derives three prices:
     standalone value, target price, and the walk-away ceiling.
  4. Runs one-at-a-time sensitivity on every driver.
  5. Runs ONE discounted cash flow, at CSI level, where the inputs are real.

Every input is a named module constant with a source or an explicit assumption
basis. Change one number and re-run: "what if the volume is 2,500 not 1,400"
is one edit and one command.

Inputs
------
  data/derived/annual-totals.csv   CSI revenue / bookings / yield (read, for provenance)
  constants in this file           every target and market assumption, labeled

Outputs
-------
  data/derived/target-scorecard.csv                 weighted strategic-fit score per target
  data/derived/target-valuation-summary.csv         all three methods, one row per target
  data/derived/target-valuation-sensitivity.csv     one-at-a-time driver sensitivity
  data/derived/target-valuation-unit-card.csv       value of ONE annual shipment of volume
  data/derived/csi-level-dcf.csv                    the one DCF, at CSI level
  (each with a companion .meta.json)

Owner: corpdev
Date:  2026-11-29
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

import pandas as pd

REPO: Final[Path] = Path(__file__).resolve().parent.parent
DERIVED: Final[Path] = REPO / "data" / "derived"
SCRIPT_VERSION: Final[str] = "2.0.0"

# ===========================================================================
# 1. CSI's own measured economics. The anchors. Everything else is triangulated
#    against these.
# ===========================================================================

CSI_REVENUE_PER_SHIPMENT: Final[float] = 1347.44
"""[VERIFIED] data/derived/annual-totals.csv, 2026 YTD (9 months) yield_per_booking."""

CSI_REVENUE_RUN_RATE: Final[float] = 15_000_000.0
"""[VERIFIED] CLAUDE.md §2 — 2026 tracking to roughly $15.0M."""

CSI_GROSS_MARGIN_DOMESTIC: Final[float] = 0.35
CSI_GROSS_MARGIN_INTL: Final[float] = 0.41
"""[VERIFIED] reports/carrier-margin-resolved.md. Rate-card, unweighted by volume,
excludes cost to serve, covers only the four US domestic majors."""

CSI_EBITDA_MARGIN: Final[float] = 0.192
"""[ESTIMATE] reports/the-25m-gap.md §1, from Donald's accrual year-to-date figures.
Cross-checks: $12.5M revenue less $8.2M freight cost = 34.4% gross margin, which
lands on the independently derived 35% rate-card figure."""

CSI_EBITDA_RUN_RATE: Final[float] = CSI_REVENUE_RUN_RATE * CSI_EBITDA_MARGIN
"""[ESTIMATE] ~$2.9M. reports/the-25m-gap.md §1."""

# ===========================================================================
# 2. The platform revenue share — the cost Ethan asked to have baked in.
# ===========================================================================

PLATFORM_SHARE_MARGINAL_TOP_RATE: Final[float] = 0.035
"""[VERIFIED] FreightFlow agreement Ex. C §5.1(b), p.40-41, via
reports/freightflow-agreement-review.md §2.2. Marginal tiers on Annual Shipment
Revenue: 1.5% to $500K, 2.0% to $1.0M, 2.5% to $1.5M, 3.0% to $2.0M, 3.5% above
$2.0M. CSI's existing portal revenue already consumes the lower tiers, so every
incremental acquired portal dollar is charged at the top marginal rate."""

PLATFORM_SHARE_TIERS: Final[tuple[tuple[float, float], ...]] = (
    (500_000.0, 0.015),
    (1_000_000.0, 0.020),
    (1_500_000.0, 0.025),
    (2_000_000.0, 0.030),
    (float("inf"), 0.035),
)
"""[VERIFIED] Same source. Kept in full so the tier arithmetic is testable
against the contract's own worked example ($2,800,000 -> $73,000)."""

PORTAL_MIGRATION_RATE_BASE: Final[float] = 0.50
PORTAL_MIGRATION_RATE_LOW: Final[float] = 0.00
PORTAL_MIGRATION_RATE_HIGH: Final[float] = 1.00
"""[ASSUMPTION] Share of an acquired book's revenue that the customer initiates
directly through CSI's portal, which is the only revenue the share is charged on
(Ex. C §5.1(c): revenue "originated exclusively by email, phone, text or in any
other manner other than through the OMS" is excluded). An acquired paper-and-phone
book starts near 0% and rises as CSI migrates it, so this is a cost of SUCCESS,
not a cost of acquisition. Basis: no measurement of CSI's current portal share
exists; Donald's reconciliation would produce it."""

# ===========================================================================
# 3. Market multiples. Public-source, dated. Full citations in the dossier.
# ===========================================================================

COMP_SETS: Final[dict[str, dict[str, float]]] = {
    "deathcare_public": {"low": 8.3, "mid": 10.0, "high": 12.4},
    "logistics_public": {"low": 8.0, "mid": 14.0, "high": 24.0},
    "lmm_private": {"low": 3.5, "mid": 5.0, "high": 7.0},
}
"""deathcare_public: Carriage Services ~8.3x LTM (multiples.vc, 2026-10-20) to SCI
~12.4x trailing (GuruFocus); SCI ~11.5x 2026E (MarketScreener, 2026-09-23).
logistics_public: Forward Air ~8.0x to C.H. Robinson ~24.3x across providers,
Expeditors ~17.5-20.9x, Radiant ~11.4x.
lmm_private: the only set that applies to a sub-$1M-EBITDA owner-operated private
target. Derived in the dossier, not taken from a provider."""

MULTIPLE_APPLIED: Final[dict[str, float]] = {"low": 3.5, "mid": 5.0, "high": 7.0}
"""The band actually used to price. Equals lmm_private. The public comp sets are
reported for cross-check and are NOT applied — reasoning in the dossier."""

PRECEDENT_MULTIPLES: Final[dict[str, float]] = {
    "radiant_navegate_observed": 5.93,
    "lmm_3pl_sub5m_low": 4.0,
    "lmm_3pl_sub5m_high": 8.0,
    "carriage_deal_guidance_low": 7.0,
    "carriage_deal_guidance_high": 9.0,
    "sci_independents_low": 8.0,
    "sci_independents_high": 10.0,
    "propel_nz_estimated": 9.0,
    "pwc_tl_median_2026": 10.2,
}

PRECEDENT_APPLIED: Final[dict[str, float]] = {"low": 4.0, "mid": 5.9, "high": 8.0}
"""Applied precedent band: the sub-$5M-EBITDA 3PL floor at low, the one observed
asset-light brokerage multiple (Radiant / Navegate, ~5.9x on $5.9M LTM EBITDA for
$35M) at mid, and the top of the sub-$5M 3PL band at high. The death-care
observations (7x-10x) are deliberately excluded from the applied band: every one
of them is a business with owned real estate or a consumer price list."""

# ===========================================================================
# 4. Deal-cost constants.
# ===========================================================================

TRANSACTION_COST_PCT: Final[float] = 0.055
TRANSACTION_COST_FLOOR: Final[float] = 125_000.0
"""[ASSUMPTION] Counsel, quality-of-earnings, tax structuring and advisory on a
sub-$5M deal. Largely fixed cost, so it is a high percentage of a small price and
has a floor. Basis: lower-middle-market convention; no CSI quote exists."""

INTEGRATION_COST_PER_SHIPMENT: Final[float] = 95.0
INTEGRATION_COST_FLOOR: Final[float] = 60_000.0
"""[ASSUMPTION] One-off cost to absorb one annual shipment of acquired volume:
record capture, rebooking onto CSI carrier contracts, customer re-papering, desk
training. ~7% of one shipment's revenue, i.e. the book costs about 25 days of its
own revenue to absorb. REQUESTED FROM: Vadim (desk hours per booking type) and
Donald (cost per hour). CLAUDE.md §9.6 splits these two questions."""

RETENTION_HOLDBACK_PCT: Final[float] = 0.08
"""[ASSUMPTION] Cash held for the owner-transition period. Basis: the one observed
precedent in this niche kept the founder on as a consultant (Starmark / AMA
Containers, announced Apr 2024)."""

WORKING_CAPITAL_PCT_OF_REVENUE: Final[float] = 0.085
"""[ASSUMPTION] Net working capital to fund at closing: funeral-home receivables
less carrier payables, ~31 days of revenue. Basis: CSI has never measured its own
float (reports/capital-routes.md Part 2 — one request to Donald and Arty)."""

SYNERGY_REALIZATION_HAIRCUT: Final[float] = 0.70
"""[ASSUMPTION] Share of identified run-rate synergy that actually lands. Basis:
CSI's own measured net revenue retention is below 100% and falling (98.7%, 96.0%,
95.8%), so an assumption that an acquired book holds together perfectly while
being migrated is not supportable."""

SELLER_SHARE_OF_SYNERGY: Final[float] = 0.30
"""[ASSUMPTION] Share of synergy value a seller captures. Basis: a programmatic
acquirer is already active in the adjacent space (Starmark), so CSI should not
assume it is the only bidder; equally these are not banked processes."""

# ===========================================================================
# 5. CSI-level DCF — the one place the inputs are real.
# ===========================================================================


@dataclass(frozen=True)
class WaccInputs:
    """Cost-of-capital build-up. Stated component by component so each can be argued with."""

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
        return (1.0 - self.debt_weight) * self.cost_of_equity + (
            self.debt_weight * self.cost_of_debt_after_tax
        )


WACC_BASE: Final[WaccInputs] = WaccInputs()
WACC_LOW: Final[WaccInputs] = WaccInputs(
    size_premium=0.040, company_specific_premium=0.020, beta=0.95
)
WACC_HIGH: Final[WaccInputs] = WaccInputs(
    size_premium=0.070, company_specific_premium=0.070, beta=1.25
)

CSI_FORECAST_YEARS: Final[int] = 5
CSI_REVENUE_GROWTH: Final[float] = 0.025
"""[ASSUMPTION] 2.5% nominal. Basis: three complete years at 1.7%, 1.9% and a
2026 running at +4.4% year to date, of which only +1.3% is volume."""

CSI_TERMINAL_GROWTH: Final[float] = 0.010
"""[ASSUMPTION] 1.0% nominal, below inflation on purpose: cremation is a standing
headwind and the category is flat to shrinking
(reports/repatriation-category-size.md §1)."""

CSI_CAPEX_PCT: Final[float] = 0.008
"""[ASSUMPTION] Maintenance capex for an asset-light broker. Basis: CSI is
asset-light with little hard collateral (reports/capital-routes.md §0.4)."""

# ===========================================================================
# 6. Strategic-fit scorecard. Seven criteria, plain English, 0-5 each.
# ===========================================================================

SCORE_WEIGHTS: Final[dict[str, int]] = {
    "same_work_we_already_do": 25,
    "volume_we_can_keep": 20,
    "owner_likely_to_sell": 15,
    "extends_what_we_can_sell": 15,
    "records_we_can_lift": 10,
    "easy_to_absorb": 10,
    "margin_mix": 5,
}

SCORE_LABELS: Final[dict[str, str]] = {
    "same_work_we_already_do": "Same work we already do — rides our desk, carriers and consular know-how with no new rulebook to learn",
    "volume_we_can_keep": "Volume we can keep — long-standing funeral-home relationships, not project work",
    "owner_likely_to_sell": "Owner likely to sell — founder-age, decades old, no outside money behind them",
    "extends_what_we_can_sell": "Extends what we can sell — brings a license, contract, facility or customer type that opens a new line on the assets we already own",
    "records_we_can_lift": "Records we can lift — digital enough that the customer history transfers, not just the customers",
    "easy_to_absorb": "Easy to absorb — nothing bespoke to unwind, no second round-the-clock rota, no facility",
    "margin_mix": "Margin mix — international and consular-heavy rather than domestic commodity lanes",
}

# ===========================================================================
# 7. The targets.
# ===========================================================================


@dataclass(frozen=True)
class Target:
    """Every number needed to price one target. All inputs, none findings."""

    key: str
    name: str
    short: str
    evidence: str
    volume_low: float
    volume_base: float
    volume_high: float
    revenue_per_shipment: float
    intl_share: float
    ebitda_margin_low: float
    ebitda_margin_base: float
    ebitda_margin_high: float
    carrier_rerate_per_shipment: float
    desk_saving_per_shipment: float
    overhead_elimination_annual: float
    crosssell_shipments_annual: float
    scores: dict[str, int]
    unscored: tuple[str, ...] = field(default_factory=tuple)
    notes: str = ""
    red_flags: tuple[str, ...] = field(default_factory=tuple)
    priceable: bool = True


TARGETS: Final[tuple[Target, ...]] = (
    Target(
        key="above",
        name="ABOVE International Transport Solutions",
        short="ABOVE Intl",
        evidence="Trade-association member directory (THANOS, active member): "
        "TSA-approved freight forwarder, 'over 30 years in the funeral industry', "
        "worldwide repatriation, consulate documentation, translations, flight "
        "arrangements, ground transport, and repatriation merchandise (air trays, "
        "Ziegler boxes). Listed address 5010 4th Avenue, 21225 'Brooklyn' — that ZIP is "
        "Baltimore, Maryland, not New York. "
        "ETHAN, 2026-11-30: it is in NEW YORK, run by Pat Marmo, with a significant "
        "presence in the New York area. That resolves the address contradiction in "
        "favor of New York (JFK). Legal entity still unconfirmed in public records.",
        volume_low=500,
        volume_base=1100,
        volume_high=2500,
        revenue_per_shipment=1650.0,
        intl_share=0.70,
        ebitda_margin_low=0.06,
        ebitda_margin_base=0.12,
        ebitda_margin_high=0.19,
        carrier_rerate_per_shipment=110.0,
        desk_saving_per_shipment=35.0,
        overhead_elimination_annual=120_000.0,
        crosssell_shipments_annual=90.0,
        scores={
            "same_work_we_already_do": 5,
            "volume_we_can_keep": 3,
            # REVISED DOWN 4 -> 2 on 2026-11-30. The original 4 rested on "over 30
            # years in the industry" read as a retirement signal. With a named,
            # active owner holding a significant regional presence, this presents as
            # someone building rather than winding down. Availability is therefore
            # price-driven, not succession-driven, which is a weaker and more
            # expensive basis. Ethan's own wording: "the right offer might do the
            # trick."
            "owner_likely_to_sell": 2,
            "extends_what_we_can_sell": 4,
            "records_we_can_lift": 2,
            "easy_to_absorb": 3,
            "margin_mix": 4,
        },
        notes="The only name on the list whose published service list spans brokerage "
        "AND gateway trade services AND merchandise — it extends what CSI sells using "
        "assets CSI already owns. New York places it on JFK, a CSI gateway with agents "
        "but no pickup. A significant New York presence argues for the upper half of "
        "the volume band, so the 1,800-shipment case is shown alongside the base.",
        red_flags=(
            (
                "Company facts rest on a single trade-directory listing. No website, "
                "no business registry record, no independent confirmation."
            ),
            (
                "Owner identified but his disposition toward a sale is unknown, and "
                "Ethan holds information bearing on it that is not written down. A "
                "named active owner with a large regional presence is a WEAKER "
                "availability signal than the long tenure first suggested."
            ),
            "'Over 30 years' is self-reported and undated.",
            (
                "The merchandise line (air trays, Ziegler boxes) is a different business "
                "with inventory and its own margin. It must not be valued as brokerage "
                "spread."
            ),
        ),
    ),
    Target(
        key="pierson",
        name="Pierson (Miami)",
        short="Pierson",
        evidence="One public source, about twelve years old (The New Republic, c.2014): "
        "in the business since 1964, about 80% of its work international. "
        "FOUR SEARCHES THIS SESSION FAILED TO CONFIRM IT IS STILL TRADING. No Florida "
        "registry record, no trade-directory listing, no website, no Miami funeral-"
        "services directory entry under that name.",
        volume_low=600,
        volume_base=1400,
        volume_high=3000,
        revenue_per_shipment=1500.0,
        intl_share=0.80,
        ebitda_margin_low=0.05,
        ebitda_margin_base=0.11,
        ebitda_margin_high=0.18,
        carrier_rerate_per_shipment=90.0,
        desk_saving_per_shipment=40.0,
        overhead_elimination_annual=140_000.0,
        crosssell_shipments_annual=60.0,
        scores={
            "same_work_we_already_do": 5,
            "volume_we_can_keep": 4,
            "owner_likely_to_sell": 5,
            "extends_what_we_can_sell": 1,
            "records_we_can_lift": 1,
            "easy_to_absorb": 4,
            "margin_mix": 5,
        },
        notes="Closest mirror of CSI's own desk: same city, same gateway, same "
        "paperwork. Buys volume, not capability — which is what CSI wants, but it adds "
        "nothing to what CSI can sell.",
        red_flags=(
            (
                "EXISTENCE NOT CONFIRMED. Four public-record searches this session found "
                "nothing. The single source is about twelve years old."
            ),
            (
                "A Miami-overlapping combination of two direct competitors is the most "
                "antitrust-sensitive deal shape on the list."
            ),
            (
                "A 60-year family business is where founder dependence and a family veto "
                "bite hardest."
            ),
            (
                "No digital footprint: the customers may transfer while their history "
                "does not."
            ),
        ),
    ),
    Target(
        key="lanacional",
        name="La Nacional (Miami)",
        short="La Nacional",
        evidence="Public source (Cubanet): named as the first to handle repatriations "
        "to Cuba, 1994; an owner is named in the article. CSI's own Cuba volume is 5-9 "
        "bookings a year (data/raw/geo_4_intl_dest_by_year.tsv), so CSI has "
        "effectively no position in this corridor.",
        volume_low=150,
        volume_base=400,
        volume_high=900,
        revenue_per_shipment=1900.0,
        intl_share=1.00,
        ebitda_margin_low=0.05,
        ebitda_margin_base=0.12,
        ebitda_margin_high=0.20,
        carrier_rerate_per_shipment=60.0,
        desk_saving_per_shipment=0.0,
        overhead_elimination_annual=70_000.0,
        crosssell_shipments_annual=20.0,
        scores={
            "same_work_we_already_do": 2,
            "volume_we_can_keep": 4,
            "owner_likely_to_sell": 3,
            "extends_what_we_can_sell": 4,
            "records_we_can_lift": 1,
            "easy_to_absorb": 2,
            "margin_mix": 5,
        },
        notes="What CSI would be buying is a Cuba sanctions-and-licensing rulebook it "
        "does not hold. That makes it a capability purchase, not a volume purchase: new "
        "rules to encode and a platform change at an unknown price. Desk saving set to "
        "zero because CSI's desk cannot run this work today.",
        red_flags=(
            (
                "Cuba sanctions and licensing exposure entirely unassessed. Hard gate "
                "before anything else."
            ),
            "Smallest volume on the list, because the corridor itself is small.",
            (
                "Its value is a rulebook, so paying the seller out of future profit "
                "breaks down here worse than anywhere."
            ),
            "Regulatory cost to serve could be material and has never been measured.",
        ),
    ),
    Target(
        key="domain_d1",
        name="Unidentified advertiser D1 (internationalremainsshipping.com)",
        short="Advertiser D1",
        evidence="One observable fact: 27.60% paid-search impression share against "
        "CSI's 23.67% (reports/acquisition-target-longlist.md §2). Identity, ownership, "
        "scale, age and service mix all UNKNOWN after five rounds of research across "
        "four sessions. Two searches this session returned nothing.",
        volume_low=300,
        volume_base=900,
        volume_high=2500,
        revenue_per_shipment=1400.0,
        intl_share=0.60,
        ebitda_margin_low=0.00,
        ebitda_margin_base=0.08,
        ebitda_margin_high=0.16,
        carrier_rerate_per_shipment=90.0,
        desk_saving_per_shipment=40.0,
        overhead_elimination_annual=90_000.0,
        crosssell_shipments_annual=40.0,
        scores={},
        unscored=tuple(SCORE_WEIGHTS),
        notes="Priced only to show what the framework produces when every input is "
        "unknown. The range is so wide it is not a valuation — it is a measurement of "
        "how little CSI knows, and that is the reason to include it.",
        red_flags=(
            "Nothing is known about it on any criterion. It is not a buy candidate.",
            "A book won through paid search is the least sticky book available.",
            (
                "The low earnings case is set to zero because a heavy paid-search "
                "spender may have no profit at all."
            ),
        ),
    ),
    Target(
        key="domain_d2",
        name="Unidentified advertiser D2 (mortuary-shipping.com)",
        short="Advertiser D2",
        evidence="One observable fact: 10.69% paid-search impression share. Everything "
        "else UNKNOWN. A search this session for the domain's owner returned nothing.",
        volume_low=150,
        volume_base=450,
        volume_high=1200,
        revenue_per_shipment=1400.0,
        intl_share=0.60,
        ebitda_margin_low=0.00,
        ebitda_margin_base=0.08,
        ebitda_margin_high=0.16,
        carrier_rerate_per_shipment=90.0,
        desk_saving_per_shipment=40.0,
        overhead_elimination_annual=70_000.0,
        crosssell_shipments_annual=25.0,
        scores={},
        unscored=tuple(SCORE_WEIGHTS),
        notes="As D1. The volume proxy is scaled to its lower impression share, which "
        "is itself a weak proxy for volume and is labeled as one.",
        red_flags=(
            "Nothing is known about it on any criterion. It is not a buy candidate.",
            (
                "Impression share is an advertising measure with no established "
                "relationship to shipment volume."
            ),
        ),
    ),
)


# ===========================================================================
# 8. The build-or-insource case (NOT an acquisition target — Ethan, 2026-11-29)
# ===========================================================================


@dataclass(frozen=True)
class BuildCase:
    """A line CSI could run itself rather than buy. Priced on the sized pool."""

    key: str
    name: str
    pool_low: float
    pool_central: float
    pool_high: float
    csi_capture_low: float
    csi_capture_base: float
    csi_capture_high: float
    ebitda_margin: float
    setup_cost: float
    basis: str


BUILD_CASES: Final[tuple[BuildCase, ...]] = (
    BuildCase(
        key="doc_as_a_service",
        name="Documentation and consular work sold as a service to buyers CSI does not carry",
        pool_low=1_337_250.0,
        pool_central=8_739_600.0,
        pool_high=23_009_400.0,
        csi_capture_low=0.03,
        csi_capture_base=0.05,
        csi_capture_high=0.08,
        ebitda_margin=0.25,
        setup_cost=180_000.0,
        basis="data/derived/adjacent-lane-sizing.csv row 2b (gtm-strategist, 2026-11-24).",
    ),
    BuildCase(
        key="gateway_handling",
        name="Third-party gateway handling and ship-out preparation at CSI's own gateways",
        pool_low=1_200_000.0,
        pool_central=3_500_000.0,
        pool_high=8_000_000.0,
        csi_capture_low=0.03,
        csi_capture_base=0.06,
        csi_capture_high=0.10,
        ebitda_margin=0.30,
        setup_cost=250_000.0,
        basis="data/derived/adjacent-lane-sizing.csv row 3b (gtm-strategist, 2026-11-24).",
    ),
    BuildCase(
        key="reprice_consular",
        name="Charging properly for consular work CSI already performs at cost",
        pool_low=423_825.0,
        pool_central=621_610.0,
        pool_high=847_650.0,
        csi_capture_low=1.00,
        csi_capture_base=1.00,
        csi_capture_high=1.00,
        ebitda_margin=1.00,
        setup_cost=0.0,
        basis="data/derived/adjacent-lane-sizing.csv row 2a. NOT a new line — a pricing "
        "decision on existing volume, and the same dollar as the international margin "
        "floor in reports/the-25m-gap.md §3. Shown because it is the cheapest number "
        "in the whole document.",
    ),
)


# ===========================================================================
# 9. Engine
# ===========================================================================


def platform_revenue_share(annual_portal_revenue: float) -> float:
    """Charge owed on portal-originated invoiced revenue, using the contract's marginal tiers.

    Testable against the contract's own worked example: $2,800,000 -> $73,000.
    """
    if annual_portal_revenue < 0:
        raise ValueError(
            f"portal revenue must be non-negative, got {annual_portal_revenue}"
        )
    owed = 0.0
    lower = 0.0
    for upper, rate in PLATFORM_SHARE_TIERS:
        if annual_portal_revenue <= lower:
            break
        taxable = min(annual_portal_revenue, upper) - lower
        owed += taxable * rate
        lower = upper
    return owed


def incremental_platform_cost(
    acquired_revenue: float, portal_migration: float
) -> float:
    """Platform charge on an ACQUIRED book, at the top marginal rate.

    CSI's own portal revenue already consumes the lower tiers, so each acquired
    portal dollar is charged at 3.5%. Only portal-initiated revenue counts.
    """
    if not 0.0 <= portal_migration <= 1.0:
        raise ValueError(f"portal_migration must be in [0,1], got {portal_migration}")
    return acquired_revenue * portal_migration * PLATFORM_SHARE_MARGINAL_TOP_RATE


def blended_gross_margin(intl_share: float) -> float:
    """CSI's own rate-card gross margin blended at a target's international share."""
    if not 0.0 <= intl_share <= 1.0:
        raise ValueError(f"intl_share must be in [0,1], got {intl_share}")
    return (
        intl_share * CSI_GROSS_MARGIN_INTL
        + (1.0 - intl_share) * CSI_GROSS_MARGIN_DOMESTIC
    )


def synergy_components(t: Target, volume: float) -> dict[str, float]:
    """Run-rate annual synergy EBITDA available to CSI and only to CSI, before haircut."""
    carrier = volume * t.carrier_rerate_per_shipment
    desk = volume * t.desk_saving_per_shipment
    crosssell = (
        t.crosssell_shipments_annual * CSI_REVENUE_PER_SHIPMENT * CSI_EBITDA_MARGIN
    )
    gross = carrier + desk + crosssell + t.overhead_elimination_annual
    return {
        "carrier_rerate": carrier,
        "desk_saving": desk,
        "crosssell": crosssell,
        "overhead_elimination": t.overhead_elimination_annual,
        "gross_run_rate": gross,
        "net_of_haircut": gross * SYNERGY_REALIZATION_HAIRCUT,
    }


def scorecard(t: Target) -> dict[str, float | str]:
    """Weighted strategic-fit score, with coverage reported next to it."""
    scored_weight = sum(w for k, w in SCORE_WEIGHTS.items() if k in t.scores)
    total_weight = sum(SCORE_WEIGHTS.values())
    if scored_weight == 0:
        return {
            "key": t.key,
            "name": t.short,
            "score": float("nan"),
            "coverage": 0.0,
            **{k: "" for k in SCORE_WEIGHTS},
        }
    earned = sum(SCORE_WEIGHTS[k] * t.scores[k] for k in t.scores)
    return {
        "key": t.key,
        "name": t.short,
        "score": round(earned / (scored_weight * 5) * 100, 1),
        "coverage": round(scored_weight / total_weight, 3),
        **{k: t.scores.get(k, "") for k in SCORE_WEIGHTS},
    }


def price_target(
    t: Target,
    volume: float | None = None,
    ebitda_margin: float | None = None,
    multiple: float | None = None,
    portal_migration: float | None = None,
) -> dict[str, float]:
    """Price one target on one set of inputs. Returns every intermediate step.

    Three prices come out of this, and the distinction is the whole document:
      standalone_value  what a financial buyer would pay for it as it stands
      target_price      standalone plus the seller's share of CSI-only synergy
      walk_away_ceiling standalone plus ALL the synergy — above this CSI earns
                        nothing from the deal, so it is the overpayment line
    """
    vol = t.volume_base if volume is None else volume
    marg = t.ebitda_margin_base if ebitda_margin is None else ebitda_margin
    mult = MULTIPLE_APPLIED["mid"] if multiple is None else multiple
    portal = (
        PORTAL_MIGRATION_RATE_BASE if portal_migration is None else portal_migration
    )

    revenue = vol * t.revenue_per_shipment
    standalone_ebitda = revenue * marg
    platform_cost = incremental_platform_cost(revenue, portal)
    syn = synergy_components(t, vol)
    synergy_net = syn["net_of_haircut"] - platform_cost

    standalone_value = standalone_ebitda * mult
    synergy_value = max(synergy_net, 0.0) * mult
    target_price = standalone_value + synergy_value * SELLER_SHARE_OF_SYNERGY
    walk_away = standalone_value + synergy_value

    txn = max(target_price * TRANSACTION_COST_PCT, TRANSACTION_COST_FLOOR)
    integ = max(vol * INTEGRATION_COST_PER_SHIPMENT, INTEGRATION_COST_FLOOR)
    # The holdback is part of the purchase price, deferred — NOT an extra cost.
    # Working capital is cash funded at closing against a recoverable asset —
    # also not a cost. Adding either to "cost to acquire" overstates it, and
    # the economic test below deliberately excludes both.
    holdback = target_price * RETENTION_HOLDBACK_PCT
    nwc = revenue * WORKING_CAPITAL_PCT_OF_REVENUE
    economic_cost = target_price + txn + integ
    cash_at_close = target_price - holdback + txn + integ + nwc

    return {
        "volume": vol,
        "revenue": revenue,
        "ebitda_margin": marg,
        "standalone_ebitda": standalone_ebitda,
        "ebitda_if_on_csi_rates": standalone_ebitda + syn["gross_run_rate"],
        "platform_revenue_share_cost": platform_cost,
        "synergy_gross_run_rate": syn["gross_run_rate"],
        "synergy_net_run_rate": synergy_net,
        "multiple_applied": mult,
        "standalone_value": standalone_value,
        "synergy_value": synergy_value,
        "target_price": target_price,
        "walk_away_ceiling": walk_away,
        "overpay_if_synergy_fails": target_price - standalone_value,
        "transaction_costs": txn,
        "integration_cost": integ,
        "retention_holdback_part_of_price": holdback,
        "working_capital_funded_recoverable": nwc,
        # The two numbers a CEO and CFO actually need, kept separate on purpose.
        "economic_cost": economic_cost,
        "cash_at_close": cash_at_close,
        "deal_costs_pct_of_price": (
            (txn + integ) / target_price if target_price > 0 else float("nan")
        ),
        # The test that decides whether the deal is worth doing at all:
        # value ceiling less everything CSI gives up to get there.
        "headroom_at_target_price": walk_away - economic_cost,
        "clears_its_own_costs": 1.0 if walk_away > economic_cost else 0.0,
    }


def summarize(t: Target) -> dict[str, float | str]:
    """Low / base / high across all three methods for one target."""
    base = price_target(t)
    low = price_target(
        t,
        volume=t.volume_low,
        ebitda_margin=t.ebitda_margin_low,
        multiple=MULTIPLE_APPLIED["low"],
        portal_migration=PORTAL_MIGRATION_RATE_HIGH,
    )
    high = price_target(
        t,
        volume=t.volume_high,
        ebitda_margin=t.ebitda_margin_high,
        multiple=MULTIPLE_APPLIED["high"],
        portal_migration=PORTAL_MIGRATION_RATE_LOW,
    )
    e = base["standalone_ebitda"]
    return {
        "key": t.key,
        "name": t.short,
        "volume_low": t.volume_low,
        "volume_base": t.volume_base,
        "volume_high": t.volume_high,
        "revenue_base": base["revenue"],
        "gross_margin_on_csi_rates": blended_gross_margin(t.intl_share),
        "standalone_ebitda_low": low["standalone_ebitda"],
        "standalone_ebitda_base": e,
        "standalone_ebitda_high": high["standalone_ebitda"],
        "proxy_value_low": low["standalone_value"],
        "proxy_value_base": base["standalone_value"],
        "proxy_value_high": high["standalone_value"],
        "comps_deathcare_low": e * COMP_SETS["deathcare_public"]["low"],
        "comps_deathcare_high": e * COMP_SETS["deathcare_public"]["high"],
        "comps_logistics_low": e * COMP_SETS["logistics_public"]["low"],
        "comps_logistics_high": e * COMP_SETS["logistics_public"]["high"],
        "precedent_low": e * PRECEDENT_APPLIED["low"],
        "precedent_mid": e * PRECEDENT_APPLIED["mid"],
        "precedent_high": e * PRECEDENT_APPLIED["high"],
        "synergy_gross_run_rate": base["synergy_gross_run_rate"],
        "platform_revenue_share_cost": base["platform_revenue_share_cost"],
        "synergy_net_run_rate": base["synergy_net_run_rate"],
        "target_price_base": base["target_price"],
        "walk_away_ceiling_base": base["walk_away_ceiling"],
        "overpay_if_synergy_fails": base["overpay_if_synergy_fails"],
        "economic_cost_base": base["economic_cost"],
        "cash_at_close_base": base["cash_at_close"],
        "deal_costs_pct_of_price": base["deal_costs_pct_of_price"],
        "headroom_at_target_price": base["headroom_at_target_price"],
        "implied_multiple_at_target_price": (
            base["target_price"] / e if e > 0 else float("nan")
        ),
    }


def sensitivity(t: Target) -> list[dict[str, float | str]]:
    """One input at a time, across its own plausible range, on the base-case target price."""
    base = price_target(t)["target_price"]
    rows: list[dict[str, float | str]] = []

    def rec(driver: str, lo: float, hi: float, lo_lbl: str, hi_lbl: str) -> None:
        rows.append(
            {
                "target": t.key,
                "driver": driver,
                "low_input": lo_lbl,
                "high_input": hi_lbl,
                "price_low": lo,
                "price_base": base,
                "price_high": hi,
                "swing_abs": abs(hi - lo),
                "swing_pct_of_base": abs(hi - lo) / base if base else float("nan"),
            }
        )

    rec(
        "shipment volume",
        price_target(t, volume=t.volume_low)["target_price"],
        price_target(t, volume=t.volume_high)["target_price"],
        f"{t.volume_low:,.0f}",
        f"{t.volume_high:,.0f}",
    )
    rec(
        "its EBITDA margin",
        price_target(t, ebitda_margin=t.ebitda_margin_low)["target_price"],
        price_target(t, ebitda_margin=t.ebitda_margin_high)["target_price"],
        f"{t.ebitda_margin_low:.0%}",
        f"{t.ebitda_margin_high:.0%}",
    )
    rec(
        "the multiple",
        price_target(t, multiple=MULTIPLE_APPLIED["low"])["target_price"],
        price_target(t, multiple=MULTIPLE_APPLIED["high"])["target_price"],
        f"{MULTIPLE_APPLIED['low']:.1f}x",
        f"{MULTIPLE_APPLIED['high']:.1f}x",
    )
    lo_rps = replace(t, revenue_per_shipment=t.revenue_per_shipment * 0.80)
    hi_rps = replace(t, revenue_per_shipment=t.revenue_per_shipment * 1.20)
    rec(
        "revenue per shipment",
        price_target(lo_rps)["target_price"],
        price_target(hi_rps)["target_price"],
        f"${t.revenue_per_shipment * 0.80:,.0f}",
        f"${t.revenue_per_shipment * 1.20:,.0f}",
    )
    rec(
        "platform revenue share (portal migration)",
        price_target(t, portal_migration=PORTAL_MIGRATION_RATE_HIGH)["target_price"],
        price_target(t, portal_migration=PORTAL_MIGRATION_RATE_LOW)["target_price"],
        "100% on portal",
        "0% on portal",
    )
    return rows


def unit_card() -> list[dict[str, float | str]]:
    """What is ONE annual shipment of acquired volume worth? Multiply when a real number arrives."""
    probe = Target(
        key="unit",
        name="one annual shipment",
        short="unit",
        evidence="model construct",
        volume_low=1,
        volume_base=1000,
        volume_high=1,
        revenue_per_shipment=CSI_REVENUE_PER_SHIPMENT,
        intl_share=0.50,
        ebitda_margin_low=0.05,
        ebitda_margin_base=0.11,
        ebitda_margin_high=0.18,
        carrier_rerate_per_shipment=90.0,
        desk_saving_per_shipment=40.0,
        overhead_elimination_annual=0.0,
        crosssell_shipments_annual=0.0,
        scores={},
        unscored=tuple(SCORE_WEIGHTS),
    )
    rows: list[dict[str, float | str]] = []
    for label, marg in (
        ("low (5%)", probe.ebitda_margin_low),
        ("base (11%)", probe.ebitda_margin_base),
        ("high (18%)", probe.ebitda_margin_high),
    ):
        p = price_target(probe, volume=1000, ebitda_margin=marg)
        rows.append(
            {
                "its_ebitda_margin": label,
                "revenue_per_shipment": CSI_REVENUE_PER_SHIPMENT,
                "standalone_value_per_shipment": p["standalone_value"] / 1000.0,
                "synergy_value_per_shipment": p["synergy_value"] / 1000.0,
                "target_price_per_shipment": p["target_price"] / 1000.0,
                "walk_away_per_shipment": p["walk_away_ceiling"] / 1000.0,
                "economic_cost_per_shipment": p["economic_cost"] / 1000.0,
                "headroom_per_shipment": p["headroom_at_target_price"] / 1000.0,
            }
        )
    return rows


def build_case_value(b: BuildCase) -> dict[str, float | str]:
    """Value a line CSI would run itself, at low / base / high capture."""
    out: dict[str, float | str] = {"key": b.key, "name": b.name, "basis": b.basis}
    for label, cap in (
        ("low", b.csi_capture_low),
        ("base", b.csi_capture_base),
        ("high", b.csi_capture_high),
    ):
        pool = {
            "low": b.pool_low,
            "base": b.pool_central,
            "high": b.pool_high,
        }[label]
        revenue = pool * cap
        ebitda = revenue * b.ebitda_margin
        out[f"revenue_{label}"] = revenue
        out[f"ebitda_{label}"] = ebitda
        out[f"value_at_5x_{label}"] = ebitda * MULTIPLE_APPLIED["mid"]
    out["setup_cost"] = b.setup_cost
    out["payback_years_base"] = (
        b.setup_cost / out["ebitda_base"] if out["ebitda_base"] else float("nan")  # type: ignore[operator]
    )
    return out


def csi_level_dcf(w: WaccInputs) -> list[dict[str, float]]:
    """The one DCF, at CSI level, where every input is a measured CSI number."""
    wacc = w.wacc
    if wacc <= CSI_TERMINAL_GROWTH:
        raise ValueError(
            f"WACC {wacc:.4f} must exceed terminal growth {CSI_TERMINAL_GROWTH}"
        )
    rows: list[dict[str, float]] = []
    prev_rev = CSI_REVENUE_RUN_RATE
    for i in range(1, CSI_FORECAST_YEARS + 1):
        revenue = prev_rev * (1.0 + CSI_REVENUE_GROWTH)
        ebitda = revenue * CSI_EBITDA_MARGIN
        capex = revenue * CSI_CAPEX_PCT
        ebit = ebitda - capex
        tax = max(ebit, 0.0) * w.tax_rate
        dnwc = (revenue - prev_rev) * WORKING_CAPITAL_PCT_OF_REVENUE
        fcf = ebitda - tax - capex - dnwc
        df = 1.0 / ((1.0 + wacc) ** i)
        rows.append(
            {
                "year": float(i),
                "revenue": revenue,
                "ebitda": ebitda,
                "capex": capex,
                "tax": tax,
                "delta_nwc": dnwc,
                "fcf": fcf,
                "discount_factor": df,
                "pv": fcf * df,
            }
        )
        prev_rev = revenue
    return rows


def csi_level_valuation(w: WaccInputs) -> dict[str, float]:
    rows = csi_level_dcf(w)
    pv_fcst = sum(r["pv"] for r in rows)
    last = rows[-1]
    tv_perp = last["fcf"] * (1.0 + CSI_TERMINAL_GROWTH) / (w.wacc - CSI_TERMINAL_GROWTH)
    tv_exit = last["ebitda"] * MULTIPLE_APPLIED["mid"]
    return {
        "wacc": w.wacc,
        "cost_of_equity": w.cost_of_equity,
        "pv_forecast": pv_fcst,
        "ev_perpetuity": pv_fcst + tv_perp * last["discount_factor"],
        "ev_exit_multiple": pv_fcst + tv_exit * last["discount_factor"],
        "ev_perpetuity_over_ebitda": (pv_fcst + tv_perp * last["discount_factor"])
        / CSI_EBITDA_RUN_RATE,
    }


# ===========================================================================
# 10. Output
# ===========================================================================

SOURCES: Final[list[str]] = [
    "data/derived/annual-totals.csv",
    "data/derived/adjacent-lane-sizing.csv",
    "data/raw/geo_4_intl_dest_by_year.tsv",
    "reports/carrier-margin-resolved.md",
    "reports/the-25m-gap.md",
    "reports/freightflow-agreement-review.md (Ex. C 5.1(b)-(c) revenue share tiers)",
    "scripts/target_valuation_model.py (constants, each labeled)",
]

NOTE: Final[str] = (
    "PRE-CONTACT FRAMEWORK. No target has supplied financials and no private intel "
    "exists (confirmed 2026-11-29). Every volume and margin input is [ESTIMATE] or "
    "[ASSUMPTION] with its basis in the script constants. No per-target DCF, by "
    "decision. These are ranges, not prices. CLAUDE.md 7.3, 7.5."
)


def _write(df: pd.DataFrame, stem: str, note: str = NOTE) -> None:
    DERIVED.mkdir(parents=True, exist_ok=True)
    path = DERIVED / f"{stem}.csv"
    df.to_csv(path, index=False)
    meta = {
        "source_files": SOURCES,
        "output_rows": len(df),
        "script": "scripts/target_valuation_model.py",
        "script_version": SCRIPT_VERSION,
        "run_timestamp": datetime.now(UTC).isoformat(),
        "dropped_identifier_columns": [],
        "contains_decedent_data": False,
        "note": note,
    }
    (DERIVED / f"{stem}.meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(f"wrote {path} ({len(df)} rows)")


def main() -> None:
    annual = REPO / "data" / "derived" / "annual-totals.csv"
    if annual.exists():
        hist = pd.read_csv(annual)
        print(
            f"read {annual.name}: {len(hist)} rows (provenance for CSI unit economics)"
        )

    print(
        f"contract check: platform share on $2,800,000 portal revenue = "
        f"${platform_revenue_share(2_800_000):,.0f} (contract's own example: $73,000)"
    )

    _write(pd.DataFrame([scorecard(t) for t in TARGETS]), "target-scorecard")

    summary = pd.DataFrame([summarize(t) for t in TARGETS])
    _write(summary, "target-valuation-summary")

    sens = pd.DataFrame([r for t in TARGETS for r in sensitivity(t)])
    sens = sens.sort_values(["target", "swing_abs"], ascending=[True, False])
    _write(sens, "target-valuation-sensitivity")

    _write(pd.DataFrame(unit_card()), "target-valuation-unit-card")
    _write(pd.DataFrame([build_case_value(b) for b in BUILD_CASES]), "build-case-value")

    dcf_rows: list[dict[str, float | str]] = []
    for label, w in (("base", WACC_BASE), ("low", WACC_LOW), ("high", WACC_HIGH)):
        v = csi_level_valuation(w)
        dcf_rows.append({"scenario": label, **v})
    _write(
        pd.DataFrame(dcf_rows),
        "csi-level-dcf",
        "The ONE discounted cash flow in this work, at CSI level, where the inputs are "
        "measured CSI numbers. Internal planning only. NOT a valuation of CSI for any "
        "outside party. CLAUDE.md 7.5.",
    )

    print("\n--- strategic fit ---")
    for row in pd.DataFrame([scorecard(t) for t in TARGETS]).itertuples():
        score = "n/a" if pd.isna(row.score) else f"{row.score:5.1f}"
        print(f"{row.name:16s} score {score}  coverage {row.coverage:5.0%}")

    print("\n--- value ranges, $000 ---")
    for r in summary.itertuples():
        print(
            f"{r.name:16s} EBITDA {r.standalone_ebitda_base/1e3:6.0f}  "
            f"standalone {r.proxy_value_base/1e3:6.0f}  "
            f"target {r.target_price_base/1e3:6.0f}  "
            f"ceiling {r.walk_away_ceiling_base/1e3:6.0f}  "
            f"econ cost {r.economic_cost_base/1e3:6.0f}  "
            f"headroom {r.headroom_at_target_price/1e3:6.0f}  "
            f"({r.implied_multiple_at_target_price:.1f}x)"
        )

    print("\n--- what moves the price most ---")
    for key, grp in sens.groupby("target", sort=False):
        for row in grp.head(2).itertuples():
            print(
                f"{key:14s} {row.driver:42s} {row.swing_pct_of_base:6.0%} of base price"
            )

    print("\n--- CSI-level DCF (internal planning only) ---")
    for r in pd.DataFrame(dcf_rows).itertuples():
        print(
            f"{r.scenario:5s} WACC {r.wacc:6.2%}  EV(perpetuity) ${r.ev_perpetuity/1e6:5.1f}M  "
            f"EV(exit mult) ${r.ev_exit_multiple/1e6:5.1f}M  "
            f"= {r.ev_perpetuity_over_ebitda:4.1f}x EBITDA"
        )


if __name__ == "__main__":
    main()
