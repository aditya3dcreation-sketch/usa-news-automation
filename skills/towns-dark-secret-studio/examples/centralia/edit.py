"""DEMO: Your Town's Dark Secret, Ep 1 'Centralia' (cold-open hook, ~28 s).
Case map -> smoking road -> 1962 -> photo slot -> 1980 sign -> 'Today' population drop -> Eli arrives -> the letter -> title.
Every beat is cued on the narrator's words with T('phrase')."""
import sys, os
ENG = os.environ.get('TDS_ENGINE', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine')); sys.path.insert(0, ENG)
from kit import *
load_words('words.json')
from timeline import S
from moves import _clamp, _sm, MapCam
from toon import person, outdoor, tag, bubble, closeup, wall
from town import *
from usmap import case_map

VO = 'vo.wav'; MUSIC = 'score.wav'; MUSIC_GAIN = 0.5; M = 'media/'
END = T('secret', 24) + 2.6
CENTRALIA = (-76.344, 40.804); PITTSBURGH = (-79.996, 40.441)
CUTS = [(T('it started'), '1962'), (T('today'), 'TODAY')]          # era jumps go through the spinning front page
def end(c, v): paper_wipe(c, v, CUTS)

# 1 ── the case map: the US, then Pennsylvania turns red, a pin drops on Centralia
t1 = T('pennsylvania')
cam1 = MapCam([(0.0, -96, 38.6, 30), (t1 + .2, -77.6, 40.9, 170)])
@S(0.0)
def _(c, v, a, b):
    case_map(c, v, cam1, states=[dict(name='Pennsylvania', t0=t1)],
             pins=[dict(lon=CENTRALIA[0], lat=CENTRALIA[1], label='Centralia', t0=t1 + .6)],
             label=('Columbia County, Pennsylvania', t1 + .8))
    end(c, v)

# 2 ── a quiet road... smoking. Eli's face.
t2 = T('a fire')
@S(t2 - .1)
def _(c, v, a, b):
    if v < t2 + 1.2:
        main_street(c, v, 'fog', dead=True); smoke_vents(c, v, [(420, 930), (980, 1000), (1500, 920)])
    else:
        main_street(c, v, 'fog', dead=True); closeup(c, 1500, 640, 2.1, 0, v)
        smoke_vents(c, v, [(1500, 920)]); eli(c, 1500, 1040, 1.0, v, 'idle', 'wide', face=-1, look=(-.3, .3)); c.restore()
    end(c, v)

# 3 ── 1962: the fire starts (miners and firefighters), date tag
t3 = T('it started')
@S(t3)
def _(c, v, a, b):
    outdoor(c, v, 'dawn'); smoke_vents(c, v, [(960, 790)], 1.0)
    person(c, 640, 1020, .95, SPEC['firefighter'], v, 'point', 'scared', talk=v > t3 + .5)
    person(c, 1290, 1020, .95, SPEC['miner'], v, 'shrug', 'wide', face=-1, seed=2)
    tag(c, 'MAY 1962', 960, 170, v, T('1962'), 80, -3, WARN, CREAM)
    end(c, v)

# 4 ── it has never gone out: a real photo of the smoking ground (placeholder until downloaded), years counting
t4 = T('it has never')
@S(t4)
def _(c, v, a, b):
    night_wall(c, v)
    photo(c, M + 'centralia_smoke.jpg', (260, 120, 1660, 860), v, t4, -1.2, 'Centralia today', None)
    from satmap import year_tag
    year_tag(c, 1962, 2026, t4 + .1, t4 + 1.7, v)
    end(c, v)

# 5 ── 1980: a living town. the sign says over a thousand
t5 = T('in 1980')
@S(t5)
def _(c, v, a, b):
    main_street(c, v, 'day')
    person(c, 300, 1030, .8, SPEC['townswoman'], v, 'wave', 'happy', seed=1)
    person(c, 520, 1030, .62, SPEC['kid'], v, 'wave', 'happy', seed=3)
    person(c, 1640, 1030, .82, SPEC['townsman'], v, 'idle', 'normal', face=-1, seed=4)
    town_sign(c, 980, 1060, .95, v, 'CENTRALIA', '1,000+', state='PENNSYLVANIA')
    tag(c, '1980', 200, 200, v, t5 + .1, 90, -4, WARN, CREAM)
    end(c, v)

# 6 ── TODAY: the same street, boarded up; the number drops to five
t6 = T('today')
@S(t6)
def _(c, v, a, b):
    if v < t6 + 1.0:
        main_street(c, v, 'fog', dead=True); smoke_vents(c, v, [(700, 960), (1300, 990)])
        town_sign(c, 980, 1060, .95, v, 'CENTRALIA', 1000, 5, t6 + .1, t6 + .9, 'PENNSYLVANIA')
    else:
        night_wall(c, v); big_number(c, v, t6 + 1.0, T('hand'), 1000, 5, 'PEOPLE  (2020 CENSUS)')
    end(c, v)

# 7 ── Eli pulls in. Biscuit howls. The blue pickup is parked down the street.
t7 = T('every town')
@S(t7)
def _(c, v, a, b):
    main_street(c, v, 'fog', dead=True); smoke_vents(c, v, [(1120, 990), (1600, 960)])
    pickup(c, 1780, 790, .3, v, -1)
    x = 200 + 420 * _sm(_clamp((v - t7) / 1.4))
    if v < t7 + 1.6: wagon(c, x, 1000, .9, v, 1, True, 1.0)
    else:
        wagon(c, 620, 1000, .9, v, 1, True, 0.0, dog=False)
        eli(c, 1000, 1040, .95, v, 'point', 'deadpan', talk=v < T('smoking') + .6, face=1, look=(.6, .1))
        biscuit(c, 1220, 1040, .8, v, howl=v > T('smoking'), face=1)
    end(c, v)

# 8 ── the letter, typed on as it is read
t8 = T('and somebody')
@S(t8)
def _(c, v, a, b):
    night_wall(c, v); letter_card(c, v, t8, 'Every town keeps a secret.\nYours did too.\nStart in Centralia.', cps=30)
    end(c, v)

# 9 ── title
t9 = T('this is your')
@S(t9)
def _(c, v, a, b):
    case_title(c, v, t9 + .1, "YOUR TOWN'S DARK SECRET", 'CENTRALIA', 'Episode 1  |  Pennsylvania')
    end(c, v)
