import unreal
REPORT = unreal.Paths.project_saved_dir() + 'DCC_light_v07.txt'
L=[]
def say(m): L.append(m); unreal.log('[DCC] '+m)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/DCC/L_DCC_HybridWorld_v07')
ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = ss.get_all_level_actors()
for a in acts:
    c = a.get_class().get_name()
    if any(k in c for k in ('Light','Fog','PostProcess','Sky','Atmosphere','Cloud','Volume')) and not c.startswith('StaticMesh'):
        loc = a.get_actor_location()
        extra=''
        try:
            lc = a.get_component_by_class(unreal.LightComponent)
            if lc: extra = 'intensity=%s color=%s' % (lc.get_editor_property('intensity'), lc.get_editor_property('light_color'))
        except Exception as e: pass
        say('%-34s %-28s (%6.0f,%6.0f,%6.0f) %s' % (a.get_actor_label(), c, loc.x, loc.y, loc.z, extra))
n_pt = sum(1 for a in acts if a.get_class().get_name()=='PointLight')
say('point lights total: %d' % n_pt)
ws = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_world_settings()
say('worldsettings gamemode: %s' % ws.get_editor_property('default_game_mode'))
open(REPORT,'w').write('\n'.join(L)+'\n')
unreal.SystemLibrary.execute_console_command(None,'QUIT_EDITOR')
