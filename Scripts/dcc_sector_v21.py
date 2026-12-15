"""Build the first Floor 1 piece on a new level, L_DCC_HybridWorld_v21.

West stair, the west hall, the north hall as far as Mordecai and one bathroom,
then the goblin neighborhood (fight, workshop, safe room, boss). v20 is only
duplicated so the new level has a world. Its actors are removed. v20 is not saved.

The saved v21 level was edited in the editor after the first build. Do not
rebuild while that umap exists. The live level also has half-arches, stone
caps over the doors, and brighter shadow-casting lights. This script now
keeps the rooms from overlapping and builds thicker walls. It does not yet
rebuild the half-arches or those lights.
"""
import os
import json
import traceback
import unreal

SRC = '/Game/DCC/L_DCC_HybridWorld_v20'
DST = '/Game/DCC/L_DCC_HybridWorld_v21'
REPORT = os.path.join(unreal.Paths.project_saved_dir(), 'DCC_v21_build.txt')
VEC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dcc_sector_v21.json')
P = '/Game/Dungeon/Meshes/Props/'
LINES = []
PLACED = []

H = 420.0
KEEP = {
    'WorldSettings', 'Brush', 'DefaultPhysicsVolume', 'AbstractNavData',
    'GameplayDebuggerPlayerManager', 'ChaosDebugDrawActor',
}


def say(msg):
    LINES.append(str(msg))
    unreal.log('[DCC21] ' + str(msg))


def finish(msg):
    say(msg)
    with open(REPORT, 'w', encoding='utf-8') as handle:
        handle.write('\n'.join(LINES) + '\n')
    unreal.SystemLibrary.execute_console_command(None, 'QUIT_EDITOR')


try:
    if unreal.EditorAssetLibrary.does_asset_exist(DST):
        finish('ABORT: v21 already exists')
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
    if 'L_DCC_HybridWorld_v21' not in current:
        finish('ABORT: loaded ' + current)
        raise SystemExit

    removed = 0
    for actor in list(eas.get_all_level_actors()):
        if actor.get_class().get_name() in KEEP:
            continue
        actor.destroy_actor()
        removed += 1
    say('removed %d actors from the v21 copy' % removed)

    classes = {}
    for key in ('DCCGameMode', 'DCCGuildmaster', 'DCCSafeRoom', 'DCCBossRoom', 'DCCEnemy', 'DCCLootBox'):
        classes[key] = unreal.load_class(None, '/Script/DCC_Unreal_poc.' + key)
        if classes[key] is None:
            finish('ABORT: missing class ' + key)
            raise SystemExit

    def load(path):
        asset = unreal.EditorAssetLibrary.load_asset(path)
        if asset is None:
            raise RuntimeError('missing ' + path)
        return asset

    def load_opt(path):
        return unreal.EditorAssetLibrary.load_asset(path)

    meshes = {
        'Ground': load(P + 'SM_Ground.SM_Ground'),
        'Wall': load(P + 'SM_Wall_00.SM_Wall_00'),
        'Arch': load(P + 'SM_Arch.SM_Arch'),
        'Torch': load(P + 'SM_Torch.SM_Torch'),
        'Door': load(P + 'SM_Dungeon_door.SM_Dungeon_door'),
        'WC': load(P + 'SM_Dungeon_wc.SM_Dungeon_wc'),
        'Bed': load(P + 'SM_Dungeon_bed.SM_Dungeon_bed'),
        'Bowl': load(P + 'SM_Dungeon_bowl.SM_Dungeon_bowl'),
        'Bench': load(P + 'SM_Dungeon_bench.SM_Dungeon_bench'),
        'Chair': load(P + 'SM_Scribe_Chair.SM_Scribe_Chair'),
        'Table': load('/Game/Dungeon/Medieval_Tavern_Props/Meshes/SM_Table.SM_Table'),
        'Cube': load('/Engine/BasicShapes/Cube.Cube'),
    }
    optional = {
        'Pot': '/Game/MedievalDungeon/Meshes/Props/SM_Pot_A_Complete.SM_Pot_A_Complete',
        'Chain': '/Game/MedievalDungeon/Meshes/Props/SM_Decor_Chains_A.SM_Decor_Chains_A',
        'Candle': '/Game/MedievalDungeon/Meshes/Props/SM_Candle.SM_Candle',
        'Mound': '/Game/MedievalDungeon/Meshes/Props/SM_Dirt_Mound_A.SM_Dirt_Mound_A',
        'Cage': '/Game/MedievalDungeon/Meshes/Props/SM_Gibbet_Cage.SM_Gibbet_Cage',
    }
    for key, path in optional.items():
        asset = load_opt(path)
        if asset is not None:
            meshes[key] = asset
            say('prop ' + key)
        else:
            say('skip prop ' + key)
    stone = meshes['Ground'].get_material(0)

    def remember(actor, kind):
        loc = actor.get_actor_location()
        PLACED.append({
            'label': actor.get_actor_label(),
            'kind': kind,
            'loc': [round(loc.x, 1), round(loc.y, 1), round(loc.z, 1)],
        })

    def mesh_actor(mesh, x, y, z, yaw, scale, label):
        actor = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x, y, z), unreal.Rotator(0, 0, yaw))
        actor.set_actor_label(label)
        comp = actor.static_mesh_component
        comp.set_static_mesh(mesh)
        comp.set_mobility(unreal.ComponentMobility.STATIC)
        comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        actor.set_actor_scale3d(unreal.Vector(*scale))
        actor.set_folder_path('DCC_V21')
        remember(actor, mesh.get_name())
        return actor

    def fit(mesh, x, y, yaw, height, label):
        bounds = mesh.get_bounding_box()
        tall = max(bounds.max.z - bounds.min.z, 1.0)
        scale = height / tall
        return mesh_actor(mesh, x, y, -bounds.min.z * scale, yaw, (scale, scale, scale), label)

    def box(label, x0, x1, y0, y1, z0, z1, material=None):
        actor = eas.spawn_actor_from_class(
            unreal.StaticMeshActor, unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
        actor.set_actor_label(label)
        comp = actor.static_mesh_component
        comp.set_static_mesh(meshes['Cube'])
        comp.set_mobility(unreal.ComponentMobility.STATIC)
        if material is not None:
            comp.set_material(0, material)
        else:
            comp.set_material(0, stone)
        actor.set_actor_scale3d(unreal.Vector((x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0))
        actor.set_folder_path('DCC_V21')
        remember(actor, 'box')
        return actor

    def light(label, x, y, z, r, g, b, intensity, radius):
        actor = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
        actor.set_actor_label(label)
        actor.set_folder_path('DCC_V21')
        comp = actor.get_component_by_class(unreal.PointLightComponent)
        comp.set_mobility(unreal.ComponentMobility.MOVABLE)
        comp.set_editor_property('intensity', intensity)
        comp.set_editor_property('attenuation_radius', radius)
        comp.set_editor_property('light_color', unreal.Color(r=r, g=g, b=b, a=255))
        comp.set_editor_property('cast_shadows', True)
        comp.set_editor_property('specular_scale', 0.25)
        remember(actor, 'light')
        return actor

    def torch(label, x, y, z, yaw):
        mesh_actor(meshes['Torch'], x, y, z, yaw, (1.3, 1.3, 1.3), label)
        light(label + '_L', x, y, z + 30, 255, 148, 64, 2800.0, 1800.0)

    def floor_tile(label, x0, x1, y0, y1, z=0.0):
        box(label + '_Col', x0, x1, y0, y1, z - 30, z)
        cx = (x0 + x1) / 2
        cy = (y0 + y1) / 2
        mesh_actor(
            meshes['Ground'], cx, cy, z, 0,
            (max(x1 - x0, 50) / 240.0, max(y1 - y0, 50) / 240.0, 1),
            label)
        mesh_actor(
            meshes['Ground'], cx, cy, z + H, 0,
            (max(x1 - x0, 50) / 240.0, max(y1 - y0, 50) / 240.0, -1),
            label + '_Ceil')

    def spans(a0, a1, gaps):
        cuts = [(a0, a1)]
        for g0, g1 in gaps:
            nxt = []
            for s0, s1 in cuts:
                if g1 <= s0 or g0 >= s1:
                    nxt.append((s0, s1))
                else:
                    if s0 < g0:
                        nxt.append((s0, min(g0, s1)))
                    if g1 < s1:
                        nxt.append((max(g1, s0), s1))
            cuts = nxt
        return [pair for pair in cuts if pair[1] - pair[0] > 30]

    def wall_along_y(label, x, y0, y1, gaps):
        for index, (s0, s1) in enumerate(spans(y0, y1, gaps)):
            box('%s_%d' % (label, index), x - 65, x + 65, s0, s1, 0, H + 40)
            step = 480.0
            y = s0 + step / 2
            n = 0
            while y < s1:
                mesh_actor(meshes['Wall'], x, y, 0, 90, (0.75, 0.75, H / 503.0), '%s_V_%d_%d' % (label, index, n))
                y += step
                n += 1

    def wall_along_x(label, y, x0, x1, gaps):
        for index, (s0, s1) in enumerate(spans(x0, x1, gaps)):
            box('%s_%d' % (label, index), s0, s1, y - 65, y + 65, 0, H + 40)
            step = 480.0
            x = s0 + step / 2
            n = 0
            while x < s1:
                mesh_actor(meshes['Wall'], x, y, 0, 0, (0.75, 0.75, H / 503.0), '%s_V_%d_%d' % (label, index, n))
                x += step
                n += 1

    def archway(label, axis, wall, start, end, torch_at):
        bounds = meshes['Arch'].get_bounding_box()
        minx, maxx = bounds.min.x, bounds.max.x
        miny, maxy = bounds.min.y, bounds.max.y
        minz = bounds.min.z
        sx = (end - start) / max(maxx - minx, 1.0)
        sy = 0.85
        sz = H / max(bounds.max.z - minz, 1.0)
        local_cx = (minx + maxx) * 0.5 * sx
        local_cy = (miny + maxy) * 0.5 * sy
        if axis == 'y':
            ax = (start + end) * 0.5 - local_cx
            ay = wall - local_cy
            yaw = 0.0
        else:
            ax = wall + local_cy
            ay = (start + end) * 0.5 - local_cx
            yaw = 90.0
        mesh_actor(meshes['Arch'], ax, ay, -minz * sz, yaw, (sx, sy, sz), label + '_A')
        tx, ty, tyaw = torch_at
        torch(label + '_Torch', tx, ty, 200, tyaw)

    # West hall, north hall, and the corner they share.
    floor_tile('DCC_V21_WestFloor', 0, 800, -700, 2400)
    floor_tile('DCC_V21_NorthFloor', 0, 4800, 2400, 3200)
    # Stair down into the hall, from the south.
    for i in range(12):
        y0 = -1108 + i * 34
        z0 = 149 - i * 15
        box('DCC_V21_Step_%02d' % i, 180, 620, y0, y0 + 34, z0, z0 + 15, stone)
    box('DCC_V21_Landing', 120, 680, -1220, -1108, 149, 169, stone)
    start = eas.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(400, -1160, 260), unreal.Rotator(0, 0, 90))
    start.set_actor_label('DCC_V21_PlayerStart')
    start.set_folder_path('DCC_V21')
    remember(start, 'player')

    # West hall walls. East wall opens into the goblin passage. North opens into the north hall.
    wall_along_y('DCC_V21_WestOuter', 0, -700, 3200, [(500, 1500)])
    wall_along_y('DCC_V21_WestInner', 800, -700, 2400, [(850, 1250)])
    wall_along_x('DCC_V21_WestSouth', -700, 0, 800, [(160, 640)])
    # North hall walls. South wall opens to Mordecai and the bathroom.
    wall_along_x('DCC_V21_NorthOuter', 3200, 0, 4800, [])
    wall_along_x('DCC_V21_NorthInner', 2400, 800, 4800, [(1400, 1800), (3400, 3800)])
    wall_along_y('DCC_V21_NorthEnd', 4800, 2400, 3200, [])

    archway('DCC_V21_GoblinDoor', 'x', 800, 850, 1250, (760, 1320, 90))
    archway('DCC_V21_GuildDoor', 'y', 2400, 1400, 1800, (1320, 2460, 0))
    archway('DCC_V21_BathDoor', 'y', 2400, 3400, 3800, (3880, 2460, 0))

    # Blue pit beside the west hall, seen over a low lip.
    box('DCC_V21_PitFloor', -900, -40, 400, 1900, -340, -300, stone)
    box('DCC_V21_PitSouth', -900, -40, 380, 420, -300, 40, stone)
    box('DCC_V21_PitNorth', -900, -40, 1880, 1920, -300, 40, stone)
    box('DCC_V21_PitWest', -920, -880, 400, 1900, -300, 40, stone)
    box('DCC_V21_PitLip', -40, 40, 400, 1900, 0, 110, stone)
    for i, py in enumerate((700, 1100, 1500)):
        light('DCC_V21_PitLight_%d' % i, -450, py, -180, 90, 160, 255, 2800.0, 1600.0)
    if 'Mound' in meshes:
        fit(meshes['Mound'], -500, 900, 20, 40, 'DCC_V21_PitRubble')

    # Mordecai, off the north hall. Stops at the fight room's north wall.
    floor_tile('DCC_V21_GuildFloor', 1100, 2100, 1900, 2400)
    wall_along_y('DCC_V21_GuildWest', 1100, 1900, 2400, [])
    wall_along_y('DCC_V21_GuildEast', 2100, 1900, 2400, [])
    wall_along_x('DCC_V21_GuildSouth', 1900, 1100, 1600, [])
    fit(meshes['Table'], 1600, 2150, 0, 80, 'DCC_V21_GuildTable')
    fit(meshes['Bench'], 1450, 2050, 0, 50, 'DCC_V21_GuildBenchL')
    fit(meshes['Bench'], 1750, 2050, 0, 50, 'DCC_V21_GuildBenchR')
    fit(meshes['Chair'], 1600, 2100, 180, 110, 'DCC_V21_GuildChair')
    light('DCC_V21_GuildLight', 1600, 2150, 230, 255, 148, 64, 2800.0, 1800.0)
    guild = eas.spawn_actor_from_class(classes['DCCGuildmaster'], unreal.Vector(1600, 2050, 90))
    guild.set_actor_label('DCC_V21_Guildmaster')
    guild.set_folder_path('DCC_V21')
    remember(guild, 'guildmaster')

    # Bathroom. A toilet behind a shop-style door. Not a safe room.
    # Shares the boss room's north wall and the fight room's east wall.
    floor_tile('DCC_V21_BathFloor', 3400, 4100, 1800, 2400)
    wall_along_y('DCC_V21_BathWest', 3400, 1900, 2400, [])
    wall_along_y('DCC_V21_BathEast', 4100, 1800, 2400, [])
    fit(meshes['WC'], 3900, 1900, 180, 90, 'DCC_V21_BathWC')
    fit(meshes['Door'], 3600, 2280, 90, 230, 'DCC_V21_BathShopDoor')
    if 'Candle' in meshes:
        fit(meshes['Candle'], 3600, 2000, 0, 35, 'DCC_V21_BathCandle')
    light('DCC_V21_BathLight', 3700, 2000, 180, 200, 214, 235, 3500.0, 1100.0)

    # Goblin neighborhood.
    floor_tile('DCC_V21_PassFloor', 800, 1600, 800, 1400)
    floor_tile('DCC_V21_FightFloor', 1600, 3400, 300, 1900)
    floor_tile('DCC_V21_WorkFloor', 2100, 3100, 1900, 2400)
    floor_tile('DCC_V21_SafeFloor', 1600, 2700, -500, 300)
    floor_tile('DCC_V21_BossFloor', 3400, 5000, 400, 1800)

    wall_along_x('DCC_V21_PassNorth', 1400, 800, 1600, [])
    wall_along_x('DCC_V21_PassSouth', 800, 800, 1600, [])
    wall_along_y('DCC_V21_FightWest', 1600, 300, 1900, [(800, 1400)])
    wall_along_x('DCC_V21_FightNorth', 1900, 1600, 3400, [(2100, 2500)])
    wall_along_x('DCC_V21_FightSouth', 300, 1600, 3400, [(1900, 2300)])
    wall_along_y('DCC_V21_FightEast', 3400, 300, 1900, [(900, 1300)])
    archway('DCC_V21_WorkDoor', 'y', 1900, 2100, 2500, (2020, 1840, 0))
    archway('DCC_V21_SafeDoor', 'y', 300, 1900, 2300, (1820, 360, 180))
    archway('DCC_V21_BossArch', 'x', 3400, 900, 1300, (3360, 1380, 90))

    # Workshop stops at the north hall and at Mordecai's east wall.
    wall_along_y('DCC_V21_WorkEast', 3100, 1900, 2400, [])
    fit(meshes['Table'], 2500, 2150, 30, 75, 'DCC_V21_WorkTable')
    fit(meshes['Bench'], 2200, 2150, 0, 48, 'DCC_V21_WorkBench')
    if 'Pot' in meshes:
        fit(meshes['Pot'], 2700, 2200, 15, 55, 'DCC_V21_WorkPot')
    if 'Chain' in meshes:
        fit(meshes['Chain'], 2500, 2100, 0, 120, 'DCC_V21_WorkChain')
    if 'Cage' in meshes:
        fit(meshes['Cage'], 2900, 2100, 40, 160, 'DCC_V21_WorkCage')
    light('DCC_V21_WorkLight', 2500, 2150, 220, 255, 148, 64, 2800.0, 1800.0)

    wall_along_y('DCC_V21_SafeWest', 1600, -500, 300, [])
    wall_along_y('DCC_V21_SafeEast', 2700, -500, 300, [])
    wall_along_x('DCC_V21_SafeSouth', -500, 1600, 2700, [])
    fit(meshes['Bed'], 1900, -200, 0, 70, 'DCC_V21_SafeBed')
    fit(meshes['Bench'], 2400, -150, 90, 50, 'DCC_V21_SafeBench')
    fit(meshes['Bowl'], 2500, 80, 0, 28, 'DCC_V21_SafeBowl')
    light('DCC_V21_SafeLight', 2100, -50, 200, 170, 200, 150, 4000.0, 1400.0)
    safe = eas.spawn_actor_from_class(classes['DCCSafeRoom'], unreal.Vector(2150, -80, 150))
    safe.set_actor_label('DCC_V21_SafeRoom')
    safe.set_folder_path('DCC_V21')
    safe.get_editor_property('zone').set_box_extent(unreal.Vector(480, 340, 220))
    remember(safe, 'saferoom')
    box_actor = eas.spawn_actor_from_class(classes['DCCLootBox'], unreal.Vector(2350, 40, 40))
    box_actor.set_actor_label('DCC_V21_SafeBox')
    box_actor.set_folder_path('DCC_V21')
    box_actor.set_editor_property('item_id', unreal.Name('BronzeBox'))
    remember(box_actor, 'loot')

    wall_along_y('DCC_V21_BossEast', 5000, 400, 1800, [])
    wall_along_x('DCC_V21_BossNorth', 1800, 3400, 5000, [])
    wall_along_x('DCC_V21_BossSouth', 400, 3400, 5000, [])
    boss_door = fit(meshes['Door'], 3400, 1100, 90, 240, 'DCC_V21_BossDoor')
    boss_door.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS)
    boss_door.set_editor_property('tags', [unreal.Name('DCCBossDoor')])
    light('DCC_V21_BossLight', 4200, 1100, 240, 255, 96, 48, 3200.0, 1800.0)
    room = eas.spawn_actor_from_class(classes['DCCBossRoom'], unreal.Vector(4200, 1100, 200))
    room.set_actor_label('DCC_V21_BossRoom')
    room.set_folder_path('DCC_V21')
    room.get_editor_property('trigger').set_box_extent(unreal.Vector(700, 600, 250))
    room.get_editor_property('boss_spawn').set_relative_location(unreal.Vector(200, 0, -80), False, False)
    room.set_editor_property('neighbourhood_name', 'Goblin Quarter')
    remember(room, 'bossroom')

    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'goblin_variants.py'), encoding='utf-8').read())
    for index, (gx, gy) in enumerate(((2100, 900), (2500, 1300), (2900, 800))):
        gob = eas.spawn_actor_from_class(classes['DCCEnemy'], unreal.Vector(gx, gy, 120), unreal.Rotator(0, 0, 180))
        gob.set_actor_label('DCC_V21_Goblin_%d' % (index + 1))
        gob.set_folder_path('DCC_V21')
        apply(gob, 'lurk')
        remember(gob, 'goblin')

    # Extra warm lights down the halls so the walk is readable and still dark.
    for index, (lx, ly, yaw) in enumerate((
        (770, 200, 90), (770, 700, 90), (770, 2000, 90),
        (1100, 3170, 180), (2800, 2430, 0), (4200, 3170, 180),
    )):
        torch('DCC_V21_HallTorch_%d' % index, lx, ly, 200, yaw)
    light('DCC_V21_StairLight', 400, -1000, 260, 255, 148, 64, 2600.0, 1400.0)
    light('DCC_V21_FightLight', 2500, 1050, 280, 255, 148, 64, 3600.0, 2000.0)
    light('DCC_V21_PassLight', 1200, 1100, 260, 255, 148, 64, 2400.0, 1400.0)

    sky = eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 400))
    sky.set_actor_label('DCC_V21_Sky')
    sky.set_folder_path('DCC_V21')
    sky_c = sky.get_component_by_class(unreal.SkyLightComponent)
    sky_c.set_mobility(unreal.ComponentMobility.MOVABLE)
    sky_c.set_editor_property('intensity', 0.35)
    remember(sky, 'sky')
    fog = eas.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0))
    fog.set_actor_label('DCC_V21_Fog')
    fog.set_folder_path('DCC_V21')
    fog_c = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
    fog_c.set_editor_property('fog_density', 0.004)
    fog_c.set_editor_property('fog_inscattering_luminance', unreal.LinearColor(0.015, 0.02, 0.035, 1.0))
    remember(fog, 'fog')
    post = eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
    post.set_actor_label('DCC_V21_Post')
    post.set_folder_path('DCC_V21')
    post.set_editor_property('unbound', True)
    settings = post.get_editor_property('settings')
    for key, val in (('auto_exposure_bias', -0.35), ('auto_exposure_min_brightness', -2.0), ('auto_exposure_max_brightness', 4.0)):
        settings.set_editor_property('override_' + key, True)
        settings.set_editor_property(key, val)
    post.set_editor_property('settings', settings)
    remember(post, 'post')

    def ambient(label, path, x, y, z, volume):
        sound = load_opt(path)
        if sound is None:
            say('skip sound ' + path)
            return
        actor = eas.spawn_actor_from_class(unreal.AmbientSound, unreal.Vector(x, y, z))
        actor.set_actor_label(label)
        actor.set_folder_path('DCC_V21')
        comp = actor.get_component_by_class(unreal.AudioComponent)
        comp.set_sound(sound)
        comp.set_editor_property('volume_multiplier', volume)
        remember(actor, 'ambient')

    ambient('DCC_V21_Wind', '/Game/SoulCave/Sound/Wav/AmbientLooping/CaveWind13', 400, 800, 220, 0.2)
    ambient('DCC_V21_Drip', '/Game/SoulCave/Sound/Wav/AmbientLooping/WaterDrips02', -400, 1100, -100, 0.28)
    ambient('DCC_V21_Bed', '/Game/Dungeon/Audio/S_Cave_Audio', 2400, 1000, 200, 0.07)
    welcome = load_opt('/Game/DCC/Audio/Voice/SW_Voice_WelcomeFloor')
    if welcome is not None:
        actor = eas.spawn_actor_from_class(unreal.AmbientSound, unreal.Vector(400, -1100, 220))
        actor.set_actor_label('DCC_V21_Welcome')
        actor.set_folder_path('DCC_V21')
        comp = actor.get_component_by_class(unreal.AudioComponent)
        comp.set_sound(welcome)
        comp.set_editor_property('volume_multiplier', 1.0)
        comp.set_editor_property('suppress_subtitles', True)
        remember(actor, 'welcome')

    pad_cls = unreal.EditorAssetLibrary.load_blueprint_class('/Game/DCC/Audio/BP_DCC_VoicePad')
    if pad_cls is not None:
        for label, path, loc in (
            ('DCC_V21_VoiceGuild', '/Game/DCC/Audio/Voice/SW_Voice_Guildmaster', (1600, 2000, 110)),
            ('DCC_V21_VoiceSafe', '/Game/DCC/Audio/Voice/SW_Voice_SafeZone', (2100, 0, 110)),
        ):
            sound = load(path)
            pad = eas.spawn_actor_from_class(pad_cls, unreal.Vector(*loc))
            pad.set_actor_label(label)
            pad.set_folder_path('DCC_V21')
            pad.set_editor_property('Line', sound)
            box = pad.get_component_by_class(unreal.BoxComponent)
            box.set_box_extent(unreal.Vector(180, 180, 150), True)
            remember(pad, 'voice')
    else:
        say('voice pad blueprint missing')

    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    world.get_world_settings().set_editor_property('default_game_mode', classes['DCCGameMode'])

    with open(VEC, 'w', encoding='utf-8') as handle:
        json.dump({'level': DST, 'units': 'cm', 'placed': PLACED}, handle, indent=2)
    level_ss.save_current_level()
    labels = [a.get_actor_label() for a in eas.get_all_level_actors() if a.get_actor_label().startswith('DCC_V21_')]
    need = ['DCC_V21_PlayerStart', 'DCC_V21_Guildmaster', 'DCC_V21_BathWC', 'DCC_V21_SafeRoom', 'DCC_V21_BossRoom', 'DCC_V21_Goblin_3', 'DCC_V21_PitLight_0']
    missing = [name for name in need if name not in labels]
    if missing:
        finish('BUILT but missing ' + ', '.join(missing))
    else:
        finish('OK placed %d v21 actors' % len(labels))
except SystemExit:
    pass
except Exception:
    finish(traceback.format_exc())
