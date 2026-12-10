"""Fetch ranking data from the US Census Bureau ACS 1-year API.

Docs: https://www.census.gov/data/developers/data-sets/acs-1year.html
A free API key (CENSUS_API_KEY) is optional but recommended:
https://api.census.gov/data/key_signup.html
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass

import requests

API = "https://api.census.gov/data/{year}/acs/acs1"
POP_VAR = "B01003_001E"
# Census "missing / not available" sentinel values are large negatives.
MISSING = {-666666666, -999999999, -888888888, -222222222, -333333333, -555555555}


@dataclass
class Row:
    name: str          # display name, e.g. "Austin, TX"
    value: float
    population: int


@dataclass
class Dataset:
    rows: list[Row]
    national: float | None
    year: int
    source_url: str
    source_name: str = "Census Bureau"
    source_line: str = ""      # footer text on frames; default = Census ACS
    asof_text: str = ""        # e.g. "November 2026"; default = year


STATE_ABBR = {
    "Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR", "California": "CA",
    "Colorado": "CO", "Connecticut": "CT", "Delaware": "DE", "District of Columbia": "DC",
    "Florida": "FL", "Georgia": "GA", "Hawaii": "HI", "Idaho": "ID", "Illinois": "IL",
    "Indiana": "IN", "Iowa": "IA", "Kansas": "KS", "Kentucky": "KY", "Louisiana": "LA",
    "Maine": "ME", "Maryland": "MD", "Massachusetts": "MA", "Michigan": "MI", "Minnesota": "MN",
    "Mississippi": "MS", "Missouri": "MO", "Montana": "MT", "Nebraska": "NE", "Nevada": "NV",
    "New Hampshire": "NH", "New Jersey": "NJ", "New Mexico": "NM", "New York": "NY",
    "North Carolina": "NC", "North Dakota": "ND", "Ohio": "OH", "Oklahoma": "OK", "Oregon": "OR",
    "Pennsylvania": "PA", "Rhode Island": "RI", "South Carolina": "SC", "South Dakota": "SD",
    "Tennessee": "TN", "Texas": "TX", "Utah": "UT", "Vermont": "VT", "Virginia": "VA",
    "Washington": "WA", "West Virginia": "WV", "Wisconsin": "WI", "Wyoming": "WY",
    "Puerto Rico": "PR",
}

_PLACE_SUFFIX = re.compile(
    r"\s+(city and borough|consolidated government \(balance\)|metro government \(balance\)|"
    r"unified government \(balance\)|metropolitan government \(balance\)|urban county|"
    r"municipality|city|town|village|borough|CDP)$",
    re.IGNORECASE,
)


def clean_place_name(raw: str) -> str:
    """'Nashville-Davidson metropolitan government (balance), Tennessee' -> 'Nashville-Davidson, TN'."""
    place, _, state = raw.rpartition(", ")
    place = _PLACE_SUFFIX.sub("", place).strip()
    return f"{place}, {STATE_ABBR.get(state, state)}"


def _vars_for(topic: dict) -> list[str]:
    if topic["kind"] == "value":
        return [topic["variable"]]
    num = topic["numerator"]
    num = num if isinstance(num, list) else [num]
    return [*num, topic["denominator"]]


def _compute(topic: dict, rec: dict[str, str]) -> float | None:
    try:
        nums = {k: float(v) for k, v in rec.items() if re.fullmatch(r"B\d+_\d+E", k)}
    except (TypeError, ValueError):
        return None
    if any(v in MISSING for v in nums.values()):
        return None
    if topic["kind"] == "value":
        return nums[topic["variable"]]
    num = topic["numerator"]
    num = num if isinstance(num, list) else [num]
    den = nums[topic["denominator"]]
    if den <= 0:
        return None
    return 100.0 * sum(nums[n] for n in num) / den


def _get(year: int, params: dict) -> list[dict[str, str]]:
    key = os.environ.get("CENSUS_API_KEY")
    if key:
        params = {**params, "key": key}
    r = requests.get(API.format(year=year), params=params, timeout=60)
    r.raise_for_status()
    header, *data = r.json()
    return [dict(zip(header, row)) for row in data]


def fetch(topic: dict, year: int | None = None, min_city_pop: int = 250_000) -> Dataset:
    """Fetch every state (or every big city) plus the national figure for one topic.

    With no year, tries the most recent ACS 1-year releases first.
    """
    years = [year] if year else [2025, 2024, 2023]
    last_err: Exception | None = None
    for y in years:
        try:
            return _fetch_year(topic, y, min_city_pop)
        except requests.HTTPError as e:  # year not released yet -> try older
            last_err = e
    raise RuntimeError(f"Census API failed for {topic['id']}: {last_err}")


def _fetch_year(topic: dict, year: int, min_city_pop: int) -> Dataset:
    get = ",".join(["NAME", POP_VAR, *_vars_for(topic)])
    geo = {"state": "state:*", "city": "place:*"}[topic["geo"]]

    rows: list[Row] = []
    for rec in _get(year, {"get": get, "for": geo}):
        name = rec["NAME"]
        if name == "Puerto Rico" or name.endswith(", Puerto Rico"):
            continue  # keep rankings to the 50 states + DC
        pop = int(float(rec[POP_VAR]))
        if topic["geo"] == "city":
            if pop < min_city_pop:
                continue
            name = clean_place_name(name)
        value = _compute(topic, {k: v for k, v in rec.items() if k != POP_VAR})
        if value is not None:
            rows.append(Row(name=name, value=value, population=pop))

    us = _get(year, {"get": get, "for": "us:1"})
    national = _compute(topic, {k: v for k, v in us[0].items() if k != POP_VAR}) if us else None

    source = f"https://data.census.gov/ (ACS {year} 1-Year Estimates, {', '.join(_vars_for(topic))})"
    return Dataset(rows=rows, national=national, year=year, source_url=source)


def rank(ds: Dataset, order: str, top: int) -> list[Row]:
    rows = sorted(ds.rows, key=lambda r: r.value, reverse=(order == "desc"))
    return rows[:top]
