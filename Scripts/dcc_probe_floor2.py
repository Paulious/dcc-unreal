import unreal
L=[]
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/DCC/L_DCC_HybridWorld_v11')
ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for (px,py) in ((0,-600),(-100,-4200)):
    L.append('--- point (%d,%d) ---' % (px,py))
    for a in ss.get_all_level_actors():
        o,e=a.get_actor_bounds(False)
        if abs(px-o.x)<=e.x and abs(py-o.y)<=e.y and o.z-e.z<=60 and o.z+e.z>=-60 and e.x>40:
            c=a.get_component_by_class(unreal.StaticMeshComponent)
            m=c.static_mesh.get_name() if c and c.static_mesh else '-'
            mat=c.get_material(0).get_name() if c and c.get_material(0) else '-'
            L.append('%-34s %-12s mat=%-18s z=%.1f..%.1f hiddenGame=%s' % (a.get_actor_label(),m,mat,o.z-e.z,o.z+e.z,a.get_editor_property('hidden')))
open(unreal.Paths.project_saved_dir()+'DCC_floor2.txt','w').write('\n'.join(L)+'\n')
unreal.SystemLibrary.execute_console_command(None,'QUIT_EDITOR')
