"""Offline tests for the research pack's XBRL handling and text extraction."""
from research import filings, xbrl


def _row(val, end, start=None, form="10-Q", filed="2026-08-26", accn="A"):
    r = {"val": val, "end": end, "form": form, "filed": filed, "accn": accn}
    if start:
        r["start"] = start
    return r


def _facts(tag, rows):
    return {"facts": {"us-gaap": {tag: {"units": {"USD": rows}}}}}


def test_quarters_rebuilt_from_year_to_date_and_annual_totals():
    rows = [
        _row(10, "2025-04-27", "2025-01-27", accn="q1"),                 # Q1 (3 months)
        _row(25, "2025-07-27", "2025-01-27", accn="q2"),                 # 6-month YTD
        _row(45, "2025-10-26", "2025-01-27", accn="q3"),                 # 9-month YTD
        _row(70, "2026-01-25", "2025-01-27", form="10-K", accn="k"),     # full year
    ]
    q = xbrl.quarterly(_facts("NetCashProvidedByUsedInOperatingActivities", rows),
                       ["NetCashProvidedByUsedInOperatingActivities"])
    assert [(p.end, p.value) for p in q] == [("2025-04-27", 10), ("2025-07-27", 15), ("2025-10-26", 20), ("2026-01-25", 25)]
    assert q[-1].form == "10-K" and q[-1].accn == "k"


def test_restated_value_wins():
    rows = [_row(5, "2025-04-27", "2025-01-27", filed="2025-05-20"),
            _row(6, "2025-04-27", "2025-01-27", filed="2026-05-20")]
    [p] = xbrl.quarterly(_facts("Revenues", rows), ["Revenues"])
    assert p.value == 6


def test_preferred_tag_kept_when_both_are_current():
    facts = {"facts": {"us-gaap": {
        "LongTermDebt": {"units": {"USD": [_row(33.4, "2026-07-26")]}},
        "LongTermDebtNoncurrent": {"units": {"USD": [_row(32.4, "2026-07-26")]}},
    }}}
    assert xbrl.instant(facts, ["LongTermDebt", "LongTermDebtNoncurrent"])[-1].value == 33.4


def test_newer_tag_used_when_old_one_stopped():
    facts = {"facts": {"us-gaap": {
        "MarketableSecuritiesCurrent": {"units": {"USD": [_row(49, "2025-10-26")]}},
        "DebtSecuritiesCurrent": {"units": {"USD": [_row(34, "2026-07-26")]}},
    }}}
    assert xbrl.instant(facts, ["MarketableSecuritiesCurrent", "DebtSecuritiesCurrent"])[-1].value == 34


def test_html_to_text_drops_hidden_xbrl_header():
    html = "<html><ix:header><x>junk</x></ix:header><p>PART IV</p><p>The report&nbsp;is late.</p></html>"
    assert filings.html_to_text(html) == "PART IV\nThe report is late."


def test_filing_summary_names_8k_items():
    f = filings.Filing("8-K", "2026-11-23", "2026-11-22", "x", "d.htm", ["5.02", "9.01"])
    assert f.what == "8-K: executive or director change"


def test_dcf_matches_hand_calculation():
    from research import dcf
    # flat $100 revenue, 40% margin -> $40 a year; r=10%, terminal 2%
    d = dcf.dcf(100, [0] * 5, 0.40, 0.10, 0.02)
    annuity = sum(40 / 1.1 ** t for t in range(1, 6))
    terminal = 40 * 1.02 / 0.08 / 1.1 ** 5
    assert abs(d["enterprise"] - (annuity + terminal)) < 1e-9
    assert dcf.per_share(d["enterprise"], 10, 2) == (d["enterprise"] + 10) / 2


def test_reverse_dcf_recovers_the_growth_it_was_given():
    from research import dcf
    target = dcf.per_share(dcf.dcf(100, [0.12] * 5, 0.4, 0.1, 0.03)["enterprise"], 5, 1)
    g = dcf.implied_growth(target, 100, 0.4, 0.1, 0.03, 5, 1)
    assert abs(g - 0.12) < 1e-6
