"""Housing data: Zillow Research public CSVs + FRED mortgage rates.

Zillow data: https://www.zillow.com/research/data/  (free, attribution required:
"Data provided by Zillow Research")
FRED 30-year mortgage rate: https://fred.stlouisfed.org/series/MORTGAGE30US
Files are monthly; they are cached under .cache/ for the current month.
"""
from __future__ import annotations

import csv
import io
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import requests

BASE = "https://files.zillowstatic.com/research/public_csvs"
FILES = {
    # metric id: (path, description)
    "home_value": ("zhvi/Metro_zhvi_uc_sfrcondo_tier_0.33_0.67_sm_sa_month.csv", "typical home value (ZHVI)"),
    "inventory": ("invt_fs/Metro_invt_fs_uc_sfrcondo_sm_month.csv", "active for-sale listings"),
    "price_cuts": ("perc_listings_price_cut/Metro_perc_listings_price_cut_uc_sfrcondo_sm_month.csv",
                   "share of listings with a price cut"),
    "days_pending": ("med_doz_pending/Metro_med_doz_pending_uc_sfrcondo_sm_month.csv",
                     "median days to pending"),
    "rent": ("zori/Metro_zori_uc_sfrcondomfr_sm_month.csv", "typical rent (ZORI)"),
}
FRED_MORTGAGE = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=MORTGAGE30US"
CACHE = Path(__file__).resolve().parent.parent / ".cache"
NATIONAL = "United States"

Series = list[tuple[date, float]]


@dataclass
class Metro:
    name: str          # "Austin, TX"
    size_rank: int     # 0 = United States, 1 = New York, ...


def _download(url: str, name: str) -> str:
    CACHE.mkdir(exist_ok=True)
    path = CACHE / f"{date.today():%Y-%m}_{name}"
    if path.exists():
        return path.read_text()
    r = requests.get(url, timeout=120, headers={"User-Agent": "usa-rankings-bot/1.0"})
    r.raise_for_status()
    path.write_text(r.text)
    return r.text


def _parse_date(s: str) -> date | None:
    try:
        y, m, d = (int(x) for x in s.split("-"))
        return date(y, m, d)
    except ValueError:
        return None


def load(metric: str) -> tuple[dict[str, Series], list[Metro]]:
    """Return {region name: [(month, value), ...]} and the metro list ordered by size."""
    path, _ = FILES[metric]
    text = _download(f"{BASE}/{path}", f"{metric}.csv")
    reader = csv.DictReader(io.StringIO(text))
    date_cols = [(c, _parse_date(c)) for c in reader.fieldnames or []]
    date_cols = [(c, d) for c, d in date_cols if d]
    out: dict[str, Series] = {}
    metros: list[Metro] = []
    for row in reader:
        name = row["RegionName"]
        series = [(d, float(row[c])) for c, d in date_cols if row.get(c) not in (None, "")]
        if metric == "price_cuts" and series and max(v for _, v in series) <= 1.0:
            series = [(d, v * 100) for d, v in series]  # fraction -> percent
        out[name] = series
        metros.append(Metro(name, int(float(row.get("SizeRank") or 0))))
    metros.sort(key=lambda m: m.size_rank)
    return out, metros


def mortgage_rates() -> Series:
    text = _download(FRED_MORTGAGE, "mortgage30.csv")
    rows = list(csv.reader(io.StringIO(text)))[1:]
    return [(d, float(v)) for ds, v in rows if (d := _parse_date(ds)) and v not in ("", ".")]


def value_at(series: Series, when: date) -> float | None:
    """Value of the last point on or before `when`."""
    best = None
    for d, v in series:
        if d <= when:
            best = v
        else:
            break
    return best


def months_ago(d: date, n: int) -> date:
    y, m = divmod(d.year * 12 + (d.month - 1) - n, 12)
    # end of month, like Zillow's columns
    nxt = date(y + (m + 1) // 12, (m + 1) % 12 + 1, 1)
    return date.fromordinal(nxt.toordinal() - 1)


def find_metro(query: str, metros: list[Metro]) -> str:
    """'austin' -> 'Austin, TX'."""
    q = query.lower().strip()
    for m in metros:
        if m.name.lower() == q:
            return m.name
    hits = [m for m in metros if m.name.lower().startswith(q) or q in m.name.lower().split(",")[0]]
    if not hits:
        raise SystemExit(f"No metro matching '{query}'. Try e.g. 'Austin, TX'.")
    return hits[0].name  # biggest match


def ranking_dataset(topic: dict):
    """Build a ranking Dataset (see fetch.py) from one Zillow metric.

    topic keys: metric (FILES key), kind: yoy | from_peak | latest, top_metros (default 100).
    """
    from .fetch import Dataset, Row

    series, metros = load(topic["metric_file"])
    keep = {m.name for m in metros if 0 < m.size_rank <= topic.get("top_metros", 100)}

    def stat(s: Series) -> float | None:
        if len(s) < 13:
            return None
        d, v = s[-1]
        if topic["kind"] == "yoy":
            prev = value_at(s, months_ago(d, 12))
            return (v / prev - 1) * 100 if prev else None
        if topic["kind"] == "from_peak":
            return (v / max(x for _, x in s) - 1) * 100
        return v

    rows = [Row(name, val, 0) for name in keep if name in series and (val := stat(series[name])) is not None]
    us = series.get(NATIONAL)
    asof = max((s[-1][0] for n, s in series.items() if n in keep and s), default=date.today())
    return Dataset(
        rows=rows, national=stat(us) if us else None, year=asof.year,
        source_url="https://www.zillow.com/research/data/",
        source_name="Zillow",
        source_line=f"Data provided by Zillow Research · {asof:%B %Y}",
        asof_text=f"{asof:%B %Y}",
    )
