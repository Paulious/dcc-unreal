"""Unreal Editor Python: add dividing walls with doorways between the Boss / Scavenger / Descent chambers
in a NEW level, L_DCC_HybridWorld_v05.

  * v04 (perimeter walls) is only loaded and measured; never modified.
  * v05 is a duplicate of v04; refuses to run if v05 already exists.
  * Dividers sit on the Scavenger chamber's west and east edges. Each has a 500 cm wide, 400 cm high doorway
    centred on the chamber midline. Only new actors named DCC_V05_Divider_* are added.
  * Saved only if: all route legs are CLEAR, every probe through a divider away from its doorway is BLOCKED,
    and both doorways are passable in both directions.
Report: <project>/Saved/DCC_dividers_report.txt
"""
import unreal

SRC = '/Game/DCC/L_DCC_HybridWorld_v04'
DST = '/Game/DCC/L_DCC_HybridWorld_v05'
REPORT = unreal.Paths.project_saved_dir() + 'DCC_dividers_report.txt'
LINES = []
DOOR_HALF_W = 250.0   # doorway half-width (500 cm wide)
DOOR_H = 400.0        # doorway height
T = 100.0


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


def divider_probes(xs, ymin, ymax, ymid):
    """Cross each divider at many y values. Returns (leaks, probes) for non-door y; and door failures."""
    leaks, total = [], 0
    ys = list(range(int(ymin + 300), int(ymax - 299), 400))
    for x in xs:
        for y in ys:
            if abs(y - ymid) <= DOOR_HALF_W + RADIUS + 20:
                continue
            for d in (-1, 1):
                total += 1
                blocked, _ = sweep((x - d * 400, y), (x + d * 400, y))
                if not blocked:
                    leaks.append('x=%d y=%d' % (x, y))
    door_fail = []
    for x in xs:
        for d in (-1, 1):
            blocked, who = sweep((x - d * 400, ymid), (x + d * 400, ymid))
            if blocked:
                door_fail.append('door x=%d dir=%d by %s' % (x, d, who))
    return leaks, total, door_fail


if unreal.EditorAssetLibrary.does_asset_exist(DST):
    finish('ABORT: %s already exists. Not overwriting. No changes made.' % DST)
    raise SystemExit
level_ss.load_level(SRC)
scav, boss, desc = find('DCC_HYB_ScavengerFloor'), find('DCC_HYB_BossFloor'), find('DCC_HYB_DescentFloor')
if not (scav and boss and desc) or find('DCC_V04_ChamberWall_South') is None:
    finish('ABORT: expected v04 chamber actors not found. No changes made.')
    raise SystemExit
o, e = scav.get_actor_bounds(False)
XS = [o.x - e.x, o.x + e.x]               # divider x positions: -1900, +1900
ymin = min(find('DCC_HYB_%sFloor' % c).get_actor_bounds(False)[0].y - find('DCC_HYB_%sFloor' % c).get_actor_bounds(False)[1].y for c in ('Scavenger', 'Boss', 'Descent'))
ymax = max(find('DCC_HYB_%sFloor' % c).get_actor_bounds(False)[0].y + find('DCC_HYB_%sFloor' % c).get_actor_bounds(False)[1].y for c in ('Scavenger', 'Boss', 'Descent'))
ymid = (ymin + ymax) / 2
roof = find('DCC_HYB_ScavengerRoof').get_actor_bounds(False)
ztop = roof[0].z + roof[1].z
zbot = o.z - e.z
say('Dividers at x=%s, y range %.0f..%.0f, doorway centre y=%.0f, z %.0f..%.0f' % (XS, ymin, ymax, ymid, zbot, ztop))

if not route_test('BASELINE v04 (read-only)'):
    finish('ABORT: baseline route not clear in v04. No changes made.')
    raise SystemExit
leaks, total, door_fail = divider_probes(XS, ymin, ymax, ymid)
say('Baseline: %d of %d divider-crossing probes passed through (expected: no dividers yet).' % (len(leaks), total))
if not leaks:
    finish('ABORT: dividers already seem present. No changes made.')
    raise SystemExit

if not unreal.EditorAssetLibrary.duplicate_asset(SRC, DST):
    finish('ABORT: could not duplicate v04 to v05. No changes made.')
    raise SystemExit
unreal.EditorAssetLibrary.save_asset(DST, False)
level_ss.load_level(DST)
say('Created and loaded %s' % DST)

ref = find('DCC_V04_ChamberWall_South')
mesh = ref.static_mesh_component.get_editor_property('static_mesh')
mat = ref.static_mesh_component.get_material(0)


def piece(label, x0, x1, y0, y1, za, zb):
    a = actor_ss.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (za + zb) / 2))
    a.set_actor_label(label)
    a.static_mesh_component.set_static_mesh(mesh)
    if mat:
        a.static_mesh_component.set_material(0, mat)
    a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100.0, (y1 - y0) / 100.0, (zb - za) / 100.0))


names = {XS[0]: 'West', XS[1]: 'East'}
for x in XS:
    n = 'DCC_V05_Divider_' + names[x]
    piece(n + '_North', x - T / 2, x + T / 2, ymid + DOOR_HALF_W, ymax, zbot, ztop)
    piece(n + '_South', x - T / 2, x + T / 2, ymin, ymid - DOOR_HALF_W, zbot, ztop)
    piece(n + '_Lintel', x - T / 2, x + T / 2, ymid - DOOR_HALF_W, ymid + DOOR_HALF_W, DOOR_H, ztop)
say('Added 6 divider pieces (DCC_V05_Divider_*), doorways %d cm wide x %d cm high.' % (2 * DOOR_HALF_W, DOOR_H))

route_ok = route_test('AFTER dividers v05')
leaks, total, door_fail = divider_probes(XS, ymin, ymax, ymid)
say('After dividers: %d of %d wall probes leaked %s; doorway failures: %s' % (len(leaks), total, leaks[:8], door_fail))
if route_ok and not leaks and not door_fail:
    unreal.EditorLoadingAndSavingUtils.save_current_level()
    finish('RESULT: PASS. Saved %s.' % DST)
else:
    finish('RESULT: FAIL. v05 NOT saved. v04 untouched.')
