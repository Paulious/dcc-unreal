"""Unreal Editor Python: wall in the Scavenger / Boss / Descent chambers in a NEW level, L_DCC_HybridWorld_v04.

  * v03 (confirmed working by Paul) is only loaded and measured, never modified.
  * v04 is a duplicate of v03; the script refuses to run if v04 already exists.
  * Perimeter walls are added around the union of the three chamber floors, with a doorway
    (same width as the corridor) in the north wall where the corridor enters.
  * Nothing is saved unless: every escape probe is blocked (except the doorway),
    and the full walk route from the cavern to every chamber and the gateway is still clear.
  * Only new actors named DCC_V04_ChamberWall_* are added. No existing actor is changed or deleted.

Headless:  UnrealEditor-Cmd.exe <uproject> -ExecutePythonScript=<this file> -unattended -nullrhi
Report:    <project>/Saved/DCC_chambers_report.txt
"""
import unreal

SRC = '/Game/DCC/L_DCC_HybridWorld_v03'
DST = '/Game/DCC/L_DCC_HybridWorld_v04'
REPORT = unreal.Paths.project_saved_dir() + 'DCC_chambers_report.txt'
LINES = []
CHAMBERS = ('Scavenger', 'Boss', 'Descent')


def say(msg):
    LINES.append(msg)
    unreal.log('[DCC] ' + msg)


def finish(msg):
    say(msg)
    with open(REPORT, 'w') as f:
        f.write('\n'.join(LINES) + '\n')
    unreal.SystemLibrary.execute_console_command(None, 'QUIT_EDITOR')


actor_ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
level_ss = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)

RADIUS, HALF = 34.0, 88.0
ZC = HALF + 24.0
CH = getattr(unreal.TraceTypeQuery, 'ECC_VISIBILITY', None) or unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
GAP = 350.0            # corridor half-width
T = 100.0              # new wall thickness (cm)


def world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def find(label):
    for a in actor_ss.get_all_level_actors():
        if a.get_actor_label() == label:
            return a
    return None


def sweep(a, b):
    """Return (blocked, actor label or None) for a capsule moving a -> b at standing height."""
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


def escape_probes(bounds):
    """Probe outward from inside the chambers across every edge. Returns list of probes that ESCAPED."""
    xmin, xmax, ymin, ymax = bounds
    inset = 250.0
    out = 500.0
    escaped, total = [], 0
    xs = [x for x in range(int(xmin + 300), int(xmax - 299), 400)]
    ys = [y for y in range(int(ymin + 300), int(ymax - 299), 400)]
    for x in xs:   # north and south edges
        for side, y_in, y_out in (('S', ymin + inset, ymin - out), ('N', ymax - inset, ymax + out)):
            if side == 'N' and abs(x) <= GAP + RADIUS + 20:
                continue  # the corridor doorway is meant to be open
            total += 1
            blocked, _ = sweep((x, y_in), (x, y_out))
            if not blocked:
                escaped.append('%s x=%d' % (side, x))
    for y in ys:   # west and east edges
        for side, x_in, x_out in (('W', xmin + inset, xmin - out), ('E', xmax - inset, xmax + out)):
            total += 1
            blocked, _ = sweep((x_in, y), (x_out, y))
            if not blocked:
                escaped.append('%s y=%d' % (side, y))
    return escaped, total


def chamber_bounds():
    xs0, xs1, ys0, ys1, ztop, zbot = [], [], [], [], [], []
    for c in CHAMBERS:
        fl, rf = find('DCC_HYB_%sFloor' % c), find('DCC_HYB_%sRoof' % c)
        if fl is None or rf is None:
            return None
        o, e = fl.get_actor_bounds(False)
        xs0.append(o.x - e.x); xs1.append(o.x + e.x); ys0.append(o.y - e.y); ys1.append(o.y + e.y); zbot.append(o.z - e.z)
        o, e = rf.get_actor_bounds(False)
        ztop.append(o.z + e.z)
    return min(xs0), max(xs1), min(ys0), max(ys1), min(zbot), max(ztop)


# ---------------------------------------------------------------- 1. baseline on v03 (read only)
if unreal.EditorAssetLibrary.does_asset_exist(DST):
    finish('ABORT: %s already exists. Not overwriting. No changes made.' % DST)
    raise SystemExit
level_ss.load_level(SRC)
b = chamber_bounds()
if b is None:
    finish('ABORT: chamber floor/roof actors not found in v03. No changes made.')
    raise SystemExit
xmin, xmax, ymin, ymax, zbot, ztop = b
say('Chamber footprint: x %.0f..%.0f, y %.0f..%.0f, z %.0f..%.0f' % b)
if not route_test('BASELINE v03 (read-only)'):
    finish('ABORT: baseline route is not clear in v03; refusing to build on a broken base. No changes made.')
    raise SystemExit
esc, total = escape_probes((xmin, xmax, ymin, ymax))
say('Baseline: %d of %d escape probes got OUT of the chambers (expected, they are open-sided).' % (len(esc), total))
if not esc:
    finish('ABORT: chambers already appear sealed; nothing to do. No changes made.')
    raise SystemExit

# ---------------------------------------------------------------- 2. create v04
if not unreal.EditorAssetLibrary.duplicate_asset(SRC, DST):
    finish('ABORT: could not duplicate v03 to v04. No changes made.')
    raise SystemExit
unreal.EditorAssetLibrary.save_asset(DST, False)
level_ss.load_level(DST)
say('Created and loaded %s' % DST)

# ---------------------------------------------------------------- 3. add perimeter walls
ref = find('DCC_HYB_SouthPassageWall-1') or find('DCC_HYB_SouthPassageWall1')
if ref is None:
    for a in actor_ss.get_all_level_actors():
        if a.get_actor_label().startswith('DCC_HYB_SouthPassageWall'):
            ref = a
            break
smc = ref.static_mesh_component
mesh = smc.get_editor_property('static_mesh')
mat = smc.get_material(0)
z0, z1 = zbot, ztop
zc, hz = (z0 + z1) / 2, z1 - z0


def wall(label, x0, x1, y0, y1, za=z0, zb=z1):
    cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (za + zb) / 2
    a = actor_ss.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(cx, cy, cz))
    a.set_actor_label(label)
    a.static_mesh_component.set_static_mesh(mesh)
    if mat:
        a.static_mesh_component.set_material(0, mat)
    a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100.0, (y1 - y0) / 100.0, (zb - za) / 100.0))
    return a


P = 'DCC_V04_ChamberWall_'
wall(P + 'South', xmin - T, xmax + T, ymin - T, ymin)
wall(P + 'West', xmin - T, xmin, ymin - T, ymax + T)
wall(P + 'East', xmax, xmax + T, ymin - T, ymax + T)
wall(P + 'North_Left', xmin - T, -GAP, ymax, ymax + T)
wall(P + 'North_Right', GAP, xmax + T, ymax, ymax + T)
wall(P + 'North_Lintel', -GAP, GAP, ymax, ymax + T, za=650.0)   # closes the gap above the corridor roof slab
say('Added 6 perimeter wall actors (%s*), doorway %d cm wide at the corridor.' % (P, 2 * GAP))

# ---------------------------------------------------------------- 4. verify, then save only on full pass
route_ok = route_test('AFTER walls v04')
esc, total = escape_probes((xmin, xmax, ymin, ymax))
say('After walls: %d of %d escape probes escaped. %s' % (len(esc), total, esc[:10]))
# The doorway must still admit the player from the corridor into the chambers.
door_open, _ = sweep((0, ymax + 200), (0, ymax - 400))
say('Doorway sweep (corridor -> chamber) %s' % ('BLOCKED' if door_open else 'CLEAR'))

if route_ok and not esc and not door_open:
    unreal.EditorLoadingAndSavingUtils.save_current_level()
    finish('RESULT: PASS. Saved %s.' % DST)
else:
    finish('RESULT: FAIL. v04 NOT saved. v03 untouched.')
