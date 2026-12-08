"""Narration for the Hoover Dam cooling-pipes Short.

`say` is what the voice reads (numbers spelled out for the TTS).
`cap` is what the on-screen captions show.
`scene` picks the visual in render.py.
"""

LINES = [
    dict(scene="hook",
         say="Buried inside Hoover Dam are five hundred eighty-two miles of steel pipe.",
         cap="Buried inside Hoover Dam are 582 miles of steel pipe."),
    dict(scene="filled",
         say="And every inch of it is filled with solid cement.",
         cap="And every inch of it is filled with solid cement."),
    dict(scene="pour",
         say="In nineteen thirty-three, engineers were about to pour over three million cubic yards of concrete into Black Canyon.",
         cap="In 1933, engineers were about to pour over 3 million cubic yards of concrete into Black Canyon."),
    dict(scene="heat",
         say="But concrete gets hot as it hardens. The cement reacts with water and gives off heat.",
         cap="But concrete gets hot as it hardens. The cement reacts with water and gives off heat."),
    dict(scene="years",
         say="Pour it all at once, and the dam would have taken about a hundred and twenty-five years to cool.",
         cap="Pour it all at once, and the dam would have taken about 125 years to cool."),
    dict(scene="crack",
         say="And as it cooled, it would shrink unevenly, and crack itself apart.",
         cap="And as it cooled, it would shrink unevenly, and crack itself apart."),
    dict(scene="blocks",
         say="So they didn't pour one dam. They poured hundreds of separate blocks, five feet at a time.",
         cap="So they didn't pour one dam. They poured hundreds of separate blocks, 5 feet at a time."),
    dict(scene="river",
         say="Through every block ran thin steel pipes. First, they pumped cold river water through them.",
         cap="Through every block ran thin steel pipes. First, they pumped cold river water through them."),
    dict(scene="ice",
         say="Then, ice water, from a refrigeration plant that could make a thousand tons of ice a day.",
         cap="Then, ice water, from a refrigeration plant that could make 1,000 tons of ice a day."),
    dict(scene="cooled",
         say="The concrete cooled almost as fast as they could pour it.",
         cap="The concrete cooled almost as fast as they could pour it."),
    dict(scene="grout",
         say="Then they pumped grout into every pipe and every gap, locking the blocks into one solid wall.",
         cap="Then they pumped grout into every pipe and every gap, locking the blocks into one solid wall."),
    dict(scene="loop",
         say="Which is why five hundred eighty-two miles of pipe are still buried inside Hoover Dam.",
         cap="Which is why 582 miles of pipe are still buried inside Hoover Dam."),
]
