import unreal, traceback
L = []
D = '/Game/DCC/Intro'
FPS = 30
def run():
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(D + '/L_Intro_Street')
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    name = 'LS_Intro_Test'
    if unreal.EditorAssetLibrary.does_asset_exist(D + '/' + name):
        L.append('ABORT sequence exists'); return
    seq = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, D, unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
    seq.set_display_rate(unreal.FrameRate(FPS, 1))
    seq.set_playback_start(0); seq.set_playback_end(4 * FPS)
    cam = eas.spawn_actor_from_class(unreal.CineCameraActor, unreal.Vector(-2400, 0, 190))
    cam.set_actor_label('Cam_Test')
    cc = cam.get_cine_camera_component()
    cc.set_editor_property('current_focal_length', 28.0)
    b = seq.add_possessable(cam)
    tr = b.add_track(unreal.MovieScene3DTransformTrack)
    sec = tr.add_section(); sec.set_range(0, 4 * FPS)
    ch = sec.get_all_channels()
    L.append('channels: %d' % len(ch))
    def key(i, f, v): ch[i].add_key(unreal.FrameNumber(f), v)
    # location x,y,z ; rotation roll,pitch,yaw
    for i, (a, bv) in enumerate([(-2400, -1700), (0, 0), (190, 215)]):
        key(i, 0, a); key(i, 4 * FPS, bv)
    for i, v in enumerate([0, 0, 0]):
        key(3 + i, 0, v); key(3 + i, 4 * FPS, v)
    # camera cut
    ct = seq.add_track(unreal.MovieSceneCameraCutTrack)
    cs = ct.add_section(); cs.set_range(0, 4 * FPS)
    bid = seq.get_binding_id(b) if hasattr(seq, 'get_binding_id') else unreal.MovieSceneObjectBindingID()
    cs.set_camera_binding_id(bid)
    unreal.EditorAssetLibrary.save_asset(D + '/' + name, False)
    unreal.EditorLevelLibrary.save_current_level()
    L.append('sequence ok')
try:
    run()
except Exception:
    L.append(traceback.format_exc())
open(unreal.Paths.project_saved_dir() + 'DCC_intro_seq.txt', 'w').write('\n'.join(L) + '\n')
unreal.SystemLibrary.execute_console_command(None, 'QUIT_EDITOR')
