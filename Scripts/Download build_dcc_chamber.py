"""Unreal Engine 5.x editor-only: build a simple DCC test chamber.
Run in an EMPTY, SAVED test level, not in Play mode.
All distances are centimetres. Does not save or delete existing actors.
"""
import unreal

PREFIX = 'DCC_POC_'
CUBE = unreal.load_asset('/Engine/BasicShapes/Cube.Cube')
if not CUBE:
    raise RuntimeError('Built-in cube mesh not found; nothing created.')

# Do not duplicate the chamber if accidentally executed twice.
existing = [a.get_actor_label() for a in unreal.EditorLevelLibrary.get_all_level_actors()]
if any(label.startswith(PREFIX) for label in existing):
    raise RuntimeError('DCC_POC actors already exist. Script stopped to avoid duplicates.')

def box(name, location, scale):
    actor = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.StaticMeshActor, unreal.Vector(*location))
    actor.set_actor_label(PREFIX + name)
    actor.static_mesh_component.set_static_mesh(CUBE)
    actor.set_actor_scale3d(unreal.Vector(*scale))
    return actor

# Engine cube is 100 cm per side. Room: 2000 x 2000 cm, 600 cm high.
# The floor top is at Z=0; player starts above it.
box('Floor', (0, 0, -25), (20, 20, 0.5))
box('Ceiling', (0, 0, 625), (20, 20, 0.5))
box('LeftWall', (-1025, 0, 300), (0.5, 21, 6))
box('RightWall', (1025, 0, 300), (0.5, 21, 6))
box('BackWall', (0, 1025, 300), (21, 0.5, 6))
# Front wall with a 300 cm wide, 300 cm high entrance in the middle.
box('FrontLeft', (-575, -1025, 300), (8.5, 0.5, 6))
box('FrontRight', (575, -1025, 300), (8.5, 0.5, 6))
box('FrontLintel', (0, -1025, 475), (3, 0.5, 2.5))

# Warm point lights, positioned inside the chamber.
for index, pos in enumerate([(-650, -650, 450), (650, 650, 450)], start=1):
    light = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.PointLight, unreal.Vector(*pos))
    light.set_actor_label(PREFIX + 'AmberLight' + str(index))
    component = light.get_component_by_class(unreal.PointLightComponent)
    component.set_editor_property('intensity', 5000.0)
    component.set_editor_property('attenuation_radius', 1800.0)
    component.set_editor_property('light_color', unreal.Color(255, 177, 95, 255))

start = unreal.EditorLevelLibrary.spawn_actor_from_class(
    unreal.PlayerStart, unreal.Vector(0, 0, 130))
start.set_actor_label(PREFIX + 'PlayerStart')

unreal.log('DCC chamber created. Save the level manually, then press Play.')
