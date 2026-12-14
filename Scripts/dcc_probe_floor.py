import unreal
L=[]
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/DCC/L_DCC_HybridWorld_v11')
ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts=ss.get_all_level_actors()
tiles=[a for a in acts if a.get_actor_label().startswith('DCC_V10_PlazaTile')]
L.append('plaza tiles: %d' % len(tiles))
for a in tiles[:2]:
    o,e=a.get_actor_bounds(False); c=a.static_mesh_component
    L.append('  %s centre=(%.0f,%.0f,%.1f) ext=(%.0f,%.0f,%.1f) mesh=%s mat=%s' % (a.get_actor_label(),o.x,o.y,o.z,e.x,e.y,e.z,c.static_mesh.get_name(), c.get_material(0).get_name() if c.get_material(0) else None))
for lab in ('Floor','DCC_HYB_CavernFloor'):
    for a in acts:
        if a.get_actor_label()==lab:
            o,e=a.get_actor_bounds(False); c=a.get_component_by_class(unreal.StaticMeshComponent)
            L.append('%s centre z=%.1f top=%.1f hidden=%s mat=%s' % (lab,o.z,o.z+e.z,a.is_hidden_ed() , c.get_material(0).get_name() if c.get_material(0) else None))
fl=[a for a in acts if a.get_actor_label().startswith('DCC_V09_Floor_')]
o,e=fl[0].get_actor_bounds(False)
L.append('labyrinth floor tile top=%.1f' % (o.z+e.z))
open(unreal.Paths.project_saved_dir()+'DCC_floor.txt','w').write('\n'.join(L)+'\n')
unreal.SystemLibrary.execute_console_command(None,'QUIT_EDITOR')
