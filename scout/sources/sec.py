"""SEC EDGAR: late filings, important 8-Ks, and 13F filings by famous funds.

Uses EDGAR full-text search (efts.sec.gov), which is free and needs no key.
SEC asks automated clients to send a contact in the User-Agent; set
SCOUT_USER_AGENT="YourProject you@example.com" (see scout/http.py).
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from urllib.parse import urlencode

from .. import http
from ..config import FAMOUS_FUNDS, IMPORTANT_8K_ITEMS, RED_FLAG_FORMS, WATCHLIST, WATCHLIST_CIKS
from ..models import Signal

EFTS = "https://efts.sec.gov/LATEST/search-index"


def _search(forms: str, start: date, end: date, ciks: list[str] | None = None) -> list[dict]:
    params = {"forms": forms, "dateRange": "custom", "startdt": start.isoformat(), "enddt": end.isoformat()}
    if ciks:
        params["ciks"] = ",".join(ciks)
    data = http.get_json(f"{EFTS}?{urlencode(params)}")
    return [h["_source"] | {"_id": h["_id"]} for h in data.get("hits", {}).get("hits", [])]


def filing_url(hit: dict) -> str:
    cik = hit["ciks"][0].lstrip("0")
    adsh = hit["adsh"]
    doc = hit["_id"].split(":", 1)[1] if ":" in hit["_id"] else ""
    return f"https://www.sec.gov/Archives/edgar/data/{cik}/{adsh.replace('-', '')}/{doc}"


def tickers_from_display(name: str) -> list[str]:
    """'NVIDIA CORP  (NVDA)  (CIK 0001045810)' -> ['NVDA'].

    Companies list several share classes ('GOOG, GOOGL, GOOGM'); keep the one on
    our watchlist so they group into one topic, otherwise the first.
    """
    parts = [p.strip() for p in name.split("(")[1:] if not p.startswith("CIK")]
    if not parts:
        return []
    all_t = [t.strip() for t in parts[0].rstrip(") ").split(",") if t.strip()]
    on_list = [t for t in all_t if t in WATCHLIST]
    return on_list[:1] or all_t[:1]


def _company(name: str) -> str:
    return name.split("(")[0].strip()


def parse_hits(hits: list[dict]) -> list[Signal]:
    out: list[Signal] = []
    for h in hits:
        form = h.get("form") or h.get("file_type") or ""
        name = (h.get("display_names") or [""])[0]
        company = _company(name)
        base = dict(
            source="sec",
            url=filing_url(h),
            published=datetime.fromisoformat(h["file_date"]).replace(tzinfo=timezone.utc),
            tickers=tickers_from_display(name),
        )
        if form in RED_FLAG_FORMS:
            out.append(Signal(kind=form, title=f"{company} filed {form}: {RED_FLAG_FORMS[form]}",
                              facts={"company": company, "form": form}, **base))
        elif form.startswith("8-K"):
            items = [i for i in (h.get("items") or []) if i in IMPORTANT_8K_ITEMS]
            if items:
                what = ", ".join(IMPORTANT_8K_ITEMS[i] for i in items)
                out.append(Signal(kind="8-K", title=f"{company} 8-K: {what}",
                                  facts={"company": company, "items": items}, **base))
        elif form.startswith("13F"):
            cik = h["ciks"][0]
            fund = FAMOUS_FUNDS.get(cik, company)
            out.append(Signal(source="13f", kind="13F", title=f"{fund} filed its 13F holdings",
                              url=base["url"], published=base["published"],
                              facts={"fund": fund, "cik": cik}))
    return out


def fetch(days: int = 3, fund_days: int = 21, log=print) -> list[Signal]:
    today = date.today()
    start = today - timedelta(days=days)
    queries = [
        # Late filings, any company. Rare, and each one is a story.
        ("late filings", lambda: _search("NT 10-Q,NT 10-K", start, today)),
        # 8-Ks with important items, watchlist only.
        ("8-K", lambda: _search("8-K", start, today, list(WATCHLIST_CIKS.values()))),
        # 13Fs from famous funds. Quarterly, so look back further.
        ("13F", lambda: _search("13F-HR", today - timedelta(days=fund_days), today, list(FAMOUS_FUNDS))),
    ]
    signals: list[Signal] = []
    for label, run in queries:
        try:
            signals += parse_hits(run())
        except http.FetchError as e:
            log(f"  ! SEC query failed ({label}): {e}")
    return signals
