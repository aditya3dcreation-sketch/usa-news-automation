"""German template (FDS_LANG=de): copy to ~/FinanceStudio/<thema>/episode.py and replace every shot with your own.
Needs vo.mp3 (ElevenLabs, German, <break> pauses at the markers), words.json (scripts/timestamps.py vo.mp3 words.json --lang de),
script.txt with [TITLE: ...] and [CHAPTER: ...] lines, photos in media/. See references/germany.md.
All numbers below are PLACEHOLDERS: take every number from your sources.md."""
import sys, os
os.environ.setdefault('FDS_LANG', 'de')                         # German formatting (1,9 Mrd. €), KAPITEL, QUELLE; before the engine import
# os.environ['FDS_VERTICAL'] = '1'                              # for the Short (its own file in short/)
ENGINE = os.environ.get('FDS_ENGINE', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
sys.path.insert(0, ENGINE)
from fin import *

film = Film(__file__, vo='vo.mp3', words='words.json', mood='money')
T = film.cue
D = os.path.dirname(os.path.abspath(__file__))
def cr(f):
    """the credit line saved next to a photo by scripts/photos.py, in German"""
    p = os.path.join(D, 'media', f + '.credit.txt')
    return ('Foto: ' + open(p, encoding='utf-8').read().splitlines()[0]) if os.path.exists(p) else ''

fin = Fin(film, chapter_subs={'DER AUFSTIEG': 'Ort, Jahr'})     # the chapter title exactly as in [CHAPTER: KAPITEL EINS | DER AUFSTIEG]
film.music = {'hits': [T('Insolvenz') + .3]}

UMSATZ = [(2015, 1.0), (2016, 1.2), (2017, 1.5), (2018, 2.0), (2019, 2.5)]      # PLACEHOLDER: billions of euros, from sources.md

# ---------------------------------------------------------------- Cold Open (thriller treatment until the [TITLE: ...] pause)
fin.photo(0, 'media/hauptsitz.jpg', frm=(.5, .5, 1.1), to=(.5, .5, 1.3))
fin.number(T('Milliarden') - .4, 1_000_000_000, label='Fehlender Betrag', sub='Geld, das es nie gab', dur=1.0, color=RED)
fin.chart(T('Umsatz') - .2, UMSATZ, 'Umsatz', sub='Milliarden Euro pro Jahr', fmt=lambda v: short(v * 1e9),
          events=[(2018, 'Aufstieg in den DAX')], crash_from=2018, dur=1.2, ymin=0)

# ---------------------------------------------------------------- Kapitel eins
fin.photo(film.chapter_at('DER AUFSTIEG') + 1.6, 'media/erste_filiale.jpg', frm=(.5, .5, 1.0), to=(.55, .5, 1.15))
fin.statement(T('Gründer') - .2, 'Der Gründer', sub='Wer er war, in einem Satz', color=CYAN, size=200)
fin.clipping(T('berichtete') - .1, outlet='Zeitung', headline='Die echte Überschrift',
             body='Der veröffentlichte Text, wörtlich kopiert.', phrase='wörtlich kopiert.', at=T('berichtete') + .5, dur=2.0, source='zeitung.de')
fin.versus(T('größer als') - .1, ('Firma A', '24 Mrd. €', 'Börsenwert', RED), ('Firma B', '19 Mrd. €', 'Börsenwert', BLUE))


@fin.screen
def words(c, t):
    datestamp(c, t, .05, T('Milliarden') - .5, '25. JUNI 2020', 'FIRMA MELDET INSOLVENZ AN')
    credit_line(c, t, 0, T('Milliarden') - .5, cr('hauptsitz.jpg'))
    stamp(c, t, T('Insolvenz'), 'INSOLVENT', RED, y=H / 2 + 120, t1=T('Milliarden') - .5)
    ticker(c, t, T('Milliarden') - .4, T('Umsatz') - .3, [('FEHLBETRAG', short(1e9), RED), ('MITARBEITER', money(5000, ''), GREEN)])
    year_badge(c, t, film.chapter_at('DER AUFSTIEG') + 2.2, T('Gründer') - .4, 1999, 'Die Gründung')
    tag(c, t, film.chapter_at('DER AUFSTIEG') + 2.2, T('Gründer') - .4, 'Ort, Bundesland', 'Was hier passierte', 'Wo alles begann')
    credit_line(c, t, film.chapter_at('DER AUFSTIEG') + 1.6, T('Gründer') - .4, cr('erste_filiale.jpg'))


fin.render()
film.main()
