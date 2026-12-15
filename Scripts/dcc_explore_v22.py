"""First explorable slice of the buried city, on a new level.

L_DCC_HybridWorld_v22. Duplicates v20 only to get a world, then deletes those
actors and builds this slice. v17 through v21 are not saved.

Three walk heights: a blue pit, a broken street, and a balcony with a warm room.
A gap in the street is a running jump. Miss it and you land in the pit.
Two stone blocks on the street are climbed with Space. No enemies.

ProceduralDungeon is not in this project. Rooms are placed by hand from the
Medieval Dungeon pack, with the older dungeon pack as a fallback.
"""
import math
import os
import traceback
import unreal

SRC = '/Game/DCC/L_DCC_HybridWorld_v20'
DST = '/Game/DCC/L_DCC_HybridWorld_v22'
REPORT = os.path.join(unreal.Paths.project_saved_dir(), 'DCC_v22_build.txt')
MD = '/Game/MedievalDungeon/Meshes/Architecture/Dungeon/'
MP = '/Game/MedievalDungeon/Meshes/Props/'
PACK = '/Game/Dungeon/Meshes/Props/'
CUBE = '/Engine/BasicShapes/Cube.Cube'
KEEP = {
    'WorldSettings', 'Brush', 'DefaultPhysicsVolume', 'AbstractNavData',
    'GameplayDebuggerPlayerManager', 'ChaosDebugDrawActor',
}

# Walk-surface tops, centimetres. +X east, +Y north.
PIT_Z = -480.0
STREET_Z = 0.0
BALCONY_Z = 400.0
CEIL_Z = 720.0

LINES = []


def say(msg):
    LINES.append(str(msg))
    unreal.log('[DCC22] ' + str(msg))


def finish(msg):
    say(msg)
    with open(REPORT, 'w', encoding='utf-8') as handle:
        handle.write('\n'.join(LINES) + '\n')
    unreal.SystemLibrary.execute_console_command(None, 'QUIT_EDITOR')


try:
    if unreal.EditorAssetLibrary.does_asset_exist(DST):
        finish('ABORT: v22 already exists')
        raise SystemExit

    level_ss = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    level_ss.load_level(SRC)
    if not unreal.EditorAssetLibrary.duplicate_asset(SRC, DST):
        finish('ABORT: duplicate failed')
        raise SystemExit
    unreal.EditorAssetLibrary.save_asset(DST, False)
    level_ss.load_level(DST)
    current = level_ss.get_current_level().get_path_name()
    if 'L_DCC_HybridWorld_v22' not in current:
        finish('ABORT: loaded ' + current)
        raise SystemExit

    removed = 0
    for actor in list(eas.get_all_level_actors()):
        if actor.get_class().get_name() in KEEP:
            continue
        actor.destroy_actor()
        removed += 1
    say('removed %d copied actors' % removed)

    def load(path):
        asset = unreal.EditorAssetLibrary.load_asset(path)
        if asset is None:
            asset = unreal.EditorAssetLibrary.load_asset(path + '.' + path.rsplit('/', 1)[-1])
        return asset

    def need(path):
        asset = load(path)
        if asset is None:
            raise RuntimeError('missing ' + path)
        return asset

    floor_mesh = load(MD + 'SM_Floor') or load(PACK + 'SM_Ground')
    wall_mesh = load(MD + 'SM_Dungeon_Wall') or load(PACK + 'SM_Wall_00')
    stair_mesh = load(MD + 'SM_Stairs_10')
    pillar_mesh = load(MD + 'SM_Pillar') or load(PACK + 'SM_Pillar')
    door_mesh = load(MD + 'SM_DoorWay') or load(PACK + 'SM_Arch')
    arch_mesh = load(MD + 'SM_Half_Arch') or load(PACK + 'SM_Arch')
    ceil_mesh = load(MD + 'SM_Ceiling_Flat') or floor_mesh
    edge_mesh = load(MD + 'SM_Edge_Stones')
    mound_mesh = load(MP + 'SM_Dirt_Mound_A')
    pot_mesh = load(MP + 'SM_Pot_A_Complete') or load(PACK + 'SM_Pot_00')
    candle_mesh = load(MP + 'SM_Candle')
    table_mesh = load(MP + 'SM_Table') or load('/Game/Dungeon/Medieval_Tavern_Props/Meshes/SM_Table')
    torch_mesh = load(MP + 'SM_Torch') or load(PACK + 'SM_Torch')
    bench_mesh = load(PACK + 'SM_Dungeon_bench')
    chain_mesh = load(MP + 'SM_Decor_Chains_A')
    bones_mesh = load('/Game/MedievalDungeon/Meshes/Skeletons/SM_Skeleton_01')
    cube = need(CUBE)
    if floor_mesh is None or wall_mesh is None:
        raise RuntimeError('no floor or wall mesh')
    stone = floor_mesh.get_material(0)

    def bounds_of(mesh):
        box = mesh.get_bounding_box()
        size = (
            max(box.max.x - box.min.x, 1.0),
            max(box.max.y - box.min.y, 1.0),
            max(box.max.z - box.min.z, 1.0),
        )
        return box, size

    for label, mesh in (
        ('floor', floor_mesh), ('wall', wall_mesh), ('stair', stair_mesh),
        ('pillar', pillar_mesh), ('door', door_mesh), ('arch', arch_mesh),
        ('ceil', ceil_mesh), ('edge', edge_mesh),
    ):
        if mesh is None:
            say('mesh %s missing' % label)
            continue
        _box, size = bounds_of(mesh)
        say('mesh %s size %.0f %.0f %.0f' % (label, size[0], size[1], size[2]))

    def spawn(cls, x, y, z, yaw=0.0):
        return eas.spawn_actor_from_class(cls, unreal.Vector(x, y, z), unreal.Rotator(0.0, 0.0, yaw))

    def tag(actor, label):
        actor.set_actor_label(label)
        actor.set_folder_path('DCC_V22')
        return actor

    def place_mesh(mesh, x, y, z, yaw, scale, label, collide):
        actor = tag(spawn(unreal.StaticMeshActor, x, y, z, yaw), label)
        comp = actor.static_mesh_component
        comp.set_static_mesh(mesh)
        comp.set_mobility(unreal.ComponentMobility.STATIC)
        if collide:
            comp.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS)
            comp.set_collision_profile_name('BlockAll')
        else:
            comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        actor.set_actor_scale3d(unreal.Vector(*scale))
        return actor

    def place_top(mesh, cx, cy, z_top, yaw, scale, label, collide):
        box, _size = bounds_of(mesh)
        az = z_top - box.max.z * scale[2]
        return place_mesh(mesh, cx, cy, az, yaw, scale, label, collide)

    def place_bottom(mesh, cx, cy, z_bottom, yaw, scale, label, collide):
        box, _size = bounds_of(mesh)
        az = z_bottom - box.min.z * scale[2]
        return place_mesh(mesh, cx, cy, az, yaw, scale, label, collide)

    def walk_box(label, x0, x1, y0, y1, z_top, thick=40.0):
        actor = tag(spawn(unreal.StaticMeshActor, (x0 + x1) / 2.0, (y0 + y1) / 2.0, z_top - thick / 2.0), label)
        comp = actor.static_mesh_component
        comp.set_static_mesh(cube)
        comp.set_mobility(unreal.ComponentMobility.STATIC)
        if stone is not None:
            comp.set_material(0, stone)
        comp.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS)
        comp.set_collision_profile_name('BlockAll')
        actor.set_actor_scale3d(unreal.Vector((x1 - x0) / 100.0, (y1 - y0) / 100.0, thick / 100.0))
        return actor

    def seal(label, x0, x1, y0, y1, z0, z1):
        """Invisible collision so a gap in the visual mesh cannot drop Carl out of the cavern."""
        actor = walk_box(label, x0, x1, y0, y1, z1, max(z1 - z0, 20.0))
        actor.set_actor_hidden_in_game(True)
        return actor

    def tile_floor(mesh, x0, x1, y0, y1, z_top, label):
        _box, size = bounds_of(mesh)
        step_x = size[0] if size[0] >= 180.0 else 320.0
        step_y = size[1] if size[1] >= 180.0 else 320.0
        sx = step_x / size[0]
        sy = step_y / size[1]
        sz = 28.0 / size[2]
        step_x *= 0.94
        step_y *= 0.94
        ix = 0
        x = x0 + step_x * 0.5
        while x < x1 + step_x * 0.2 and ix < 24:
            iy = 0
            y = y0 + step_y * 0.5
            while y < y1 + step_y * 0.2 and iy < 24:
                place_top(mesh, x, y, z_top + 1.0, 0.0, (sx, sy, sz), '%s_%d_%d' % (label, ix, iy), False)
                y += step_y
                iy += 1
            x += step_x
            ix += 1

    def platform(label, x0, x1, y0, y1, z_top):
        walk_box(label + '_Walk', x0, x1, y0, y1, z_top, 48.0)
        tile_floor(floor_mesh, x0, x1, y0, y1, z_top, label + '_Vis')

    def stone_ceiling(x0, x1, y0, y1, z_top, label):
        """Cubes, not the flat ceiling mesh. That mesh is single-sided, so from below it showed the sky."""
        step = 500.0
        ix = 0
        x = x0
        while x < x1 and ix < 16:
            iy = 0
            y = y0
            while y < y1 and iy < 16:
                walk_box(
                    '%s_%d_%d' % (label, ix, iy),
                    x, min(x + step, x1), y, min(y + step, y1),
                    z_top, 60.0,
                )
                y += step * 0.98
                iy += 1
            x += step * 0.98
            ix += 1

    def steps(label, x0, x1, y_low, z_low, y_high, z_high):
        """Walkable stairs along Y. Each rise stays under the default 45 cm step."""
        rise_total = z_high - z_low
        count = max(4, int(round(abs(rise_total) / 28.0)))
        rise = rise_total / float(count)
        run = y_high - y_low
        tread = run / float(count)
        cx = (x0 + x1) / 2.0
        for i in range(count):
            top = z_low + rise * float(i + 1)
            ya = y_low + tread * float(i)
            yb = y_low + tread * float(i + 1)
            box = walk_box('%s_%02d' % (label, i), x0, x1, min(ya, yb), max(ya, yb), top, max(abs(rise), 24.0))
            if edge_mesh is not None:
                box.set_actor_hidden_in_game(True)
                _ebox, esize = bounds_of(edge_mesh)
                place_bottom(
                    edge_mesh, cx, (ya + yb) / 2.0, top - abs(rise), 0.0,
                    (abs(x1 - x0) / esize[0], abs(tread) / esize[1], abs(rise) / esize[2]),
                    '%s_Vis_%02d' % (label, i), False,
                )

    def wall_run(label, x0, x1, y, z_bottom, z_top):
        """Wall runs along X. Mesh length is local Y, so yaw 90 turns that along X."""
        _box, size = bounds_of(wall_mesh)
        length = size[1]
        tall = size[2]
        span = max(z_top - z_bottom, 40.0)
        scale_z = 1.0 if span + 10.0 >= tall else span / tall
        step = length * 0.92
        height = tall * scale_z
        z = z_bottom
        layer = 0
        while z < z_top - 30.0 and layer < 6:
            x = x0
            index = 0
            while x < x1 - 10.0 and index < 40:
                place_bottom(
                    wall_mesh, x + step * 0.5, y, z, 90.0,
                    (1.0, 1.0, scale_z),
                    '%s_%d_%d' % (label, layer, index),
                    True,
                )
                x += step
                index += 1
            z += max(height * 0.92, 40.0)
            layer += 1

    def wall_run_y(label, x, y0, y1, z_bottom, z_top):
        """Wall runs along Y. Mesh length is already local Y, so yaw stays 0."""
        _box, size = bounds_of(wall_mesh)
        length = size[1]
        tall = size[2]
        span = max(z_top - z_bottom, 40.0)
        scale_z = 1.0 if span + 10.0 >= tall else span / tall
        step = length * 0.92
        height = tall * scale_z
        z = z_bottom
        layer = 0
        while z < z_top - 30.0 and layer < 6:
            y = y0
            index = 0
            while y < y1 - 10.0 and index < 40:
                place_bottom(
                    wall_mesh, x, y + step * 0.5, z, 0.0,
                    (1.0, 1.0, scale_z),
                    '%s_%d_%d' % (label, layer, index),
                    True,
                )
                y += step
                index += 1
            z += max(height * 0.92, 40.0)
            layer += 1

    def prop(mesh, x, y, z_bottom, yaw, height, label, collide=True):
        if mesh is None:
            return None
        _box, size = bounds_of(mesh)
        scale = height / size[2]
        return place_bottom(mesh, x, y, z_bottom, yaw, (scale, scale, scale), label, collide)

    def light(label, x, y, z, r, g, b, intensity, radius, shadows):
        actor = tag(spawn(unreal.PointLight, x, y, z), label)
        comp = actor.get_component_by_class(unreal.PointLightComponent)
        comp.set_mobility(unreal.ComponentMobility.MOVABLE)
        comp.set_editor_property('intensity', intensity)
        comp.set_editor_property('attenuation_radius', radius)
        comp.set_editor_property('light_color', unreal.Color(r=r, g=g, b=b, a=255))
        comp.set_editor_property('cast_shadows', shadows)
        comp.set_editor_property('specular_scale', 0.12)
        return actor

    # Cavern floor, then the broken street and the balcony. The street gap is open.
    platform('DCC_V22_Pit', -400, 4200, -2600, 2800, PIT_Z)
    platform('DCC_V22_West', -100, 1500, -700, 800, STREET_Z)
    platform('DCC_V22_East', 1780, 3900, -700, 800, STREET_Z)
    platform('DCC_V22_Balcony', 0, 3400, 1680, 2700, BALCONY_Z)
    # Chest-high climbs. The low block is 115 cm. The high block is 190 cm.
    platform('DCC_V22_MantleLow', 1050, 1480, 280, 720, 115.0)
    platform('DCC_V22_MantleHigh', 1280, 1580, 280, 560, 190.0)

    steps('DCC_V22_StairNorth', 150, 700, 800, STREET_Z, 1750, BALCONY_Z)
    steps('DCC_V22_StairSouth', 200, 750, -1550, PIT_Z, -700, STREET_Z)
    steps('DCC_V22_StairEast', 2800, 3400, -1650, PIT_Z, -700, STREET_Z)

    # Faces under the broken street so the pit reads as a drop, not a missing texture.
    seal('DCC_V22_SealGapW', 1460, 1520, -700, 800, PIT_Z, STREET_Z)
    seal('DCC_V22_SealGapE', 1760, 1820, -700, 800, PIT_Z, STREET_Z)
    # Outer shell. Hidden, so a hole in a wall mesh cannot drop him out of the map.
    seal('DCC_V22_ShellN', -500, 4300, 2740, 2860, PIT_Z, CEIL_Z)
    seal('DCC_V22_ShellS', -500, 4300, -2680, -2560, PIT_Z, CEIL_Z)
    seal('DCC_V22_ShellW', -520, -380, -2680, 2860, PIT_Z, CEIL_Z)
    seal('DCC_V22_ShellE', 4120, 4260, -2680, 2860, PIT_Z, CEIL_Z)
    seal('DCC_V22_ShellTop', -500, 4300, -2680, 2860, CEIL_Z - 40.0, CEIL_Z)

    wall_run('DCC_V22_WallN', -200, 4000, 2760, PIT_Z, CEIL_Z)
    wall_run('DCC_V22_WallS', -200, 4000, -2580, PIT_Z, CEIL_Z)
    # Stone faces on the drops, with gaps left for the stairs.
    wall_run('DCC_V22_CliffWestA', -100, 180, -730, PIT_Z, STREET_Z)
    wall_run('DCC_V22_CliffWestB', 770, 1500, -730, PIT_Z, STREET_Z)
    wall_run('DCC_V22_CliffEastA', 1780, 2780, -730, PIT_Z, STREET_Z)
    wall_run('DCC_V22_CliffEastB', 3420, 3900, -730, PIT_Z, STREET_Z)
    wall_run_y('DCC_V22_CliffGapW', 1530, -700, 800, PIT_Z, STREET_Z)
    wall_run_y('DCC_V22_CliffGapE', 1750, -700, 800, PIT_Z, STREET_Z)
    wall_run_y('DCC_V22_WallW', -420, -2500, 2700, PIT_Z, CEIL_Z)
    wall_run_y('DCC_V22_WallE', 4080, -2500, 2700, PIT_Z, CEIL_Z)
    stone_ceiling(-400, 4200, -2600, 2800, CEIL_Z, 'DCC_V22_Ceil')

    # Shop on the balcony. Open doorway faces south, toward the street.
    wall_run('DCC_V22_ShopWallN', 2300, 3350, 2620, BALCONY_Z, BALCONY_Z + 320.0)
    wall_run_y('DCC_V22_ShopWallW', 2340, 2000, 2660, BALCONY_Z, BALCONY_Z + 320.0)
    wall_run_y('DCC_V22_ShopWallE', 3280, 2000, 2660, BALCONY_Z, BALCONY_Z + 320.0)
    wall_run('DCC_V22_ShopWallSA', 2300, 2680, 2020, BALCONY_Z, BALCONY_Z + 320.0)
    wall_run('DCC_V22_ShopWallSB', 3040, 3350, 2020, BALCONY_Z, BALCONY_Z + 320.0)
    walk_box('DCC_V22_ShopLid', 2300, 3350, 1980, 2660, BALCONY_Z + 330.0, 24.0)
    if door_mesh is not None:
        _box, size = bounds_of(door_mesh)
        scale = 300.0 / size[2]
        place_bottom(door_mesh, 2860, 2020, BALCONY_Z, 0.0, (scale, scale, scale), 'DCC_V22_ShopDoor', False)
    if arch_mesh is not None:
        _box, size = bounds_of(arch_mesh)
        place_bottom(arch_mesh, 480, -520, STREET_Z, 0.0, (1.0, 1.0, 1.0), 'DCC_V22_Arch_0', False)
        place_bottom(arch_mesh, 2500, 520, STREET_Z, 180.0, (1.0, 1.0, 1.0), 'DCC_V22_Arch_1', False)

    if pillar_mesh is not None:
        for index, (px, py) in enumerate(((550, -420), (550, 480), (2400, -420), (2400, 480), (1600, -1800))):
            z = STREET_Z if py > -700 else PIT_Z
            prop(pillar_mesh, px, py, z, 0.0, 520.0, 'DCC_V22_Pillar_%d' % index)

    prop(table_mesh, 3000, 2400, BALCONY_Z, 0.0, 80.0, 'DCC_V22_ShopTable')
    prop(bench_mesh, 2780, 2360, BALCONY_Z, 90.0, 50.0, 'DCC_V22_ShopBench')
    prop(pot_mesh, 3180, 2480, BALCONY_Z, 20.0, 45.0, 'DCC_V22_ShopPot')
    prop(candle_mesh, 2920, 2420, BALCONY_Z + 80.0, 0.0, 18.0, 'DCC_V22_ShopCandle')
    prop(torch_mesh, 2420, 2300, BALCONY_Z + 160.0, 0.0, 70.0, 'DCC_V22_ShopTorch')
    prop(chain_mesh, 900, 200, CEIL_Z - 180.0, 0.0, 160.0, 'DCC_V22_Chain', False)
    prop(bones_mesh, 2100, -1900, PIT_Z, 30.0, 40.0, 'DCC_V22_Bones', False)
    if mound_mesh is not None:
        for index, (mx, my, mz) in enumerate((
            (1400, -500, STREET_Z), (1900, 500, STREET_Z), (800, -1900, PIT_Z), (2500, -2100, PIT_Z),
        )):
            prop(mound_mesh, mx, my, mz, index * 40.0, 70.0, 'DCC_V22_Rubble_%d' % index, False)
    if edge_mesh is not None:
        _box, size = bounds_of(edge_mesh)
        for index, ex in enumerate((1100, 2100, 3000)):
            place_bottom(edge_mesh, ex, -620, STREET_Z, 0.0, (1.0, 1.0, 1.0), 'DCC_V22_Lip_%d' % index, False)

    # Readable cave. Low specular so wet stone does not go chrome. Torches stay the warm pools.
    light('DCC_V22_FillWest', 700, 50, 280, 255, 186, 130, 700.0, 2200.0, False)
    light('DCC_V22_FillEast', 2800, 50, 280, 255, 186, 130, 700.0, 2200.0, False)
    light('DCC_V22_FillBalcony', 1600, 2200, 620, 255, 180, 120, 600.0, 2000.0, False)
    light('DCC_V22_FillPit', 1800, -1700, -200, 140, 150, 170, 400.0, 1800.0, False)
    for index, (lx, ly) in enumerate(((200, 200), (900, -200), (2300, 200), (3300, -200), (600, 2100))):
        z = BALCONY_Z + 180.0 if ly > 1500 else 220.0
        prop(torch_mesh, lx, ly, z - 40.0, 180.0, 70.0, 'DCC_V22_Torch_%d' % index)
        light('DCC_V22_TorchLight_%d' % index, lx, ly, z + 40.0, 255, 150, 70, 5500.0, 1600.0, True)
    light('DCC_V22_ShopLight', 2920, 2360, BALCONY_Z + 200.0, 255, 164, 70, 8000.0, 900.0, True)
    for index, (px, py) in enumerate(((900, -1800), (2000, -1400), (3000, -1900))):
        light('DCC_V22_PitLight_%d' % index, px, py, -220.0, 70, 170, 255, 7000.0, 1800.0, True)

    sun = tag(spawn(unreal.DirectionalLight, 0, 0, 200), 'DCC_V22_Sun')
    sun.set_actor_rotation(unreal.Rotator(0.0, -55.0, 35.0), False)
    sun_c = sun.get_component_by_class(unreal.DirectionalLightComponent)
    sun_c.set_mobility(unreal.ComponentMobility.MOVABLE)
    sun_c.set_editor_property('intensity', 0.08)
    sun_c.set_editor_property('cast_shadows', False)
    sun_c.set_editor_property('specular_scale', 0.02)
    sun_c.set_editor_property('light_color', unreal.Color(r=255, g=214, b=170, a=255))
    sun_c.set_editor_property('atmosphere_sun_light', False)

    sky = tag(spawn(unreal.SkyLight, 0, 0, 400), 'DCC_V22_Sky')
    sky_c = sky.get_component_by_class(unreal.SkyLightComponent)
    sky_c.set_mobility(unreal.ComponentMobility.MOVABLE)
    sky_c.set_editor_property('intensity', 0.25)
    sky_c.set_editor_property('real_time_capture', False)
    sky_c.set_editor_property('lower_hemisphere_is_black', False)

    fog = tag(spawn(unreal.ExponentialHeightFog, 0, 0, 0), 'DCC_V22_Fog')
    fog_c = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
    fog_c.set_editor_property('fog_density', 0.012)
    fog_c.set_editor_property('fog_inscattering_luminance', unreal.LinearColor(0.035, 0.04, 0.055, 1.0))

    post = tag(spawn(unreal.PostProcessVolume, 0, 0, 0), 'DCC_V22_Post')
    post.set_editor_property('unbound', True)
    settings = post.get_editor_property('settings')
    for key, val in (
        ('auto_exposure_bias', 0.15),
        ('auto_exposure_min_brightness', -0.6),
        ('auto_exposure_max_brightness', 2.2),
        ('bloom_intensity', 0.2),
    ):
        settings.set_editor_property('override_' + key, True)
        settings.set_editor_property(key, val)
    post.set_editor_property('settings', settings)

    def ambient(label, path, x, y, z, volume):
        sound = load(path)
        if sound is None:
            say('skip sound ' + path)
            return
        actor = tag(spawn(unreal.AmbientSound, x, y, z), label)
        comp = actor.get_component_by_class(unreal.AudioComponent)
        comp.set_sound(sound)
        comp.set_editor_property('volume_multiplier', volume)

    ambient('DCC_V22_Wind', '/Game/SoulCave/Sound/Wav/AmbientLooping/CaveWind13', 700, 200, 200, 0.22)
    ambient('DCC_V22_Drip', '/Game/SoulCave/Sound/Wav/AmbientLooping/WaterDrips02', 1800, -1500, -200, 0.3)
    ambient('DCC_V22_Cave', '/Game/Dungeon/Audio/S_Cave_Audio', 2400, 400, 200, 0.08)

    start = tag(spawn(unreal.PlayerStart, 220, 0, 160, 0.0), 'DCC_V22_PlayerStart')
    start.set_actor_rotation(unreal.Rotator(0.0, 0.0, 0.0), False)

    game_mode = unreal.load_class(None, '/Script/DCC_Unreal_poc.DCCGameMode')
    if game_mode is None:
        raise RuntimeError('DCCGameMode missing')
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    world.get_world_settings().set_editor_property('default_game_mode', game_mode)

    level_ss.save_current_level()
    labels = [a.get_actor_label() for a in eas.get_all_level_actors() if a.get_actor_label().startswith('DCC_V22_')]
    need_names = [
        'DCC_V22_PlayerStart', 'DCC_V22_PitLight_0', 'DCC_V22_ShopLight',
        'DCC_V22_StairNorth_00', 'DCC_V22_MantleLow_Walk', 'DCC_V22_West_Walk',
    ]
    missing = [name for name in need_names if name not in labels]
    say('placed %d v22 actors' % len(labels))
    if missing:
        finish('BUILT but missing ' + ', '.join(missing))
    else:
        finish('OK placed %d v22 actors' % len(labels))
except SystemExit:
    pass
except Exception:
    finish(traceback.format_exc())
