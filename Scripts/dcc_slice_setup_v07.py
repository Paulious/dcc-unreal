"""Unreal Editor Python: place the vertical-slice gameplay actors in a NEW level, L_DCC_HybridWorld_v07 (from v06).

Adds: Guildmaster (next to the guild hall), Safe Room volume (on the blue-pylon platform), Boss Room (Boss chamber, west room)
with a tagged door in its doorway, and sets the level's GameMode override to DCCGameMode.
v06 is never modified. Refuses to run if v07 exists.
Report: <project>/Saved/DCC_slice_setup_report.txt
"""
import unreal

SRC = '/Game/DCC/L_DCC_HybridWorld_v06'
DST = '/Game/DCC/L_DCC_HybridWorld_v07'
REPORT = unreal.Paths.project_saved_dir() + 'DCC_slice_setup_report.txt'
LINES = []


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

if unreal.EditorAssetLibrary.does_asset_exist(DST):
    finish('ABORT: %s already exists. No changes made.' % DST)
    raise SystemExit

classes = {}
for key in ('DCCGameMode', 'DCCGuildmaster', 'DCCSafeRoom', 'DCCBossRoom'):
    c = unreal.load_class(None, '/Script/DCC_Unreal_poc.' + key)
    if c is None:
        finish('ABORT: C++ class %s not loaded (is the module compiled?). No changes made.' % key)
        raise SystemExit
    classes[key] = c

level_ss.load_level(SRC)
labels = {a.get_actor_label() for a in actor_ss.get_all_level_actors()}
if 'DCC_V05_Divider_West_North' not in labels or 'DCC_HYB_SafeRoomPlatform' not in labels:
    finish('ABORT: v06 does not look like the expected level. No changes made.')
    raise SystemExit
if not unreal.EditorAssetLibrary.duplicate_asset(SRC, DST):
    finish('ABORT: could not duplicate v06 to v07.')
    raise SystemExit
unreal.EditorAssetLibrary.save_asset(DST, False)
level_ss.load_level(DST)
say('Created and loaded %s' % DST)


def spawn(cls, label, loc):
    a = actor_ss.spawn_actor_from_class(cls, unreal.Vector(*loc))
    a.set_actor_label(label)
    return a


# Game mode override for this level.
ws = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_world_settings()
ws.set_editor_property('default_game_mode', classes['DCCGameMode'])

spawn(classes['DCCGuildmaster'], 'DCC_V07_Guildmaster', (-2350, 1000, 90))

safe = spawn(classes['DCCSafeRoom'], 'DCC_V07_SafeRoom', (-2200, 200, 150))
safe.get_editor_property('zone').set_box_extent(unreal.Vector(520, 420, 250))

room = spawn(classes['DCCBossRoom'], 'DCC_V07_BossRoom', (-3100, -7100, 300))
room.get_editor_property('trigger').set_box_extent(unreal.Vector(1100, 950, 300))
room.get_editor_property('boss_spawn').set_relative_location(unreal.Vector(-200, 0, -120), False, False)
room.set_editor_property('neighbourhood_name', 'The Boss Chamber')

cube = unreal.load_asset('/Engine/BasicShapes/Cube.Cube')
door = actor_ss.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(-1900, -7100, 200))
door.set_actor_label('DCC_V07_BossDoor')
door.static_mesh_component.set_static_mesh(cube)
door.set_actor_scale3d(unreal.Vector(0.6, 5.0, 4.0))
door.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
door.set_editor_property('tags', [unreal.Name('DCCBossDoor')])
door.set_actor_hidden_in_game(True)

n = {c: 0 for c in classes}
for a in actor_ss.get_all_level_actors():
    for k, c in classes.items():
        if k != 'DCCGameMode' and a.get_class() == c:
            n[k] += 1
say('Placed: %s' % {k: v for k, v in n.items() if k != 'DCCGameMode'})
ok = all(n[k] == 1 for k in ('DCCGuildmaster', 'DCCSafeRoom', 'DCCBossRoom'))
if ok:
    unreal.EditorLoadingAndSavingUtils.save_current_level()
    finish('RESULT: PASS. Saved %s.' % DST)
else:
    finish('RESULT: FAIL. Level not saved.')
