import unreal
L=[]
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/DCC/L_DCC_HybridWorld_v09')
ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
rows=[]
for a in ss.get_all_level_actors():
    lab=a.get_actor_label()
    if lab.startswith('DCC_HYB_') or lab.startswith('DCC_V07') or lab in ('Floor','SM_SkySphere'):
        o,e=a.get_actor_bounds(False)
        c=a.get_component_by_class(unreal.StaticMeshComponent)
        mesh=c.static_mesh.get_name() if c and c.static_mesh else '-'
        rows.append((lab,a.get_class().get_name(),mesh,o.x,o.y,o.z,e.x*2,e.y*2,e.z*2))
rows.sort(key=lambda r:r[0])
for r in rows: L.append('%-34s %-18s %-14s c=(%6.0f,%6.0f,%5.0f) size=(%5.0f x %5.0f x %5.0f)' % r)
open(unreal.Paths.project_saved_dir()+'DCC_hub.txt','w').write('\n'.join(L)+'\n')
unreal.SystemLibrary.execute_console_command(None,'QUIT_EDITOR')
