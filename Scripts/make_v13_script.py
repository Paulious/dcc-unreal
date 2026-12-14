"""Derives dcc_labyrinth_v13.py from dcc_labyrinth_v12.py (v12 stays as it was)."""
BASE = r'D:\Projects\DCC-Unreal\DCC_Unreal_poc\Scripts\\'
s = open(BASE + 'dcc_labyrinth_v12.py').read()


def swap(old, new, count=1):
    global s
    assert s.count(old) >= 1, 'anchor missing: ' + old[:70]
    s = s.replace(old, new) if count == 0 else s.replace(old, new, count)


swap("DST = '/Game/DCC/L_DCC_HybridWorld_v12'", "DST = '/Game/DCC/L_DCC_HybridWorld_v13'")
swap("'DCC_v12_report.txt'", "'DCC_v13_report.txt'")
swap('v12 NOT saved', 'v13 NOT saved')

# SM_Ground is a flat plane AT its pivot (verified from its vertices), so the walkable surface is the actor's z.
swap("-20.0 + 0.3 * ((c + r) % 2)", "0.0 - 0.3 * ((c + r) % 2)")
swap("H + 20.0 - 0.3 * ((c + r) % 2)", "H + 0.3 * ((c + r) % 2)")
swap("-20.0 + 0.3 * ((i + j) % 2)", "0.0 - 0.3 * ((i + j) % 2)")
swap("H + 20.0 - 0.3 * ((i + j) % 2)", "H + 0.3 * ((i + j) % 2)")
swap("unreal.Vector(cx(c), cy(r), 4.0))\n    g.set_actor_label", "unreal.Vector(cx(c), cy(r), 2.2))\n    g.set_actor_label")

# plaque material: stone-and-wood instead of the engine's checker
swap("    p.set_actor_label(label)\n    p.set_editor_property('title', title)",
     "    p.set_actor_label(label)\n    _pm = unreal.load_asset('/Game/Dungeon/Meshes/Props/SM_Wooden_Beam').get_material(0)\n"
     "    if _pm:\n        p.get_component_by_class(unreal.StaticMeshComponent).set_material(0, _pm)\n    p.set_editor_property('title', title)")

a = s.index("def prop(nm, x, y, yaw, label, z_centre=None, wall=None):")
b = s.index("say('Dressing: %s' % ', '.join")
dress = r'''def prop(nm, x, y, yaw, label, z_centre=None, wall=None, zbase=0.0, lay=False):
    """Place a pack prop. Rests on the floor (or on zbase), or is mounted on a wall face at height z_centre."""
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
    if lay and e.z > 1.4 * max(e.x, e.y):
        a.set_actor_rotation(unreal.Rotator(0.0, 90.0, yaw), False)
        o, e = a.get_actor_bounds(False)
    if max(e.x, e.y, e.z) * 2 > 420 or max(e.x, e.y, e.z) * 2 < 3:
        actor_ss.destroy_actor(a)
        skipped += 1
        return None
    loc = a.get_actor_location()
    if z_centre is None:
        a.set_actor_location(unreal.Vector(loc.x, loc.y, loc.z + (zbase - (o.z - e.z))), False, False)
    else:
        a.set_actor_location(unreal.Vector(loc.x, loc.y, loc.z + (z_centre - o.z)), False, False)
        if wall:
            nx, ny = wall
            o, e = a.get_actor_bounds(False)
            near = (o.x - nx * e.x) if nx else (o.y - ny * e.y)
            face = x if nx else y
            loc = a.get_actor_location()
            d = (face - near) * (nx if nx else ny)
            a.set_actor_location(unreal.Vector(loc.x + nx * d, loc.y + ny * d, loc.z), False, False)
    created.append(a)
    return a


def names(pats, excl=()):
    return [n for n in ASSETS if any(p in n.lower() for p in pats) and not any(x in n.lower() for x in excl)]


def pat_pick(pats, excl=()):
    ns = names(pats, excl)
    if not ns:
        missing.add('/'.join(pats))
        return None
    return random.choice(ns)


def add_flame_if_pit(a, nm, label):
    if 'charcoal' in nm.lower() and FIRE:
        o, e = a.get_actor_bounds(False)
        f = actor_ss.spawn_actor_from_class(FIRE, unreal.Vector(o.x, o.y, o.z + e.z * 0.6))
        f.set_actor_label(label + '_Flame')
        f.set_actor_scale3d(unreal.Vector(2.0, 2.0, 2.0))
        created.append(f)
        light(label + '_Light', o.x, o.y, o.z + e.z + 60.0, (255, 130, 50), 650.0, 900.0)


USED = set()
CNT = [0]
FOODS = ['beef', 'bread', 'cheese', 'egg', 'bottle', 'cup_', 'pitcher', 'mug', 'plate', 'bowl', 'cutlery', 'spoon', 'pouch']
WEAPONS = ['medieval_weapons_']
WEXCL = ('rack', 'stone')


def lab(nm):
    CNT[0] += 1
    return 'DCC_V13_Prop_%03d_%s' % (CNT[0], nm)


def note(reg, a):
    if a:
        dressed[reg] = dressed.get(reg, 0) + 1
    return a


def pick_cell(reg):
    cells = [c for c, r_ in CELLS.items() if r_ == reg and not (reg == 'shrine' and c in PLATES)]
    good = [c for c in cells if c not in DOORCELLS] or cells
    cand = [c for c in good if c not in USED] or good
    c = random.choice(cand)
    USED.add(c)
    return c


def spot(c, r=170.0, tries=6):
    for _ in range(tries):
        x, y = cx(c[0]) + random.uniform(-r, r), cy(c[1]) + random.uniform(-r, r)
        if all(abs(x - q[0]) > 130 or abs(y - q[1]) > 130 for q in pillars):
            return x, y
    return x, y


def op_floor(reg, pats, n, excl=(), lay=False):
    for _ in range(n):
        nm = pat_pick(pats, excl)
        if nm:
            c = pick_cell(reg) if random.random() < 0.5 else random.choice([k for k, r_ in CELLS.items() if r_ == reg and not (reg == 'shrine' and k in PLATES)])
            x, y = spot(c)
            a = note(reg, prop(nm, x, y, random.uniform(0, 360), lab(nm), lay=lay))
            if a:
                add_flame_if_pit(a, nm, lab(nm))


def op_wall(reg, pats, n, excl=(), mount=False, lay=False):
    for _ in range(n):
        nm = pat_pick(pats, excl)
        if not nm or not SLOTS.get(reg):
            continue
        ax, line, mid, nrm = random.choice(SLOTS[reg])
        lat = random.uniform(-170, 170)
        d = T / 2 + (0.0 if mount else 60.0)
        x, y = (mid + lat, line + nrm[1] * d) if ax == 'x' else (line + nrm[0] * d, mid + lat)
        if mount:
            a = prop(nm, x, y, YAWN[nrm], lab(nm), z_centre=random.uniform(150, 200), wall=nrm)
        else:
            a = prop(nm, x, y, YAWN[nrm], lab(nm), lay=lay)
        if a:
            note(reg, a)
            add_flame_if_pit(a, nm, lab(nm))


def op_bones(reg):
    """A fallen crawler or goblin kill: a heap of bones with strewn limbs, a dropped weapon and a pouch."""
    c = pick_cell(reg)
    x, y = spot(c, 120)
    note(reg, prop(pat_pick(['skeleton_pile']) or '', x, y, random.uniform(0, 360), lab('pile'))) if names(['skeleton_pile']) else None
    for pats in (['skeleton_arm'], ['skeleton_leg'], ['skeleton_pelvis', 'skull_0'], ['skeleton_leg', 'skeleton_arm']):
        nm = pat_pick(pats)
        if nm:
            note(reg, prop(nm, x + random.uniform(-110, 110), y + random.uniform(-110, 110), random.uniform(0, 360), lab(nm), lay=True))
    nm = pat_pick(WEAPONS, WEXCL)
    if nm:
        note(reg, prop(nm, x + random.uniform(-90, 90), y + random.uniform(-90, 90), random.uniform(0, 360), lab(nm), lay=True))
    nm = pat_pick(['pouch'])
    if nm and random.random() < 0.7:
        note(reg, prop(nm, x + random.uniform(-80, 80), y + random.uniform(-80, 80), random.uniform(0, 360), lab(nm)))


def op_spill(reg, n=6):
    """Scattered scraps: food, bottles, cups, a broken egg."""
    c = pick_cell(reg)
    x, y = spot(c, 130)
    for _ in range(n):
        nm = pat_pick(FOODS)
        if nm:
            note(reg, prop(nm, x + random.uniform(-100, 100), y + random.uniform(-100, 100), random.uniform(0, 360), lab(nm), lay=('bottle' in nm)))


def op_wpile(reg, n=4):
    c = pick_cell(reg)
    x, y = spot(c, 120)
    for _ in range(n):
        nm = pat_pick(WEAPONS, WEXCL)
        if nm:
            note(reg, prop(nm, x + random.uniform(-70, 70), y + random.uniform(-70, 70), random.uniform(0, 360), lab(nm), lay=True))


def op_table(reg, chairs=True):
    """A laid table: plates, food and drink on top, a bench or chair beside it."""
    c = pick_cell(reg)
    x, y = spot(c, 90)
    yaw = random.choice([0.0, 90.0])
    t = prop(pat_pick(['sm_table']) or '', x, y, yaw, lab('table')) if names(['sm_table']) else None
    if not t:
        return
    note(reg, t)
    o, e = t.get_actor_bounds(False)
    top = o.z + e.z
    for _ in range(random.randint(5, 8)):
        nm = pat_pick(FOODS + ['candles_holder'])
        if nm:
            note(reg, prop(nm, o.x + random.uniform(-0.35, 0.35) * e.x, o.y + random.uniform(-0.35, 0.35) * e.y,
                           random.uniform(0, 360), lab(nm), zbase=top))
    if chairs:
        nm = pat_pick(['scribe_chair', 'sm_bench'])
        if nm:
            note(reg, prop(nm, o.x + (e.x + 70 if yaw == 0.0 else 0), o.y + (0 if yaw == 0.0 else e.y + 70), yaw + 90.0, lab(nm)))


def op_camp(reg):
    """An abandoned crawler camp: a charcoal pit, bedroll, bench, mugs, scraps and a dropped pouch."""
    c = pick_cell(reg)
    x, y = cx(c[0]), cy(c[1])
    pit = pat_pick(['charcoal'])
    if pit:
        a = note(reg, prop(pit, x, y, 0.0, lab(pit)))
        if a:
            add_flame_if_pit(a, pit, lab(pit))
    for pats, r_ in ((['dungeon_bed'], 190), (['sm_bench', 'dungeon_bench'], 150), (['pouch'], 110), (['mug', 'cup_'], 100),
                     (['bowl', 'plate'], 100), (['bread', 'cheese', 'beef'], 90), (['bottle'], 100)):
        nm = pat_pick(pats)
        if nm:
            ang = random.uniform(0, 6.283)
            note(reg, prop(nm, x + r_ * __import__('math').cos(ang), y + r_ * __import__('math').sin(ang), random.uniform(0, 360), lab(nm), lay=('bottle' in nm)))


# per-room scenes, in the spirit of the book: abandoned crawler camps, goblin scrap heaps, spilled loot, fallen bodies
ROOMS = {
    'hall': [('camp',), ('wall', ['dungeon_bench'], 2), ('wall', ['charcoal'], 2), ('spill', 3), ('wall', ['candles_holder'], 3, ()),
             ('bones',)],
    'corrA': [('bones',), ('spill', 3), ('mount', ['torture_devices_chains', 'shackles', 'chain_holder'], 3), ('floor', ['candle_'], 4),
              ('floor', ['pouch', 'bottle'], 3)],
    'corrS1': [('spill', 3), ('floor', ['skull_0', 'skeleton_arm'], 2)], 'corrW': [('bones',), ('spill', 3), ('floor', ['bottle'], 2)],
    'corrE': [('bones',), ('spill', 3), ('floor', ['candle_'], 2)],
    'corrC': [('bones',), ('spill', 4), ('mount', ['torture_devices_chains', 'shackles'], 3), ('floor', ['pouch'], 2)],
    'corrBW': [('spill', 3), ('floor', ['bottle', 'mug'], 2)], 'corrBE': [('spill', 3), ('floor', ['bottle', 'mug'], 2)],
    'safeCorr': [('floor', ['candle_'], 5), ('wall', ['candles_holder'], 2)],
    'scav': [('camp',), ('camp',), ('table',), ('spill', 6), ('spill', 6), ('bones',), ('bones',), ('wpile', 4), ('wall', ['dungeon_chest'], 3),
             ('wall', ['dungeon_bench'], 2), ('floor', ['bottle', 'pitcher', 'jug'], 6), ('mount', ['shackles', 'torture_devices_chains'], 3),
             ('floor', ['pouch'], 4), ('floor', ['bread', 'cheese', 'beef'], 5), ('floor', ['candle_'], 5)],
    'shrine': [('wall', ['charcoal'], 4), ('floor', ['candle_'], 12), ('wall', ['candles_holder'], 4), ('bones',), ('floor', ['pouch'], 2),
               ('mount', ['shackles', 'chain_holder'], 2), ('floor', ['bowl', 'cup_', 'pitcher'], 4)],
    'safe': [('wall', ['dungeon_bed'], 3), ('wall', ['dungeon_bench'], 1), ('wall', ['dungeon_chest'], 1), ('table', False),
             ('wall', ['candles_holder'], 3), ('floor', ['candle_'], 8), ('spill', 5), ('floor', ['pouch', 'cup_'], 3)],
    'boss': [('bones',), ('bones',), ('bones',), ('bones',), ('wpile', 5), ('wpile', 4), ('table',), ('spill', 6), ('spill', 6),
             ('wall', ['torture_devices_breaking', 'judas', 'cage', 'iron_belt'], 3), ('mount', ['torture_devices_chains', 'shackles'], 6),
             ('wall', ['charcoal'], 2), ('floor', ['bottle', 'pitcher', 'mug'], 5)],
    'barracks': [('wall', ['dungeon_bed'], 6), ('table',), ('table',), ('wall', ['dungeon_bench'], 3), ('wpile', 4), ('wpile', 3),
                 ('spill', 6), ('spill', 5), ('camp',), ('wall', ['rack'], 2), ('wall', ['dungeon_chest'], 2), ('floor', ['mug', 'bottle'], 6),
                 ('mount', ['shackles'], 2)],
    'armoury': [('wall', ['rack'], 4), ('wpile', 6), ('wpile', 5), ('wall', ['dungeon_chest'], 3), ('floor', ['dungeon_beam', 'wooden_beam'], 3),
                ('wall', ['cage'], 1), ('bones',), ('floor', ['pouch'], 3), ('wall', ['weapons_'], 0, WEXCL)],
    'vault': [('wall', ['dungeon_chest'], 5), ('wall', ['cage'], 2), ('bones',), ('bones',), ('spill', 4), ('wpile', 3), ('floor', ['key_'], 3),
              ('floor', ['pouch'], 6), ('floor', ['candle_'], 6), ('wall', ['candles_holder'], 3)],
    'descent': [('bones',), ('bones',), ('bones',), ('camp',), ('wpile', 4), ('wpile', 3), ('spill', 5),
                ('mount', ['torture_devices_chains', 'chain_holder'], 5), ('wall', ['judas', 'breaking_wheel', 'cage'], 2),
                ('floor', ['pouch', 'bottle'], 4)],
}
for reg, ops in ROOMS.items():
    for op in ops:
        k = op[0]
        if k == 'camp':
            op_camp(reg)
        elif k == 'bones':
            op_bones(reg)
        elif k == 'spill':
            op_spill(reg, op[1])
        elif k == 'wpile':
            op_wpile(reg, op[1])
        elif k == 'table':
            op_table(reg, op[1] if len(op) > 1 else True)
        elif k == 'floor':
            op_floor(reg, op[1], op[2], lay=any(p in ('bottle',) for p in op[1]))
        elif k == 'wall':
            op_wall(reg, op[1], op[2], op[3] if len(op) > 3 else ())
        elif k == 'mount':
            op_wall(reg, op[1], op[2], mount=True)
'''
s = s[:a] + dress + s[b:]
# the old THEMES loop is gone; keep dressing summary lines that follow
open(BASE + 'dcc_labyrinth_v13.py', 'w').write(s)
print('written', len(s))
