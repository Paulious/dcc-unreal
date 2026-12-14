"""Unreal Editor Python: non-destructive Soul: Cave rock dressing for DCC hybrid v02.
Run ONLY with L_DCC_HybridWorld_v02 open, outside Play mode.
Does not delete original walls, change game assets, or save the level.
"""
import unreal
import math
import random

PREFIX = 'DCC_ROCK_V02_'
ROOT = '/Game/SoulCave/Environment/Meshes/Rocks'
random.seed(2026)

actors = unreal.EditorLevelLibrary.get_all_level_actors()
labels = {actor.get_actor_label() for actor in actors}
if 'DCC_HYB_CavernFloor' not in labels:
    raise RuntimeError('Open L_DCC_HybridWorld_v02 first: cavern floor not found.')
if any(label.startswith(PREFIX) for label in labels):
    raise RuntimeError('Rock dressing already exists. Refusing to create duplicates.')

# Find actual imported assets instead of assuming their full package paths.
assets = unreal.EditorAssetLibrary.list_assets(ROOT, recursive=True, include_folder=False)
if not assets:
    raise RuntimeError('No Soul: Cave assets found under ' + ROOT)

def find_mesh(stem):
    for path in assets:
        asset_name = path.rsplit('/', 1)[-1].split('.')[0]
        if asset_name.lower() == stem.lower():
            mesh = unreal.load_asset(path)
            if isinstance(mesh, unreal.StaticMesh):
                return mesh
    return None

names = [
    'SM_Cave_Rock_CurvedWall',
    'SM_Cave_Rock_Large01',
    'SM_Cave_Rock_Large02',
    'SM_Cave_Rock_Ceiling',
]
meshes = {name: find_mesh(name) for name in names}
missing = [name for name, mesh in meshes.items() if mesh is None]
if missing:
    raise RuntimeError('Required meshes not found: ' + ', '.join(missing) + '. Nothing placed.')

# The original prototype's cavern is about 90 x 70 metres (cm in Unreal).
# These are decorative rock formations INSIDE its existing collision walls.
# Their scale is intentionally modest because Soul: Cave mesh dimensions vary.
placements = []
for i in range(14):
    x = -3900 + i * 600
    placements.append(('North_%02d' % i, 'SM_Cave_Rock_CurvedWall', (x, 3100, 350), (0, 0, 0), (2.0, 2.0, 2.0)))
    placements.append(('South_%02d' % i, 'SM_Cave_Rock_CurvedWall', (x, -3100, 350), (0, 0, 180), (2.0, 2.0, 2.0)))
for i in range(10):
    y = -2800 + i * 620
    placements.append(('West_%02d' % i, 'SM_Cave_Rock_CurvedWall', (-4050, y, 350), (0, 0, 90), (2.0, 2.0, 2.0)))
    placements.append(('East_%02d' % i, 'SM_Cave_Rock_CurvedWall', (4050, y, 350), (0, 0, -90), (2.0, 2.0, 2.0)))

# Isolated formations away from the central plaza and roads.
for i, (x, y) in enumerate([(-3400,-2300), (-3100,2600), (3500,2400), (3500,-2400)]):
    name = 'SM_Cave_Rock_Large01' if i % 2 == 0 else 'SM_Cave_Rock_Large02'
    placements.append(('Formation_%02d' % i, name, (x,y,0), (0,0,random.randrange(360)), (2.0,2.0,2.0)))

# A few ceiling formations. Existing box ceiling is retained for rollback.
for i, (x, y) in enumerate([(-2900,0), (2900,0), (0,2600), (0,-2500)]):
    placements.append(('Ceiling_%02d' % i, 'SM_Cave_Rock_Ceiling', (x,y,1040), (180,0,0), (2.0,2.0,2.0)))

for label, mesh_name, xyz, rotation, scale in placements:
    actor = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.StaticMeshActor, unreal.Vector(*xyz))
    actor.set_actor_label(PREFIX + label)
    actor.static_mesh_component.set_static_mesh(meshes[mesh_name])
    actor.set_actor_rotation(unreal.Rotator(*rotation), False)
    actor.set_actor_scale3d(unreal.Vector(*scale))

unreal.log('Placed %d Soul: Cave rock actors. Inspect placement and scale before saving.' % len(placements))
unreal.log_warning('Original rectangular walls and ceiling remain. This is a visual dressing pass, not a complete organic cavern replacement.')
