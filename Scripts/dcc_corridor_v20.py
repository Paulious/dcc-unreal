"""Build L_DCC_HybridWorld_v20 from Scripts/dcc_corridor_v20_vectors.json.

A straight built corridor, a stair at the west end, a guild room, and a restroom.
Pack meshes are visual. Collision is engine cubes. v17, v18 and v19 are not opened.
Writes the placed transforms back into the same JSON under "placed".
"""
import json
import os
import unreal

LEVEL = '/Game/DCC/L_DCC_HybridWorld_v20'
VEC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dcc_corridor_v20_vectors.json')
P = '/Game/Dungeon/Meshes/Props/'
CUBE = '/Engine/BasicShapes/Cube.Cube'
MOD = 512.0
WALL_Y = 262.0
WALL_S = 0.8
H = 402.0
ARCH_P = 133.2
FILL = 66.0
FILL_AT = 243.0

with open(VEC, 'r', encoding='utf-8') as f:
    SPEC = json.load(f)

lvl = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
current = lvl.get_current_level().get_path_name()
if 'L_DCC_HybridWorld_v20' not in current:
    raise RuntimeError('refusing to build, current level is ' + current)
if any(a.get_actor_label().startswith('DCC_V20_') for a in eas.get_all_level_actors()):
    raise RuntimeError('v20 actors already present')

def load(path):
    asset = unreal.EditorAssetLibrary.load_asset(path)
    if asset is None:
        raise RuntimeError('missing ' + path)
    return asset

meshes = {
    'Ground': load(P + 'SM_Ground.SM_Ground'),
    'Wall0': load(P + 'SM_Wall_00.SM_Wall_00'),
    'Wall1': load(P + 'SM_Wall_01.SM_Wall_01'),
    'Arch': load(P + 'SM_Arch.SM_Arch'),
    'Torch': load(P + 'SM_Torch.SM_Torch'),
    'Door': load(P + 'SM_Dungeon_door.SM_Dungeon_door'),
    'WC': load(P + 'SM_Dungeon_wc.SM_Dungeon_wc'),
    'Bed': load(P + 'SM_Dungeon_bed.SM_Dungeon_bed'),
    'Bowl': load(P + 'SM_Dungeon_bowl.SM_Dungeon_bowl'),
    'Bench': load(P + 'SM_Dungeon_bench.SM_Dungeon_bench'),
    'Chair': load(P + 'SM_Scribe_Chair.SM_Scribe_Chair'),
    'Table': load('/Game/Dungeon/Medieval_Tavern_Props/Meshes/SM_Table.SM_Table'),
    'Cube': load(CUBE),
}
stone = meshes['Ground'].get_material(0)
placed = []


def remember(actor, kind):
    loc = actor.get_actor_location()
    sc = actor.get_actor_scale3d()
    rot = actor.get_actor_rotation()
    placed.append({
        'label': actor.get_actor_label(),
        'kind': kind,
        'loc': [round(loc.x, 1), round(loc.y, 1), round(loc.z, 1)],
        'yaw': round(rot.yaw, 1),
        'scale': [round(sc.x, 3), round(sc.y, 3), round(sc.z, 3)],
    })


def mesh_actor(mesh, x, y, z, yaw, scale, label):
    actor = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x, y, z), unreal.Rotator(0, 0, yaw))
    actor.set_actor_label(label)
    comp = actor.static_mesh_component
    comp.set_static_mesh(mesh)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    actor.set_actor_scale3d(unreal.Vector(*scale))
    actor.set_folder_path('DCC_V20')
    remember(actor, mesh.get_name())
    return actor


def box(label, x0, x1, y0, y1, z0, z1, material=None):
    actor = eas.spawn_actor_from_class(
        unreal.StaticMeshActor, unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    actor.set_actor_label(label)
    comp = actor.static_mesh_component
    comp.set_static_mesh(meshes['Cube'])
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    if material is not None:
        comp.set_material(0, material)
    actor.set_actor_scale3d(unreal.Vector((x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0))
    actor.set_folder_path('DCC_V20')
    remember(actor, 'collision' if material is None else 'step')
    return actor


def fit(mesh, x, y, yaw, height, label):
    bounds = mesh.get_bounding_box()
    tall = max(bounds.max.z - bounds.min.z, 1.0)
    scale = height / tall
    actor = mesh_actor(mesh, x, y, -bounds.min.z * scale, yaw, (scale, scale, scale), label)
    return actor


def cx(i):
    return 256.0 + i * MOD


# Floor, ceiling, and one walk slab under the whole slice.
for i in range(8):
    x = cx(i)
    mesh_actor(meshes['Ground'], x, 0, -0.3 * (i % 2), 0, (MOD / 240.0, 450.0 / 240.0, 1), 'DCC_V20_Floor_%d' % i)
    mesh_actor(meshes['Ground'], x, 0, H + 0.3 * (i % 2), 0, (MOD / 240.0, 450.0 / 240.0, -1), 'DCC_V20_Ceil_%d' % i)
box('DCC_V20_WalkSlab', -900, 4300, -900, 900, -40, -5)

doors = {1: 1, 3: -1}  # module -> side (+1 north guild, -1 south restroom)
for i in range(8):
    x = cx(i)
    for side in (1, -1):
        y = side * WALL_Y
        if doors.get(i) == side:
            for sgn in (-1, 1):
                yw = 180.0 if sgn > 0 else 0.0
                mesh_actor(meshes['Arch'], x + sgn * ARCH_P, y, 0, yw, (0.8, 0.8, H / 503.0),
                           'DCC_V20_Arch_%d_%d_%d' % (i, side, sgn))
                mesh_actor(meshes['Wall0'], x + sgn * FILL_AT, y, 0, 0, (FILL / 641.0, 124.0 / 155.0, H / 503.0),
                           'DCC_V20_Fill_%d_%d_%d' % (i, side, sgn))
            half = 100.0
            box('DCC_V20_Jamb_%d_%d_a' % (i, side), x - MOD / 2, x - half, y - 20, y + 20, 0, H)
            box('DCC_V20_Jamb_%d_%d_b' % (i, side), x + half, x + MOD / 2, y - 20, y + 20, 0, H)
            box('DCC_V20_Lintel_%d_%d' % (i, side), x - MOD / 2, x + MOD / 2, y - 20, y + 20, 280, H)
        else:
            wall = meshes['Wall0'] if (i + side) % 2 == 0 else meshes['Wall1']
            mesh_actor(wall, x, y, 0, 0, (WALL_S, WALL_S, WALL_S), 'DCC_V20_Wall_%d_%d' % (i, side))
            box('DCC_V20_WallCol_%d_%d' % (i, side), x - MOD / 2, x + MOD / 2, y - 20, y + 20, 0, H)
            fit(meshes['Door'], x, y - side * 40.0, 90.0 if side > 0 else -90.0, 220.0, 'DCC_V20_Door_%d_%d' % (i, side))
        if doors.get(i) != side:
            mesh_actor(meshes['Torch'], x, y - side * 70.0, 210, 180.0 if side > 0 else 0.0, (1.4, 1.4, 1.4),
                       'DCC_V20_Torch_%d_%d' % (i, side))
            lamp = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y - side * 110.0, 230))
            lamp.set_actor_label('DCC_V20_Light_%d_%d' % (i, side))
            lamp.set_folder_path('DCC_V20')
            comp = lamp.get_component_by_class(unreal.PointLightComponent)
            comp.set_editor_property('intensity', 600.0)
            comp.set_editor_property('attenuation_radius', 700.0)
            comp.set_editor_property('light_color', unreal.Color(r=255, g=150, b=60, a=255))
            comp.set_editor_property('cast_shadows', False)
            remember(lamp, 'light')

box('DCC_V20_EndWall', 4096 - 20, 4096 + 20, -WALL_Y, WALL_Y, 0, H)
mesh_actor(meshes['Wall0'], 4096, 0, 0, 90, (WALL_S, WALL_S, WALL_S), 'DCC_V20_EndVis')

# Stair, rising toward -X. Landing at the top. Player starts there, facing +X.
for i in range(14):
    x0 = -30.0 - i * 30.0
    z0 = i * 15.0
    step = box('DCC_V20_Step_%02d' % i, x0, x0 + 30.0, -200, 200, z0, z0 + 15.0, stone)
box('DCC_V20_Landing', -820, -420, -200, 200, 195, 210, stone)
start = eas.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(-620, 0, 300), unreal.Rotator(0, 0, 0))
start.set_actor_label('DCC_V20_PlayerStart')
start.set_folder_path('DCC_V20')
remember(start, 'player')

def room(name, x, side, depth):
    y_near = side * WALL_Y
    y_far = side * (WALL_Y + depth)
    y0, y1 = (y_near, y_far) if y_far > y_near else (y_far, y_near)
    mid_y = (y0 + y1) / 2
    mesh_actor(meshes['Ground'], x, mid_y, 0, 0, (MOD / 240.0, depth / 240.0, 1), 'DCC_V20_%s_Floor' % name)
    mesh_actor(meshes['Ground'], x, mid_y, H, 0, (MOD / 240.0, depth / 240.0, -1), 'DCC_V20_%s_Ceil' % name)
    box('DCC_V20_%s_Back' % name, x - MOD / 2, x + MOD / 2, y_far - 20, y_far + 20, 0, H)
    mesh_actor(meshes['Wall0'], x, y_far, 0, 0, (WALL_S, WALL_S, WALL_S), 'DCC_V20_%s_BackVis' % name)
    for edge, sgn in ((x - MOD / 2, -1), (x + MOD / 2, 1)):
        box('DCC_V20_%s_Side_%d' % (name, sgn), edge - 20, edge + 20, y0, y1, 0, H)
        mesh_actor(meshes['Wall0'], edge, mid_y, 0, 90, (WALL_S, WALL_S, WALL_S), 'DCC_V20_%s_SideVis_%d' % (name, sgn))
    return mid_y

guild_y = room('Guild', cx(1), 1, 520.0)
fit(meshes['Table'], cx(1), guild_y + 40, 0, 80, 'DCC_V20_Guild_Table')
fit(meshes['Bench'], cx(1) - 140, guild_y - 80, 0, 50, 'DCC_V20_Guild_BenchL')
fit(meshes['Bench'], cx(1) + 140, guild_y - 80, 0, 50, 'DCC_V20_Guild_BenchR')
fit(meshes['Chair'], cx(1), guild_y + 160, 180, 110, 'DCC_V20_Guild_Chair')
gl = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(cx(1), guild_y, 220))
gl.set_actor_label('DCC_V20_Guild_Light')
gl.set_folder_path('DCC_V20')
gc = gl.get_component_by_class(unreal.PointLightComponent)
gc.set_editor_property('intensity', 700.0)
gc.set_editor_property('attenuation_radius', 800.0)
gc.set_editor_property('light_color', unreal.Color(r=255, g=160, b=70, a=255))
gc.set_editor_property('cast_shadows', False)
remember(gl, 'light')

rest_y = room('Rest', cx(3), -1, 500.0)
fit(meshes['WC'], cx(3) + 80, rest_y, 90, 80, 'DCC_V20_Rest_WC')
fit(meshes['Bed'], cx(3) - 80, rest_y - 40, 0, 70, 'DCC_V20_Rest_Bed')
fit(meshes['Bowl'], cx(3) + 80, rest_y + 80, 0, 25, 'DCC_V20_Rest_Bowl')
rl = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(cx(3), rest_y, 180))
rl.set_actor_label('DCC_V20_Rest_Light')
rl.set_folder_path('DCC_V20')
rc = rl.get_component_by_class(unreal.PointLightComponent)
rc.set_editor_property('intensity', 2200.0)
rc.set_editor_property('attenuation_radius', 600.0)
rc.set_editor_property('light_color', unreal.Color(r=220, g=230, b=255, a=255))
rc.set_editor_property('cast_shadows', False)
remember(rl, 'light')

sky = eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 300))
sky.set_actor_label('DCC_V20_Sky')
sky.set_folder_path('DCC_V20')
sky.get_component_by_class(unreal.SkyLightComponent).set_editor_property('intensity', 0.15)
remember(sky, 'sky')

fog = eas.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0))
fog.set_actor_label('DCC_V20_Fog')
fog.set_folder_path('DCC_V20')
fc = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
fc.set_editor_property('fog_density', 0.008)
fc.set_editor_property('fog_inscattering_luminance', unreal.LinearColor(0.02, 0.025, 0.04, 1.0))
remember(fog, 'fog')

pp = eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
pp.set_actor_label('DCC_V20_Post')
pp.set_folder_path('DCC_V20')
pp.set_editor_property('unbound', True)
st = pp.get_editor_property('settings')
for key, val in (('auto_exposure_bias', -1.0), ('auto_exposure_min_brightness', 0.5), ('auto_exposure_max_brightness', 1.0)):
    st.set_editor_property('override_' + key, True)
    st.set_editor_property(key, val)
pp.set_editor_property('settings', st)
remember(pp, 'post')

SPEC['placed'] = placed
with open(VEC, 'w', encoding='utf-8') as f:
    json.dump(SPEC, f, indent=2)
lvl.save_current_level()
'placed %d actors on %s' % (len(placed), current)
