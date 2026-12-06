"""Simple DCF and reverse DCF on top of a research pack.

    python -m research.dcf NVDA

Reads data/research/<T>/*.json (the fact sheet) and research/assumptions/<T>.json
(the scenarios). Every input from the fact sheet keeps its source; every
assumption is labelled as one. The output is the "valuation" section of the
script: value per share in each scenario, and what the current price assumes.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def _margins(fcf_margin, n: int) -> list[float]:
    return list(fcf_margin) if isinstance(fcf_margin, (list, tuple)) else [fcf_margin] * n


def dcf(revenue0: float, growth: list[float], fcf_margin, r: float, g_term: float) -> dict:
    """Value of the business in the same units as revenue0. Year-by-year detail included.

    fcf_margin is one number, or one per year (for a company still building, e.g. negative early on);
    the terminal value uses the last year's margin.
    """
    years, rev, pv_sum = [], revenue0, 0.0
    margins = _margins(fcf_margin, len(growth))
    for t, g in enumerate(growth, 1):
        rev *= 1 + g
        fcf = rev * margins[t - 1]
        pv = fcf / (1 + r) ** t
        pv_sum += pv
        years.append({"year": t, "revenue": rev, "fcf": fcf, "pv": pv})
    terminal = years[-1]["fcf"] * (1 + g_term) / (r - g_term)
    pv_terminal = terminal / (1 + r) ** len(growth)
    return {"years": years, "pv_fcf": pv_sum, "pv_terminal": pv_terminal, "enterprise": pv_sum + pv_terminal}


def per_share(ev: float, net_cash: float, shares: float) -> float:
    return (ev + net_cash) / shares


def implied_growth(target_price: float, revenue0: float, fcf_margin, r: float, g_term: float,
                   net_cash: float, shares: float, years: int = 5) -> float:
    """Constant yearly revenue growth for `years` that makes the DCF equal the price (bisection)."""
    lo, hi = -0.5, 1.5
    for _ in range(100):
        mid = (lo + hi) / 2
        v = per_share(dcf(revenue0, [mid] * years, fcf_margin, r, g_term)["enterprise"], net_cash, shares)
        lo, hi = (mid, hi) if v < target_price else (lo, mid)
    return (lo + hi) / 2


def load_pack(ticker: str, data_dir: Path) -> dict:
    files = sorted((data_dir / ticker).glob("*.json"), key=lambda p: p.stat().st_mtime)
    files = [f for f in files if not f.name.startswith("dcf")]
    if not files:
        raise SystemExit(f"No research pack for {ticker}. Run: python -m research {ticker}")
    return json.loads(files[-1].read_text())


def run(ticker: str, data_dir: Path = Path("data/research")) -> tuple[dict, str]:
    ticker = ticker.upper()
    pack = load_pack(ticker, data_dir)
    facts = {f["id"]: f for f in pack["facts"]}
    a = json.loads((ROOT / "assumptions" / f"{ticker}.json").read_text())

    def need(fid):
        if fid not in facts:
            raise SystemExit(f"fact sheet has no '{fid}'")
        return facts[fid]

    price, shares = need("price")["value"], need("shares")["value"]
    rev0 = need("revenue_ttm")["value"]
    cash = need("cash")["value"] + (facts.get("short_term_investments") or {"value": 0})["value"]
    debt = (facts.get("total_debt") or need("long_term_debt"))["value"]
    net_cash = cash - debt
    stakes = (facts.get("all_stakes") or {"value": 0})["value"]
    fcf_ttm = need("free_cash_flow_ttm")["value"]
    r = a["discount_rate"]

    results = {}
    for name, s in a["scenarios"].items():
        d = dcf(rev0, s["growth"], s["fcf_margin"], r, s["terminal_growth"])
        results[name] = {
            **s, "enterprise": d["enterprise"], "years": d["years"],
            "per_share": per_share(d["enterprise"], net_cash, shares),
            "per_share_with_stakes": per_share(d["enterprise"], net_cash + stakes, shares),
            "terminal_share": d["pv_terminal"] / d["enterprise"],
        }

    base = a["scenarios"]["base"]
    implied = implied_growth(price, rev0, base["fcf_margin"], r, base["terminal_growth"], net_cash, shares)
    sens = {}
    for rr in (r - 0.01, r, r + 0.01):
        for dm in (-0.05, 0.0, 0.05):
            ms = [x + dm for x in _margins(base["fcf_margin"], len(base["growth"]))]
            d = dcf(rev0, base["growth"], ms, rr, base["terminal_growth"])
            sens[(round(rr, 3), round(ms[-1], 3))] = per_share(d["enterprise"], net_cash, shares)

    out = {"ticker": ticker, "price": price, "shares_b": shares, "revenue_ttm_b": rev0, "net_cash_b": net_cash,
           "stakes_b": stakes, "discount_rate": r, "fcf_margin_ttm": fcf_ttm / rev0, "scenarios": results,
           "implied_growth_5y": implied,
           "sensitivity_base": {f"r={k[0]:.0%},margin={k[1]:.0%}": v for k, v in sens.items()}}

    # ---------- markdown
    L = [f"# DCF: {pack['company']} ({ticker})", "",
         "**Inputs from the fact sheet** (sourced):", "",
         f"- Price **${price:,.2f}** ({need('price')['source']})",
         f"- Revenue, last 4 quarters **${rev0:,.1f}B** ({need('revenue_ttm')['source']})",
         f"- Free cash flow, last 4 quarters **${fcf_ttm:,.1f}B**, a **{fcf_ttm / rev0:.0%}** margin",
         f"- Cash and short-term investments **${cash:,.1f}B**, debt **${debt:,.1f}B**, "
         f"net cash **${net_cash:,.1f}B**",
         f"- Stakes in other companies **${stakes:,.1f}B** (shown separately; private ones have no market price)",
         f"- Shares **{shares:.2f}B** (latest count; future dilution ignored)", "",
         f"**Assumptions (mine, not data):** discount rate {r:.0%}; scenarios below. "
         f"Edit `research/assumptions/{ticker}.json` to change them.", "",
         "| Scenario | Story | Revenue growth, years 1-5 | FCF margin | Value per share | vs price | With stakes |",
         "|---|---|---|---|---|---|---|"]
    for name, s in results.items():
        g = ", ".join(f"{x:+.0%}" for x in s["growth"])
        mg = s["fcf_margin"]
        mtxt = " → ".join(f"{x:.0%}" for x in mg) if isinstance(mg, list) else f"{mg:.0%}"
        v, vs = s["per_share"], s["per_share_with_stakes"]
        shown = f"**${v:,.0f}**" if v > 0 else "**$0** ¹"
        L.append(f"| **{name}** | {s['story']} | {g} | {mtxt} | {shown} | "
                 f"{(max(v, 0) / price - 1):+.0%} | ${max(vs, 0):,.0f} |")
    if any(x["per_share"] <= 0 for x in results.values()):
        L += ["", "¹ The model gives a value below zero: the debt is worth more than the business in this case. "
              "A share can't be worth less than $0, so shareholders would be left with little or nothing."]
    rq = facts.get("revenue_q")
    if rq:
        run_rate = rq["value"] * 4
        rr_vals = {n: per_share(dcf(run_rate, sc["growth"], sc["fcf_margin"], r, sc["terminal_growth"])["enterprise"],
                                net_cash, shares) for n, sc in a["scenarios"].items()}
        out["run_rate_per_share"] = rr_vals
        L += ["", f"**If you start from the latest quarter x 4 (${run_rate:,.0f}B) instead of the last 4 quarters:** "
              + ", ".join(f"{n} ${max(v, 0):,.0f}" for n, v in rr_vals.items())
              + ". The last-4-quarters start is more cautious; say which one you use."]
    L += ["", "## What today's price assumes (reverse DCF)", "",
          f"At ${price:,.2f}, with the base-case cash margins and a {r:.0%} discount rate, the market is "
          f"pricing in about **{implied:+.1%} revenue growth a year for 5 years**, then {base['terminal_growth']:.0%}.",
          "", "## Base case sensitivity (value per share)", "",
          "| Discount rate \\ final-year FCF margin | " + " | ".join(f"{m:.0%}" for m in sorted({k[1] for k in sens})) + " |",
          "|---|---|---|---|"]
    for rr in sorted({k[0] for k in sens}):
        L.append(f"| {rr:.0%} | " + " | ".join(f"${sens[(rr, m)]:,.0f}" for m in sorted({k[1] for k in sens})) + " |")
    L += ["", "## How much of the value is far in the future", ""]
    L += [f"- {n}: {s['terminal_share']:.0%} of the value comes after year 5" for n, s in results.items()
          if 0 < s["terminal_share"] <= 1]
    L += ["", "_Educational analysis, not investment advice._", ""]
    return out, "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="research.dcf")
    ap.add_argument("ticker")
    ap.add_argument("--data", default="data/research")
    args = ap.parse_args(argv)
    out, md = run(args.ticker, Path(args.data))
    d = Path(args.data) / args.ticker.upper()
    (d / "dcf.md").write_text(md)
    (d / "dcf.json").write_text(json.dumps(out, indent=2))
    print(md)
    print(f"\nSaved {d / 'dcf.md'}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
