"""Find a company's important recent SEC filings and (optionally) download their text.

Listing uses data.sec.gov. Downloading the documents uses www.sec.gov/Archives,
which refuses clients without a contact in the User-Agent: set SCOUT_USER_AGENT
to "YourProject you@example.com" yourself before running with --docs.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path

from scout import http

SUBMISSIONS = "https://data.sec.gov/submissions/CIK{cik}.json"
ARCHIVE = "https://www.sec.gov/Archives/edgar/data/{cik}/{adsh}"

ITEM_NAMES = {
    "1.01": "major agreement signed", "1.05": "cybersecurity incident", "2.02": "earnings results",
    "2.03": "new debt", "2.05": "restructuring or layoffs", "2.06": "impairment",
    "3.01": "delisting notice", "4.01": "auditor change", "4.02": "past financials unreliable",
    "5.02": "executive or director change", "5.07": "shareholder vote results", "7.01": "Reg FD disclosure", "8.01": "other event",
}
KEY_FORMS = {"NT 10-Q", "NT 10-K", "8-K", "10-Q", "10-K", "10-Q/A", "10-K/A", "20-F", "6-K"}


@dataclass
class Filing:
    form: str
    filed: str
    period: str
    accession: str
    primary_doc: str
    items: list[str] = field(default_factory=list)
    url: str = ""
    text_file: str | None = None
    exhibits: list[str] = field(default_factory=list)

    @property
    def what(self) -> str:
        if self.form == "8-K":
            names = [ITEM_NAMES.get(i, i) for i in self.items if i != "9.01"]
            return "8-K: " + (", ".join(names) or "exhibits only")
        return {"NT 10-Q": "NT 10-Q: quarterly report will be late", "NT 10-K": "NT 10-K: annual report will be late",
                "10-Q": "10-Q: quarterly report", "10-K": "10-K: annual report"}.get(self.form, self.form)


def recent(cik: str, days: int = 120, submissions: dict | None = None) -> tuple[dict, list[Filing]]:
    sub = submissions or http.get_json(SUBMISSIONS.format(cik=cik.zfill(10)))
    r = sub["filings"]["recent"]
    cutoff = (date.today() - timedelta(days=days)).isoformat()
    out: list[Filing] = []
    latest_periodic_seen = False
    for i, form in enumerate(r["form"]):
        if form not in KEY_FORMS:
            continue
        filed = r["filingDate"][i]
        is_periodic = form in ("10-Q", "10-K", "20-F")
        # always keep the latest 10-Q/10-K even if older than the window
        if filed < cutoff and not (is_periodic and not latest_periodic_seen):
            continue
        if is_periodic:
            if latest_periodic_seen and filed < cutoff:
                continue
            latest_periodic_seen = True
        adsh = r["accessionNumber"][i]
        items = [x for x in (r["items"][i] or "").split(",") if x]
        f = Filing(form, filed, r["reportDate"][i], adsh, r["primaryDocument"][i], items)
        f.url = f"{ARCHIVE.format(cik=int(cik), adsh=adsh.replace('-', ''))}/{f.primary_doc}"
        out.append(f)
    return sub, out


class _Text(HTMLParser):
    BLOCK = {"p", "div", "br", "tr", "li", "h1", "h2", "h3", "h4", "table", "td"}

    def __init__(self):
        super().__init__()
        self.parts: list[str] = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "ix:header"):
            self.skip += 1
        elif tag in self.BLOCK:
            self.parts.append("\n" if tag != "td" else " ")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "ix:header"):
            self.skip = max(0, self.skip - 1)

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def html_to_text(html: str) -> str:
    p = _Text()
    p.feed(html)
    text = "".join(p.parts).replace("\xa0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    return re.sub(r"\n\s*\n+", "\n\n", text).strip()


def download(f: Filing, cik: str, outdir: Path, log=print) -> None:
    """Save the filing's main document (and an 8-K's press-release exhibits) as text."""
    outdir.mkdir(parents=True, exist_ok=True)
    stem = f"{f.filed}_{f.form.replace(' ', '').replace('/', '-')}_{f.accession}"
    try:
        path = outdir / f"{stem}.txt"
        path.write_text(html_to_text(http.get(f.url).decode("utf-8", "replace")))
        f.text_file = str(path)
    except http.FetchError as e:
        log(f"  ! could not download {f.form} {f.filed}: {e}")
        if "403" in str(e):
            log('    SEC Archives needs a contact. Set SCOUT_USER_AGENT="YourProject you@example.com" and rerun.')
        return
    if f.form == "8-K" and "9.01" in f.items:
        base = ARCHIVE.format(cik=int(cik), adsh=f.accession.replace("-", ""))
        try:
            index = json.loads(http.get(f"{base}/index.json"))
        except (http.FetchError, ValueError) as e:
            log(f"  ! could not list exhibits for 8-K {f.filed}: {e}")
            return
        for item in index.get("directory", {}).get("item", []):
            name = item.get("name", "")
            if re.search(r"(ex|exhibit)-?99", name, re.I) and name.endswith((".htm", ".html")):
                try:
                    p = outdir / f"{stem}_{name.rsplit('.', 1)[0]}.txt"
                    p.write_text(html_to_text(http.get(f"{base}/{name}").decode("utf-8", "replace")))
                    f.exhibits.append(str(p))
                except http.FetchError as e:
                    log(f"  ! could not download exhibit {name}: {e}")
