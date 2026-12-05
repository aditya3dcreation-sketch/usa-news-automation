"""Price moves: drawdown from 52-week high and big daily/weekly moves.

Uses Yahoo Finance's public chart endpoint. It is unofficial and has no
published terms for automated use, so keep the watchlist small and runs rare
(the scout makes one request per ticker per run).
"""
from __future__ import annotations

from datetime import datetime, timezone

from .. import http
from ..models import Signal

CHART = "https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=1y&interval=1d"

DRAWDOWN_MIN = 20.0  # % below 52-week high
DAILY_MOVE_MIN = 6.0  # % in one day
WEEKLY_MOVE_MIN = 12.0  # % over 5 trading days


def analyze_chart(data: dict, label: str | None = None) -> dict | None:
    """Return price stats from a Yahoo chart response, or None if unusable."""
    try:
        res = data["chart"]["result"][0]
    except (KeyError, IndexError, TypeError):
        return None
    meta = res.get("meta", {})
    closes = [c for c in (res.get("indicators", {}).get("quote", [{}])[0].get("close") or []) if c is not None]
    if len(closes) < 6:
        return None
    price = meta.get("regularMarketPrice") or closes[-1]
    high = max(closes + [meta.get("fiftyTwoWeekHigh") or 0])
    return {
        "symbol": meta.get("symbol"),
        "name": label or meta.get("shortName") or meta.get("symbol"),
        "price": round(price, 2),
        "high_52w": round(high, 2),
        "drawdown_pct": round((1 - price / high) * 100, 1) if high else 0.0,
        "day_pct": round((price / closes[-2] - 1) * 100, 1),
        "week_pct": round((price / closes[-6] - 1) * 100, 1),
        "as_of": datetime.fromtimestamp(meta.get("regularMarketTime", 0), tz=timezone.utc),
    }


def signals_from_stats(stats: dict, ticker: str, is_macro: bool = False) -> list[Signal]:
    out: list[Signal] = []
    name, p = stats["name"], stats["price"]
    common = dict(source="price", published=stats["as_of"], tickers=[] if is_macro else [ticker],
                  url=f"https://finance.yahoo.com/quote/{ticker}", facts=stats | {"macro": is_macro})
    if not is_macro and stats["drawdown_pct"] >= DRAWDOWN_MIN:
        out.append(Signal(kind="drawdown",
                          title=f"{name} is {stats['drawdown_pct']:.0f}% below its 52-week high (${p} vs ${stats['high_52w']})",
                          **common))
    if abs(stats["day_pct"]) >= DAILY_MOVE_MIN:
        word = "jumped" if stats["day_pct"] > 0 else "fell"
        out.append(Signal(kind="daily_move", title=f"{name} {word} {abs(stats['day_pct']):.1f}% in one day", **common))
    if abs(stats["week_pct"]) >= WEEKLY_MOVE_MIN:
        word = "up" if stats["week_pct"] > 0 else "down"
        out.append(Signal(kind="weekly_move", title=f"{name} is {word} {abs(stats['week_pct']):.1f}% in a week", **common))
    return out


def fetch(watchlist: list[str], macro: dict[str, str], log=print) -> list[Signal]:
    signals: list[Signal] = []
    targets = [(t, None, False) for t in watchlist] + [(t, label, True) for t, label in macro.items()]
    for ticker, label, is_macro in targets:
        try:
            stats = analyze_chart(http.get_json(CHART.format(sym=ticker)), label)
        except (http.FetchError, ValueError) as e:
            log(f"  ! price failed: {ticker}: {e}")
            continue
        if stats:
            signals += signals_from_stats(stats, ticker, is_macro)
    return signals
