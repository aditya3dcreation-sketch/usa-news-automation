"""Watchlists and keyword lists that drive topic scoring.

Edit these to change what the scout cares about.
"""

# Household-name stocks. A topic about one of these is far more likely to get views.
# ticker -> name aliases used to spot the company in headlines (lowercase).
WATCHLIST: dict[str, list[str]] = {
    "NVDA": ["nvidia", "jensen huang"],
    "AAPL": ["apple", "tim cook", "iphone"],
    "MSFT": ["microsoft", "satya nadella"],
    "GOOGL": ["alphabet", "google", "sundar pichai"],
    "AMZN": ["amazon", "aws", "andy jassy"],
    "META": ["meta platforms", "facebook", "zuckerberg"],
    "TSLA": ["tesla", "elon musk"],
    "BRK-B": ["berkshire", "buffett", "greg abel"],
    "AVGO": ["broadcom"],
    "AMD": ["amd", "advanced micro devices", "lisa su"],
    "INTC": ["intel"],
    "MU": ["micron"],
    "MRVL": ["marvell"],
    "TSM": ["tsmc", "taiwan semiconductor"],
    "ORCL": ["oracle", "larry ellison"],
    "CRM": ["salesforce"],
    "ADBE": ["adobe"],
    "NFLX": ["netflix"],
    "PLTR": ["palantir"],
    "RDDT": ["reddit"],
    "COST": ["costco"],
    "WMT": ["walmart"],
    "KO": ["coca-cola", "coca cola"],
    "JPM": ["jpmorgan", "jamie dimon"],
    "LLY": ["eli lilly"],
    "NVO": ["novo nordisk"],
    "DIS": ["disney"],
    "BA": ["boeing"],
    "COIN": ["coinbase"],
    "UNH": ["unitedhealth"],
}

# SEC CIK numbers for the watchlist (checked against EDGAR on 2026-12-05).
# Add the CIK here when you add a ticker above: https://www.sec.gov/edgar/searchedgar/companysearch
WATCHLIST_CIKS: dict[str, str] = {t: str(c).zfill(10) for t, c in {
    "NVDA": 1045810, "AAPL": 320193, "MSFT": 789019, "GOOGL": 1652044, "AMZN": 1018724,
    "META": 1326801, "TSLA": 1318605, "BRK-B": 1067983, "AVGO": 1730168, "AMD": 2488,
    "INTC": 50863, "MU": 723125, "MRVL": 1835632, "TSM": 1046179, "ORCL": 1341439,
    "CRM": 1108524, "ADBE": 796343, "NFLX": 1065280, "PLTR": 1321655, "RDDT": 1713445,
    "COST": 909832, "WMT": 104169, "KO": 21344, "JPM": 19617, "LLY": 59478,
    "NVO": 353278, "DIS": 1744489, "BA": 12927, "COIN": 1679788, "UNH": 731766,
}.items()}

# Market-wide tickers for "Wall Street is selling X" style macro topics.
MACRO_TICKERS: dict[str, str] = {
    "^GSPC": "The S&P 500",
    "^IXIC": "The Nasdaq",
    "^SOX": "Chip Stocks",
    "BTC-USD": "Bitcoin",
}

# Famous funds whose 13F filings become "smart money" videos. CIKs from SEC EDGAR.
FAMOUS_FUNDS: dict[str, str] = {
    "0001067983": "Berkshire Hathaway",
    "0001350694": "Bridgewater Associates (Ray Dalio)",
    "0001037389": "Renaissance Technologies (Jim Simons)",
    "0001536411": "Duquesne Family Office (Stanley Druckenmiller)",
    "0001603466": "Point72 (Steve Cohen)",
    "0001336528": "Pershing Square (Bill Ackman)",
    "0001649339": "Scion Asset Management (Michael Burry)",
    "0001006438": "Appaloosa (David Tepper)",
}

FAMOUS_INVESTORS = [
    "buffett", "munger", "berkshire", "burry", "druckenmiller", "dalio", "bridgewater",
    "ackman", "tepper", "renaissance", "simons", "cathie wood", "ark invest", "icahn",
    "soros", "point72", "steve cohen", "greg abel", "jim cramer",
]

# Words that signal the "smart money is moving" format, the one that went viral.
SMART_MONEY = [
    "wall street", "hedge fund", "billionaire", "selling", "sold", "dumping", "dumped",
    "bought", "buying", "stake", "13f", "insider", "institutions", "fund manager",
]

# Two facts in conflict: the hook formula.
TENSION = [
    " but ", " yet ", "despite", "even as", " while ", "what's the catch", "problem",
    "value trap", "or is", " vs", "warning", "red flag", "priced for",
]

FEAR = [
    "crash", "plunge", "tumble", "sell-off", "selloff", "bubble", "worst", "collapse",
    "fall", "falls", "drop", "lost", "erases", "wiped", "delay", "late", "lawsuit",
    "investigation", "probe", "fraud", "bankrupt", "layoffs", "warning", "recession",
]

HISTORY = [
    "dot-com", "dotcom", "2000", "2008", "1929", "1987", "bubble", "history",
    "since 2020", "since march 2020", "since 2008", "record", "decade",
]

# Headlines that are personal-finance advice columns, not market stories.
NOISE = [
    "my husband", "my wife", "my sister", "my brother", "my adviser", "my parents",
    "i have a $", "dividend stocks to", "best stocks to buy", "should i ", "retire",
    "social security", "estate plan", "401(k)", "price, news, quote", "charts, data & news",
]

# 8-K items that usually mean a story. https://www.sec.gov/fast-answers/answersform8khtm.html
IMPORTANT_8K_ITEMS: dict[str, str] = {
    "1.05": "cybersecurity incident",
    "2.05": "restructuring or layoffs",
    "2.06": "material impairment",
    "3.01": "delisting notice",
    "4.01": "auditor change",
    "4.02": "past financials can no longer be relied on",
    "5.02": "executive or director departure",
}

# SEC forms that are red flags on their own.
RED_FLAG_FORMS: dict[str, str] = {
    "NT 10-Q": "late quarterly report",
    "NT 10-K": "late annual report",
}
