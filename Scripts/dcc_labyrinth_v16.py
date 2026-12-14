"""Unreal Editor Python: v11 = v07 hub + a NEW labyrinth built from the PackDev "Dungeon Environment" kit.

  * v07 is only loaded and measured; v09 is a duplicate. Refuses to run if v09 exists.
  * Removes the old blockout labyrinth (everything south of the cavern wall except rocks/roof/the cavern doorway) and the
    safe-room platform from the plaza, then builds the new maze from the REGIONS/DOORS tables below.
  * Collision is made from engine cubes (deterministic, testable); pack meshes are VISUAL ONLY (no collision).
  * Dark dungeon lighting. Safe room is behind a riddle: plaque (Scavenger chamber) -> four glyphs (Shrine) -> door.
  * Saved only if every walk test, wall probe, ceiling probe and spawn-floor probe passes.
Report: <project>/Saved/DCC_v09_report.txt
"""
import random
import unreal

SRC = '/Game/DCC/L_DCC_HybridWorld_v07'
DST = '/Game/DCC/L_DCC_HybridWorld_v16'
REPORT = unreal.Paths.project_saved_dir() + 'DCC_v16_report.txt'
LINES = []
P = '/Game/Dungeon/Meshes/Props/'
U, T, H = 512.0, 124.0, 402.0          # cell size, wall thickness, wall height
Y0 = -3625.0                           # north edge of row 0 (south face of the cavern wall)
DW, DH = 240.0, 300.0                  # doorway clear width / height used for collision
DW_VIS = 260.0                         # visual opening between the two arch piers
WALL_S = 0.8
RADIUS, HALF = 34.0, 88.0
ZC = HALF + 36.0
random.seed(1337)

# name: (col0,row0,col1,row1) inclusive. col 12 starts at x=0, so cols 11+12 straddle the entrance.
REGIONS = {
    'hall': (11, 0, 12, 1), 'corrA': (11, 2, 11, 5), 'scav': (8, 6, 14, 9),
    'corrW': (6, 7, 7, 7), 'boss': (1, 6, 5, 9), 'corrE': (15, 7, 16, 7), 'descent': (17, 6, 22, 9),
    'corrS1': (10, 3, 10, 3), 'shrine': (5, 2, 9, 4), 'safeCorr': (12, 3, 13, 3), 'safe': (14, 2, 15, 4),
    'corrC': (11, 10, 11, 12), 'barracks': (8, 13, 14, 16), 'corrBW': (6, 14, 7, 14), 'armoury': (1, 13, 5, 16),
    'corrBE': (15, 14, 16, 14), 'vault': (17, 13, 21, 16),
}
# (cellA, cellB): kind.  'arch' = open doorway, 'bossgate' = barred while the boss fight runs, 'puzzle' = riddle door.
DOORS = {
    ((11, 1), (11, 2)): 'arch', ((11, 5), (11, 6)): 'arch', ((11, 3), (10, 3)): 'arch', ((10, 3), (9, 3)): 'arch',
    ((11, 3), (12, 3)): 'arch', ((13, 3), (14, 3)): 'puzzle',
    ((7, 7), (8, 7)): 'arch', ((5, 7), (6, 7)): 'bossgate', ((14, 7), (15, 7)): 'arch', ((16, 7), (17, 7)): 'arch',
    ((11, 9), (11, 10)): 'arch', ((11, 12), (11, 13)): 'arch', ((8, 14), (7, 14)): 'arch', ((6, 14), (5, 14)): 'arch',
    ((14, 14), (15, 14)): 'arch', ((16, 14), (17, 14)): 'arch',
}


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


# ---------------------------------------------------------------- grid helpers
def cx(c):
    return (c - 12) * U + U / 2


def cy(r):
    return Y0 - r * U - U / 2


CELLS = {}
for name, (c0, r0, c1, r1) in REGIONS.items():
    for c in range(c0, c1 + 1):
        for r in range(r0, r1 + 1):
            assert (c, r) not in CELLS, 'region overlap at %s' % ((c, r),)
            CELLS[(c, r)] = name
DOORKEY = {frozenset(k): v for k, v in DOORS.items()}
for k in DOORS:
    assert k[0] in CELLS and k[1] in CELLS, 'door joins a non-cell: %s' % (k,)
    assert CELLS[k[0]] != CELLS[k[1]], 'door inside one region: %s' % (k,)

EDGES = {}   # frozenset({cellA,cellB}) -> dict
for (c, r), reg in CELLS.items():
    for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        n = (c + dc, r + dr)
        key = frozenset({(c, r), n})
        if key in EDGES or CELLS.get(n) == reg:
            continue
        if reg == 'hall' and n[1] == -1:
            continue                       # the existing cavern wall is the hall's north wall
        kind = DOORKEY.get(key, 'wall')
        if dc != 0:   # neighbour east/west -> vertical line, runs along Y
            EDGES[key] = dict(axis='y', line=(max(c, n[0]) - 12) * U, mid=cy(r), kind=kind, cells=((c, r), n))
        else:
            EDGES[key] = dict(axis='x', line=Y0 - max(r, n[1]) * U, mid=cx(c), kind=kind, cells=((c, r), n))
say('Grid: %d regions, %d open cells, %d edges (%d doors)' % (len(REGIONS), len(CELLS), len(EDGES),
                                                              sum(1 for e in EDGES.values() if e['kind'] != 'wall')))
GX0, GX1 = (0 - 12) * U, (24 - 12) * U
GY1 = Y0 - 17 * U

# ---------------------------------------------------------------- preflight
if unreal.EditorAssetLibrary.does_asset_exist(DST):
    finish('ABORT: %s already exists. No changes made.' % DST)
    raise SystemExit
need = ['SM_Wall_00', 'SM_Wall_01', 'SM_Arch', 'SM_Ground', 'SM_Pillar', 'SM_Torch', 'SM_Bars', 'SM_Dungeon_door']
meshes = {}
for n in need:
    m = unreal.load_asset(P + n)
    if not isinstance(m, unreal.StaticMesh):
        finish('ABORT: pack mesh missing %s' % n)
        raise SystemExit
    meshes[n] = m
meshes['Cube'] = unreal.load_asset('/Engine/BasicShapes/Cube.Cube')
cls = {}
for k in ('DCCEnemy', 'DCCSafeRoom', 'DCCLootBox', 'DCCBossRoom', 'DCCPuzzleDoor', 'DCCPuzzleGlyph', 'DCCPlaque'):
    cls[k] = unreal.load_class(None, '/Script/DCC_Unreal_poc.' + k)
    if cls[k] is None:
        finish('ABORT: C++ class %s missing (compile first)' % k)
        raise SystemExit

level_ss.load_level(SRC)
if find('DCC_V07_BossRoom') is None or find('DCC_V03_SouthWall_Left') is None:
    finish('ABORT: v07 does not look as expected. No changes made.')
    raise SystemExit
if not unreal.EditorAssetLibrary.duplicate_asset(SRC, DST):
    finish('ABORT: duplicate failed.')
    raise SystemExit
unreal.EditorAssetLibrary.save_asset(DST, False)
level_ss.load_level(DST)
say('Created and loaded %s' % DST)

# ---------------------------------------------------------------- 0. remove the old labyrinth and plaza safe room
removed = 0
KEEP_PREFIX = ('DCC_ROCK', 'DCC_ROOF', 'DCC_V03', 'DCC_V07_Guildmaster')
for a in list(actor_ss.get_all_level_actors()):
    lab = a.get_actor_label()
    o, e = a.get_actor_bounds(False)
    old_lab = lab.startswith(('DCC_HYB_', 'DCC_V04', 'DCC_V05', 'DCC_V06', 'DCC_V07_Boss'))
    south = o.y < -3640 and not lab.startswith(KEEP_PREFIX)
    plaza_safe = lab.startswith(('DCC_HYB_Safe', 'DCC_V07_SafeRoom'))
    if (old_lab and south) or plaza_safe:
        actor_ss.destroy_actor(a)
        removed += 1
say('Removed %d old labyrinth / plaza-safe-room actors.' % removed)
for a in actor_ss.get_all_level_actors():
    c = a.get_component_by_class(unreal.StaticMeshComponent)
    if c is None:
        continue
    o, e = a.get_actor_bounds(False)
    if o.y - e.y < -3640 and o.y + e.y > -4700 and abs(o.x) < 1200 and not a.get_actor_label().startswith('DCC_V03'):
        say('NOTE: leftover actor near the new entrance hall: %s' % a.get_actor_label())

created = []


def place(mesh, x, y, z, yaw=0.0, scale=(1, 1, 1), label='', collide=False):
    a = actor_ss.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x, y, z), unreal.Rotator(0, 0, yaw))
    if label:
        a.set_actor_label(label)
    c = a.static_mesh_component
    c.set_static_mesh(meshes[mesh])
    c.set_mobility(unreal.ComponentMobility.STATIC)
    if not collide:
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        c.set_collision_profile_name('NoCollision')
    a.set_actor_scale3d(unreal.Vector(*scale))
    created.append(a)
    return a


def cube(label, x0, x1, y0, y1, z0, z1, visible=True):
    a = actor_ss.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    a.set_actor_label(label)
    c = a.static_mesh_component
    c.set_static_mesh(meshes['Cube'])
    c.set_mobility(unreal.ComponentMobility.STATIC)
    a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0))
    if not visible:
        a.set_actor_hidden_in_game(True)
    created.append(a)
    return a


def light(label, x, y, z, color, intensity, radius, shadows=False):
    a = actor_ss.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    a.set_actor_label(label)
    c = a.get_component_by_class(unreal.PointLightComponent)
    c.set_editor_property('intensity', intensity)
    c.set_editor_property('light_color', unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    c.set_editor_property('attenuation_radius', radius)
    c.set_editor_property('source_radius', 10.0)
    c.set_editor_property('cast_shadows', shadows)
    return a


# ---------------------------------------------------------------- 1. dungeon lighting (hub too)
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
    except Exception as ex:
        say('lighting warn on %s: %s' % (a.get_actor_label(), ex))
pp = actor_ss.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
pp.set_actor_label('DCC_V09_DungeonPostProcess')
pp.set_editor_property('unbound', True)
st = pp.get_editor_property('settings')
for k, v in (('auto_exposure_bias', -1.0), ('auto_exposure_min_brightness', 0.5), ('auto_exposure_max_brightness', 1.5)):
    st.set_editor_property('override_' + k, True)
    st.set_editor_property(k, v)
pp.set_editor_property('settings', st)

# ---------------------------------------------------------------- 2. collision + visuals from the grid
cube('DCC_V09_Floor', GX0 - 200, GX1 + 200, GY1 - 200, Y0 + 20, -80.0, 0.0, visible=False)
cube('DCC_V09_EntranceFloor', -700.0, 700.0, -3700.0, -3250.0, -80.0, 0.0, visible=False)
cube('DCC_V09_Ceiling', GX0 - 200, GX1 + 200, GY1 - 200, Y0 + 150, H, H + 60.0, visible=False)
cube('DCC_V09_EntranceLintel', -350.0, 350.0, Y0, Y0 + 150.0, H, 650.0)
for (c, r), reg in CELLS.items():
    place('SM_Ground', cx(c), cy(r), 0.0 - 0.3 * ((c + r) % 2), 0.0, (U / 240.0 * 1.3, U / 240.0 * 1.3, 1.0), 'DCC_V09_Floor_%d_%d' % (c, r))
    place('SM_Ground', cx(c), cy(r), H + 0.3 * ((c + r) % 2), 0.0, (U / 240.0 * 1.3, U / 240.0 * 1.3, -1.0), 'DCC_V09_Ceil_%d_%d' % (c, r))

expect = []   # (label, axis, line, mid, kind)
ARCH_SX = 1.1
ARCH_W = 311.0 * ARCH_SX * WALL_S      # arch width after scaling
for key, e in EDGES.items():
    ax, line, mid, kind = e['axis'], e['line'], e['mid'], e['kind']
    lab = 'DCC_V09_%s_%d' % (kind, len(expect))
    expect.append((lab, ax, line, mid, kind))
    yaw = 0.0 if ax == 'x' else 90.0
    a0, a1 = mid - U / 2, mid + U / 2

    def at(along, across):
        return (along, across) if ax == 'x' else (across, along)

    if kind == 'wall':
        x, y = at(mid, line)
        place('SM_Wall_00' if random.random() < 0.5 else 'SM_Wall_01', x, y, 0.0, yaw, (WALL_S, WALL_S, WALL_S), lab + '_vis')
        x0, x1, y0, y1 = ((a0 - T / 2, a1 + T / 2, line - T / 2, line + T / 2) if ax == 'x'
                          else (line - T / 2, line + T / 2, a0 - T / 2, a1 + T / 2))
        cube(lab + '_col', x0, x1, y0, y1, -80.0, H, visible=False)
    else:
        gl, gr = mid - DW / 2, mid + DW / 2
        for i, (s0, s1) in enumerate(((a0 - T / 2, gl), (gr, a1 + T / 2))):
            x0, x1, y0, y1 = ((s0, s1, line - T / 2, line + T / 2) if ax == 'x' else (line - T / 2, line + T / 2, s0, s1))
            cube('%s_col%d' % (lab, i), x0, x1, y0, y1, -80.0, H, visible=False)
        x0, x1, y0, y1 = ((a0 - T / 2, a1 + T / 2, line - T / 2, line + T / 2) if ax == 'x'
                          else (line - T / 2, line + T / 2, a0 - T / 2, a1 + T / 2))
        cube(lab + '_lintel', x0, x1, y0, y1, DH, H, visible=False)
        # visuals: the pack builds a doorway from TWO mirrored half-arches (pier on the pivot side, curve reaching across)
        sxa, sya, sza = 0.8, T / 155.0, H / 503.0
        p = DW_VIS / 2 + 4 * sxa
        outer = p + 96 * sxa
        for sgn in (-1, 1):
            if ax == 'x':
                yw = 180.0 if sgn > 0 else 0.0
            else:
                yw = -90.0 if sgn > 0 else 90.0
            x, y = at(mid + sgn * p, line)
            place('SM_Arch', x, y, 0.0, yw, (sxa, sya, sza), '%s_arch%d' % (lab, sgn))
        fill = U / 2 + 20.0 - outer
        for sgn in (-1, 1):
            x, y = at(mid + sgn * (outer + fill / 2), line)
            place('SM_Wall_00', x, y, 0.0, yaw, (fill / 641.0, T / 155.0, H / 503.0), '%s_fill%d' % (lab, sgn))
say('Built %d wall/door edges, %d cells of floor and ceiling.' % (len(EDGES), len(CELLS)))

# ---------------------------------------------------------------- 3. props: torches, pillars
FIRE = unreal.EditorAssetLibrary.load_blueprint_class('/Game/Dungeon/Candles/Blueprints/BP_Flame_00')
say('Flame blueprint class: %s' % FIRE)
TORCH_Z = 210.0
tn = 0


def mount_torch(fx, fy, nx, ny, label):
    """Torch whose back touches the face point (fx,fy); (nx,ny) is the axis-aligned direction into the room."""
    yaw = {(0, 1): 0.0, (0, -1): 180.0, (1, 0): -90.0, (-1, 0): 90.0}[(int(nx), int(ny))]
    t = place('SM_Torch', fx, fy, TORCH_Z, yaw, (1.4, 1.4, 1.4), label)
    o, e = t.get_actor_bounds(False)
    near = (o.x - nx * e.x) if nx else (o.y - ny * e.y)
    delta = ((fx - near) * nx if nx else (fy - near) * ny) + 1.0
    loc = t.get_actor_location()
    t.set_actor_location(unreal.Vector(loc.x + nx * delta, loc.y + ny * delta, loc.z), False, False)
    o, e = t.get_actor_bounds(False)
    top = o.z + e.z
    if FIRE:
        f = actor_ss.spawn_actor_from_class(FIRE, unreal.Vector(o.x, o.y, top - 4.0))
        f.set_actor_label(label + '_Flame')
        f.set_actor_scale3d(unreal.Vector(1.6, 1.6, 1.6))
        created.append(f)
    light(label + '_Light', o.x + nx * 25.0, o.y + ny * 25.0, top + 25.0, (255, 140, 60), 500.0, 850.0)


for key, e in EDGES.items():
    if e['kind'] != 'wall':
        continue
    ax, line, mid = e['axis'], e['line'], e['mid']
    ca, cb = e['cells']
    inside = ca if ca in CELLS else cb
    if random.random() > 0.55:
        continue
    if ax == 'x':
        n = 1.0 if cy(inside[1]) > line else -1.0
        mount_torch(mid, line + n * T / 2, 0, n, 'DCC_V09_Torch_%02d' % tn)
    else:
        n = 1.0 if cx(inside[0]) > line else -1.0
        mount_torch(line + n * T / 2, mid, n, 0, 'DCC_V09_Torch_%02d' % tn)
    tn += 1
say('Torches: %d' % tn)

pillars = []
for reg, cols_rows in (('scav', [(9, 6), (9, 9), (13, 6), (13, 9)]), ('boss', [(2, 6), (2, 9), (4, 6), (4, 9)]),
                       ('descent', [(18, 6), (18, 9), (21, 6), (21, 9)]), ('barracks', [(9, 13), (9, 16), (13, 13), (13, 16)]),
                       ('armoury', [(2, 13), (4, 13), (2, 16), (4, 16)]), ('vault', [(18, 13), (20, 13), (18, 16), (20, 16)])):
    for (c, r) in cols_rows:
        x, y = cx(c), cy(r)
        place('SM_Pillar', x, y, 0.0, 0.0, (0.8, 0.8, 0.8), 'DCC_V09_Pillar_%d_%d' % (c, r))
        cube('DCC_V09_PillarCol_%d_%d' % (c, r), x - 55, x + 55, y - 55, y + 55, -80.0, H, visible=False)
        pillars.append((x, y))

# ---------------------------------------------------------------- 3b. plaza: swap the blockout shapes for dungeon pieces
PL = ('DCC_HYB_TownHouse', 'DCC_HYB_TownRoof', 'DCC_HYB_Crystal', 'DCC_HYB_Ruin', 'DCC_HYB_CeilingSpire', 'DCC_HYB_GuildHall',
      'DCC_HYB_GuildRoof', 'DCC_HYB_CavernColumn', 'DCC_HYB_CentralPlaza', 'DCC_HYB_Road')
n_rm = 0
for a in list(actor_ss.get_all_level_actors()):
    lab = a.get_actor_label()
    _o, _e = a.get_actor_bounds(False)
    if lab.startswith('DCC_ROCK_V02_South') or lab.startswith('DCC_ROCK') and _o.y - _e.y < -3640 and _o.y + _e.y > -4700 and _o.x + _e.x > -560 and _o.x - _e.x < 560:
        actor_ss.destroy_actor(a)
        n_rm += 1
    elif lab.startswith(PL):
        actor_ss.destroy_actor(a)
        n_rm += 1
    elif a.get_class().get_name() == 'PointLight' and not lab.startswith('DCC_V09'):
        o, _e = a.get_actor_bounds(False)
        if o.y > -3640:
            actor_ss.destroy_actor(a)
            n_rm += 1
say('Plaza: removed %d blockout shapes and floating lights.' % n_rm)
left = [a.get_actor_label() for a in actor_ss.get_all_level_actors() if a.get_class().get_name() == 'PointLight' and not a.get_actor_label().startswith('DCC_V09')]
say('Plaza: remaining non-V09 point lights: %s' % left)
n_rock = 0
for a in list(actor_ss.get_all_level_actors()):
    lab = a.get_actor_label()
    if lab.startswith('DCC_ROCK'):
        _o, _e = a.get_actor_bounds(False)
        if _o.x + _e.x > -2870 and _o.x - _e.x < 2870 and _o.y + _e.y > -3425 and _o.y - _e.y < 2319:
            actor_ss.destroy_actor(a)
            n_rock += 1
    elif lab.startswith('DCC_V03_SouthWall'):
        a.set_actor_hidden_in_game(True)       # keeps its collision; the pack walls are the visible face now
say('Plaza: removed %d rock meshes overlapping the courtyard and hid the old south-wall slabs.' % n_rock)
cf = find('DCC_HYB_CavernFloor')
if cf:
    cf.set_actor_hidden_in_game(True)       # collision stays; dungeon tiles are laid on top
PX0, PX1 = -3072.0, 3072.0
PY0, PY1 = Y0, Y0 + 12 * U
for i in range(12):
    for j in range(12):
        x, y = PX0 + U / 2 + i * U, PY0 + U / 2 + j * U
        place('SM_Ground', x, y, 0.0 - 0.3 * ((i + j) % 2), 90.0 * random.randint(0, 3),
              (U / 240.0 * 1.3, U / 240.0 * 1.3, 1.0), 'DCC_V12_PlazaFloor_%d_%d' % (i, j))
        place('SM_Ground', x, y, H + 0.3 * ((i + j) % 2), 0.0,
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
cols = []
for d in (900.0, 1700.0, 2500.0, 3200.0):          # south road, towards the labyrinth
    for sx_ in (-1, 1):
        cols.append((sx_ * 330.0, -d, -sx_))
for d in (900.0, 1700.0, 2300.0):                  # north / east / west roads
    for sx_ in (-1, 1):
        cols.append((sx_ * 330.0, d, -sx_))
        cols.append((d, sx_ * 330.0, 0))
        cols.append((-d, sx_ * 330.0, 0))
for sx_ in (-1, 1):
    for sy_ in (-1, 1):
        cols.append((sx_ * 650.0, sy_ * 650.0, -sx_))
pn = 0
for (x, y, nx) in cols:
    place('SM_Pillar', x, y, 0.0, 0.0, (0.9, 0.9, 0.9), 'DCC_V10_PlazaPillar_%02d' % pn)
    cube('DCC_V10_PlazaPillarCol_%02d' % pn, x - 58, x + 58, y - 56, y + 56, -80.0, 420.0, visible=False)
    if nx == 0:                                     # east/west roads: torch faces the road (along y)
        ny = -1.0 if y > 0 else 1.0
        mount_torch(x, y + ny * 56.0, 0, ny, 'DCC_V10_PlazaTorch_%02d' % pn)
    else:
        mount_torch(x + nx * 58.0, y, nx, 0, 'DCC_V10_PlazaTorch_%02d' % pn)
    pn += 1
say('Plaza: %d torch pillars.' % pn)
gx, gy = -2350.0, 1000.0                              # guildmaster alcove from pack walls
for (px, py, yw, lab) in ((gx - 256, gy + 420, 0.0, 'BackL'), (gx + 256, gy + 420, 0.0, 'BackR'),
                          (gx - 500, gy + 164, 90.0, 'SideL'), (gx + 500, gy + 164, 90.0, 'SideR')):
    place('SM_Wall_00', px, py, 0.0, yw, (WALL_S, WALL_S, WALL_S), 'DCC_V10_Alcove_' + lab)
cube('DCC_V10_AlcoveBackCol', gx - 512, gx + 512, gy + 360, gy + 480, -80.0, H, visible=False)
cube('DCC_V10_AlcoveSideLCol', gx - 560, gx - 440, gy - 100, gy + 480, -80.0, H, visible=False)
cube('DCC_V10_AlcoveSideRCol', gx + 440, gx + 560, gy - 100, gy + 480, -80.0, H, visible=False)
mount_torch(gx - 380, gy + 358, 0, -1, 'DCC_V10_AlcoveTorchL')
mount_torch(gx + 380, gy + 358, 0, -1, 'DCC_V10_AlcoveTorchR')

# ---------------------------------------------------------------- 4. gameplay actors
bc = REGIONS['boss']
bx0, bx1 = (bc[0] - 12) * U, (bc[2] + 1 - 12) * U
by1, by0 = Y0 - bc[1] * U, Y0 - (bc[3] + 1) * U
room = actor_ss.spawn_actor_from_class(cls['DCCBossRoom'], unreal.Vector((bx0 + bx1) / 2, (by0 + by1) / 2, 300.0))
room.set_actor_label('DCC_V09_BossRoom')
room.get_editor_property('trigger').set_box_extent(unreal.Vector((bx1 - bx0) / 2 - 150, (by1 - by0) / 2 - 150, 300))
room.get_editor_property('boss_spawn').set_relative_location(unreal.Vector(-300, 0, -150), False, False)
room.set_editor_property('neighbourhood_name', 'The Boss Chamber')

boss_gate = None
for key, e in EDGES.items():
    if e['kind'] == 'bossgate':
        gx, gy = (e['line'], e['mid']) if e['axis'] == 'y' else (e['mid'], e['line'])
        gate = actor_ss.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(gx, gy, 0.0),
                                               unreal.Rotator(0, 0, 90.0 if e['axis'] == 'y' else 0.0))
        gate.set_actor_label('DCC_V09_BossGate')
        gate.static_mesh_component.set_static_mesh(meshes['SM_Bars'])
        gate.set_actor_scale3d(unreal.Vector(DW / 233.0 * 1.05, 1.5, DH / 236.0 * 1.2))
        gate.static_mesh_component.set_collision_profile_name('BlockAll')
        gate.set_editor_property('tags', [unreal.Name('DCCBossDoor')])
        gate.set_actor_hidden_in_game(True)
        gate.set_actor_enable_collision(False)
        boss_gate = gate

sol = ['Eye', 'Sun', 'Moon', 'Star']
pd = None
for key, e in EDGES.items():
    if e['kind'] == 'puzzle':
        gx, gy = (e['line'], e['mid']) if e['axis'] == 'y' else (e['mid'], e['line'])
        pd = actor_ss.spawn_actor_from_class(cls['DCCPuzzleDoor'], unreal.Vector(gx, gy, DH / 2 + 5))
        pd.set_actor_label('DCC_V09_PuzzleDoor')
        pd.set_actor_scale3d(unreal.Vector(0.5 if e['axis'] == 'y' else DW / 100.0, DW / 100.0 if e['axis'] == 'y' else 0.5, DH / 100.0 + 0.1))
        pd.set_editor_property('puzzle_id', 'SafeRoomRiddle')
        pd.set_editor_property('solution', [unreal.Name(s) for s in sol])
        pd.get_editor_property('visual').set_static_mesh(meshes['SM_Dungeon_door'])
pg = {'Eye': (6, 2), 'Sun': (8, 2), 'Moon': (6, 4), 'Star': (8, 4)}
for name, (c, r) in pg.items():
    g = actor_ss.spawn_actor_from_class(cls['DCCPuzzleGlyph'], unreal.Vector(cx(c), cy(r), 2.2))
    g.set_actor_label('DCC_V09_Glyph_%s' % name)
    g.set_editor_property('puzzle_id', 'SafeRoomRiddle')
    g.set_editor_property('glyph_name', name)
def make_plaque(label, x, y, z, yaw, title, text):
    p = actor_ss.spawn_actor_from_class(cls['DCCPlaque'], unreal.Vector(x, y, z), unreal.Rotator(0, 0, yaw))
    p.set_actor_label(label)
    _pm = unreal.load_asset('/Game/Dungeon/Meshes/Props/SM_Wooden_Beam').get_material(0)
    if _pm:
        p.get_component_by_class(unreal.StaticMeshComponent).set_material(0, _pm)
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
sr = REGIONS['safe']
sx0, sx1 = (sr[0] - 12) * U, (sr[2] + 1 - 12) * U
sy1, sy0 = Y0 - sr[1] * U, Y0 - (sr[3] + 1) * U
safe = actor_ss.spawn_actor_from_class(cls['DCCSafeRoom'], unreal.Vector((sx0 + sx1) / 2, (sy0 + sy1) / 2, 150.0))
safe.set_actor_label('DCC_V09_SafeRoom')
safe.get_editor_property('zone').set_box_extent(unreal.Vector((sx1 - sx0) / 2 - 20, (sy1 - sy0) / 2 - 20, 250))
light('DCC_V09_SafeRoom_Candlelight', (sx0 + sx1) / 2, (sy0 + sy1) / 2, 260.0, (255, 170, 90), 700.0, 1100.0)


def region_cells(name):
    c0, r0, c1, r1 = REGIONS[name]
    return [(cx(c), cy(r)) for c in range(c0, c1 + 1) for r in range(r0, r1 + 1)]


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
for reg, count, nm, hp, dmg in (('scav', 4, 'Dungeon Goblin', 60.0, 10.0), ('barracks', 5, 'Barracks Goblin', 70.0, 11.0),
                                ('armoury', 3, 'Armoury Goblin', 60.0, 10.0), ('descent', 3, 'Gate Goblin', 80.0, 12.0),
                                ('vault', 2, 'Vault Guard', 90.0, 13.0), ('corrC', 1, 'Lurking Goblin', 60.0, 10.0)):
    pool = [p for p in region_cells(reg) if all(abs(p[0] - q[0]) > 130 or abs(p[1] - q[1]) > 130 for q in pillars)]
    random.shuffle(pool)
    for i in range(min(count, len(pool))):
        enemies.append(spawn_enemy('DCC_V09_%s_%d' % (reg, i), pool[i][0], pool[i][1], nm, hp, dmg, (0.2, 0.55, 0.2), 20))
enemies.append(spawn_enemy('DCC_V09_Sergeant', cx(11), cy(15), 'Goblin Sergeant', 160.0, 16.0, (0.7, 0.2, 0.15), 60))
boxes = []
for lab, (x, y) in (('Armoury', (cx(1), cy(16))), ('Vault', (cx(21), cy(13)))):
    b = actor_ss.spawn_actor_from_class(cls['DCCLootBox'], unreal.Vector(x, y, 60.0))
    b.set_actor_label('DCC_V09_LootBox_' + lab)
    boxes.append(b)
say('Placed %d monsters, %d loot boxes, riddle plaque, %d glyphs, puzzle door, safe room, boss room + gate.' % (len(enemies), len(boxes), len(pg)))

# ---------------------------------------------------------------- 4b. dressing the dungeon with pack props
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


def prop(nm, x, y, yaw, label, z_centre=None, wall=None, zbase=0.0, lay=False):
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
# the plaza joins the dressing as a pseudo-region: plaza cell (i, j) -> grid (i + 6, -(j + 1))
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
SCRAPS = FOODS + ['skull_0', 'skeleton_arm', 'skeleton_leg', 'candle_melted', 'candle_0', 'key_']
for reg in list(ROOMS.keys()):
    ncell = len([c for c, r_ in CELLS.items() if r_ == reg])
    op_floor(reg, SCRAPS, int(ncell * (0.5 if reg == 'plaza' else 1.2)), lay=False)
say('Dressing: %s' % ', '.join('%s %d' % kv for kv in sorted(dressed.items())))
say('Dressing: %d too big/small and skipped; no mesh found for: %s' % (skipped, sorted(missing)))

# ---------------------------------------------------------------- 5. verification
for _a in actor_ss.get_all_level_actors():
    if _a.get_actor_label() == 'DCC_V07_BossDoor':
        _a.set_actor_enable_collision(False)


def leg_cells(*cells):
    return [(cx(c), cy(r)) for c, r in cells]


ROUTE = [
    ('Plaza -> entrance hall', [(0, -3000), (0, -3880)]),
    ('Hall -> corridor A -> Scavenger', leg_cells((11, 1), (11, 2), (11, 6))),
    ('Scavenger -> boss chamber', leg_cells((8, 7), (7, 7), (6, 7), (4, 7))),
    ('Scavenger -> descent chamber', leg_cells((14, 7), (15, 7), (16, 7), (19, 7))),
    ('Corridor A -> shrine', leg_cells((11, 3), (10, 3), (9, 3), (7, 3))),
    ('Corridor A -> safe corridor', leg_cells((11, 3), (12, 3), (13, 3))),
    ('Scavenger -> corridor C -> barracks', leg_cells((11, 9), (11, 10), (11, 13), (11, 14))),
    ('Barracks -> armoury', leg_cells((8, 14), (7, 14), (6, 14), (3, 14))),
    ('Barracks -> vault', leg_cells((14, 14), (15, 14), (16, 14), (19, 14))),
]


def route_test(title, legs):
    say('--- route test: %s ---' % title)
    ok_all = True
    for name, pts in legs:
        blocked_any, who_any, gaps = False, None, 0
        for a, b in zip(pts, pts[1:]):
            blocked, who = sweep(a, b)
            if blocked:
                blocked_any, who_any = True, who
            dx, dy = b[0] - a[0], b[1] - a[1]
            n = int(max(abs(dx), abs(dy)) // 100) + 1
            for i in range(n + 1):
                x, y = a[0] + dx * i / n, a[1] + dy * i / n
                if not (ground(x, y) or ground(x, y, 80, -120)):
                    gaps += 1
        ok = (not blocked_any) and gaps == 0
        ok_all &= ok
        say('%-40s %s%s%s' % (name, 'CLEAR' if ok else 'FAIL', (' blocked by %s' % who_any) if blocked_any else '',
                              (' ground gaps: %d' % gaps) if gaps else ''))
    return ok_all


ok_routes = route_test('walk the labyrinth', ROUTE)
pa, pb = leg_cells((13, 3), (14, 3))
blocked, who = sweep(pa, pb)
say('Puzzle door blocks while locked: %s (%s)' % ('YES' if blocked else 'NO  <-- FAIL', who))
ok_puzzle_closed = blocked
pd.set_actor_enable_collision(False)
blocked, who = sweep(pa, pb)
say('Safe room reachable once solved:  %s' % ('YES' if not blocked else 'NO  <-- FAIL (%s)' % who))
ok_puzzle_open = not blocked
safe_inside = leg_cells((14, 3), (15, 3))
blocked2, who2 = sweep(safe_inside[0], safe_inside[1])
say('Safe room interior walkable:      %s' % ('YES' if not blocked2 else 'NO <-- FAIL (%s)' % who2))
pd.set_actor_enable_collision(True)

say('--- wall integrity probes ---')
wall_fail, probes = 0, 0
for lab, ax, line, mid, kind in expect:
    if kind == 'wall':
        for o in (-U / 3, 0.0, U / 3):
            p = mid + o
            a, b = ((p, line - 230), (p, line + 230)) if ax == 'x' else ((line - 230, p), (line + 230, p))
            blocked, who = sweep(a, b)
            probes += 1
            if not blocked:
                wall_fail += 1
                say('  LEAK: %s' % lab)
    elif kind == 'arch':
        a, b = ((mid, line - 230), (mid, line + 230)) if ax == 'x' else ((line - 230, mid), (line + 230, mid))
        blocked, who = sweep(a, b)
        probes += 1
        if blocked:
            wall_fail += 1
            say('  DOORWAY BLOCKED: %s by %s' % (lab, who))
        for o in (-(DW / 2 + 70), DW / 2 + 70):
            p = mid + o
            a, b = ((p, line - 230), (p, line + 230)) if ax == 'x' else ((line - 230, p), (line + 230, p))
            blocked, who = sweep(a, b)
            probes += 1
            if not blocked:
                wall_fail += 1
                say('  LEAK beside doorway: %s' % lab)
say('Wall probes: %d, failures: %d' % (probes, wall_fail))

say('--- courtyard wall probes ---')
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
ceil_fail = 0
for reg in REGIONS:
    c0, r0, c1, r1 = REGIONS[reg]
    x, y = (cx(c0) + cx(c1)) / 2, (cy(r0) + cy(r1)) / 2
    r = unreal.SystemLibrary.line_trace_single(world(), unreal.Vector(x, y, 250), unreal.Vector(x, y, 1200), CH, False, [],
                                               unreal.DrawDebugTrace.NONE, True)
    if not (bool(r[0]) if isinstance(r, tuple) else r is not None):
        ceil_fail += 1
        say('  no ceiling over %s' % reg)
floor_fail = 0
for e in enemies + boxes:
    l = e.get_actor_location()
    if not ground(l.x, l.y, 150, -50):
        floor_fail += 1
        say('  no floor under %s' % e.get_actor_label())
say('Ceiling failures: %d, spawn-floor failures: %d' % (ceil_fail, floor_fail))

if ok_routes and ok_puzzle_closed and ok_puzzle_open and not blocked2 and wall_fail == 0 and ceil_fail == 0 and floor_fail == 0 and pw_fail == 0 and plaza_ceil_ok:
    unreal.EditorLoadingAndSavingUtils.save_current_level()
    finish('RESULT: PASS. Saved %s (%d new actors).' % (DST, len(created)))
else:
    finish('RESULT: FAIL. v16 NOT saved. v07 untouched.')
