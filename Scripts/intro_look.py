import unreal
L=[]
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/DCC/Intro/L_Intro_Street')
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.PostProcessVolume): eas.destroy_actor(a)
pp=eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0,0,0))
pp.set_actor_label('IntroLook')
pp.set_editor_property('unbound', True)
st=pp.get_editor_property('settings')
def S(k,v):
    try:
        st.set_editor_property('override_'+k, True); st.set_editor_property(k, v)
    except Exception as ex: L.append('skip %s: %s'%(k,ex))
S('auto_exposure_min_brightness', 0.6); S('auto_exposure_max_brightness', 0.6)
S('auto_exposure_bias', -1.6)
S('bloom_intensity', 0.9); S('bloom_threshold', 0.6)
S('vignette_intensity', 0.55)
S('film_grain_intensity', 0.08) if hasattr(st,'film_grain_intensity') else None
S('scene_fringe_intensity', 0.4)
pp.set_editor_property('settings', st)
unreal.EditorLevelLibrary.save_current_level()
L.append('look applied')
open(unreal.Paths.project_saved_dir()+'DCC_intro_look.txt','w').write('\n'.join(L)+'\n')
unreal.SystemLibrary.execute_console_command(None,'QUIT_EDITOR')
