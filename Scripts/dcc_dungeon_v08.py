"""Unreal Editor Python: v08 = v07 + dark dungeon lighting, a REAL enclosed safe room, and a new southern wing of
three more rooms (Armoury, Barracks, Safe Room 2) with monsters, torches and Soul: Cave dressing.

  * v07 is only loaded and measured. v08 is a duplicate; refuses to run if v08 exists.
  * Existing actors changed in v08 only: sun/sky/cloud/atmosphere switched off, sky light and fog darkened, safe-room
    glow lights recoloured, the chamber south wall replaced by segments with a doorway (same pattern as v03), and one
    visual-only wall panel removed so the doorway is not painted over.
  * Saved only if every walk test, every wall-integrity probe and every ceiling probe passes.
Report: <project>/Saved/DCC_v08_report.txt
"""
import math
import unreal

SRC = '/Game/DCC/L_DCC_HybridWorld_v07'
DST = '/Game/DCC/L_DCC_HybridWorld_v08'
REPORT = unreal.Paths.project_saved_dir() + 'DCC_v08_report.txt'
LINES = []
MR = '/Game/SoulCave/Environment/Meshes/'
WALL_MESH = MR + 'Building_Slum/SM_Slums_Wall_02k'
FLOOR_MESH = MR + 'Nature/SM_Ground_Plane_Warble'
CEIL_MESH = MR + 'Rocks/SM_Cave_Rock_Ceiling'
CUBE = '/Engine/BasicShapes/Cube.Cube'
EPS, TH = 2.0, 2.5
RADIUS, HALF = 34.0, 88.0
ZC = HALF + 36.0   # capsule bottom 36 cm up: steps under 45 cm (platform lip, slabs) are walkable in game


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
CH = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1


def world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def find(label):
    for a in actor_ss.get_all_level_actors():
        if a.get_actor_label() == label:
            return a
    return None


def hit_info(r):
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


def sweep(a, b, z=ZC):
    return hit_info(unreal.SystemLibrary.capsule_trace_single(
        world(), unreal.Vector(a[0], a[1], z), unreal.Vector(b[0], b[1], z), RADIUS, HALF, CH, False, [],
        unreal.DrawDebugTrace.NONE, True))


def ground(x, y, ztop=150, zbot=-120):
    r = unreal.SystemLibrary.line_trace_single(world(), unreal.Vector(x, y, ztop), unreal.Vector(x, y, zbot), CH, False, [],
                                               unreal.DrawDebugTrace.NONE, True)
    return bool(r[0]) if isinstance(r, tuple) else (r is not None and bool(r.to_tuple()[0]))


OLD_ROUTE = [
    ('Plaza -> south wall line', (0, 0), (0, -3300)), ('Through south wall', (0, -3300), (0, -3800)),
    ('Southern corridor', (0, -3800), (0, -6500)), ('Corridor -> Scavenger', (0, -6500), (0, -7100)),
    ('Scavenger -> Boss', (0, -7100), (-2400, -7100)), ('Scavenger -> Descent', (0, -7100), (2400, -7100)),
    ('Descent -> gateway', (2400, -7100), (2500, -7100)), ('Through gateway', (2500, -7100), (2500, -7900)),
]
NEW_ROUTE = [
    ('Plaza -> safe room door -> inside', (-1000, 200), (-2200, 200)),
    ('Scavenger -> new south door -> Barracks', (0, -7100), (0, -9200)),
    ('Barracks -> Armoury', (0, -9200), (-3200, -9200)),
    ('Barracks -> Safe Room 2', (0, -9200), (3200, -9200)),
]


def route_test(title, legs):
    say('--- route test: %s ---' % title)
    ok_all = True
    for name, a, b in legs:
        blocked, who = sweep(a, b)
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = int(max(abs(dx), abs(dy)) // 100) + 1
        gaps = 0
        for i in range(n + 1):
            x, y = a[0] + dx * i / n, a[1] + dy * i / n
            if not (ground(x, y) or ground(x, y, 80, -120)):
                gaps += 1
        ok = (not blocked) and gaps == 0
        ok_all &= ok
        say('%-42s %s%s%s' % (name, 'CLEAR' if ok else 'FAIL', (' blocked by %s' % who) if blocked else '',
                              (' ground gaps: %d' % gaps) if gaps else ''))
    return ok_all


# ------------------------------------------------------------------ preflight
if unreal.EditorAssetLibrary.does_asset_exist(DST):
    finish('ABORT: %s already exists. No changes made.' % DST)
    raise SystemExit
meshes = {}
for key, path in (('wall', WALL_MESH), ('floor', FLOOR_MESH), ('ceil', CEIL_MESH), ('cube', CUBE)):
    m = unreal.load_asset(path)
    if not isinstance(m, unreal.StaticMesh):
        finish('ABORT: mesh missing %s' % path)
        raise SystemExit
    meshes[key] = m
cls = {}
for k in ('DCCEnemy', 'DCCSafeRoom', 'DCCLootBox'):
    cls[k] = unreal.load_class(None, '/Script/DCC_Unreal_poc.' + k)
    if cls[k] is None:
        finish('ABORT: C++ class %s missing' % k)
        raise SystemExit

level_ss.load_level(SRC)
for _a in actor_ss.get_all_level_actors():
    if _a.get_actor_label() == 'DCC_V07_BossDoor':
        _a.set_actor_enable_collision(False)   # in-memory only: the boss room re-enables it when the fight locks
wall_s = find('DCC_V04_ChamberWall_South')
panel5 = find('DCC_V06_Vis_WallS_05')
if wall_s is None or panel5 is None or find('DCC_V07_SafeRoom') is None:
    finish('ABORT: v07 does not look as expected (south wall=%s, panel=%s). No changes made.' % (wall_s, panel5))
    raise SystemExit
so, se = wall_s.get_actor_bounds(False)
say('South wall actor: centre (%.0f,%.0f,%.0f) half-extent (%.0f,%.0f,%.0f)' % (so.x, so.y, so.z, se.x, se.y, se.z))
WX0, WX1, WY0, WY1 = -4300.0, 4300.0, -10200.0, -8200.0
for a in actor_ss.get_all_level_actors():
    c = a.get_component_by_class(unreal.StaticMeshComponent)
    if c is None or a == wall_s:
        continue
    o, e = a.get_actor_bounds(False)
    if o.y + e.y > WY0 - 150 and o.y - e.y < WY1 + 20 and o.x + e.x > WX0 - 150 and o.x - e.x < WX1 + 150 and (o.y + e.y) < -8250:
        say('NOTE: existing actor in wing footprint: %s' % a.get_actor_label())
if not route_test('BASELINE v07 (read-only)', OLD_ROUTE):
    finish('ABORT: baseline not clear. No changes made.')
    raise SystemExit
if not unreal.EditorAssetLibrary.duplicate_asset(SRC, DST):
    finish('ABORT: duplicate failed.')
    raise SystemExit
unreal.EditorAssetLibrary.save_asset(DST, False)
level_ss.load_level(DST)
for _a in actor_ss.get_all_level_actors():
    if _a.get_actor_label() == 'DCC_V07_BossDoor':
        _a.set_actor_enable_collision(False)
wall_s = find('DCC_V04_ChamberWall_South')
panel5 = find('DCC_V06_Vis_WallS_05')
say('Created and loaded %s' % DST)

created = []
expect = []   # wall integrity expectations: (label, axis, line, a0, a1, doors[(lo,hi)])


def tag(a):
    return a


def cube(label, x0, x1, y0, y1, z0, z1):
    a = actor_ss.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    a.set_actor_label(label)
    c = a.static_mesh_component
    c.set_static_mesh(meshes['cube'])
    c.set_mobility(unreal.ComponentMobility.STATIC)
    a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0))
    created.append(a)
    return a


def put(label, key, center, yaw, scale):
    m = meshes[key]
    o = m.get_bounds().origin
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    ox, oy, oz = o.x * scale[0], o.y * scale[1], o.z * scale[2]
    loc = unreal.Vector(center[0] - (cy * ox - sy * oy), center[1] - (sy * ox + cy * oy), center[2] - oz)
    a = actor_ss.spawn_actor_from_class(unreal.StaticMeshActor, loc, unreal.Rotator(0, 0, yaw))
    a.set_actor_label(label)
    c = a.static_mesh_component
    c.set_static_mesh(m)
    c.set_mobility(unreal.ComponentMobility.STATIC)
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    c.set_collision_profile_name('NoCollision')
    a.set_actor_scale3d(unreal.Vector(*scale))
    created.append(a)
    return a


WB = meshes['wall'].get_bounds().box_extent * 2
PW = WB.x * TH


def vis_wall(prefix, axis, fixed, a0, a1, inward, zlo, zhi):
    length = a1 - a0
    if length < 20:
        return
    n = max(1, int(round(length / 750.0)))
    w = length / n
    zc, hz = (zlo + zhi) / 2, zhi - zlo
    for i in range(n):
        c = a0 + w * (i + 0.5)
        sc = (TH, w / WB.y, hz / WB.z)
        off = inward * (PW / 2 + EPS)
        if axis == 'x':
            put('%s_%02d' % (prefix, i), 'wall', (c, fixed + off, zc), 90.0, sc)
        else:
            put('%s_%02d' % (prefix, i), 'wall', (fixed + off, c, zc), 0.0, sc)


def vis_floor(prefix, x0, x1, y0, y1, ztop):
    FB = meshes['floor'].get_bounds().box_extent * 2
    nx, ny = max(1, int(round((x1 - x0) / 1000.0))), max(1, int(round((y1 - y0) / 1000.0)))
    tw, th = (x1 - x0) / nx, (y1 - y0) / ny
    for i in range(nx):
        for j in range(ny):
            put('%s_%02d_%02d' % (prefix, i, j), 'floor', (x0 + tw * (i + .5), y0 + th * (j + .5), ztop - FB.z / 2),
                90.0 * ((i + j) % 4), (tw / FB.x, th / FB.y, 1.0) if (i + j) % 2 == 0 else (th / FB.y, tw / FB.x, 1.0))


def vis_ceiling(prefix, x0, x1, y0, y1, zlow):
    CB = meshes['ceil'].get_bounds().box_extent * 2
    nx, ny = max(1, int(round((x1 - x0) / 950.0))), max(1, int(round((y1 - y0) / 500.0)))
    cw, chh = (x1 - x0) / nx, (y1 - y0) / ny
    for i in range(nx):
        for j in range(ny):
            put('%s_%02d_%02d' % (prefix, i, j), 'ceil', (x0 + cw * (i + .5), y0 + chh * (j + .5), zlow + CB.z / 2),
                0.0, (1.15 * cw / CB.x, 1.15 * chh / CB.y, 1.0))


def wall(prefix, axis, line, a0, a1, zlo, zhi, doors, thick=100.0, faces=(+1, -1), door_h=400.0):
    """Solid wall run (cubes) centred on `line` along `axis` with doorways [(lo,hi)], plus stone panels on `faces`."""
    expect.append((prefix, axis, line, a0, a1, list(doors)))
    spans, cur = [], a0
    for lo, hi in sorted(doors):
        if lo > cur:
            spans.append((cur, lo))
        cur = hi
    if cur < a1:
        spans.append((cur, a1))
    h = thick / 2
    for i, (s0, s1) in enumerate(spans):
        if axis == 'x':
            cube('%s_Seg%d' % (prefix, i), s0, s1, line - h, line + h, zlo, zhi)
        else:
            cube('%s_Seg%d' % (prefix, i), line - h, line + h, s0, s1, zlo, zhi)
        for f in faces:
            vis_wall('DCC_V08_Vis_%s_Seg%d_%s' % (prefix, i, 'p' if f > 0 else 'n'), axis, line + f * h, s0, s1, f, zlo, zhi)
    for i, (lo, hi) in enumerate(sorted(doors)):
        if axis == 'x':
            cube('%s_Lintel%d' % (prefix, i), lo, hi, line - h, line + h, door_h, zhi)
        else:
            cube('%s_Lintel%d' % (prefix, i), line - h, line + h, lo, hi, door_h, zhi)
        for f in faces:
            vis_wall('DCC_V08_Vis_%s_Lintel%d_%s' % (prefix, i, 'p' if f > 0 else 'n'), axis, line + f * h, lo, hi, f, door_h, zhi)


def light(label, x, y, z, color, intensity, radius):
    a = actor_ss.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    a.set_actor_label(label)
    c = a.get_component_by_class(unreal.PointLightComponent)
    c.set_editor_property('intensity', intensity)
    c.set_editor_property('light_color', unreal.Color(*color))
    c.set_editor_property('attenuation_radius', radius)
    c.set_editor_property('source_radius', 12.0)
    return a


WARM = (60, 140, 255, 255)   # NOTE: unreal.Color positional order is (B, G, R, A): this is warm orange

# ------------------------------------------------------------------ 1. dungeon lighting
for a in actor_ss.get_all_level_actors():
    n = a.get_class().get_name()
    try:
        if n == 'DirectionalLight':
            a.get_component_by_class(unreal.DirectionalLightComponent).set_editor_property('intensity', 0.0)
            a.set_actor_hidden_in_game(True)
        elif n in ('SkyAtmosphere', 'VolumetricCloud'):
            a.set_actor_hidden_in_game(True)
        elif n == 'SkyLight':
            a.get_component_by_class(unreal.SkyLightComponent).set_editor_property('intensity', 0.06)
        elif n == 'ExponentialHeightFog':
            fc = a.get_component_by_class(unreal.ExponentialHeightFogComponent)
            fc.set_editor_property('fog_density', 0.004)
            fc.set_editor_property('fog_inscattering_luminance', unreal.LinearColor(0.012, 0.01, 0.016, 1.0))
        elif n == 'PointLight' and a.get_actor_label().startswith('DCC_HYB_SafeGlow'):
            c = a.get_component_by_class(unreal.PointLightComponent)
            c.set_editor_property('light_color', unreal.Color(*WARM))
            c.set_editor_property('intensity', 1400.0)
            c.set_editor_property('attenuation_radius', 700.0)
    except Exception as ex:
        say('lighting warn on %s: %s' % (a.get_actor_label(), ex))
pp = actor_ss.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
pp.set_actor_label('DCC_V08_DungeonPostProcess')
pp.set_editor_property('unbound', True)
st = pp.get_editor_property('settings')
st.set_editor_property('override_auto_exposure_bias', True)
st.set_editor_property('auto_exposure_bias', -1.0)
st.set_editor_property('override_auto_exposure_min_brightness', True)
st.set_editor_property('auto_exposure_min_brightness', 0.35)
st.set_editor_property('override_auto_exposure_max_brightness', True)
st.set_editor_property('auto_exposure_max_brightness', 0.8)
pp.set_editor_property('settings', st)
say('Lighting: sun/sky/clouds off, sky light 0.06, fog darkened, post-process exposure clamped.')

# ------------------------------------------------------------------ 2. real safe room (existing platform)
SX0, SX1, SY0, SY1, SZ1 = -2700.0, -1700.0, -200.0, 600.0, 460.0
wall('SafeRoom_W', 'y', SX0 - 50, SY0 - 100, SY1 + 100, -80.0, SZ1, [], faces=(+1,))
wall('SafeRoom_S', 'x', SY0 - 50, SX0 - 100, SX1 + 100, -80.0, SZ1, [], faces=(+1,))
wall('SafeRoom_N', 'x', SY1 + 50, SX0 - 100, SX1 + 100, -80.0, SZ1, [], faces=(-1,))
wall('SafeRoom_E', 'y', SX1 + 50, SY0 - 100, SY1 + 100, -80.0, SZ1, [(0.0, 400.0)], faces=(-1,), door_h=300.0)
cube('DCC_V08_SafeRoom_Ceiling', SX0 - 100, SX1 + 100, SY0 - 100, SY1 + 100, SZ1, SZ1 + 60)
vis_ceiling('DCC_V08_Vis_SafeRoom_Ceil', SX0, SX1, SY0, SY1, 400.0)
vis_floor('DCC_V08_Vis_SafeRoom_Floor', SX0, SX1, SY0, SY1, 32.0)
light('DCC_V08_SafeRoom_Torch_A', -2200, 200, 330, WARM, 2200.0, 900.0)

# ------------------------------------------------------------------ 3. southern door + new wing
sc, sx = wall_s.get_actor_bounds(False)
wxa, wxb = sc.x - sx.x, sc.x + sx.x
wy0, wy1 = sc.y - sx.y, sc.y + sx.y
wz0, wz1 = sc.z - sx.z, sc.z + sx.z
DOORX = (-391.0, 391.0)
actor_ss.destroy_actor(wall_s)
actor_ss.destroy_actor(panel5)
cube('DCC_V08_ChamberWall_South_L', wxa, DOORX[0], wy0, wy1, wz0, wz1)
cube('DCC_V08_ChamberWall_South_R', DOORX[1], wxb, wy0, wy1, wz0, wz1)
cube('DCC_V08_ChamberWall_South_Lintel', DOORX[0], DOORX[1], wy0, wy1, 400.0, wz1)
vis_wall('DCC_V08_Vis_ChamberSouth_Lintel', 'x', -8100.0, DOORX[0], DOORX[1], +1, 400.0, 750.0)
expect.append(('ChamberSouthDoor', 'x', (wy0 + wy1) / 2, wxa, wxb, [DOORX]))
cube('DCC_V08_DoorThreshold', DOORX[0], DOORX[1], wy0 - 5, wy1 + 5, -80.0, 0.0)
say('South wall replaced by segments with a %.0f cm doorway at x %s' % (DOORX[1] - DOORX[0], DOORX))

DIVX = (-1900.0, 1900.0)
DDOOR = (-9450.0, -8950.0)
wall('Wing_South', 'x', WY0 - 50, WX0 - 100, WX1 + 100, -80.0, 750.0, [], faces=(+1,))
wall('Wing_West', 'y', WX0 - 50, WY0, WY1, -80.0, 750.0, [], faces=(+1,))
wall('Wing_East', 'y', WX1 + 50, WY0, WY1, -80.0, 750.0, [], faces=(-1,))
wall('Wing_DivW', 'y', DIVX[0], WY0, WY1, -80.0, 750.0, [DDOOR])
wall('Wing_DivE', 'y', DIVX[1], WY0, WY1, -80.0, 750.0, [DDOOR])
wall('Wing_North', 'x', WY1 + 50, WX0, WX1, -80.0, 750.0, [DOORX], faces=(-1,))
cube('DCC_V08_Wing_Floor', WX0, WX1, WY0, WY1, -80.0, 0.0)
cube('DCC_V08_Wing_Ceiling', WX0 - 100, WX1 + 100, WY0 - 100, WY1 + 100, 750.0, 810.0)
vis_floor('DCC_V08_Vis_Wing_Floor', WX0, WX1, WY0, WY1, 2.0)
vis_ceiling('DCC_V08_Vis_Wing_Ceil', WX0, WX1, WY0, WY1, 560.0)
for i, (tx, ty) in enumerate([(-4150, -8350), (-4150, -10050), (-2050, -8350), (-2050, -10050), (-1750, -8350), (-1750, -10050),
                              (1750, -8350), (1750, -10050), (2050, -8350), (2050, -10050), (4150, -8350), (4150, -10050),
                              (-3100, -9200), (0, -9200), (3100, -9200)]):
    light('DCC_V08_Torch_%02d' % i, tx, ty, 380.0, WARM, 2400.0, 1100.0)

# ------------------------------------------------------------------ 4. monsters, loot, safe room 2
def spawn_enemy(label, x, y, name, hp, dmg, colour, xp):
    a = actor_ss.spawn_actor_from_class(cls['DCCEnemy'], unreal.Vector(x, y, 100.0))
    a.set_actor_label(label)
    a.set_editor_property('display_name', name)
    a.set_editor_property('max_health', hp)
    a.set_editor_property('attack_damage', dmg)
    a.set_editor_property('xp_reward', xp)
    a.set_editor_property('body_color', unreal.LinearColor(*colour))
    return a


enemies = []
for i, (x, y) in enumerate([(-3600, -9000), (-3300, -9500), (-2700, -9100)]):
    enemies.append(spawn_enemy('DCC_V08_Armoury_Goblin_%d' % i, x, y, 'Armoury Goblin', 60.0, 10.0, (0.2, 0.6, 0.2), 20))
for i, (x, y) in enumerate([(-1100, -8800), (-300, -9600), (500, -8700), (1100, -9500)]):
    enemies.append(spawn_enemy('DCC_V08_Barracks_Goblin_%d' % i, x, y, 'Barracks Goblin', 70.0, 11.0, (0.25, 0.55, 0.2), 25))
enemies.append(spawn_enemy('DCC_V08_Barracks_Sergeant', 0.0, -9200.0, 'Goblin Sergeant', 160.0, 16.0, (0.7, 0.2, 0.15), 60))
box = actor_ss.spawn_actor_from_class(cls['DCCLootBox'], unreal.Vector(-4000.0, -9200.0, 60.0))
box.set_actor_label('DCC_V08_Armoury_LootBox')
sr2 = actor_ss.spawn_actor_from_class(cls['DCCSafeRoom'], unreal.Vector(3100.0, -9200.0, 150.0))
sr2.set_actor_label('DCC_V08_SafeRoom2')
sr2.get_editor_property('zone').set_box_extent(unreal.Vector(1100, 950, 250))
say('Placed %d monsters, 1 loot box, safe room 2.' % len(enemies))

# ------------------------------------------------------------------ 5. verification
ok_routes = route_test('OLD legs after changes', OLD_ROUTE)
ok_new = route_test('NEW legs', NEW_ROUTE)

say('--- wall integrity probes (every solid span must block, every doorway must pass) ---')
wall_fail, probes = 0, 0
for lab, axis, line, a0, a1, doors in expect:
    p = a0 + 150.0
    while p < a1 - 100.0:
        in_door = any(lo - 10 <= p <= hi + 10 for lo, hi in doors)
        near_door = any(lo - 90 <= p <= hi + 90 for lo, hi in doors)
        if not near_door and not (axis == 'x' and abs(p) < 0):
            if axis == 'x':
                a, b = (p, line - 200), (p, line + 200)
            else:
                a, b = (line - 200, p), (line + 200, p)
            blocked, who = sweep(a, b)
            probes += 1
            if not blocked:
                wall_fail += 1
                say('  LEAK: %s at %s=%.0f' % (lab, 'x' if axis == 'x' else 'y', p))
        p += 300.0
    for lo, hi in doors:
        mid = (lo + hi) / 2
        a, b = ((mid, line - 200), (mid, line + 200)) if axis == 'x' else ((line - 200, mid), (line + 200, mid))
        blocked, who = sweep(a, b)
        probes += 1
        if blocked:
            wall_fail += 1
            say('  DOORWAY BLOCKED: %s by %s' % (lab, who))
say('Wall probes: %d, failures: %d' % (probes, wall_fail))

ceil_fail = 0
for nme, x, y, z in [('safe room', -2200, 200, 200), ('armoury', -3100, -9200, 300), ('barracks', 0, -9200, 300), ('safe room 2', 3100, -9200, 300)]:
    r = unreal.SystemLibrary.line_trace_single(world(), unreal.Vector(x, y, z), unreal.Vector(x, y, 1500), CH, False, [],
                                               unreal.DrawDebugTrace.NONE, True)
    ok = bool(r[0]) if isinstance(r, tuple) else (r is not None)
    say('Ceiling over %-12s %s' % (nme, 'present' if ok else 'MISSING'))
    ceil_fail += 0 if ok else 1
floor_fail = 0
for e in enemies + [box]:
    l = e.get_actor_location()
    if not ground(l.x, l.y, 150, -50):
        floor_fail += 1
        say('  no floor under %s' % e.get_actor_label())
say('Spawn floor check failures: %d' % floor_fail)

if ok_routes and ok_new and wall_fail == 0 and ceil_fail == 0 and floor_fail == 0:
    unreal.EditorLoadingAndSavingUtils.save_current_level()
    finish('RESULT: PASS. Saved %s (%d new geometry/visual actors).' % (DST, len(created)))
else:
    finish('RESULT: FAIL. v08 NOT saved. v07 untouched.')
