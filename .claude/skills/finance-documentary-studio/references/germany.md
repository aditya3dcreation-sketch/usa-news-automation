# German films for a German audience (FDS_LANG=de)

Read this before anything else when the film is for Germany (or Austria / Switzerland). Everything in the other
references still applies; this file says what changes.

## Switch the engine to German
Put this at the top of `episode.py`, **before** `from fin import *` (copy `examples/germany/episode_de.py`):

    os.environ.setdefault('FDS_LANG', 'de')

What it changes by itself:
- Money: `money(6_100_000_000)` → `6.100.000.000 €`, `short(1.9e9)` → `1,9 Mrd. €` (`Tsd.`, `Mio.`, `Mrd.`, `Bio.`).
  `fin.number` counts in euros by default; `prefix='$'` gives `3,2 Mrd. $` for US companies, `prefix=''` a plain count (`8.000`).
- Chapter cards say `KAPITEL 01` (or whatever the marker says: `[CHAPTER: KAPITEL EINS | DER AUFSTIEG]`).
- Clippings say `QUELLE`, and recreated ones `Zitat wörtlich, Layout nachgestellt`.
- Cues match umlauts and ß: `T('Übernahme')`, `T('größer')` (ß and ss are treated the same).
- `scripts/timestamps.py` uses the multilingual Whisper model with `--lang de` (or `FDS_LANG=de` in the environment;
  ~480 MB, downloaded once).

Everything else on screen is your own text, so write it in German: `stamp(... 'INSOLVENT')`, `datestamp(... '25. JUNI 2020', 'WIRECARD MELDET INSOLVENZ AN')`,
labels, tags, `credit_line('Foto: ...')`, ticker labels (`'UMSATZ 2019'`). In chart `fmt=` use `short(v * 1e9)`, not an f-string with `$`.

German stamps: INSOLVENT, PLEITE, VERKAUFT, GESCHLOSSEN, BETRUG, VERHAFTET, ANGEKLAGT, ZERSCHLAGEN, ÜBERNOMMEN.
Dates: `25. JUNI 2020`, years plain (`1999`), places `Aschheim bei München`.

## Voice: ElevenLabs (the free Kokoro voice cannot speak German)
`scripts/voice.py` is English only. For German films the user records the narration in ElevenLabs and sends `vo.mp3`:
1. Model: **Eleven Multilingual v2** (it reads `<break time="2s" />` tags; v3 ignores them).
2. Voice: from the Voice Library, filtered to German, a native male or female "narration / documentary" voice.
   Settings that suit documentary: Stability about 50 %, Similarity about 75 %, Style 0 to 15 %, Speed 0.95 to 1.0.
3. Give the user a copy of the script made for ElevenLabs: the `[TITLE: ...]` line replaced by `<break time="3s" />`,
   each `[CHAPTER: ...]` line by `<break time="2s" />`. ElevenLabs allows at most 3 s per break.
4. Numbers in that copy written as words where the model may stumble: "1,9 Milliarden Euro" not "1,9 Mrd. €",
   "Zweitausendzwanzig" only if the year was misread. Abbreviations spelled out ("E-Y" or "Ernst and Young" for EY,
   "Dax" is fine). Listen to the first minute before the user renders the whole script.
5. Long films: generate per chapter and join them, or use Projects; the pauses must survive the join.
6. Then, in the project folder:

       python3 scripts/timestamps.py vo.mp3 words.json --lang de
       python3 scripts/vocheck.py script.txt words.json

   `Film(__file__, vo='vo.mp3', ...)`. Chapter cards are placed on the 1.5 s+ pauses, matched in order to the markers.
The Short gets its own MP3 (brisk, not rushed; no breaks except the loop ending).

## Script (German)
`references/script.md` applies, with these changes:
- About **130 to 140 words a minute** (German words are longer): a 10-minute film is about 1,350 words.
- Spoken numbers as people say them: "sechs Milliarden Euro", "neuntausend Filialen", "im Jahr 2004" or "2004".
  On screen the engine formats them German style by itself.
- Title shapes that work in German: "WIE WIRECARD | 1,9 MRD. € VERSCHWINDEN LIESS", "VOM DAX-KONZERN | ZUR PLEITE",
  "WARUM SCHLECKER | 50.000 JOBS VERLOR", "WIE ALDI | SO VIEL GELD VERDIENT". Two numbers that clash beat any adjective.
- Du or Sie: documentary narration addresses no one; for the call to action use the plain YouTube "ihr"
  ("Wenn euch solche Wirtschaftsgeschichten gefallen, ...").
- Avoid anglicisms where a plain German word exists; keep established ones (Start-up, CEO, Short-Seller is fine).
- No em dashes, no "Doch was dann geschah, ...", no "Lasst uns eintauchen". Run the humanizer on the German text.
- Never sounds like investment advice. Put "Keine Anlageberatung." in the description.

## Research and sources (Germany)
All free:
- **Unternehmensregister / Bundesanzeiger** (unternehmensregister.de, bundesanzeiger.de): published annual accounts
  (Jahresabschlüsse) of German companies, including private ones (GmbH). Revenue (Umsatzerlöse), result, employees.
- **Company investor-relations sites**: Geschäftsberichte (annual reports), ad-hoc notices, press releases.
- **insolvenzbekanntmachungen.de**: official insolvency notices (court, date, administrator).
- **BaFin** (bafin.de): enforcement, short-selling bans, measures. **Bundesbank**, **Destatis** for macro numbers.
- **Bundestag** (bundestag.de, dip.bundestag.de): reports of inquiry committees (Untersuchungsausschuss) are rich,
  citable primary sources for big scandals.
- Court press releases (e.g. Landgericht München I) for trials and verdicts.
- Reputable news, cited by name: Handelsblatt, FAZ, Süddeutsche Zeitung, Der Spiegel, Die Zeit, Wirtschaftswoche,
  Manager Magazin, tagesschau.de, Reuters / dpa; the Financial Times for international stories.
- Wikipedia (de) only to find the primary source.
Same rule as always: every number in `sources.md` with source and year; estimates marked; restatements noted.

## German law (read with references/legal.md; not legal advice)
- **Unschuldsvermutung / Verdachtsberichterstattung**: while proceedings are open, nobody is guilty. Say "laut Anklage",
  "die Staatsanwaltschaft wirft ihm vor", "mutmaßlich", give the person's own position ("Er bestreitet die Vorwürfe"),
  and check the current state of the case on the day you write. After a verdict: say which court, when, and whether it is final (rechtskräftig).
- **Persönlichkeitsrecht / KUG §§ 22, 23**: pictures of people need consent unless they are figures of contemporary
  history in that role (CEOs, founders, politicians at public events). Private bystanders: crop or blur them.
- **Panoramafreiheit (§ 59 UrhG)**: buildings photographed from a public street are fine; Commons photos still need their licence credit.
- **Zitatrecht (§ 51 UrhG)**: clippings of articles stay short, are discussed in the film, and name the source (the `QUELLE` label).
- A monetised German channel needs an **Impressum** (provider identification) on the channel's About page; mention it once to the user.

## Topics that often work for a German audience (check demand first, never invent numbers)
Wirecard, Schlecker, Karstadt / Galeria (several insolvencies), Quelle, Air Berlin, Neuer Markt (EM.TV, Infomatec),
the Telekom "Volksaktie", Hypo Real Estate, the VW diesel scandal (what it cost), Nokia Bochum, Grundig, Agfa, Loewe,
FlowTex, P&R container fraud, Thomas Cook / Neckermann, how Aldi / Lidl / dm / Würth make money, Germany's hidden champions.
Follow `references/research.md`: look at German YouTube (search in German: "Aufstieg und Fall", "Pleite", "Skandal",
"Wie verdient ... Geld", "Doku") and report the real numbers you saw, or say "unverified".

## Photos
`scripts/photos.py search` works with German terms too ("Wirecard Aschheim", "Schlecker Filiale", "Karstadt Kaufhaus").
Write the credit line as `'Foto: ' + ...` in the episode file (see the German template).

## Upload (German) — upload.md
- 3 titles in German (≤ 70 characters), e.g. "Wie Wirecard 1,9 Milliarden Euro verschwinden ließ".
- Description: 2 to 3 sentences, then "Kapitel:" with timestamps (00:00 Intro, ...), then "Quellen:" (short list),
  "Fotos:" (the credits), "Keine Anlageberatung."
- Tags in German (wirtschaft, doku, pleite, skandal, finanzen, the company name) plus a few English ones.
- Thumbnail ideas: one striking photo + a big German number ("1,9 MRD. €") + 2 to 4 words ("EINFACH WEG").
- Short: German title, one line that links the full video ("Die ganze Geschichte: ..."), hashtags #wirtschaft #finanzen #doku #shorts.
