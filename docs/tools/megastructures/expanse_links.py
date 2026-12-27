"""Transverse profiles for the short Jigsaw links between district buildings.

Two runs of seven stations, north to south. Each station gives the outside
wall and the inner return (read upwards, mirrored), then roof courses 6..8
(read left to right). The two middle five-by-five doorways stay unobstructed.
# frame, = base, : cladding, + trim, G glazing, * lamp, R old rail.
"""

# The outside walls and first roof course seal each passage against the terrain.
# Upper courses step back from the edges, so the different spans read from above too.
SPANS = {
    # Parallel rails. Cable gantry with offset head vs. low sawtooth truss.
    'well': ('##+R=R+##', ('HllMllH', 'TlmpmlT'), {
        'H': ('#####', '#   #', '###*#####', ' ##  ##  ', '  #  #   '),
        'l': ('#GGG:', ':    ', ':##GG##::', '  #  #   '),
        'M': ('##*##', '#   #', '###+++###', ' ####### ', '  ####   '),
        'T': ('###:#', '    #', '##G###G##', '   ###   '),
        'm': (':#GG#', '    +', ':##:::##:', '    #    '),
        'p': (':G#G#', '    #', '##+G*G+##', ' ####### '),
    }),
    # Swept green ridge at the ends of the covered bridge. The second span
    # has a central lantern pavilion and two lower, level galleries.
    'tide': ('##+===+##', ('EaaBaaE', 'gbECEbg'), {
        'E': ('#####', '#   #', '::#####::', ' :::#::: ', '   :::   '),
        'a': ('#GGGG', ':    ', ':##+++##:', '  ::#::  ', '    :    '),
        'B': ('##*##', '+   #', '::#####::', ' :::#::: ', '    :    '),
        'g': ('#####', '#   +', '#########', '  :::::  '),
        'b': ('#GGG+', '#    ', '::+GGG+::', '   :::   '),
        'C': ('#+G+#', '    #', '##+#*#+##', ' ::+++:: ', '  ::#::  '),
    }),
    # The green inspection duct hugs one wall. On the exhaust link the
    # double vents straddle a sunken, slotted drain along the spine.
    'rain': ('##+===+##', ('IqqLqqI', 'vAvAvAv'), {
        'I': ('#####', '#   #', '##+#==+##', ' ###     ', '  #      '),
        'q': ('::GGG', '+    ', '#::#GGG:#', ' +=#     ', '  =      '),
        'L': ('##*##', '    #', '###+==###', ' ####### ', ' ###     '),
        'v': ('#GGG:', '    :', '::=+G+=::', ' ==   == '),
        'A': ('#:+:#', '#   +', '####*####', ' =#= =#= ', '  +   +  '),
    }),
    # Pinched throats between cells. Two small comb lenses on the nursery
    # run, one wide amber lantern over the ceremonial walk.
    'wax': ('::+===+::', ('nlclcln', 'bhLOLhb'), {
        'n': ('##:##', '#   #', '##+++++##', '  :::::  '),
        'l': (':GGG:', '+   +', ':++GGG++:', '   :::   '),
        'c': ('+GGG+', '     ', ':+GG*GG+:', ' :+GGG+: ', '   +++   '),
        'b': ('##+##', '## ##', '#:::::::#'),
        'h': (':+G+:', '#   #', '::+++++::', '  :+:+:  '),
        'L': (':GGG:', '+   +', ':++GGG++:', ' :++G++: ', '  :+++:  '),
        'O': ('+G*G+', '     ', '++GGGGG++', ' +GGGGG+ ', '  +GGG+  '),
    }),
    # The flat observation tube has a pair of low lateral longerons.
    # The service lock has three raised transverse pressure collars.
    'ring': ('##=+=+=##', ('DggEggD', 'KffKffK'), {
        'D': ('#####', '#   #', '##++#++##', '##     ##'),
        'g': ('#GGGG', '     ', '##GGGGG##', ':+     +:'),
        'E': ('##*##', '+   +', '##+=#=+##', '##     ##'),
        'K': ('##+##', '#+ +#', '####*####', ' #++#++# ', '  #####  '),
        'f': ('::GG:', '    #', ':==GGG==:', '   :+:   '),
    }),
    # Fairlead with a side-mounted winch race. The breakwater pass has a
    # narrow, raised longitudinal clerestory between broad shoulders.
    'dock': ('##+===+##', ('PwsPswP', 'HccFccH'), {
        'P': ('#####', '#   #', '##+#*#+##', '  ##  ## ', '      #  '),
        'w': ('::GG:', '+    ', ':++GGG++:', '      ## '),
        's': (':#GG:', '#   +', ':##+++##:', '  ##  ## '),
        'H': ('#####', '## ##', '##+:::+##', '  :::::  ', '   ###   '),
        'c': ('::G+:', ':   +', ':::GGG:::', '   +G+   ', '    #    '),
        'F': ('#+*+#', '    #', '##+++++##', '  ##G##  ', '   ###   '),
    }),
}


# A sealed socket is a five-wide wall bay when viewed from either side. Use
# full glass blocks only. Everything here lies in MegaBlocks' port mask, so
# a linked socket loses the entire bay. Dots retain the room's own cladding.
# Read from lintel down to the sill. The central sill block is the Jigsaw.
BAYS = {
    'well': (  # Sloping braces, mill bars, quarry slot, bolted inspection hatch.
        '#...# #G.G# .#G#. ..#.. =====',
        '##### G#G#G G#G#G .#.#. =====',
        '..... =+++= #GGG# .===. #...#',
        '=...= .###. #GGG# .###. =...=',
    ),
    'tide': (  # Moon window, double screen, horizontal transom, lattice.
        '..#.. .#G#. #GGG# .#G#. ..#..',
        '##### GG#GG GG#GG ##### .....',
        '.###. #GGG# #...# #...# .....',
        '..... .G#G. .###. .G#G. .....',
    ),
    'rain': (  # Gauge, sampling window, twin inspection slots, storm shutter.
        '..+.. .#G#. .#G#. .#G#. .###.',
        '.===. =GGG= =GGG= .===. .....',
        '.#.#. .G.G. .G.G. .#.#. .+.+.',
        '##### ..GGG .GGG. GGG.. #####',
    ),
    'wax': (  # One large cell and three arrangements of smaller wax lenses.
        '.+++. +GGG+ GGGGG +GGG+ .+++.',
        '.+.+. +G+G+ .+G+. ..+.. .....',
        '..+.. .+G+. +GGG+ .+++. .....',
        '..... .+++. +G+G+ .+++. .....',
    ),
    'ring': (  # Clamped viewport, observation band, recessed lugs, docking lock.
        '.===. =GGG= =GGG= .===. .....',
        '..... #...# GGGGG #...# .....',
        '==.== #...# #G.G# #...# ==.==',
        '..#.. .#G#. #GGG# .#G#. ..#..',
    ),
    'dock': (  # Long lookout, crossed ribs, paired scuttles, ice guard.
        '..... ##### GGGGG ===== .....',
        '#...# .#G#. .G#G. .#G#. #...#',
        '.=.=. =G=G= .=.=. ..... .....',
        '..... .###. .GGG. #...# .===.',
    ),
}


def palette(skin):
    return dict(zip('=#:*+G', skin))


def window_bays(site, name, skin):
    # Turn the sequence once per template, independent of run-time pool draws.
    bays = BAYS[site]
    phase = sum(map(ord, name)) % len(bays)
    tiles = palette(skin)
    for pattern in bays[phase:] + bays[:phase]:
        rows = pattern.split()
        if len(rows) != 5 or any(len(row) != 5 for row in rows):
            raise ValueError((site, pattern, 'expected a five-square bay'))
        yield {(x, y): tiles[c] for y, row in enumerate(reversed(rows), 1)
               for x, c in enumerate(row, -2) if c != '.'}


def span(m, site, rise, variant, skin):
    floor, runs, sections = SPANS[site]
    tiles = palette(skin)
    tiles['R'] = 'quark:rusty_iron_plate'
    hand = 1 if rise % 2 == 0 else -1
    if len(runs[variant]) != 7 or len(floor) != 9 or ' ' in floor:
        raise ValueError((site, variant, 'expected a seven-by-nine span'))
    for i, key in enumerate(runs[variant]):
        z, y = i - 3, (i * rise + 3) // 6
        side, cheek, *courses = sections[key]
        if (len(side) != 5 or ' ' in side or len(cheek) != 5 or not 1 <= len(courses) <= 3
                or ' ' in courses[0] or any(len(row) != 9 for row in courses)):
            raise ValueError((site, key, 'invalid or unsealed section'))
        for x, block in enumerate(floor, -4):
            m.put(x, y - 1, z, skin[1] if abs(x) >= 3 else skin[0])
            m.put(x, y, z, tiles[block])
        for x, stack in ((4, side), (3, cheek)):
            for dy, block in enumerate(stack, 1):
                if block != ' ':
                    for sign in (-1, 1):
                        m.put(sign * x, y + dy, z, tiles[block])
        for dy, row in enumerate(courses, 6):
            for x, block in enumerate(row, -4):
                if block != ' ':
                    m.put(hand * x, y + dy, z, tiles[block])
