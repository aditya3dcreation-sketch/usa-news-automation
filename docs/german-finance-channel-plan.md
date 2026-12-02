# German Finance Channel – Plan

**Channel ka naam (suggestions):** Geld & Alltag · Finanzen Kompakt · Dein Geld Heute
**Audience:** Germany, Austria, Switzerland (DACH), 25–60 saal ke log
**Format:** har hafte 3 long videos (8–12 min) + roz 2 Shorts
**Upload time:** 17:00–19:00 CET

> Har video me "Keine Anlageberatung" disclaimer aur sources (Bundesregierung, Verbraucherzentrale, Finanztip, Destatis) dikhana zaroori hai.
> Jo bhi rule ya amount (Rente, Bürgergeld, Freibetrag) video me bolo, upload se pehle official source se check karo. Ye topics hain, facts nahi.

---

## Part 1: 30 video topics

### A. Naye niyam / sarkari badlav (sabse zyada views)
1. Ab Januar 2027: Diese Änderungen betreffen dein Geld
2. Rente 2027: So viel mehr bekommst du wirklich
3. Bürgergeld 2027: Neue Regeln, neue Beträge – was sich ändert
4. Mindestlohn 2027: Was er für Minijobber und Midijobber bedeutet
5. Grundfreibetrag & Steuertarif 2027: Bleibt dir mehr Netto?
6. Deutschlandticket: Neuer Preis – lohnt es sich noch?
7. Kindergeld & Kinderzuschlag: Aktuelle Beträge und wer sie bekommt

### B. Steuern (sabse zyada RPM)
8. Steuererklärung selber machen: Die 10 meistvergessenen Ausgaben
9. Homeoffice-Pauschale: So holst du dir Geld vom Finanzamt zurück
10. Sparerpauschbetrag: Freistellungsauftrag richtig verteilen
11. Steuerklasse wechseln: Wann sich das für Ehepaare lohnt
12. Erbschaft & Schenkung: Diese Freibeträge solltest du kennen

### C. Investieren / Sparen
13. ETF-Sparplan für Anfänger: In 10 Minuten erklärt
14. Tagesgeld vs. Festgeld: Wo dein Geld gerade mehr bringt
15. MSCI World oder All-World ETF? Der ehrliche Vergleich
16. Wie viel Geld solltest du mit 30, 40, 50 gespart haben?
17. Inflation erklärt: Warum dein Erspartes weniger wert wird
18. Gold als Absicherung: Sinnvoll oder überbewertet?

### D. Rente & Vorsorge
19. Rentenlücke berechnen: So viel fehlt dir im Alter
20. Riester, Rürup, bAV: Was lohnt sich überhaupt noch?
21. Früher in Rente gehen: Was es wirklich kostet

### E. Kosten sparen im Alltag
22. Strom & Gas wechseln: So sparst du Hunderte Euro im Jahr
23. Versicherungen: Diese 3 brauchst du, diese 5 nicht
24. Kfz-Versicherung wechseln: Warum November so wichtig ist
25. Abo-Falle: So findest und kündigst du versteckte Abos
26. Handyvertrag: Warum du wahrscheinlich zu viel zahlst

### F. Wohnen & Kredit
27. Mieten oder kaufen 2027? Die Rechnung mit echten Zahlen
28. Bauzinsen aktuell: Was das für deinen Kredit bedeutet
29. Wohngeld: Hast du Anspruch und weißt es nicht?
30. SCHUFA-Score verbessern: Was wirklich funktioniert

**Shorts idea:** har long video se 2–3 Shorts nikalo (ek tip, ek number, ek "wusstest du?" fact).

---

## Part 2: Automation pipeline

```
 [1] News fetch ─► [2] Filter & rank ─► [3] Script (AI) ─► [4] Fact-check + REVIEW (insaan)
                                                                    │
 [8] Upload ◄── [7] Thumbnail ◄── [6] Video assemble ◄── [5] Voice (TTS) + subtitles
```

| Step | Kya hota hai | Tool |
|---|---|---|
| 1. Fetch | Finance news RSS se lena | `feedparser` – tagesschau Wirtschaft, Handelsblatt, Spiegel Wirtschaft, Bundesregierung, Destatis |
| 2. Filter | Keywords (Rente, Steuer, Bürgergeld, ETF, Zinsen…) se score; duplicate hatana | Python + SQLite |
| 3. Script | German script: hook (15 sec) → explanation → "Was bedeutet das für dich?" → CTA + disclaimer | Claude API |
| 4. Fact-check | AI se har number/claim ki list nikalwao, phir **insaan** source se check kare | Claude API + manual |
| 5. Voice | German neural voice; subtitles (.srt) | ElevenLabs ya Azure TTS (`de-DE-ConradNeural` / `de-DE-KatjaNeural`), Whisper for SRT |
| 6. Video | Stock footage + charts + text overlays + background music | Pexels API, `matplotlib` charts, FFmpeg / MoviePy |
| 7. Thumbnail | Bada number + chehra/emotion + 3–4 shabd | Pillow template |
| 8. Upload | Title, description (sources + disclaimer), tags, scheduled publish | YouTube Data API v3 (`publishAt`) |

### Review gate kyun zaroori hai
- Finance YMYL category hai – galat number = demonetization/strike ka risk.
- YouTube "inauthentic/repetitious content" policy: har video me apna analysis angle hona chahiye, sirf news padhna kaafi nahi.
- Isliye step 4 ke baad pipeline **ruk jayegi** jab tak aap approve na karo.

### Folder structure (proposed)
```
german-finance/
  config.yaml          # feeds, keywords, voice, upload schedule
  fetch.py             # step 1–2
  script_writer.py     # step 3–4
  tts.py               # step 5
  render.py            # step 6–7
  upload.py            # step 8
  data/news.db
  output/<date>/<slug>/  script.md, voice.mp3, subs.srt, video.mp4, thumb.png
```

### Har video ka andaazan kharcha
| Cheez | Cost |
|---|---|
| AI script + fact-check | ~$0.10–0.50 |
| TTS (10 min) | ~$0.50–3 (Azure sasta, ElevenLabs behtar) |
| Stock footage (Pexels) | Free |
| **Total** | **~$1–4 per video** |

---

## Part 3: Rollout plan

| Hafta | Kaam |
|---|---|
| 1 | Channel banao, branding, 5 videos manually (pipeline ke saath) – German speaker se review |
| 2–4 | Har hafte 3 long + 10 Shorts; analytics dekho (CTR, retention) |
| 5–8 | Jo topics chale unpe double down; thumbnail A/B test |
| Target | 1,000 subs + 4,000 watch hours → monetization |

**Pehle 3 videos ke liye best picks:** #1 (Ab Januar 2027), #2 (Rente 2027), #8 (Steuererklärung) – ye December–January me sabse zyada search hote hain.
