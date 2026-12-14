"""Unreal Editor Python: ceiling coverage pass for DCC hybrid world.
Run in L_DCC_HybridWorld_v02, outside Play mode. Adds only DCC_ROOF_V03 actors.
Does not remove, hide, or modify the existing flat ceiling. Save manually.
"""
import unreal
import random

random.seed(20261213)
P = 'DCC_ROOF_V03_'
lib = unreal.EditorLevelLibrary
actors = lib.get_all_level_actors()
labels = {a.get_actor_label() for a in actors}
if 'DCC_HYB_CavernCeiling' not in labels:
    raise RuntimeError('Original cavern ceiling not found; open L_DCC_HybridWorld_v02.')
if any(label.startswith(P) for label in labels):
    raise RuntimeError('Roof V03 actors already exist; refusing duplicate run.')

root = '/Game/SoulCave/Environment/Meshes/Rocks'
paths = unreal.EditorAssetLibrary.list_assets(root, recursive=True, include_folder=False)
mesh = None
for path in paths:
    if path.rsplit('/', 1)[-1].split('.')[0].lower() == 'sm_cave_rock_ceiling':
        candidate = unreal.load_asset(path)
        if isinstance(candidate, unreal.StaticMesh):
            mesh = candidate
            break
if mesh is None:
    raise RuntimeError('Soul: Cave ceiling mesh not found. No actors created.')

# Bounds are measured in centimetres. Use these to make roughly 12m tiles.
bounds = mesh.get_bounds()
size = bounds.box_extent * 2.0
if min(size.x, size.y, size.z) <= 0:
    raise RuntimeError('Ceiling mesh has invalid bounds. No actors created.')

# Make an 8x7 grid over the 90m x 70m cavern. Each tile overlaps its neighbor.
# Flat original ceiling remains as a no-sky backstop while the visual mesh is assessed.
step_x = 1120.0
step_y = 1050.0
target_x = step_x * 1.25
target_y = step_y * 1.25
scale_x = target_x / size.x
scale_y = target_y / size.y
# Prevent implausible vertical thickness when source mesh is unusually deep.
scale_z = min(scale_x, scale_y, 2.0)
# Position ceiling rock surfaces above normal play space, near original roof underside.
roof_z = 1120.0
placed = 0
for ix in range(8):
    for iy in range(7):
        x = (ix - 3.5) * step_x
        y = (iy - 3.0) * step_y
        z = roof_z + random.uniform(-35, 35)
        actor = lib.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x, y, z))
        actor.set_actor_label(P + 'Tile_%02d_%02d' % (ix, iy))
        actor.static_mesh_component.set_static_mesh(mesh)
        actor.set_actor_scale3d(unreal.Vector(scale_x, scale_y, scale_z))
        # Rotating by 180 degrees around Z changes variation without flipping the roof.
        actor.set_actor_rotation(unreal.Rotator(0, 0, random.choice((0, 180))), False)
        placed += 1

unreal.log('DCC natural roof: placed %d overlapping ceiling-rock tiles.' % placed)
unreal.log_warning('Original flat ceiling retained as sky blocker. Inspect underside, scale, and collision before saving.')
