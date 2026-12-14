import unreal
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/DCC/L_DCC_HybridWorld_v16')
L=[]
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    lab=a.get_actor_label(); n=a.get_class().get_name()
    if lab.startswith('Gob_') or n in ('CineCameraActor',) or (n in('DirectionalLight','SkyLight')) or (n=='StaticMeshActor' and not lab.startswith('DCC')):
        L.append('%s | %s | %s'%(lab,n,a.get_actor_location()))
open(unreal.Paths.project_saved_dir()+'DCC_junk.txt','w').write('\n'.join(L))
unreal.SystemLibrary.execute_console_command(None,'QUIT_EDITOR')
