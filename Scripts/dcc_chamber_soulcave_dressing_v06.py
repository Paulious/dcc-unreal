"""Unreal Editor Python: Soul: Cave visual dressing for the three chambers, in a NEW level, L_DCC_HybridWorld_v06.

  * v05 (confirmed working) is only loaded and measured; never modified.
  * v06 = duplicate of v05. Refuses to run if v06 exists.
  * Adds VISUAL-ONLY actors (NoCollision) named DCC_V06_Vis_*: stone wall panels on the inner faces of the
    chamber perimeter walls and dividers, Warble ground tiles for the floor, cave-rock ceiling tiles.
    The tested grey blockout cubes and their collision are left exactly as they are.
  * Saved only if every route leg is still CLEAR and every new actor has collision disabled.
Report: <project>/Saved/DCC_dressing_report.txt
"""
import math
import unreal

SRC = '/Game/DCC/L_DCC_HybridWorld_v05'
DST = '/Game/DCC/L_DCC_HybridWorld_v06'
REPORT = unreal.Paths.project_saved_dir() + 'DCC_dressing_report.txt'
LINES = []
MESH_ROOT = '/Game/SoulCave/Environment/Meshes/'
WALL_MESH = MESH_ROOT + 'Building_Slum/SM_Slums_Wall_02k'
FLOOR_MESH = MESH_ROOT + 'Nature/SM_Ground_Plane_Warble'
CEIL_MESH = MESH_ROOT + 'Rocks/SM_Cave_Rock_Ceiling'
EPS = 2.0            # panels sit 2 cm inside the cube faces to avoid z-fighting
Z_TOP = 750.0
DOOR_HALF_W, DOOR_H = 250.0, 400.0


def say(m):
    LINES.append(m)
    unreal.log('[DCC] ' + m)


def finish(m):
    say(m)
    with open(REPORT, 'w') as f:
        f.write('\n'.join(LINES) + '\n')
    unreal.SystemLibrary.execute_console_command(None, 'QUIT_EDITOR')


actor_ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
level_ss = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
RADIUS, HALF = 34.0, 88.0
ZC = HALF + 24.0
CH = getattr(unreal.TraceTypeQuery, 'ECC_VISIBILITY', None) or unreal.TraceTypeQuery.TRACE_TYPE_QUERY1


def world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def find(label):
    for a in actor_ss.get_all_level_actors():
        if a.get_actor_label() == label:
            return a
    return None


def sweep(a, b):
    r = unreal.SystemLibrary.capsule_trace_single(
        world(), unreal.Vector(a[0], a[1], ZC), unreal.Vector(b[0], b[1], ZC),
        RADIUS, HALF, CH, False, [], unreal.DrawDebugTrace.NONE, True)
    if isinstance(r, tuple):
        blocked, hit = bool(r[0]), r[1]
    else:
        hit = r
        blocked = hit is not None and bool(hit.to_tuple()[0])
    who = None
    if blocked and hit is not None:
        try:
            act = hit.to_tuple()[9]
            who = act.get_actor_label() if act else '?'
        except Exception:
            who = '?'
    return blocked, who


def ground(x, y):
    r = unreal.SystemLibrary.line_trace_single(
        world(), unreal.Vector(x, y, 150), unreal.Vector(x, y, -120), CH, False, [],
        unreal.DrawDebugTrace.NONE, True)
    return bool(r[0]) if isinstance(r, tuple) else (r is not None and bool(r.to_tuple()[0]))


ROUTE = [
    ('Cavern plaza -> south wall line', (0, 0), (0, -3300)),
    ('Through south wall into corridor', (0, -3300), (0, -3800)),
    ('Southern corridor', (0, -3800), (0, -6500)),
    ('Corridor -> Scavenger chamber', (0, -6500), (0, -7100)),
    ('Scavenger -> Boss chamber', (0, -7100), (-2400, -7100)),
    ('Scavenger -> Descent chamber', (0, -7100), (2400, -7100)),
    ('Descent chamber -> gateway', (2400, -7100), (2500, -7100)),
    ('Through descent gateway', (2500, -7100), (2500, -7900)),
]


def route_test(title):
    say('--- route test: %s ---' % title)
    ok_all = True
    for name, a, b in ROUTE:
        blocked, who = sweep(a, b)
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = int(max(abs(dx), abs(dy)) // 100) + 1
        gaps = sum(1 for i in range(n + 1) if not ground(a[0] + dx * i / n, a[1] + dy * i / n))
        ok = (not blocked) and gaps == 0
        ok_all &= ok
        say('%-38s %s%s%s' % (name, 'CLEAR' if ok else 'FAIL', (' blocked by %s' % who) if blocked else '',
                              (' ground gaps: %d' % gaps) if gaps else ''))
    return ok_all


if unreal.EditorAssetLibrary.does_asset_exist(DST):
    finish('ABORT: %s already exists. Not overwriting. No changes made.' % DST)
    raise SystemExit
meshes = {}
for key, path in (('wall', WALL_MESH), ('floor', FLOOR_MESH), ('ceil', CEIL_MESH)):
    m = unreal.load_asset(path)
    if not isinstance(m, unreal.StaticMesh):
        finish('ABORT: mesh not found: %s. No changes made.' % path)
        raise SystemExit
    meshes[key] = m

level_ss.load_level(SRC)
if find('DCC_V05_Divider_West_North') is None:
    finish('ABORT: v05 divider actors not found. No changes made.')
    raise SystemExit
fl = [find('DCC_HYB_%sFloor' % c).get_actor_bounds(False) for c in ('Scavenger', 'Boss', 'Descent')]
xmin = min(o.x - e.x for o, e in fl); xmax = max(o.x + e.x for o, e in fl)
ymin = min(o.y - e.y for o, e in fl); ymax = max(o.y + e.y for o, e in fl)
ymid = (ymin + ymax) / 2
so, se = find('DCC_HYB_ScavengerFloor').get_actor_bounds(False)
DIV_X = [so.x - se.x, so.x + se.x]
say('Chamber footprint x %.0f..%.0f y %.0f..%.0f; dividers at %s' % (xmin, xmax, ymin, ymax, DIV_X))
if not route_test('BASELINE v05 (read-only)'):
    finish('ABORT: baseline route not clear. No changes made.')
    raise SystemExit

if not unreal.EditorAssetLibrary.duplicate_asset(SRC, DST):
    finish('ABORT: could not duplicate v05 to v06. No changes made.')
    raise SystemExit
unreal.EditorAssetLibrary.save_asset(DST, False)
level_ss.load_level(DST)
say('Created and loaded %s' % DST)

created = []


def put(label, key, center, yaw, scale):
    """Spawn a visual-only mesh so that its BOUNDING-BOX CENTRE sits at `center` (cm)."""
    m = meshes[key]
    b = m.get_bounds()
    o = b.origin
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    ox, oy, oz = o.x * scale[0], o.y * scale[1], o.z * scale[2]
    loc = unreal.Vector(center[0] - (cy * ox - sy * oy), center[1] - (sy * ox + cy * oy), center[2] - oz)
    a = actor_ss.spawn_actor_from_class(unreal.StaticMeshActor, loc, unreal.Rotator(0, 0, yaw))
    a.set_actor_label(label)
    c = a.static_mesh_component
    c.set_static_mesh(m)
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    c.set_collision_profile_name('NoCollision')
    a.set_actor_scale3d(unreal.Vector(*scale))
    created.append(a)
    return a


WB = meshes['wall'].get_bounds().box_extent * 2   # 20 x 300 x 300
PW = WB.x * 2.5                                    # panel thickness after scale
TH = 2.5


def wall_run(prefix, axis, fixed, a0, a1, inward, zlo=0.0, zhi=Z_TOP):
    """Panels along `axis` ('x' or 'y') from a0..a1 at coordinate `fixed`; `inward` = +1/-1 normal toward the room."""
    length = a1 - a0
    n = max(1, int(round(length / 750.0)))
    w = length / n
    zc, hz = (zlo + zhi) / 2, zhi - zlo
    for i in range(n):
        c = a0 + w * (i + 0.5)
        sc = (TH, w / WB.y, hz / WB.z)
        off = inward * (PW / 2 + EPS)
        if axis == 'x':   # run along X: panel thin axis is Y -> yaw 90
            put('%s_%02d' % (prefix, i), 'wall', (c, fixed + off, zc), 90.0, sc)
        else:
            put('%s_%02d' % (prefix, i), 'wall', (fixed + off, c, zc), 0.0, sc)


V = 'DCC_V06_Vis_'
# Perimeter (inner faces are the floor edges); north wall has the 700 cm corridor doorway.
wall_run(V + 'WallS', 'x', ymin, xmin, xmax, +1)
wall_run(V + 'WallW', 'y', xmin, ymin, ymax, +1)
wall_run(V + 'WallE', 'y', xmax, ymin, ymax, -1)
wall_run(V + 'WallNL', 'x', ymax, xmin, -350.0, -1)
wall_run(V + 'WallNR', 'x', ymax, 350.0, xmax, -1)
# Dividers: both faces; door gap in the middle; lintel panel above each doorway.
for tag, x0 in zip(('DivW', 'DivE'), DIV_X):
    for side, sgn in (('a', -1), ('b', +1)):
        face = x0 + sgn * 50.0
        wall_run('%s%s_%sN' % (V, tag, side), 'y', face, ymid + DOOR_HALF_W, ymax, sgn)
        wall_run('%s%s_%sS' % (V, tag, side), 'y', face, ymin, ymid - DOOR_HALF_W, sgn)
        wall_run('%s%s_%sL' % (V, tag, side), 'y', face, ymid - DOOR_HALF_W, ymid + DOOR_HALF_W, sgn,
                 zlo=DOOR_H, zhi=Z_TOP)
# Floor: Warble ground tiles, top surface 2 cm above the blockout floor.
FB = meshes['floor'].get_bounds().box_extent * 2
nx, ny = int(round((xmax - xmin) / 1000.0)), int(round((ymax - ymin) / 1000.0))
tw, th = (xmax - xmin) / nx, (ymax - ymin) / ny
for i in range(nx):
    for j in range(ny):
        put('%sFloor_%02d_%02d' % (V, i, j), 'floor',
            (xmin + tw * (i + 0.5), ymin + th * (j + 0.5), 2.0 - FB.z / 2),
            90.0 * ((i + j) % 4), (tw / FB.x, th / FB.y, 1.0) if (i + j) % 2 == 0 else (th / FB.y, tw / FB.x, 1.0))
# Ceiling: overlapping cave-rock tiles with their lower edge at z=560.
CB = meshes['ceil'].get_bounds().box_extent * 2
cx_n, cy_n = int(round((xmax - xmin) / 950.0)), int(round((ymax - ymin) / 500.0))
cw, ch_ = (xmax - xmin) / cx_n, (ymax - ymin) / cy_n
for i in range(cx_n):
    for j in range(cy_n):
        sx, sy = 1.15 * cw / CB.x, 1.15 * ch_ / CB.y
        put('%sCeil_%02d_%02d' % (V, i, j), 'ceil',
            (xmin + cw * (i + 0.5), ymin + ch_ * (j + 0.5), 560.0 + CB.z / 2), 0.0, (sx, sy, 1.0))
say('Added %d visual-only actors (%s*).' % (len(created), V))

bad = [a.get_actor_label() for a in created
       if a.static_mesh_component.get_collision_enabled() != unreal.CollisionEnabled.NO_COLLISION]
route_ok = route_test('AFTER dressing v06')
say('Actors with collision still enabled: %d %s' % (len(bad), bad[:5]))
if route_ok and not bad:
    unreal.EditorLoadingAndSavingUtils.save_current_level()
    finish('RESULT: PASS. Saved %s (%d visual actors).' % (DST, len(created)))
else:
    finish('RESULT: FAIL. v06 NOT saved. v05 untouched.')
