import unreal, traceback, sys, os
L = []
D = '/Game/DCC/Goblin'
exec(open(r'D:\Projects\DCC-Unreal\DCC_Unreal_poc\Scripts\goblin_variants.py').read())
# optional grip override via environment: GRIP="roll,pitch,yaw;x,y,z"
g = os.environ.get('GRIP')
rot = off = None
if g:
    a, b = g.split(';'); rot = [float(x) for x in a.split(',')]; off = [float(x) for x in b.split(',')]
def run():
    name = os.environ.get('LINEUP', 'L_Goblin_Lineup')
    path = D + '/' + name
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.delete_asset(path)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).new_level(path)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    cube = unreal.load_asset('/Engine/BasicShapes/Cube.Cube')
    fl = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 4000, -50))
    fl.static_mesh_component.set_static_mesh(cube); fl.set_actor_scale3d(unreal.Vector(60, 30, 1))
    fl.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    sun = eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 500))
    sun.set_actor_rotation(unreal.Rotator(roll=0, pitch=-35, yaw=-40), False)
    sun.get_component_by_class(unreal.DirectionalLightComponent).set_editor_property('intensity', 4.0)
    sky = eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 600))
    sky.get_component_by_class(unreal.SkyLightComponent).set_editor_property('intensity', 1.2)
    keys = list(VARIANTS.keys())
    for i, k in enumerate(keys):
        a = eas.spawn_actor_from_class(unreal.DCCEnemy, unreal.Vector(-690 + i * 230, 4000, 100))
        a.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=-90), False)
        a.set_actor_label('Gob_' + k)
        apply(a, k, rot, off)
    unreal.EditorLevelLibrary.save_current_level()
    # one-second sequence with a fixed camera
    sname = 'LS_Lineup'
    if unreal.EditorAssetLibrary.does_asset_exist(D + '/' + sname): unreal.EditorAssetLibrary.delete_asset(D + '/' + sname)
    seq = unreal.AssetToolsHelpers.get_asset_tools().create_asset(sname, D, unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
    seq.set_display_rate(unreal.FrameRate(30, 1)); seq.set_playback_start(0); seq.set_playback_end(75)
    cam = eas.spawn_actor_from_class(unreal.CineCameraActor, unreal.Vector(0, 1800, 120))
    cam.get_cine_camera_component().set_editor_property('current_focal_length', 24.0)
    cam.set_actor_rotation(unreal.Rotator(roll=0, pitch=-3, yaw=90), False)
    b = seq.add_possessable(cam)
    tr = b.add_track(unreal.MovieScene3DTransformTrack); sec = tr.add_section(); sec.set_range(0, 75)
    ch = sec.get_all_channels()
    for i, v in enumerate((0, 1800, 120, 0, -1, 90, 1, 1, 1)): ch[i].add_key(unreal.FrameNumber(0), float(v))
    ct = seq.add_track(unreal.MovieSceneCameraCutTrack); cs = ct.add_section(); cs.set_range(0, 75)
    cs.set_camera_binding_id(seq.get_binding_id(b))
    unreal.EditorAssetLibrary.save_asset(D + '/' + sname, False)
    unreal.EditorLevelLibrary.save_current_level()
    L.append('lineup ok')
try: run()
except Exception: L.append(traceback.format_exc())
open(unreal.Paths.project_saved_dir() + 'DCC_lineup.txt', 'w').write('\n'.join(L))
unreal.SystemLibrary.execute_console_command(None, 'QUIT_EDITOR')
