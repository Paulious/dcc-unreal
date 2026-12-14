"""Derives dcc_labyrinth_v12.py from dcc_labyrinth_v11.py (v11 stays as it was)."""
import re
BASE = r'D:\Projects\DCC-Unreal\DCC_Unreal_poc\Scripts\\'
s = open(BASE + 'dcc_labyrinth_v11.py').read()


def swap(old, new, count=1):
    global s
    assert s.count(old) >= 1, 'anchor missing: ' + old[:60]
    s = s.replace(old, new) if count == 0 else s.replace(old, new, count)


swap("DST = '/Game/DCC/L_DCC_HybridWorld_v11'", "DST = '/Game/DCC/L_DCC_HybridWorld_v12'")
swap("'DCC_v11_report.txt'", "'DCC_v12_report.txt'")
swap('v11 NOT saved', 'v12 NOT saved')
swap('* 1.08', '* 1.3', 0)
swap('for d in (900.0, 1700.0, 2600.0):', 'for d in (900.0, 1700.0, 2300.0):')

# ---------------------------------------------------------------- plaza: a pack-built courtyard instead of the open cavern
a = s.index('TS = 480.0')
b = s.index("cols = []")
courtyard = r'''PX0, PX1 = -3072.0, 3072.0
PY0, PY1 = Y0, Y0 + 12 * U
for i in range(12):
    for j in range(12):
        x, y = PX0 + U / 2 + i * U, PY0 + U / 2 + j * U
        place('SM_Ground', x, y, -20.0 + 0.3 * ((i + j) % 2), 90.0 * random.randint(0, 3),
              (U / 240.0 * 1.3, U / 240.0 * 1.3, 1.0), 'DCC_V12_PlazaFloor_%d_%d' % (i, j))
        place('SM_Ground', x, y, H + 20.0 - 0.3 * ((i + j) % 2), 0.0,
              (U / 240.0 * 1.3, U / 240.0 * 1.3, -1.0), 'DCC_V12_PlazaCeil_%d_%d' % (i, j))
cube('DCC_V12_PlazaCeiling', PX0 - 100, PX1 + 100, PY0 - 60, PY1 + 100, H, H + 60.0, visible=False)
WS = (WALL_S, WALL_S, WALL_S)
for i in range(12):
    x = PX0 + U / 2 + i * U
    place('SM_Wall_00' if random.random() < 0.5 else 'SM_Wall_01', x, PY1, 0.0, 0.0, WS, 'DCC_V12_PlazaWallN_%d' % i)
    if random.random() < 0.6:
        mount_torch(x, PY1 - T / 2, 0, -1, 'DCC_V12_PlazaTorchN_%d' % i)
    if i not in (5, 6):
        place('SM_Wall_00' if random.random() < 0.5 else 'SM_Wall_01', x, PY0, 0.0, 0.0, WS, 'DCC_V12_PlazaWallS_%d' % i)
        if random.random() < 0.6:
            mount_torch(x, PY0 + T / 2, 0, 1, 'DCC_V12_PlazaTorchS_%d' % i)
for j in range(12):
    y = PY0 + U / 2 + j * U
    place('SM_Wall_00' if random.random() < 0.5 else 'SM_Wall_01', PX0, y, 0.0, 90.0, WS, 'DCC_V12_PlazaWallW_%d' % j)
    place('SM_Wall_00' if random.random() < 0.5 else 'SM_Wall_01', PX1, y, 0.0, 90.0, WS, 'DCC_V12_PlazaWallE_%d' % j)
    if random.random() < 0.6:
        mount_torch(PX0 + T / 2, y, 1, 0, 'DCC_V12_PlazaTorchW_%d' % j)
    if random.random() < 0.6:
        mount_torch(PX1 - T / 2, y, -1, 0, 'DCC_V12_PlazaTorchE_%d' % j)
for sgn in (-1, 1):
    place('SM_Wall_00', sgn * 431.0, PY0, 0.0, 0.0, (162.0 / 641.0, T / 155.0, H / 503.0), 'DCC_V12_PlazaWallSfill_%d' % sgn)
cube('DCC_V12_PlazaColN', PX0 - T / 2, PX1 + T / 2, PY1 - T / 2, PY1 + T / 2, -80.0, H, visible=False)
cube('DCC_V12_PlazaColW', PX0 - T / 2, PX0 + T / 2, PY0, PY1, -80.0, H, visible=False)
cube('DCC_V12_PlazaColE', PX1 - T / 2, PX1 + T / 2, PY0, PY1, -80.0, H, visible=False)
cube('DCC_V12_PlazaColSL', PX0 - T / 2, -350.0, PY0 - T / 2, PY0 + T / 2, -80.0, H, visible=False)
cube('DCC_V12_PlazaColSR', 350.0, PX1 + T / 2, PY0 - T / 2, PY0 + T / 2, -80.0, H, visible=False)
say('Plaza courtyard built: 12 x 12 cells with pack walls, ceiling and torches.')
'''
s = s[:a] + courtyard + s[b:]

# ---------------------------------------------------------------- puzzle: floor plates + several discoverable plaques
swap("unreal.Vector(cx(c), cy(r), 55.0))\n    g.set_actor_label", "unreal.Vector(cx(c), cy(r), 4.0))\n    g.set_actor_label")
a = s.index("plaque = actor_ss.spawn_actor_from_class(cls['DCCPlaque']")
b = s.index("sr = REGIONS['safe']")
plaques = r'''def make_plaque(label, x, y, z, yaw, title, text):
    p = actor_ss.spawn_actor_from_class(cls['DCCPlaque'], unreal.Vector(x, y, z), unreal.Rotator(0, 0, yaw))
    p.set_actor_label(label)
    p.set_editor_property('title', title)
    p.set_editor_property('text', text)
    light(label + '_Light', x + (60 if yaw == 0 else 0), y + (60 if yaw != 0 else 0), z + 60.0, (255, 215, 150), 300.0, 450.0)
    return p


make_plaque('DCC_V09_Plaque_Hint', -512 + T / 2 + 20.0, cy(4), 190.0, 0.0, 'Scratched into the stone',
            'A sealed refuge lies east of here, and its door answers only to a riddle. The full riddle is carved in the '
            "Scavenger's hall, south of this corridor.")
make_plaque('DCC_V09_RiddlePlaque', cx(9), Y0 - 6 * U - T / 2 - 20.0, 190.0, 90.0, 'The Riddle of the Four Glyphs',
            "The Eye wakes first, for nothing stirs unseen. The Sun rises in the Eye's sight. The Moon chases the Sun and never leads. "
            'The Star comes last and outlasts them all. Stand upon each glyph until it wakes, then wake the next before the last one '
            'sleeps. The glyph plates lie in the shrine, west of the first corridor.')
make_plaque('DCC_V09_Plaque_Shrine', cx(7), Y0 - 2 * U - T / 2 - 20.0, 190.0, 90.0, 'Altar of the Four',
            'Eye. Sun. Moon. Star. Each plate wakes if you stand upon it. A woken plate burns only a short while, '
            'and waking the next one renews it. Let the chain go dark and you must begin again.')
make_plaque('DCC_V09_Plaque_Door', cx(13), Y0 - 3 * U - T / 2 - 20.0, 190.0, 90.0, 'A sealed door',
            'The door will not move. Four glyph plates in the shrine hold its key. Wake them in the order of the riddle '
            'before the light fades.')
'''
s = s[:a] + plaques + s[b:]

# ---------------------------------------------------------------- dressing
a = s.index("# ---------------------------------------------------------------- 5. verification")
dress = r'''# ---------------------------------------------------------------- 4b. dressing the dungeon with pack props
ASSETS = {}
for pth in unreal.EditorAssetLibrary.list_assets('/Game/Dungeon/', True, False):
    nm = pth.split('/')[-1].split('.')[0]
    if nm.startswith('SM_') and not any(k in nm.lower() for k in ('door', 'window', 'toplock', 'torch', '_wc', 'ground', 'roof', 'wall', 'arch', 'pillar')):
        ASSETS[nm] = pth.split('.')[0]
say('Prop meshes available: %d' % len(ASSETS))
PM = {}
DOORCELLS = set()
for k, e in EDGES.items():
    if e['kind'] != 'wall':
        DOORCELLS |= set(e['cells'])
SLOTS = {}
for k, e in EDGES.items():
    if e['kind'] != 'wall':
        continue
    ca, cb = e['cells']
    inside = ca if ca in CELLS else cb
    reg = CELLS[inside]
    if e['axis'] == 'x':
        n = (0, 1) if cy(inside[1]) > e['line'] else (0, -1)
    else:
        n = (1, 0) if cx(inside[0]) > e['line'] else (-1, 0)
    SLOTS.setdefault(reg, []).append((e['axis'], e['line'], e['mid'], n))
YAWN = {(0, 1): 90.0, (0, -1): -90.0, (1, 0): 0.0, (-1, 0): 180.0}
PLATES = [(6, 2), (8, 2), (6, 4), (8, 4)]
dressed, missing, skipped = {}, set(), 0


def prop(nm, x, y, yaw, label, z_centre=None, wall=None):
    """Place a pack prop. Grounded on the floor, or mounted on a wall face at height z_centre."""
    global skipped
    if nm not in PM:
        PM[nm] = unreal.load_asset(ASSETS[nm])
    a = actor_ss.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x, y, 0.0), unreal.Rotator(0, 0, yaw))
    a.set_actor_label(label)
    c = a.static_mesh_component
    c.set_static_mesh(PM[nm])
    c.set_mobility(unreal.ComponentMobility.STATIC)
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    o, e = a.get_actor_bounds(False)
    if max(e.x, e.y, e.z) * 2 > 420 or max(e.x, e.y, e.z) * 2 < 6:
        actor_ss.destroy_actor(a)
        skipped += 1
        return None
    loc = a.get_actor_location()
    if z_centre is None:
        a.set_actor_location(unreal.Vector(loc.x, loc.y, loc.z - (o.z - e.z)), False, False)
    else:
        a.set_actor_location(unreal.Vector(loc.x, loc.y, loc.z + (z_centre - o.z)), False, False)
        if wall:
            nx, ny = wall
            o, e = a.get_actor_bounds(False)
            near = (o.x - nx * e.x) if nx else (o.y - ny * e.y)
            face = x if nx else y
            fixed = (x - nx * 0.0, y) if nx else (x, y)
            loc = a.get_actor_location()
            d = (face - near) * (nx if nx else ny)
            a.set_actor_location(unreal.Vector(loc.x + nx * d, loc.y + ny * d, loc.z), False, False)
    created.append(a)
    return a


def pat_pick(pats):
    names = [n for n in ASSETS if any(p in n.lower() for p in pats)]
    if not names:
        missing.add('/'.join(pats))
        return None
    return random.choice(names)


def add_flame_if_pit(a, nm, label):
    if 'charcoal' in nm.lower() and FIRE:
        o, e = a.get_actor_bounds(False)
        f = actor_ss.spawn_actor_from_class(FIRE, unreal.Vector(o.x, o.y, o.z + e.z * 0.6))
        f.set_actor_label(label + '_Flame')
        f.set_actor_scale3d(unreal.Vector(2.0, 2.0, 2.0))
        created.append(f)
        light(label + '_Light', o.x, o.y, o.z + e.z + 60.0, (255, 130, 50), 650.0, 900.0)


THEMES = {
    'hall': [(['charcoal'], 2, 'wall'), (['skull'], 2, 'floor'), (['bench'], 2, 'wall')],
    'corrA': [(['skull', 'skeleton'], 2, 'floor'), (['chain', 'shackle'], 3, 'mount')],
    'corrS1': [(['skull'], 1, 'wall')], 'corrW': [(['skeleton', 'skull'], 1, 'wall'), (['chain', 'shackle'], 1, 'mount')],
    'corrE': [(['skeleton', 'skull'], 1, 'wall'), (['chain', 'shackle'], 1, 'mount')],
    'corrC': [(['skull', 'skeleton'], 2, 'wall'), (['chain', 'shackle'], 2, 'mount')],
    'corrBW': [(['skull'], 1, 'wall')], 'corrBE': [(['skull'], 1, 'wall')],
    'safeCorr': [(['candle'], 2, 'wall'), (['skull'], 1, 'wall')],
    'scav': [(['chest', 'barrel', 'crate'], 3, 'wall'), (['bench'], 2, 'wall'), (['skull'], 4, 'floor'), (['skeleton_pile'], 3, 'floor'),
             (['pot', 'bowl', 'mug', 'plate'], 5, 'floor'), (['shackle', 'chains'], 3, 'mount')],
    'shrine': [(['charcoal'], 4, 'wall'), (['skull'], 3, 'floor'), (['candle'], 6, 'floor'), (['skeleton'], 2, 'floor'),
               (['chain', 'shackle'], 2, 'mount')],
    'safe': [(['bed'], 3, 'wall'), (['bench'], 1, 'wall'), (['chest'], 1, 'wall'), (['candle'], 4, 'floor'),
             (['pot', 'mug', 'bowl', 'plate'], 3, 'floor')],
    'boss': [(['skeleton_pile'], 6, 'floor'), (['skull'], 8, 'floor'), (['chains', 'shackle'], 5, 'mount'),
             (['breaking_wheel', 'judas', 'cage'], 3, 'wall'), (['charcoal'], 2, 'wall')],
    'barracks': [(['bed'], 6, 'wall'), (['bench'], 3, 'wall'), (['mug', 'plate', 'bowl'], 6, 'floor'), (['chest'], 2, 'wall'),
                 (['spear'], 3, 'wall')],
    'armoury': [(['spear'], 6, 'wall'), (['chest'], 3, 'wall'), (['beam'], 3, 'floor'), (['cage'], 1, 'wall'), (['sword'], 3, 'wall')],
    'vault': [(['chest'], 5, 'wall'), (['cage'], 2, 'wall'), (['skull'], 4, 'floor'), (['skeleton'], 2, 'floor'), (['key'], 2, 'floor')],
    'descent': [(['skeleton_pile'], 4, 'floor'), (['chain'], 4, 'mount'), (['judas', 'wheel', 'cage'], 2, 'wall'), (['skull'], 5, 'floor')],
}
pn = 0
for reg, items in THEMES.items():
    cells = [c for c, r_ in CELLS.items() if r_ == reg]
    free = [c for c in cells if c not in DOORCELLS and not (reg == 'shrine' and c in PLATES)]
    for pats, count, mode in items:
        for _ in range(count):
            nm = pat_pick(pats)
            if not nm:
                break
            lab = 'DCC_V12_Prop_%03d_%s' % (pn, nm)
            pn += 1
            a = None
            if mode in ('wall', 'mount') and SLOTS.get(reg):
                ax, line, mid, n = random.choice(SLOTS[reg])
                lat = random.uniform(-170, 170)
                if mode == 'wall':
                    d = T / 2 + 60.0
                    x, y = (mid + lat, line + n[1] * d) if ax == 'x' else (line + n[0] * d, mid + lat)
                    a = prop(nm, x, y, YAWN[n], lab)
                else:
                    d = T / 2
                    x, y = (mid + lat, line + n[1] * d) if ax == 'x' else (line + n[0] * d, mid + lat)
                    a = prop(nm, x, y, YAWN[n], lab, z_centre=170.0, wall=n)
            elif free:
                c = random.choice(free)
                x, y = cx(c[0]) + random.uniform(-170, 170), cy(c[1]) + random.uniform(-170, 170)
                if all(abs(x - q[0]) > 130 or abs(y - q[1]) > 130 for q in pillars):
                    a = prop(nm, x, y, random.uniform(0, 360), lab)
            if a:
                dressed[reg] = dressed.get(reg, 0) + 1
                add_flame_if_pit(a, nm, lab)
say('Dressing: %s' % ', '.join('%s %d' % kv for kv in sorted(dressed.items())))
say('Dressing: %d too big/small and skipped; no mesh found for: %s' % (skipped, sorted(missing)))

'''
s = s[:a] + dress + s[a:]

# ---------------------------------------------------------------- extra verification: courtyard walls
a = s.index("ceil_fail = 0\n")
probes = r'''say('--- courtyard wall probes ---')
pw_fail = 0
for i in range(12):
    x = PX0 + U / 2 + i * U
    segs = [((x, PY1 - 230), (x, PY1 + 230))]
    if i not in (5, 6):
        segs.append(((x, PY0 + 230), (x, PY0 - 230)))
    y = PY0 + U / 2 + i * U
    segs += [((PX0 + 230, y), (PX0 - 230, y)), ((PX1 - 230, y), (PX1 + 230, y))]
    for a_, b_ in segs:
        blocked, who = sweep(a_, b_)
        if not blocked:
            pw_fail += 1
            say('  LEAK in courtyard wall near (%.0f,%.0f)->(%.0f,%.0f)' % (a_ + b_))
say('Courtyard wall failures: %d' % pw_fail)
r_ = unreal.SystemLibrary.line_trace_single(world(), unreal.Vector(0, 0, 250), unreal.Vector(0, 0, 1200), CH, False, [],
                                            unreal.DrawDebugTrace.NONE, True)
plaza_ceil_ok = bool(r_[0]) if isinstance(r_, tuple) else (r_ is not None)
say('Courtyard ceiling present: %s' % plaza_ceil_ok)
'''
s = s[:a] + probes + s[a:]
swap("and ceil_fail == 0 and floor_fail == 0:", "and ceil_fail == 0 and floor_fail == 0 and pw_fail == 0 and plaza_ceil_ok:")
open(BASE + 'dcc_labyrinth_v12.py', 'w').write(s)
print('written', len(s))
