---
slug: great-salad-oil-swindle
stage: 4 — Fact Verification
agent: fact-checker
date: 2026-12-10
inputs: [CLAUDE.md, .claude/skills/source-verification/SKILL.md, templates/fact-check-report.md, output/topic-research/great-salad-oil-swindle/research-dossier.md, manager brief (Stage 4)]
status: DRAFT
---
# Fact-Check Report — The Great Salad Oil Swindle

> **ACCESS STATEMENT (read first).**
> **Sources actually opened and read: 0. Sources I tried and could not open: 20 URLs on 15 hosts.**
> Every WebFetch attempt was refused by the network proxy (or the tool refused the host). That
> included every primary source and every mirror the brief named (berkshirehathaway.com,
> law.justia.com, time.com, courtlistener.com, openjurist.org, law.resource.org, casetext.com,
> web.archive.org, sechistorical.org, ageconsearch.umn.edu, pulitzer.org, govinfo.gov, nytimes.com,
> bls.gov, fraser.stlouisfed.org, loc.gov, newyorkfed.org, presidency.ucsb.edu, en.wikipedia.org).
> The proxy README says policy denials must not be retried or routed around, so I did not
> try curl or any other workaround.
>
> All evidence below comes from **web-search result excerpts** (14 searches). None of it comes from pages I
> opened. Consequences, applied strictly:
> - **No claim is graded A.** The skill forbids citing what I did not see in full. A primary record
>   seen only as a search excerpt does not count as opening it.
> - **"B (snippet)"** means at least one reputable source (court opinion, contemporaneous TIME,
>   SEC Historical Society, Fortune) appeared in search excerpts with consistent content, and nothing contradicted it.
>   These grades are **provisional**. Before QC, someone with fetch access must open them and confirm.
> - **No quotation is cleared as verbatim.** The script must paraphrase every quote.
> - Claims the dossier lists that I could **not** re-find in my own searches are graded **D**. I did not inherit the researcher's snippets.

## Verdict: VIABLE WITH CAVEATS
**Counts:** A 0 · B 33 · C 9 · D 34 · X 3  (79 claims)

**Core premise (graded separately):**
- (a) Allied borrowed against warehouse receipts for vegetable oil that largely did not exist: **B (snippet)**. See C-001, C-012 and C-015.
- (b) The November 1963 collapse caused the suspension and bankruptcy of Ira Haupt & Co. and left an American Express warehousing subsidiary facing large claims: **B (snippet)**. See C-002, C-003, C-026 and C-047.
- (c) De Angelis was convicted, by guilty plea to four federal counts: **B (snippet)**. See C-004 and C-067. The final length of his sentence is **C**.

The story holds together. It rests on several independent excerpts of court opinions and contemporaneous TIME reporting, and nothing contradicts the core. It is viable. The caveats:
1. Before the script is locked, a re-verification pass with working fetch access should open at least the 1969 Haupt opinion, TIME 1965 "The Man Who Fooled Everybody", TIME "Oil, Vinegar & Sugar" and the Buffett 1994 letter. That pass would upgrade the core to A and clear quotes.
2. Several of the most "viral" details cannot be used as fact: seawater, more oil than existed in the US, the 1.8B lb figure, $180M, and a 20-year sentence.
3. No inflation-adjusted figure is cleared.

## What the script MAY say
(Facts at B. Attribute where noted. Hedge words stay in.)
- Allied Crude Vegetable Oil Refining Corp., run by Anthony "Tino" De Angelis, operated a refinery and leased storage tanks in Bayonne, New Jersey. TIME reported 139 tanks leased between 1958 and 1962. [C-005][C-006]
- Lenders advanced money against warehouse receipts issued by an American Express warehousing subsidiary. Much of the oil those receipts described was not there, and some receipts were forged. [C-001][C-015][C-017]
- Accounts of the investigation describe tanks that held mostly water with a layer of oil on top. Say "water", **not** "seawater". [C-012]
- Allied had taken a large, leveraged position in vegetable-oil futures. [C-018]
- Allied collapsed into bankruptcy in November 1963. Say "on or about November 19". The exact day is disputed. [C-023][C-024]
- The NYSE suspended Ira Haupt & Co. (reported Wednesday, Nov 20, 1963). J.R. Williston & Beane was also suspended. [C-026][C-027]
- In later bankruptcy litigation, Haupt's trustee **alleged** about $31.8 million owed by Allied, and alleged about $18.5 million in face value of forged receipts. Attribute these as alleged figures from the 1969 court opinion. [C-029][C-030]
- After President Kennedy was shot on Nov 22, 1963, the NYSE closed early, at a reported 2:07 p.m. It stayed closed Monday Nov 25 for the funeral and reopened Tuesday Nov 26. [C-035][C-036]
- NYSE member firms, organized by NYSE president G. Keith Funston, put up money so Haupt's customers were repaid. Give the amount as a range or attribute it ("between $9.5 million and $12 million depending on the account"). [C-040][C-041][C-076]
- On Nov 27, 1963, American Express president Howard Clark said publicly that the company felt a moral obligation to act if the subsidiary's liabilities exceeded its insurance and assets. **Paraphrase only.** [C-044][C-075]
- TIME reported that American Express was not legally responsible for roughly $100 million in claims against the subsidiary, but offered creditors $60 million on top of a $20 million insurance settlement. The after-tax cost has been reported at about $32 million. [C-047][C-048]
- AmEx stock fell steeply. Attribute it: "TIME reported a fall from $62 to $35 within a month." [C-045]
- Warren Buffett later wrote, in his 1994 Berkshire letter, that his partnership put about 40% of its capital into AmEx after the scandal. Paraphrase this. Fortune (adapting Foerster) reports $3 million, BPL's largest holding at 17%, by June 1964, and later accounts say he kept buying until about $13 million by 1966. Present these as a build-up over time, not one moment. [C-060][C-061][C-062]
- Fortune (Foerster) reports that Buffett wrote to Clark backing the settlement. Attribute it. [C-064]
- De Angelis pleaded guilty to four federal counts of fraud and conspiracy. In June 1965, Judge Reynier J. Wortendyke Jr. sentenced him to ten years and committed him to the custody of the Attorney General for a Bureau of Prisons study, after which the sentence could be affirmed or reduced (TIME, June 4, 1965). [C-004][C-067]
- WSJ reporter Norman C. Miller won a 1964 Pulitzer Prize for his coverage. He later wrote *The Great Salad Oil Swindle* (1965). Miller has died; reported date Mar 29, 2025. [C-070][C-073][C-074]

## What the script MUST NOT say
- That the tanks held **"seawater"**. No contemporaneous source was found (D). [C-013]
- That Allied claimed **"more oil than existed in the United States"** or "twice the nation's supply", as fact. The superlative is untested against USDA data (D). [C-057]
- "1.8 billion pounds vs 110 million pounds" or "900,000 vs 55,000 tons", as fact (D). [C-056]
- That American Express (the parent) was charged with or convicted of fraud, or was "found liable" (X). [C-058]
- That AmEx "paid $150 million" (X). [C-059]
- That Miller won the Pulitzer for **National Reporting** (X). [C-072]
- That De Angelis got **20 years**, or served exactly seven years and was released in 1972, as settled fact (C/D). [C-068][C-069]
- De Angelis's birth date, death date and place, the Gobel school-lunch episode, and the 1975 livestock scheme (all D). [C-008]–[C-011]
- Any named warehouse inspector, employee or "Donald Miller" as complicit or as an AmEx Warehousing executive (D, and a legal risk). [C-016][C-077]
- Buffett held "more than 5% of American Express" or was its "largest single stockholder" (D). [C-063][C-065]
- AmEx "lost $125 million in market value". Also no "$92.50 / +124%" (D). [C-046][C-066]
- "First unscheduled NYSE closure since 1951", or "record" one-day gain (D). [C-038][C-039]
- Any inflation-adjusted figure (D, UNVERIFIED). [C-078]
- Any direct quotation in quotation marks. None are cleared.
- Specific figures that were not re-verified: the $150M futures position, $19M margin calls, $1.61M, $5M Comenzo, 20,700 customers, $136M receipts, $219M claims, and the Apr 9, 1964 offer date (D).

## Must-frame-as-disputed
- **Total losses** (C-054): "more than $150 million from 51 institutions" / $175M / "over $180M". These measure different things. Preferred framing: "estimates of the total run from about $150 million to over $180 million, depending on what is counted." Better still, anchor on the court-alleged Haupt figures and TIME's ~$100M in claims against the subsidiary.
- **Bankruptcy day** (C-024): Nov 19 in most accounts, Nov 18 in one.
- **Haupt rescue amount** (C-041): $9.5M (TIME, Funston profile: supplied by member firms) vs $12M (TIME; SEC Historical Society: fund). Possibly a member-firm contribution within a larger fund. Unresolved.
- **AmEx share price drop** (C-045): $62 to $35 (TIME) vs 65 to 37 (Benzinga). Attribute to TIME.
- **Final sentence** (C-068): ten years plus study (TIME, June 1965, contemporaneous) vs 20 years (Wikipedia and retellings). Say "sentenced to ten years, subject to a federal review; later accounts give a different final term."
- **$22.5M vs $18.46M** of forged receipts held by Haupt (C-031). Prefer the court figure, attributed as alleged.
- **Pulitzer category** (C-071): Local General or Spot News Reporting per a 1964 clipping and the pulitzer.org winner page (excerpts). A pulitzer.org year listing reportedly shows "finalist". Say "won a Pulitzer Prize" without naming the category until a page is opened.
- **When the scheme "happened"** (C-079): the fraud built up over years and collapsed in Nov 1963. Avoid "the 1962 swindle".
- **Date of TIME "Oil, Vinegar & Sugar"** (C-049): 1964 (dossier) vs Sept 3, 1965 (Wikipedia citation). Do not date it on screen.

## Claims ledger
Grade key: **B (snippet)** = provisional, seen in search excerpts only. No source below was opened.

| ID | Claim (exact wording) | Grade | Sources checked (publisher, date, URL) | Notes / correct wording |
|---|---|---|---|---|
| C-001 | Allied borrowed against warehouse receipts for vegetable oil that largely did not exist. **[CORE a]** | B (snippet) | S.D.N.Y., In re Ira Haupt & Co., 304 F. Supp. 917 (July 29, 1969), excerpt: receipts allegedly issued by AmEx's warehouse subsidiary "without oil behind them" — https://law.justia.com/cases/federal/district-courts/FSupp/304/917/1867870/ ; leagle.com/decision/19691221304fsupp91711038 ; Haupt limited-partners case excerpt (leagle, "Salad Oil Scandal" of Nov 1963) | Two independent legal-text excerpts plus TIME. Upgrade to A when the opinion is opened. Wording: "receipts for oil that, in large part, was not there." |
| C-002 | The Nov 1963 collapse caused the suspension and bankruptcy of Ira Haupt & Co. **[CORE b]** | B (snippet) | 1964 decision excerpt, "financial disaster which befell Ira Haupt & Co. … as a result of the so-called salad oil scandal in November 1963" (leagle.com/decision/1964401234fsupp1671362); Haupt LP case excerpt, Haupt "went into bankruptcy because of its inability to meet its obligations on large loans made to Allied"; 2d Cir. excerpt (Haupt bankruptcy) | Consistent across several court excerpts. |
| C-003 | An American Express warehousing subsidiary issued the receipts and faced large claims. **[CORE b]** | B (snippet) | Haupt 1969 excerpt (Amexco subsidiary); TIME "Oil, Vinegar & Sugar" excerpt (~$100M claims against bankrupt subsidiary) — https://time.com/archive/6636164/corporations-oil-vinegar-sugar | Say "subsidiary", never "American Express" alone as issuer. |
| C-004 | De Angelis pleaded guilty to four federal counts (fraud and conspiracy). **[CORE c]** | B (snippet) | TIME, "Crime: The Man Who Fooled Everybody", June 4, 1965, excerpt — https://time.com/archive/6833300/crime-the-man-who-fooled-everybody ; Wikipedia agrees (map only) | Benzinga's "1965 trial" is unsupported. Use "pleaded guilty". |
| C-005 | Allied operated a refinery/tank farm in Bayonne, New Jersey. | B (snippet) | TIME 1965 excerpt ("built a sprawling refinery in Bayonne"); NJ trustee-case excerpt (oil stored in Bayonne) | — |
| C-006 | Between 1958 and 1962 De Angelis leased 139 oil storage tanks. | B (snippet) | TIME 1965 excerpt (same URL as C-004) | Attribute to TIME if used. |
| C-007 | Allied was founded in 1955. | D | Not found by me. Dossier: Wikipedia / TheBlock only | Omit or say "by the late 1950s". |
| C-008 | De Angelis born Nov 3, 1915, Bronx. | D | Wikipedia only (excerpt) | Omit. |
| C-009 | De Angelis died Sept 26, 2009, Eustis FL, age 93. | D | Wikipedia excerpt; no obituary found in search | Omit, or "died in 2009" only after an obituary is found. |
| C-010 | 1950s Adolph Gobel school-lunch meat overcharge episode. | D | Not found by me | Omit. |
| C-011 | c. 1975 livestock scheme. | D | Not found by me | Omit. |
| C-012 | Tanks held mostly water with a layer of oil on top. | B (snippet) | Benzinga 2021 ("investigators' reports"); MoneyWeek; Wikipedia. All secondary, likely tracing to Miller (1965) | Counts as one source, via Miller. Use "water". Attribute: "according to accounts of the investigation". |
| C-013 | The tanks were filled with "seawater". | D | No contemporaneous source in any search. Appears only in recent retellings (e.g. markethistories.com headline) | Red flag: detail found only in recent retellings. Do not use. If addressed, frame as an unconfirmed popular embellishment. |
| C-014 | Oil was pumped between tanks / hidden compartments fooled inspectors. | D | Not found in my searches | Omit until a source is opened. |
| C-015 | Some warehouse receipts were forged. | B (snippet) | Haupt 1969 excerpt ("forged warehouse receipts"); Wikipedia ("those receipts were forged") | — |
| C-016 | AmEx's men at Constable Hook were also working for De Angelis. | D | Single secondary excerpt (MoneyWeek-type retelling) | Legal risk (implies individual complicity). Do not use. |
| C-017 | The original issuer was American Express Field Warehousing Corp. (wholly owned subsidiary). Reportedly the business was sold in May 1963 and custody moved to a new subsidiary (American Express Warehousing, Ltd.). | B (snippet) | Haupt LP case excerpt (leagle); N.Y. App. Div. excerpt: "Lawrence American Field Warehousing Corp., formerly known as American Express Field Warehousing Corporation" | Entity naming is complex. Script: "an American Express warehousing subsidiary". |
| C-018 | Allied built a large leveraged position in vegetable-oil futures. | B (snippet) | TIME excerpts (1963/1965); Haupt opinion (receipts as margin for commodity trades) | — |
| C-019 | The futures position was about $150M. | D | Not re-found (dossier TIME snippet only) | Omit until opened. |
| C-020 | Allied expected Soviet purchases to lift prices. | D | Not re-found | Omit. |
| C-021 | Futures "cracked" Nov 15, 1963. | D | Not re-found | Omit the exact date. |
| C-022 | Allied faced ~$19M in margin calls it could not meet. | D | Only the TIME headline "Wall Street: $19 Million in the Hole" seen as a result title; the figure's meaning was not seen | Omit. |
| C-023 | Allied went bankrupt in November 1963. | B (snippet) | Haupt 1969 excerpt ("since November 1963 … adjudicated a bankrupt"); multiple secondary | — |
| C-024 | Allied filed for bankruptcy on Nov 19, 1963. | C | Nov 19: crossingwallstreet, Wikipedia, MoneyWeek. Nov 18: Wikipedia-derived excerpt ("started filing for bankruptcy on November 18") | Frame: "on or about November 19". |
| C-025 | De Angelis also filed for personal bankruptcy. | D | Single blog excerpt | Omit. |
| C-026 | The NYSE suspended Ira Haupt & Co. on Wednesday, Nov 20, 1963. | B (snippet) | InvestmentNews, "Day JFK killed NYSE faced massive selloff" — https://www.investmentnews.com/industry-news/day-jfk-killed-nyse-faced-massive-selloff/55145 | Single source on the day. |
| C-027 | J.R. Williston & Beane was also suspended by the NYSE. | B (snippet) | MoneyWeek / Wikipedia ("two brokerage houses … suspended"); dossier TIME | Weakish. Keep it brief. |
| C-028 | Williston & Beane was reinstated within two days. | D | Search found nothing | Omit. |
| C-029 | Allied's indebtedness to Haupt was alleged at $31,823,726.13. | B (snippet) | Haupt 1969 excerpt ("it is alleged") | Attribute as an alleged figure: "about $32 million, the trustee alleged". |
| C-030 | Forged receipts held by Haupt had an alleged face value of $18,461,707.44. | B (snippet) | Haupt 1969 excerpt | Attribute as alleged. TIME "at least $18M" owed to Haupt (dossier) is consistent. |
| C-031 | $22.5M of Haupt-held receipts were counterfeit. | C | InvestmentNews (dossier excerpt) vs court figure $18.46M | Prefer the court figure. |
| C-032 | $1,610,000 owed to Williston & Beane. | D | Not re-found | Omit. |
| C-033 | Comenzo & Co. lent Allied $5M on receipts. | D | Not re-found | Omit. |
| C-034 | Haupt had 20,700 customers. | D | Not re-found | Omit, or "thousands of customers" (also D). |
| C-035 | NYSE halted trading at 2:07 p.m. ET on Nov 22, 1963, after Kennedy was shot. | B (snippet) | InvestmentNews excerpt; Sixth Floor Museum oral-history excerpt (jfk.org) | — |
| C-036 | Markets were closed Mon Nov 25 (funeral) and reopened Tue Nov 26, 1963. | B (snippet) | Global Financial Data 2013 excerpt — https://globalfinancialdata.com/the-fiftieth-anniversary-of-jfk-and-the-great-salad-oil-swindle ; EO 11128 (federal agencies closed Nov 25; this does not by itself cover the NYSE) | — |
| C-037 | On Nov 26 the Dow gained 32.03 points to close at 743.52 on 9M+ shares. | B (snippet) | GFD excerpt; second excerpt for +32.03 | Numbers only. |
| C-038 | The Nov 26 gain was a "record". | D | Single unattributed excerpt ("then-record") | Superlative. Do not use. |
| C-039 | First unscheduled closure since 1951. | D | Not re-found | Do not use. |
| C-040 | NYSE member firms funded repayment of Haupt's customers. | B (snippet) | TIME Funston profile excerpt — https://content.time.com/time/magazine/article/0,9171,842841,00.html ; TIME excerpt (898126); SEC Historical Society SRO gallery — https://www.sechistorical.org/museum/galleries/sro/sro03e.php | Fact solid. Amount disputed (C-041). |
| C-041 | The rescue amount ($9.5M vs $12M). | C | TIME (Funston profile): members supplied $9.5M. TIME: fund of $12M. SEC Hist. Soc.: exchange extended $12M | Present as a range, or attribute each figure. |
| C-042 | Rescue was $36M. | D | Wikipedia only (dossier) | Likely a conflation. Omit. |
| C-043 | The NYSE created a special trust to cover future member-firm failures. | B (snippet) | SEC Historical Society excerpt | Attribute to the SEC Historical Society. |
| C-044 | On Nov 27, 1963, AmEx president Howard Clark said the company felt morally bound to act if the subsidiary's liabilities exceeded its insurance and assets. | B (snippet) — **quote NOT cleared** | Fortune 2024 (Foerster) excerpt; TIME excerpt | Paraphrase only. |
| C-045 | AmEx stock fell from $62 to $35 within a month. | C | TIME "Oil, Vinegar & Sugar" excerpt ($62 to $35) vs Benzinga (65 Oct 1963 to 37 Jan 1964) vs commentary ("fell 50%") | Attribute to TIME. "Fell by roughly 40%" is safe. |
| C-046 | AmEx lost ~$125M in market value. | D | Not re-found | Omit. |
| C-047 | AmEx, though not legally responsible for ~$100M in claims on its subsidiary, offered creditors $60M on top of a $20M insurance settlement. | B (snippet) | TIME "Oil, Vinegar & Sugar" excerpt; Fortune 2024 ($60M settlement by 1967) | Keep "not legally responsible" (per TIME). Good for the reputation angle. |
| C-048 | The after-tax cost was about $31.6–32M. | B (snippet) | Fortune 2024 ($31.6M); Yahoo Finance UK / Jeff Gramm excerpt ($32M net of tax) | "About $32 million after taxes." |
| C-049 | TIME "Oil, Vinegar & Sugar" is a 1964 article. | C | Dossier: c.1964. Wikipedia citation: Sept 3, 1965 (it reports 1964 results, which fits 1965) | Do not date it on screen. |
| C-050 | AmEx made its first settlement offer Apr 9, 1964. | D | Not re-found (Heimann excerpt in dossier only) | Omit. |
| C-051 | Shareholders sued (Heimann, 1967) and the court upheld the settlement under the business-judgment rule. | D | My search did not surface Heimann at all | **High priority to open.** Key to untold angle #2. Do not use until verified. |
| C-052 | Kassner v. American Express (1972). | D | Not re-found | Omit. |
| C-053 | $136M of valid and forged receipts in circulation. | D | Not re-found | Omit. |
| C-054 | Total losses: >$150M from 51 institutions / $175M / >$180M. | C | Secondary only: investinganswers/others ($150M, 51), Penn Stater & todayifoundout ($175M), Wikipedia ($180M) | These measure different things. Frame as a range with what is counted. Never "$180M stolen". |
| C-055 | 160 damage claims totaling $219M. | D | Not re-found | Omit. |
| C-056 | 1.8B lb of oil claimed vs ~110M lb actual. | D | Wikipedia + Benzinga (likely single origin) | Omit. |
| C-057 | Allied claimed more oil than existed in the entire US. | D | Wikipedia excerpt only. USDA "Fats and Oils Outlook 1963" PDF could not be opened | Superlative without support. Do not use. |
| C-058 | American Express (parent) was charged with or convicted of fraud / found liable. | X | No record found. TIME: parent not legally responsible; payment was voluntary | Use only as a correction, if at all. |
| C-059 | AmEx paid $150M to cover the guarantees. | X | MoneyWeek excerpt; contradicted by TIME/Fortune ($60M + $20M insurance) | Do not use. |
| C-060 | After the scandal, the Buffett Partnership put about 40% of its capital into AmEx (Buffett, 1994 letter). | B (snippet) — **quote NOT cleared** | Buffett 1994 letter, via reproductions: littlebloginvesting.blogspot.com; midgardfinance.com (excerpt). Primary https://www.berkshirehathaway.com/letters/1994.html refused | Paraphrase with attribution: "Buffett later wrote…". |
| C-061 | By June 1964, BPL had $3M in AmEx, its largest holding, about 17%. | B (snippet) | Fortune 2024 (Foerster) — https://dc.fortune.com/2024/09/22/warren-buffett-investing-strategy-american-express-stock-scandal | The 17% is of BPL, not of AmEx. |
| C-062 | Buffett kept buying into 1966, to about $13M. | B (snippet) | Patch (quoting Schroeder, *The Snowball*); MOI Global (summary of Buffett's 1993 talk: largest holding 1964, one-third of BPL 1965, $13M 1966) | Two derivative sources. Attribute. |
| C-063 | BPL owned >5% of AmEx. | D | No source found | Omit. |
| C-064 | Buffett wrote to Clark backing the settlement. | B (snippet) | Fortune 2024 (Foerster) | The letter's date is D. Do not quote it. |
| C-065 | Buffett was AmEx's largest single stockholder. | D | Garbled single excerpt (Patch) | Omit. |
| C-066 | AmEx later hit $92.50 (+124%). | D | Not re-found | Omit. |
| C-067 | June 1965: Judge Reynier J. Wortendyke Jr. sentenced De Angelis to ten years, committed to the custody of AG Nicholas Katzenbach for study; Bureau of Prisons director Myrl Alexander to report (due August) and could recommend affirming, reducing, or probation. | B (snippet) | TIME, June 4, 1965, excerpts (https://content.time.com/time/subscriber/article/0,33009,898315-1,00.html) | The "Jr." suffix is not confirmed. Use "Judge Reynier Wortendyke". |
| C-068 | De Angelis was sentenced to 20 years. | C | Wikipedia, markethistories (20) vs TIME 1965 (10 plus study) | The final term is unresolved. Frame as disputed / "later accounts differ". |
| C-069 | De Angelis served ~7 years and was released in 1972. | D | Wikipedia-derived excerpts only | Omit or hedge heavily. No BOP or newspaper record found. |
| C-070 | Norman C. Miller (WSJ) won a 1964 Pulitzer for coverage of the swindle. | B (snippet) | pulitzer.org winner page excerpt (https://www.pulitzer.org/winners/norman-c-miller); 1964 newspaper clipping excerpt (newspapers.com) | Citation wording ("comprehensive account of a multi-million dollar vegetable oil swindle in New Jersey") **not cleared verbatim**. |
| C-071 | The category was Local General or Spot News Reporting. | C | Clipping and winner page vs year-listing excerpt showing "finalist" | Omit the category. |
| C-072 | Miller won for National Reporting. | X | That category is not supported by any source found | Do not use. |
| C-073 | Miller died Mar 29, 2025, aged 90. | B (snippet) | Yahoo News headline excerpt "Norman C. Miller, Pulitzer Prize-winning journalist, dies at age 90"; Penn Stater "In Memoriam" | Corrects the dossier ("status unverified"). Do not describe him as living. |
| C-074 | Miller published *The Great Salad Oil Swindle* in 1965. | B (snippet) | Pulitzer/Wikipedia/Penn Stater excerpts | Publisher (Coward-McCann) not confirmed. |
| C-075 | Howard L. Clark was president of American Express in 1963. | B (snippet) | Fortune; TIME excerpts | Living status unverified. Avoid "the late". |
| C-076 | NYSE president G. Keith Funston organized member firms' funding. | B (snippet) | TIME Funston profile excerpt | — |
| C-077 | "Donald Miller" was president of AmEx Warehousing. | D | No source | Do not use. |
| C-078 | Inflation conversions (e.g. $150M ≈ $1.5B; $60M ≈ $0.6B in 2024 $). | D (UNVERIFIED) | BLS pages could not be opened. Search excerpts gave 2024 monthly CPI-U (309.698 Jan to 317.604 Dec) but no confirmed annual averages | See numbers notes. |
| C-079 | The swindle took place "in 1962". | C | Wikipedia's "bilked 51 banks … 1962" vs the Nov 1963 collapse | Say the scheme built over years and collapsed in Nov 1963. |

## Quotation verification
**No quotation is cleared.** No source page was opened.

| Claim ID | Verified wording | Source | Issue |
|---|---|---|---|
| C-044 | NOT VERIFIED. Excerpt fragment: "feels morally bound to do everything it can" | Fortune 2024; TIME (excerpts) | Paraphrase only. Open TIME "Oil, Vinegar & Sugar" or a Nov 28, 1963 newspaper. |
| C-060 | NOT VERIFIED. The blog reproduction's wording is not cleared | Buffett 1994 letter (primary refused) | Paraphrase only. Opening berkshirehathaway.com/letters/1994.html would clear it in one step. |
| C-067 | NOT VERIFIED | TIME, June 4, 1965 | This is reporter narration, not a quote. Paraphrase. |
| C-070 | NOT VERIFIED | pulitzer.org citation | Paraphrase ("for his reporting on the swindle"). |
| — | Miller's description of De Angelis ("a fat little man…") seen in a secondary excerpt | Secondary, unopened | Do not use. It is also Miller's copyrighted prose. |
| — | Heimann "business judgment" language | Dossier search paraphrase only | Not a quote. Do not use. |

## Numbers & inflation notes
- **Inflation method:** US BLS CPI-U, annual average. The dossier's index values (1963 = 30.6; 2024 = 313.689; ratio ≈ 10.25) are plausible. The 2024 figure is consistent with the monthly 2024 values seen in a state labor-market reproduction of BLS data. **But I could not open BLS**, so every adjusted figure is **UNVERIFIED** (C-078). The 2025 annual average could not be confirmed, and an excerpt notes the October 2025 CPI value was not published because of the funding lapse. Recommendation: no adjusted dollar figures in the script until someone runs the BLS CPI calculator. If one is essential, write "roughly ten times that in today's dollars" and label it an approximation (still requires sign-off).
- **What each loss figure measures** (do not merge them):
  - $31.8M: Allied's alleged total debt to Haupt (court, alleged).
  - $18.46M: face value of forged receipts Haupt held (court, alleged).
  - ~$100M: claims against the AmEx subsidiary (TIME).
  - $60M + $20M: AmEx's offer plus insurance (TIME).
  - ~$32M: after-tax cost of the settlement (Fortune / Gramm).
  - $150M / $175M / $180M: secondary estimates of total lender losses or inventory value (C).
  - $9.5M / $12M: Haupt customer rescue (C).
- **Often misquoted:** "$180 million", "1.8 billion pounds", "more oil than existed in America", "20 years", "seawater", "AmEx paid $150M". All are D/C/X above.
- **Share prices:** these are 1963 nominal dollars per share. Do not compare them with today's AmEx share price; there have been splits since.
- **Buffett percentages:** 17% and 40% are shares of *BPL's* capital, not of American Express.

## Legal / ethical flags
- **Warren Buffett (living):** use only his own published words, paraphrased (1994 letter), and attributed reporting (Foerster/Fortune). Do not ascribe motives or private thoughts. Do not present him as the hero of a fraud story in a way that implies endorsement.
- **American Express (active company):** the subsidiary issued the receipts. TIME reported that the parent was not legally responsible and paid voluntarily. Never imply the parent committed or was convicted of fraud (C-058 is X). Trademark/logo use needs clearance; avoid implying endorsement.
- **Ira Haupt & Co. partners, AmEx warehouse staff, Bayonne employees and inspectors:** name no individual as complicit. The court figures are trustee **allegations**. The Constable Hook "working for De Angelis" claim (C-016) and "Donald Miller" (C-077) are out.
- **De Angelis:** his death is unconfirmed (C-009). Treat him as likely deceased but do not state a date. Stick to the plea and the sentencing record. No Mafia or organized-crime implication; nothing was found.
- **Norman C. Miller:** reported deceased in 2025 (C-073). His book is copyrighted: use it for facts only, no prose or structure.
- **Kennedy assassination:** handle with gravity. Do not frame the closure as "lucky" or a "gift" to Wall Street. Describe the closure as fact (C-035, C-036) and the rescue as organized during it. The "timing helped" interpretation must be presented as interpretation.
- **John Brooks, "Making the Customers Whole":** do not mirror its assassination-weekend structure (dossier §7). Not checked this session.
- **Copyright:** TIME and WSJ text and pages need a licence. Do not show them on screen.

## Sources that could not be opened
All attempted 2026-12-10. Each was refused by the proxy unless noted otherwise.
1. Berkshire Hathaway — 1994 Chairman's Letter — https://www.berkshirehathaway.com/letters/1994.html
2. Justia — In re Ira Haupt & Co., 304 F. Supp. 917 (S.D.N.Y. 1969) — https://law.justia.com/cases/federal/district-courts/FSupp/304/917/1867870/
3. TIME — Crime: The Man Who Fooled Everybody (June 4, 1965) — https://time.com/archive/6833300/crime-the-man-who-fooled-everybody
4. CourtListener search — https://www.courtlistener.com/
5. OpenJurist — 394 F.2d 496 (2d Cir. 1968) — https://openjurist.org/394/f2d/496
6. Internet Archive snapshot of the Buffett 1994 letter — web.archive.org (tool refused the host)
7. SEC Historical Society — SRO gallery (Haupt) — https://www.sechistorical.org/museum/galleries/sro/sro03e.php
8. AgEcon Search — USDA Fats and Oils Outlook 1963 — https://ageconsearch.umn.edu/record/347846/files/FatsOilsOutlook1963.pdf
9. Pulitzer — 1964 prize winners — https://www.pulitzer.org/prize-winners-by-year/1964
10. law.resource.org — 394 F.2d 496 — https://law.resource.org/pub/us/case/reporter/F2/394/394.F2d.496.html
11. Casetext — In re Ira Haupt (tool refused the host)
12. GovInfo search — https://www.govinfo.gov/
13. New York Times — De Angelis obituary (guessed URL; tool refused the host, and the obituary's existence is unconfirmed)
14. BLS — historical CPI-U table — https://www.bls.gov/cpi/
15. FRASER (St. Louis Fed) — https://fraser.stlouisfed.org/
16. Library of Congress search — https://www.loc.gov/
17. Wikipedia — Salad oil scandal (map only) — https://en.wikipedia.org/wiki/Salad_oil_scandal
18. SEC Historical Society — 1963-11-26 Heller–Funston paper (**new primary lead**) — https://www.sechistorical.org/collection/papers/1960/1963_1126_HellerFunstonT.pdf
19. Federal Reserve Bank of New York — Monthly Review, Dec 1, 1963 (**new primary lead**) — https://www.newyorkfed.org/medialibrary/media/research/monthly_review/1963_pdf/12_1_63.pdf
20. UCSB American Presidency Project — EO 11128 (Nov 25, 1963 closure) — https://presidency.ucsb.edu/node/239418

Seen only as search results and not attempted, for the re-verification pass. New leads are marked ★:
- TIME, "Corporations: Oil, Vinegar & Sugar" — https://content.time.com/time/subscriber/article/0,33009,842074,00.html
- TIME, Funston profile — https://content.time.com/time/magazine/article/0,9171,842841,00.html ; TIME 898126
- 2d Cir. 1968 (Hays, J.) — https://www.leagle.com/decision/1968890394f2d4961759
- ★ Haupt limited partners v. American Express (leagle) and the 1964 Haupt decision — https://leagle.com/decision/1964401234fsupp1671362
- ★ SEC Historical Society, Funston papers Nov 15 and Nov 20, 1963 — https://www.sechistorical.org/collection/papers/1960/1963_1120_FunstonHouse.pdf
- ★ Senate hearing, 88th Congress — https://www.govinfo.gov/content/pkg/CHRG-88shrg27211Op13/pdf/CHRG-88shrg27211Op13.pdf (relevance unconfirmed)
- ★ SEC News Digest 1964 — https://sec.gov/news/digest/1964/dig011364.pdf (relevance unconfirmed)
- InvestmentNews; Global Financial Data; Fortune 2024 (Foerster); Patch (*The Snowball*); MOI Global; Yahoo/Gramm; Penn Stater; Yahoo News (Miller obituary)
- Do NOT confuse: *De Angelis v. United States*, 354 F. Supp. 913 (E.D. Pa. 1972) concerns **Edward James** De Angelis (narcotics). It is unrelated to Tino.
