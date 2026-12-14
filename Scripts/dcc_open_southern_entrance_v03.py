"""Unreal Editor Python: open the southern labyrinth entrance in a NEW level, L_DCC_HybridWorld_v03.

Safe by design:
  * L_DCC_HybridWorld_v02 is only loaded and measured, never modified or saved.
  * v03 is created by duplicating v02; the script refuses to run if v03 already exists.
  * Nothing is changed unless the baseline walk test on v02 actually fails.
  * The original south wall is replaced by two wall segments plus a lintel over the tunnel.
  * Soul: Cave rocks are only MOVED sideways (never deleted) and only if they still block the route.
  * Existing actors (including the natural roof) and asset collision settings are not touched.

Run headless:
  UnrealEditor-Cmd.exe <project>.uproject -ExecutePythonScript=<this file> -unattended -nullrhi
or in the editor via Tools > Execute Python Script.
Report is written to <project>/Saved/DCC_south_entrance_report.txt
"""
import unreal

SRC = '/Game/DCC/L_DCC_HybridWorld_v02'
DST = '/Game/DCC/L_DCC_HybridWorld_v03'
WALL_LABEL = 'DCC_HYB_SouthWall'
REPORT = unreal.Paths.project_saved_dir() + 'DCC_south_entrance_report.txt'
LINES = []


def say(msg):
    LINES.append(msg)
    unreal.log('[DCC] ' + msg)


def flush_report():
    with open(REPORT, 'w') as f:
        f.write('\n'.join(LINES) + '\n')


def finish(code_msg):
    say(code_msg)
    flush_report()
    unreal.SystemLibrary.execute_console_command(None, 'QUIT_EDITOR')


actor_ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
level_ss = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)

# Player-sized capsule (ThirdPerson mannequin: r=34, half height=88). Floor top is Z=0.
RADIUS, HALF = 34.0, 88.0
ZC = HALF + 24.0  # capsule bottom 24 cm up: clears the 16 cm plaza/road slabs (character steps up 45 cm)
CH = getattr(unreal.TraceTypeQuery, 'ECC_VISIBILITY', None) or unreal.TraceTypeQuery.TRACE_TYPE_QUERY1  # Visibility channel

# Route legs as (name, (x0,y0), (x1,y1)). Cavern -> corridor -> Scavenger -> Boss / Descent -> gateway.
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


def trace_capsule(world, a, b):
    r = unreal.SystemLibrary.capsule_trace_single(
        world, unreal.Vector(a[0], a[1], ZC), unreal.Vector(b[0], b[1], ZC),
        RADIUS, HALF, CH, False, [], unreal.DrawDebugTrace.NONE, True)
    # Python binding returns (bool, HitResult) or a HitResult depending on version.
    if isinstance(r, tuple):
        blocked, hit = bool(r[0]), r[1]
    else:
        hit = r
        blocked = hit is not None and bool(hit.to_tuple()[0])
    who = None
    if blocked and hit is not None:
        try:
            act = hit.to_tuple()[9]  # hit actor
            who = act.get_actor_label() if act else '?'
            o, e = act.get_actor_bounds(False)
            who = '%s [bounds x %.0f..%.0f, y %.0f..%.0f, z %.0f..%.0f]' % (
                who, o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z)
        except Exception as ex:
            who = '? (%s)' % ex
    return blocked, who


def has_ground(world, x, y):
    r = unreal.SystemLibrary.line_trace_single(
        world, unreal.Vector(x, y, 150), unreal.Vector(x, y, -120), CH, False, [],
        unreal.DrawDebugTrace.NONE, True)
    if isinstance(r, tuple):
        return bool(r[0])
    return r is not None and bool(r.to_tuple()[0])


def walk_test(label):
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    say('--- walk test: %s ---' % label)
    first_block = None
    all_ok = True
    for name, a, b in ROUTE:
        blocked, who = trace_capsule(world, a, b)
        # Ground continuity every 100 cm.
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = int(max(abs(dx), abs(dy)) // 100) + 1
        gaps = [i for i in range(n + 1)
                if not has_ground(world, a[0] + dx * i / n, a[1] + dy * i / n)]
        ok = (not blocked) and not gaps
        all_ok &= ok
        say('%-38s %s%s%s' % (name, 'CLEAR' if ok else 'FAIL',
                              (' blocked by ' + who) if blocked else '',
                              (' ground gaps at %d samples' % len(gaps)) if gaps else ''))
        if blocked and first_block is None:
            first_block = (name, who)
    return all_ok, first_block


def find(label):
    for a in actor_ss.get_all_level_actors():
        if a.get_actor_label() == label:
            return a
    return None


# ---------------------------------------------------------------- 1. baseline on v02 (read only)
if unreal.EditorAssetLibrary.does_asset_exist(DST):
    finish('ABORT: %s already exists. Not overwriting. No changes made.' % DST)
    raise SystemExit
level_ss.load_level(SRC)
if find(WALL_LABEL) is None:
    finish('ABORT: %s not found in v02. No changes made.' % WALL_LABEL)
    raise SystemExit
ok, first = walk_test('BASELINE v02 (read-only)')
if ok:
    finish('ABORT: baseline route is already clear, so the test cannot confirm the defect. No changes made.')
    raise SystemExit
say('Baseline blocked first at: %s' % (first,))

# ---------------------------------------------------------------- 2. create v03
if not unreal.EditorAssetLibrary.duplicate_asset(SRC, DST):
    finish('ABORT: could not duplicate v02 to v03. No changes made.')
    raise SystemExit
unreal.EditorAssetLibrary.save_asset(DST, False)  # a duplicated level must be saved before it can be loaded
level_ss.load_level(DST)
say('Created and loaded %s' % DST)

# ---------------------------------------------------------------- 3. replace wall with two segments + lintel
wall = find(WALL_LABEL)
loc = wall.get_actor_location()
sc = wall.get_actor_scale3d()
smc = wall.static_mesh_component
mesh = smc.get_editor_property('static_mesh')
mat = smc.get_material(0)
half_w = sc.x * 50.0            # cube is 100 cm
half_t = sc.y * 50.0
half_h = sc.z * 50.0
z_bot = loc.z - half_h
z_top = loc.z + half_h
say('Original wall: loc=(%.0f,%.0f,%.0f) scale=(%.1f,%.1f,%.1f) x:[%.0f,%.0f] z:[%.0f,%.0f]' % (
    loc.x, loc.y, loc.z, sc.x, sc.y, sc.z, loc.x - half_w, loc.x + half_w, z_bot, z_top))

GAP = 350.0          # half-width of the tunnel interior (SouthPassage width 700)
LINTEL_BOTTOM = 650.0  # tunnel interior height; roof slab sits above this


def piece(label, cx, cz, wx, wz):
    a = actor_ss.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(cx, loc.y, cz))
    a.set_actor_label(label)
    a.static_mesh_component.set_static_mesh(mesh)
    if mat:
        a.static_mesh_component.set_material(0, mat)
    a.set_actor_scale3d(unreal.Vector(wx / 100.0, sc.y, wz / 100.0))
    return a


left_x0, left_x1 = loc.x - half_w, loc.x - GAP
right_x0, right_x1 = loc.x + GAP, loc.x + half_w
piece('DCC_V03_SouthWall_Left', (left_x0 + left_x1) / 2, loc.z, left_x1 - left_x0, 2 * half_h)
piece('DCC_V03_SouthWall_Right', (right_x0 + right_x1) / 2, loc.z, right_x1 - right_x0, 2 * half_h)
piece('DCC_V03_SouthWall_Lintel', loc.x, (LINTEL_BOTTOM + z_top) / 2, 2 * GAP, z_top - LINTEL_BOTTOM)
actor_ss.destroy_actor(wall)   # only in v03; v02 keeps the original wall
say('Replaced %s with Left/Right segments and a lintel (doorway %d cm wide).' % (WALL_LABEL, 2 * GAP))

# ---------------------------------------------------------------- 4. verify; move blocking south rocks sideways if needed
moved = []
for attempt in range(8):
    ok, first = walk_test('AFTER FIX v03 (attempt %d)' % (attempt + 1))
    if ok:
        break
    who = first[1] if first else ''
    label = who.split(' [')[0] if who else ''
    if not label.startswith('DCC_ROCK_V02_South_'):
        say('Remaining blocker is not a south rock (%s). Stopping without further changes.' % who)
        break
    rock = find(label)
    origin, ext = rock.get_actor_bounds(False)
    margin = GAP + 120.0
    rl = rock.get_actor_location()
    side = 1.0 if origin.x >= 0 else -1.0
    new_center = side * (margin + ext.x)
    shift = new_center - origin.x
    rock.set_actor_location(unreal.Vector(rl.x + shift, rl.y, rl.z), False, False)
    moved.append((label, shift))
    say('Moved %s sideways by %.0f cm (bounds half-width %.0f) to clear the doorway.' % (label, shift, ext.x))

# ---------------------------------------------------------------- 5. save v03 only if the final test passed
final_ok, final_first = walk_test('FINAL v03')
if final_ok:
    unreal.EditorLoadingAndSavingUtils.save_current_level()
    finish('RESULT: PASS. Saved %s. Rocks moved: %s' % (DST, moved or 'none'))
else:
    finish('RESULT: FAIL. v03 NOT saved (first block: %s). v02 untouched.' % (final_first,))
