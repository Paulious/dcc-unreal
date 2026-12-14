import unreal
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/DCC/L_DCC_HybridWorld_v16')
L=[]
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if ('DCCEnemy' in a.get_class().get_name() or 'DCCBoss' in a.get_class().get_name()):
        l=a.get_actor_location(); L.append('%s %d %d %d'%(a.get_actor_label(),l.x,l.y,l.z))
open(unreal.Paths.project_saved_dir()+'DCC_enemies.txt','w').write('\n'.join(L))
unreal.SystemLibrary.execute_console_command(None,'QUIT_EDITOR')
