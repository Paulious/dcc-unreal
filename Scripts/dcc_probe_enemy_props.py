import unreal
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/DCC/L_DCC_HybridWorld_v16')
L=[]
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    n=a.get_class().get_name()
    if n in ('DCCEnemy','DCCBoss') or 'Enemy' in n:
        L.append('%s | %s | hp=%s dmg=%s spd=%s xp=%s name=%s' % (a.get_actor_label(), n, a.get_editor_property('max_health'), a.get_editor_property('attack_damage'), a.get_editor_property('move_speed'), a.get_editor_property('xpreward'), a.get_editor_property('display_name')))
open(unreal.Paths.project_saved_dir()+'DCC_enemy_props.txt','w').write('\n'.join(L))
unreal.SystemLibrary.execute_console_command(None,'QUIT_EDITOR')
