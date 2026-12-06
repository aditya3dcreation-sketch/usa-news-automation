"""Build the research pack: numbers, price history, valuation, red flags, headlines, filings."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone

from scout import config as scout_config, http, scoring
from scout.sources import news

from . import filings as filings_mod
from . import xbrl

COMPANYFACTS = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
CHART = "https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=5y&interval=1d"
B = 1e9


@dataclass
class Fact:
    """One number with where it came from. The script writer may only use these."""
    id: str
    label: str
    value: float | str
    unit: str
    source: str
    note: str = ""

    def show(self) -> str:
        if isinstance(self.value, str):
            return self.value
        if self.unit == "$B":
            return f"${self.value:,.1f}B"
        if self.unit == "$":
            return f"${self.value:,.2f}"
        if self.unit == "%":
            return f"{self.value:+.1f}%" if self.note == "signed" else f"{self.value:.1f}%"
        if self.unit == "x":
            return f"{self.value:.1f}x"
        if self.unit == "days":
            return f"{self.value:.0f} days"
        if self.unit == "B shares":
            return f"{self.value:.2f}B shares"
        return f"{self.value} {self.unit}"


@dataclass
class Pack:
    ticker: str
    company: str
    generated: datetime
    facts: list[Fact] = field(default_factory=list)
    quarters: dict = field(default_factory=dict)  # metric -> [(end, value $B, source)]
    flags: list[str] = field(default_factory=list)
    filings: list = field(default_factory=list)
    headlines: list = field(default_factory=list)
    gaps: list[str] = field(default_factory=list)

    def add(self, *a, **kw) -> Fact:
        f = Fact(*a, **kw)
        self.facts.append(f)
        return f

    def get(self, fid: str) -> Fact | None:
        return next((f for f in self.facts if f.id == fid), None)


def _pct(a: float, b: float) -> float:
    return (a / b - 1) * 100 if b else 0.0


def price_history(ticker: str) -> dict | None:
    data = http.get_json(CHART.format(sym=ticker))
    res = data["chart"]["result"][0]
    ts, closes = res["timestamp"], res["indicators"]["quote"][0]["close"]
    rows = [(datetime.fromtimestamp(t, tz=timezone.utc).date().isoformat(), c) for t, c in zip(ts, closes) if c]
    meta = res["meta"]
    price = meta.get("regularMarketPrice") or rows[-1][1]
    peak_date, peak = max(rows, key=lambda r: r[1])
    # worst fall from a running high, before the current one (history parallel material)
    worst, run_hi, run_hi_d, worst_info = 0.0, 0.0, "", None
    for d, c in rows:
        if c > run_hi:
            run_hi, run_hi_d = c, d
        dd = 1 - c / run_hi
        if dd > worst and d < peak_date:
            worst, worst_info = dd, (run_hi_d, run_hi, d, c)
    one_year_back = (date.fromisoformat(rows[-1][0]) - timedelta(days=365)).isoformat()
    year_ago = next((c for d, c in rows if d >= one_year_back), rows[0][1])
    return {
        "price": price, "as_of": datetime.fromtimestamp(meta["regularMarketTime"], tz=timezone.utc).date().isoformat(),
        "peak": peak, "peak_date": peak_date, "year_ago": year_ago, "worst_prior": worst_info,
        "five_years_ago": rows[0], "high_52w_intraday": meta.get("fiftyTwoWeekHigh"), "day_pct": _pct(price, meta.get("chartPreviousClose") or rows[-2][1]),
    }


def build(ticker: str, docs_dir=None, news_days: int = 7, log=print) -> Pack:
    ticker = ticker.upper()
    cik = scout_config.WATCHLIST_CIKS.get(ticker)
    if not cik:
        raise SystemExit(f"{ticker}: add its SEC CIK to WATCHLIST_CIKS in scout/config.py first")

    log("SEC filings list...")
    sub, fl = filings_mod.recent(cik)
    pack = Pack(ticker, sub["name"], datetime.now(timezone.utc))
    pack.filings = fl

    log("SEC financial data (XBRL)...")
    facts = http.get_json(COMPANYFACTS.format(cik=cik))
    m = xbrl.all_metrics(facts)
    for k, pts in m.items():
        pack.quarters[k] = [(p.end, p.value / B, p.source) for p in pts[-9:]]

    def last(k, n=1):
        pts = m.get(k) or []
        return pts[-n] if len(pts) >= n else None

    def back(k, days_lo, days_hi):
        """The point roughly N days before the latest one (None if the series has a gap there)."""
        pts = m.get(k) or []
        if not pts:
            return None
        end = date.fromisoformat(pts[-1].end)
        for q in reversed(pts[:-1]):
            gap = (end - date.fromisoformat(q.end)).days
            if days_lo <= gap <= days_hi:
                return q
        return None

    # latest quarter numbers + growth
    for k in ("revenue", "gross_profit", "operating_income", "net_income", "investment_gains",
              "operating_cash_flow", "capex", "free_cash_flow", "buybacks"):
        p, prev, yago = last(k), back(k, 80, 100), back(k, 350, 380)
        if not p:
            continue
        pack.add(f"{k}_q", f"{xbrl.LABELS[k]}, quarter ended {p.end}", p.value / B, "$B", p.source)
        if prev and prev.value:
            pack.add(f"{k}_qoq", f"{xbrl.LABELS[k]} change vs previous quarter", _pct(p.value, prev.value), "%",
                     f"computed from {p.source} and {prev.source}", "signed")
        if yago and yago.value:
            pack.add(f"{k}_yoy", f"{xbrl.LABELS[k]} change vs a year earlier ({yago.end})", _pct(p.value, yago.value),
                     "%", f"computed from {p.source} and {yago.source}", "signed")
        ttm = m[k][-4:]
        if len(ttm) == 4 and (date.fromisoformat(ttm[-1].end) - date.fromisoformat(ttm[0].end)).days < 300:
            pack.add(f"{k}_ttm", f"{xbrl.LABELS[k]}, last 4 reported quarters ({ttm[0].end} to {ttm[-1].end})",
                     sum(x.value for x in ttm) / B, "$B", f"sum of 4 quarters, latest {ttm[-1].source}")

    for k in ("cash", "short_term_investments", "receivables", "inventory", "long_term_debt", "short_term_debt",
              "backlog", "purchase_commitments", "lease_liabilities", "equity_investments",
              "private_stakes", "private_markups"):
        p, prev, yago = last(k), back(k, 80, 100), back(k, 350, 380)
        if not p:
            continue
        pack.add(f"{k}", f"{xbrl.LABELS[k]} at {p.end}", p.value / B, "$B", p.source)
        if prev:
            pack.add(f"{k}_prev", f"{xbrl.LABELS[k]} at {prev.end}", prev.value / B, "$B", prev.source)
        if yago:
            pack.add(f"{k}_yago", f"{xbrl.LABELS[k]} at {yago.end}", yago.value / B, "$B", yago.source)

    sh = xbrl.shares_outstanding(facts)
    if sh:
        pack.add("shares", f"Shares outstanding at {sh.end}", sh.value / B, "B shares", sh.source)

    # ---- price + valuation
    log("Price history...")
    try:
        ph = price_history(ticker)
    except (http.FetchError, KeyError, IndexError, ValueError) as e:
        ph = None
        pack.gaps.append(f"Price history unavailable: {e}")
    src_px = f"Yahoo Finance daily closes, as of {ph['as_of']}" if ph else ""
    if ph:
        pack.add("price", f"Share price ({ph['as_of']})", ph["price"], "$", src_px)
        pack.add("peak", f"5-year closing high ({ph['peak_date']})", ph["peak"], "$", src_px)
        pack.add("drawdown", "Below the closing high", (1 - ph["price"] / ph["peak"]) * 100, "%", src_px)
        if ph.get("high_52w_intraday"):
            pack.add("drawdown_intraday", f"Below the 52-week intraday high (${ph['high_52w_intraday']:,.2f})",
                     (1 - ph["price"] / ph["high_52w_intraday"]) * 100, "%", src_px)
        pack.add("one_year", "Change over the last year", _pct(ph["price"], ph["year_ago"]), "%", src_px, "signed")
        d0, p0 = ph["five_years_ago"]
        pack.add("five_year", f"Change since {d0}", _pct(ph["price"], p0), "%", src_px, "signed")
        if ph["worst_prior"]:
            hd, hv, ld, lv = ph["worst_prior"]
            pack.add("prior_crash", f"Biggest earlier fall in 5 years: {hd} high to {ld} low", (1 - lv / hv) * 100, "%",
                     src_px, f"${hv:,.2f} to ${lv:,.2f}")
        if sh:
            mcap = ph["price"] * sh.value / B
            pack.add("market_cap", "Market value (price x shares outstanding)", mcap, "$B",
                     f"computed: {src_px}; shares from {sh.source}")
            peak_cap = ph["peak"] * sh.value / B
            pack.add("value_lost", "Market value lost since the high (same share count)", peak_cap - mcap, "$B",
                     "computed from the two prices above")
            for k, label, unit in (("net_income_ttm", "Price to earnings (last 4 quarters)", "x"),
                                   ("revenue_ttm", "Price to sales (last 4 quarters)", "x")):
                f = pack.get(k)
                if f and f.value > 0:
                    pack.add(f"pe" if k.startswith("net") else "ps", label, mcap / f.value, unit,
                             f"market value / {f.label}")
            fcf = pack.get("free_cash_flow_ttm")
            if fcf:
                pack.add("fcf_yield", "Free cash flow yield (FCF / market value)", fcf.value / mcap * 100, "%",
                         "computed")

    # ---- red flags and tensions: the raw material for the hook
    rev, rev_p = last("revenue"), last("revenue", 2)
    ar, ar_p = last("receivables"), last("receivables", 2)
    if rev and ar and rev_p and ar_p and rev.end == ar.end:
        dso = ar.value / rev.value * 91
        dso_p = ar_p.value / rev_p.value * 91
        pack.add("dso", f"Days to collect from customers ({ar.end})", dso, "days",
                 "receivables / quarterly revenue x 91", f"previous quarter {dso_p:.0f} days")
        if _pct(ar.value, ar_p.value) > _pct(rev.value, rev_p.value) + 10:
            pack.flags.append(
                f"Customers owe a lot more: receivables {_pct(ar.value, ar_p.value):+.0f}% in one quarter vs revenue "
                f"{_pct(rev.value, rev_p.value):+.0f}% (collection time {dso_p:.0f} -> {dso:.0f} days).")
    inv, inv_p = last("inventory"), last("inventory", 2)
    if inv and inv_p and rev and rev_p and _pct(inv.value, inv_p.value) > _pct(rev.value, rev_p.value) + 5:
        pack.flags.append(f"Inventory {_pct(inv.value, inv_p.value):+.0f}% in a quarter, faster than revenue "
                          f"({_pct(rev.value, rev_p.value):+.0f}%).")
    debt, debt_p = last("long_term_debt"), last("long_term_debt", 2)
    if debt and debt_p and debt.value > debt_p.value * 1.5:
        pack.flags.append(f"Long-term debt jumped from ${debt_p.value / B:.1f}B to ${debt.value / B:.1f}B in one quarter.")
    eq, eq_y = last("equity_investments"), back("equity_investments", 170, 200)
    if eq and eq_y and eq.value > eq_y.value * 1.5:
        pack.flags.append(f"Stakes in listed companies grew from ${eq_y.value / B:.1f}B ({eq_y.end}) to "
                          f"${eq.value / B:.1f}B ({eq.end}). Check whether these are customers (circular money).")
    ni, ocf, gains = last("net_income"), last("operating_cash_flow"), m.get("investment_gains") or []
    for g in gains[-2:]:
        q_ni = next((x for x in m["net_income"] if x.end == g.end), None)
        if q_ni and g.value > 0 and g.value / q_ni.value > 0.1:
            pack.flags.append(f"Quarter ended {g.end}: ${g.value / B:.1f}B of the ${q_ni.value / B:.1f}B net income "
                              f"({g.value / q_ni.value * 100:.0f}%) was gains on investments, not from the main business.")
    if ni and ocf and ni.end == ocf.end and ocf.value < ni.value * 0.6:
        pack.flags.append(f"Profit is not turning into cash: quarter ended {ni.end} net income ${ni.value / B:.1f}B "
                          f"but operating cash flow only ${ocf.value / B:.1f}B.")
    ps, eq_now = last("private_stakes"), last("equity_investments")
    if ps and eq_now and ps.end == eq_now.end:
        mk = last("private_markups")
        pack.add("all_stakes", f"All stakes in other companies at {ps.end} (listed + private)",
                 (ps.value + eq_now.value) / B, "$B", ps.source)
        if mk and mk.end == ps.end:
            pack.flags.append(f"${ps.value / B:.1f}B is in private companies with no market price; "
                              f"${mk.value / B:.1f}B of that value comes from NVIDIA marking them up.")
    bb, fcf = pack.get("buybacks_ttm"), pack.get("free_cash_flow_ttm")
    capex_t, rev_t, ocf_t = pack.get("capex_ttm"), pack.get("revenue_ttm"), pack.get("operating_cash_flow_ttm")
    if fcf and fcf.value < 0:
        pack.flags.append(f"Burning cash: free cash flow was ${fcf.value:.1f}B over the last 4 quarters "
                          f"(operating cash ${ocf_t.value:.1f}B minus capital spending ${capex_t.value:.1f}B)."
                          if ocf_t and capex_t else f"Burning cash: free cash flow ${fcf.value:.1f}B over the last 4 quarters.")
    if capex_t and rev_t and capex_t.value > rev_t.value * 0.5:
        pack.flags.append(f"Capital spending (${capex_t.value:.1f}B) was {capex_t.value / rev_t.value * 100:.0f}% of revenue "
                          f"(${rev_t.value:.1f}B) over the last 4 quarters.")
    bl = last("backlog")
    if bl and rev_t:
        pack.add("backlog_years", "Signed contracts divided by yearly revenue", bl.value / B / rev_t.value, "x",
                 f"backlog from {bl.source} / revenue last 4 quarters")
    pc, pc_p = last("purchase_commitments"), back("purchase_commitments", 80, 100)
    if pc and pc_p and pc.value > pc_p.value * 1.5:
        pack.flags.append(f"Purchase commitments jumped from ${pc_p.value / B:.1f}B to ${pc.value / B:.1f}B in one quarter.")
    std = last("short_term_debt")
    if debt and std and debt.end == std.end:
        pack.add("total_debt", f"Total debt at {debt.end} (long-term + due within a year)", (debt.value + std.value) / B,
                 "$B", f"{debt.source}")
    if bb and fcf and fcf.value > 0 and bb.value > fcf.value * 0.8:
        pack.flags.append(f"Buybacks (${bb.value:.1f}B) used {bb.value / fcf.value * 100:.0f}% of free cash flow "
                          f"(${fcf.value:.1f}B) over the last 4 quarters.")
    for f in fl:
        if f.form.startswith("NT "):
            pack.flags.append(f"{f.what} (filed {f.filed}). Read the reason in Part IV of the notice.")
        if f.form == "8-K" and {"4.02", "4.01", "5.02", "1.05", "2.05"} & set(f.items):
            pack.flags.append(f"{f.what} (filed {f.filed}).")
    latest_q = last("revenue")
    if latest_q:
        newest_periodic = next((f for f in fl if f.form in ("10-Q", "10-K")), None)
        late = next((f for f in fl if f.form.startswith("NT ")), None)
        if late:
            pack.gaps.append(f"Latest financials in SEC data are for the quarter ended {latest_q.end}. The next report "
                             f"is late (NT filed {late.filed}); newer numbers exist only in the earnings press release "
                             "(8-K item 2.02 exhibit 99.1), which is unaudited.")

    # ---- headlines
    log("Headlines...")
    try:
        hs = news.fetch(days=news_days, log=log)
        pack.headlines = [h for h in hs if ticker in scoring.match_tickers(h.title)]
    except Exception as e:  # news is nice-to-have
        pack.gaps.append(f"Headlines unavailable: {e}")

    # ---- documents
    if docs_dir is not None:
        log("Downloading filing documents...")
        for f in fl:
            filings_mod.download(f, cik, docs_dir, log)
        if not any(f.text_file for f in fl):
            pack.gaps.append("Filing documents were not downloaded (SEC needs SCOUT_USER_AGENT with a contact).")
    else:
        pack.gaps.append("Filing documents not downloaded: rerun with --docs to read the notices and press releases.")

    pack.gaps += [
        "Analyst consensus (number of analysts, average target, ratings): not collected yet, add by hand from a "
        "source you can cite.",
        "Customer concentration and purchase commitments: read the latest 10-Q notes (concentration of revenue, "
        "commitments).",
    ]
    return pack
