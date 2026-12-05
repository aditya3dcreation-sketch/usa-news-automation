"""Offline tests. Fixtures are trimmed copies of real responses from 2026-12-05."""
import json
from datetime import datetime, timezone
from pathlib import Path

from scout import report, scoring, titles
from scout.models import Signal
from scout.sources import news, prices, sec

FX = Path(__file__).parent / "fixtures"
NOW = datetime(2026, 12, 5, 21, 0, tzinfo=timezone.utc)


def test_parse_marketwatch_rss():
    items = news.parse_rss((FX / "marketwatch.xml").read_bytes(), "MW")
    assert len(items) == 10
    assert items[2].title.startswith("Jensen Huang")
    assert items[2].published.tzinfo is not None
    assert all(i.url.startswith("https://www.marketwatch.com/") for i in items)


def test_google_news_title_suffix_is_stripped():
    xml = b"""<rss><channel><item><title>Stocks slip on Nvidia filing delay - Reuters</title>
    <link>https://x</link><pubDate>Fri, 04 Dec 2026 21:44:38 GMT</pubDate>
    <source url="https://reuters.com">Reuters</source></item></channel></rss>"""
    [s] = news.parse_rss(xml, "GN")
    assert s.title == "Stocks slip on Nvidia filing delay"
    assert s.facts["publisher"] == "Reuters"


def test_noise_and_ticker_matching():
    assert scoring.is_noise("My husband covers his dad's housing costs")
    assert scoring.match_tickers("Washington wants Jensen Huang out at Nvidia") == ["NVDA"]
    assert scoring.match_tickers("Amdocs reports earnings") == []  # no false AMD hit
    assert scoring.match_tickers("What lies ahead for Berkshire after Buffett") == ["BRK-B"]


def test_parse_sec_late_filing():
    data = json.loads((FX / "efts_nt10q.json").read_text())
    hits = [h["_source"] | {"_id": h["_id"]} for h in data["hits"]["hits"]]
    sigs = sec.parse_hits(hits)
    nv = next(s for s in sigs if s.tickers == ["NVDA"])
    assert nv.kind == "NT 10-Q"
    assert nv.url == "https://www.sec.gov/Archives/edgar/data/1045810/000104581026000095/q3fy27nt10-q.htm"


def test_share_classes_collapse_to_watchlist_ticker():
    assert sec.tickers_from_display("Alphabet Inc.  (GOOG, GOOGL, GOOGM)  (CIK 0001652044)") == ["GOOGL"]
    assert sec.tickers_from_display("BERKSHIRE HATHAWAY INC  (BRK-A, BRK-B)  (CIK 0001067983)") == ["BRK-B"]
    assert sec.tickers_from_display("Some Fund LP  (CIK 0000000001)") == []


def test_8k_only_keeps_important_items():
    base = {"ciks": ["0000796343"], "adsh": "0000796343-26-000001", "_id": "0000796343-26-000001:a.htm",
            "file_date": "2026-12-01", "display_names": ["ADOBE INC.  (ADBE)  (CIK 0000796343)"], "form": "8-K"}
    assert sec.parse_hits([base | {"items": ["2.02", "9.01"]}]) == []  # routine earnings release
    [s] = sec.parse_hits([base | {"items": ["5.02", "9.01"]}])
    assert s.tickers == ["ADBE"] and "executive" in s.title


def test_price_stats_from_real_chart():
    stats = prices.analyze_chart(json.loads((FX / "yahoo_chart_nvda.json").read_text()))
    assert stats["price"] == 138.81
    assert stats["drawdown_pct"] == 43.0
    assert stats["day_pct"] == -7.8
    kinds = {s.kind for s in prices.signals_from_stats(stats, "NVDA")}
    assert kinds == {"drawdown", "daily_move"}


def test_bad_chart_is_ignored():
    assert prices.analyze_chart({"chart": {"result": None}}) is None


def _nvda_day():
    stats = prices.analyze_chart(json.loads((FX / "yahoo_chart_nvda.json").read_text()))
    data = json.loads((FX / "efts_nt10q.json").read_text())
    sigs = sec.parse_hits([h["_source"] | {"_id": h["_id"]} for h in data["hits"]["hits"]])
    sigs += prices.signals_from_stats(stats, "NVDA")
    sigs += news.parse_rss((FX / "marketwatch.xml").read_bytes(), "MW")
    sigs.append(Signal(source="news", kind="headline", published=NOW,
                       title="Washington wants Jensen Huang out at Nvidia. Wall Street is betting he survives."))
    return sigs


def test_ranking_puts_multi_source_story_first():
    ranked = scoring.rank(_nvda_day(), now=NOW)
    top = ranked[0]
    assert top.key == "NVDA"
    assert top.label == "Nvidia"
    assert {s.source for s in top.signals} == {"news", "sec", "price"}
    assert any("SEC red flag" in r for r in top.reasons)
    # advice-column headlines never become topics
    assert not any("husband" in t.label.lower() for t in ranked)


def test_title_ideas_use_real_numbers():
    top = titles.suggest(scoring.rank(_nvda_day(), now=NOW)[0])
    assert "Nvidia Just Delayed Its Earnings Report. Here's What That Means." in top.title_ideas
    assert any("43%" in t for t in top.title_ideas)
    assert "NVIDIA IS / LATE" in top.thumbnail_ideas


def test_market_topic_titles_do_not_use_placeholder_name():
    sigs = [
        Signal(source="price", kind="daily_move", title="Chip Stocks fell 6.4% in one day", published=NOW,
               facts={"name": "Chip Stocks", "day_pct": -6.4, "week_pct": -9.0, "macro": True}),
        Signal(source="price", kind="weekly_move", title="Bitcoin is down 27.5% in a week", published=NOW,
               facts={"name": "Bitcoin", "day_pct": -1.0, "week_pct": -27.5, "macro": True}),
    ]
    [t] = scoring.rank(sigs, now=NOW)
    titles.suggest(t)
    assert t.title_ideas[0] == "Chip Stocks Just Fell 6% in a Day. Is History Repeating?"
    assert not any("whole market" in x.lower() for x in t.title_ideas + t.thumbnail_ideas)


def test_small_company_late_filing_scores_low():
    sig = Signal(source="sec", kind="NT 10-Q", title="TINY CO filed NT 10-Q", published=NOW,
                 tickers=["TINY"], facts={"company": "TINY CO"})
    [t] = scoring.rank([sig], now=NOW)
    assert t.score < 4  # under the default --min-score


def test_old_13f_scores_less_than_fresh():
    def f(day):
        return Signal(source="13f", kind="13F", title="x", published=datetime(2026, 12, day, tzinfo=timezone.utc),
                      facts={"fund": "Berkshire Hathaway", "cik": "0001067983"})
    fresh = scoring.rank([f(3)], now=NOW)[0].score
    old = scoring.rank([Signal(**{**f(3).__dict__, "published": datetime(2026, 11, 14, tzinfo=timezone.utc)})], now=NOW)[0].score
    assert fresh > old


def test_report_renders():
    topics = [titles.suggest(t) for t in scoring.rank(_nvda_day(), now=NOW)][:3]
    md = report.to_markdown(topics, NOW, {"news": 11, "sec": 2, "price": 2})
    assert "## 1. Nvidia" in md and "Research checklist" in md
    assert json.loads(report.to_json(topics, NOW))["topics"][0]["key"] == "NVDA"
