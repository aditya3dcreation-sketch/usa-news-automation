"""Pull quarterly numbers out of SEC XBRL "companyfacts".

SEC gives cash-flow items only as year-to-date totals and Q4 only inside the
annual 10-K, so quarters are rebuilt by subtracting one YTD total from the next.
Every value keeps the filing it came from so the script can cite it.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date

FORMS = ("10-Q", "10-K", "10-Q/A", "10-K/A", "20-F", "40-F", "6-K")

# metric -> candidate tags, best first. The tag with the most recent data wins.
FLOW_TAGS = {
    "revenue": ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet"],
    "gross_profit": ["GrossProfit"],
    "operating_income": ["OperatingIncomeLoss"],
    "net_income": ["NetIncomeLoss"],
    "rnd": ["ResearchAndDevelopmentExpense"],
    "operating_cash_flow": ["NetCashProvidedByUsedInOperatingActivities"],
    "capex": ["PaymentsToAcquireProductiveAssets", "PaymentsToAcquirePropertyPlantAndEquipment"],
    "buybacks": ["PaymentsForRepurchaseOfCommonStock"],
    "investment_gains": ["GainLossOnInvestments"],
}
INSTANT_TAGS = {
    "cash": ["CashAndCashEquivalentsAtCarryingValue"],
    "short_term_investments": ["MarketableSecuritiesCurrent", "DebtSecuritiesCurrent",
                               "AvailableForSaleSecuritiesDebtSecuritiesCurrent", "ShortTermInvestments"],
    "receivables": ["AccountsReceivableNetCurrent"],
    "inventory": ["InventoryNet"],
    "long_term_debt": ["LongTermDebt", "LongTermDebtNoncurrent", "LongTermNotesAndLoans"],
    "short_term_debt": ["DebtCurrent", "NotesPayableCurrent", "LongTermDebtCurrent"],
    "backlog": ["RevenueRemainingPerformanceObligation"],
    "purchase_commitments": ["UnrecordedUnconditionalPurchaseObligationBalanceSheetAmount"],
    "lease_liabilities": ["OperatingLeaseLiability"],
    "equity_investments": ["EquitySecuritiesFvNi"],
    "private_stakes": ["EquitySecuritiesWithoutReadilyDeterminableFairValueAmount"],
    "private_markups": ["EquitySecuritiesWithoutReadilyDeterminableFairValueUpwardPriceAdjustmentCumulativeAmount"],
    "total_assets": ["Assets"],
}

LABELS = {
    "revenue": "Revenue", "gross_profit": "Gross profit", "operating_income": "Operating income",
    "net_income": "Net income", "rnd": "R&D spending", "operating_cash_flow": "Operating cash flow",
    "capex": "Capital spending", "free_cash_flow": "Free cash flow", "buybacks": "Share buybacks", "investment_gains": "Gains on investments (inside net income)",
    "cash": "Cash", "short_term_investments": "Short-term investments", "receivables": "Money customers owe (receivables)",
    "inventory": "Inventory", "long_term_debt": "Long-term debt", "short_term_debt": "Debt due within a year",
    "backlog": "Signed contracts not yet delivered (remaining performance obligations)",
    "purchase_commitments": "Purchase commitments not on the balance sheet", "lease_liabilities": "Lease liabilities", "equity_investments": "Stakes in listed companies (market value)",
    "private_stakes": "Stakes in private companies (book value)",
    "private_markups": "Total markups on private stakes so far",
    "total_assets": "Total assets",
}


@dataclass
class Point:
    end: str
    value: float
    form: str
    filed: str
    accn: str
    start: str | None = None

    @property
    def source(self) -> str:
        return f"{self.form} filed {self.filed} (accession {self.accn})"


def _days(a: str, b: str) -> int:
    return (date.fromisoformat(b) - date.fromisoformat(a)).days


def _rows(facts: dict, tag: str) -> list[dict]:
    node = facts.get("facts", {}).get("us-gaap", {}).get(tag)
    if not node:
        return []
    units = node["units"].get("USD") or next(iter(node["units"].values()))
    return [r for r in units if r.get("form") in FORMS]


def _latest_filed(rows: list[dict], key) -> dict:
    """Same period reported in several filings: keep the most recent filing (restatements win)."""
    best: dict = {}
    for r in rows:
        k = key(r)
        if k not in best or r["filed"] > best[k]["filed"]:
            best[k] = r
    return best


def _pick_tag(facts: dict, tags: list[str]) -> str | None:
    latest = {t: max((r["end"] for r in _rows(facts, t)), default="") for t in tags}
    newest = max(latest.values(), default="")
    # among tags that reach the newest period, keep the caller's order of preference
    return next((t for t in tags if newest and latest[t] == newest), None)


def quarterly(facts: dict, tags: list[str]) -> list[Point]:
    tag = _pick_tag(facts, tags)
    if not tag:
        return []
    rows = [r for r in _rows(facts, tag) if r.get("start")]
    periods = _latest_filed(rows, lambda r: (r["start"], r["end"]))
    out: dict[str, Point] = {}
    # 1) periods that are already one quarter long
    for (s, e), r in periods.items():
        if 80 <= _days(s, e) <= 100:
            out[e] = Point(e, r["val"], r["form"], r["filed"], r["accn"], s)
    # 2) difference consecutive year-to-date totals that share a start date
    by_start: dict[str, list[tuple[str, dict]]] = {}
    for (s, e), r in periods.items():
        by_start.setdefault(s, []).append((e, r))
    for s, ends in by_start.items():
        ends.sort()
        for (e1, r1), (e2, r2) in zip(ends, ends[1:]):
            if e2 not in out and 80 <= _days(e1, e2) <= 100:
                out[e2] = Point(e2, r2["val"] - r1["val"], r2["form"], r2["filed"], r2["accn"], e1)
    return [out[k] for k in sorted(out)]


def instant(facts: dict, tags: list[str]) -> list[Point]:
    tag = _pick_tag(facts, tags)
    if not tag:
        return []
    rows = [r for r in _rows(facts, tag) if not r.get("start")]
    pts = _latest_filed(rows, lambda r: r["end"])
    return [Point(e, r["val"], r["form"], r["filed"], r["accn"]) for e, r in sorted(pts.items())]


def shares_outstanding(facts: dict) -> Point | None:
    node = facts.get("facts", {}).get("dei", {}).get("EntityCommonStockSharesOutstanding")
    if not node:
        return None
    r = max(node["units"]["shares"], key=lambda r: (r["end"], r["filed"]))
    return Point(r["end"], r["val"], r["form"], r["filed"], r["accn"])


def all_metrics(facts: dict) -> dict[str, list[Point]]:
    m = {k: quarterly(facts, v) for k, v in FLOW_TAGS.items()}
    m |= {k: instant(facts, v) for k, v in INSTANT_TAGS.items()}
    # free cash flow = operating cash flow - capex, only where both exist for the same quarter
    capex = {p.end: p for p in m["capex"]}
    m["free_cash_flow"] = [
        Point(p.end, p.value - capex[p.end].value, p.form, p.filed, p.accn, p.start)
        for p in m["operating_cash_flow"] if p.end in capex
    ]
    return m
