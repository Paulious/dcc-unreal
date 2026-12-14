"""Derives dcc_labyrinth_v14.py from dcc_labyrinth_v13.py (v13 stays as it was): denser clutter and a dressed plaza."""
BASE = r'D:\Projects\DCC-Unreal\DCC_Unreal_poc\Scripts\\'
s = open(BASE + 'dcc_labyrinth_v13.py').read()


def swap(old, new):
    global s
    assert s.count(old) == 1, 'anchor count %d: %s' % (s.count(old), old[:70])
    s = s.replace(old, new)


swap("DST = '/Game/DCC/L_DCC_HybridWorld_v13'", "DST = '/Game/DCC/L_DCC_HybridWorld_v14'")
swap("'DCC_v13_report.txt'", "'DCC_v14_report.txt'")
swap('v13 NOT saved', 'v14 NOT saved')

anchor = "for reg, ops in ROOMS.items():\n    for op in ops:"
extra = r'''# the plaza joins the dressing as a pseudo-region: plaza cell (i, j) -> grid (i + 6, -(j + 1))
for i in range(12):
    for j in range(12):
        CELLS[(i + 6, -(j + 1))] = 'plaza'
SLOTS['plaza'] = []
for i in range(12):
    mx = PX0 + U / 2 + i * U
    SLOTS['plaza'].append(('x', PY1, mx, (0, -1)))
    if i not in (5, 6):
        SLOTS['plaza'].append(('x', PY0, mx, (0, 1)))
for j in range(12):
    my = PY0 + U / 2 + j * U
    SLOTS['plaza'].append(('y', PX0, my, (1, 0)))
    SLOTS['plaza'].append(('y', PX1, my, (-1, 0)))
ROOMS['plaza'] = [('camp',), ('camp',), ('camp',), ('camp',), ('table',), ('table',), ('table',), ('wall', ['dungeon_bench'], 8),
                  ('wall', ['charcoal'], 5), ('wall', ['dungeon_chest'], 5), ('wall', ['candles_holder'], 6), ('bones',), ('bones',),
                  ('bones',), ('wpile', 4), ('wpile', 3), ('spill', 8), ('spill', 8), ('spill', 8), ('wall', ['rack'], 3),
                  ('floor', ['bottle', 'pitcher', 'mug', 'pouch'], 14), ('floor', ['candle_'], 12), ('mount', ['shackles', 'chain_holder'], 6)]
'''
swap(anchor, extra + anchor)

# extra scatter in every room so floors are never bare
tail_anchor = "say('Dressing: %s' % ', '.join"
scatter = r'''SCRAPS = FOODS + ['skull_0', 'skeleton_arm', 'skeleton_leg', 'candle_melted', 'candle_0', 'key_']
for reg in list(ROOMS.keys()):
    ncell = len([c for c, r_ in CELLS.items() if r_ == reg])
    op_floor(reg, SCRAPS, int(ncell * (0.5 if reg == 'plaza' else 1.2)), lay=False)
'''
swap(tail_anchor, scatter + tail_anchor)
open(BASE + 'dcc_labyrinth_v14.py', 'w').write(s)
print('written', len(s))
