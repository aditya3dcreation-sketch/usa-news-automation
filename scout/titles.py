"""Title and thumbnail-text ideas, using the title formulas from the breakdown doc.

These are starting points for a human (or the script writer) to pick from.
Every number in them comes straight from a signal, so it can be checked.
"""
from __future__ import annotations

from .config import WATCHLIST
from .models import Topic


def _first(topic: Topic, kind: str):
    return next((s for s in topic.signals if s.kind == kind), None)


def suggest(topic: Topic) -> Topic:
    name = topic.label
    up = name.upper()
    titles: list[str] = []
    thumbs: list[str] = []
    news_text = " ".join(s.title.lower() for s in topic.signals if s.source == "news")

    late = _first(topic, "NT 10-Q") or _first(topic, "NT 10-K")
    dd = _first(topic, "drawdown")
    day = _first(topic, "daily_move")
    k8 = _first(topic, "8-K")
    f13 = _first(topic, "13F")

    if topic.key.startswith("FUND:") and f13:
        fund = f13.facts["fund"].split(" (")[0]
        titles += [f"{fund} Just Revealed What It Bought. What's the Catch?",
                   f"{fund} Is Selling. Here's What They Know."]
        thumbs += [f"{fund.upper()} / IS SELLING", "SMART MONEY / IS LEAVING"]
    if topic.key == "MARKET":
        movers = [s for s in topic.signals if s.source == "price"]
        # A one-day stock move is the story; a crypto weekly swing is background.
        movers.sort(key=lambda s: (s.kind != "daily_move", s.facts["name"] == "Bitcoin",
                                   -abs(s.facts["day_pct"] if s.kind == "daily_move" else s.facts["week_pct"])))
        if movers:
            m = movers[0]
            pct = m.facts["day_pct"] if m.kind == "daily_move" else m.facts["week_pct"]
            when = "in a Day" if m.kind == "daily_move" else "in a Week"
            verb = "Fell" if pct < 0 else "Jumped"
            titles.append(f"{m.facts['name']} Just {verb} {abs(pct):.0f}% {when}. Is History Repeating?")
        titles += ["Wall Street Is Selling Stocks. Here's Why.",
                   "Is This 2000 All Over Again?"]
        thumbs += ["HISTORY IS / REPEATING", "THE CRASH / HAS STARTED?"]
        topic.title_ideas, topic.thumbnail_ideas = titles[:4], thumbs[:3]
        return topic
    if late:
        titles += [f"{name} Just Delayed Its Earnings Report. Here's What That Means.",
                   f"{name} Is Priced for a Disaster"]
        thumbs += [f"{up} IS / LATE", f"{up} / RED FLAG"]
    if k8 and "4.02" in k8.facts.get("items", []):
        titles.append(f"{name} Just Admitted Its Numbers Were Wrong. Here's the Problem.")
        thumbs.append(f"{up} / NUMBERS WRONG")
    elif k8 and "5.02" in k8.facts.get("items", []):
        titles.append(f"{name}'s Leadership Is Changing. Here's the Problem.")
    if dd:
        pct = dd.facts["drawdown_pct"]
        titles += [f"{name} Is Down {pct:.0f}% From Its High. Cheap or a Value Trap?",
                   f"Is {name} a Turnaround Opportunity or Value Trap?"]
        thumbs += [f"{up} IS / TOO CHEAP", f"{up} COULD / FALL {min(50, round(pct / 10) * 10)}%"]
    if day and not dd:
        pct = day.facts["day_pct"]
        verb = "Soared" if pct > 0 else "Crashed"
        titles.append(f"{name} Just {verb} {abs(pct):.0f}% in a Day. Here's Why.")
    if "wall street" in news_text or "hedge fund" in news_text or "selling" in news_text:
        titles.append(f"Wall Street Is Selling {name}. Here's Why.")
        thumbs.append(f"{up} / SELL-OFF")
    if any(w in news_text for w in ("buffett", "berkshire", "burry", "druckenmiller", "ackman", "tepper")):
        titles.append(f"Why the Smartest Investors Are Watching {name} Right Now")
    if not titles and topic.key in WATCHLIST:
        titles += [f"Wall Street Sees {name} Going Higher. Here's the Problem.",
                   f"Is {name} a Turnaround Opportunity or Value Trap?"]
        thumbs.append(f"{up} IS / NOT CHEAP.")

    topic.title_ideas = list(dict.fromkeys(titles))[:4]
    topic.thumbnail_ideas = list(dict.fromkeys(thumbs))[:3]
    return topic
