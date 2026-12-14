import unreal
L=[]
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/DCC/L_DCC_HybridWorld_v13')
ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
props=[a for a in ss.get_all_level_actors() if a.get_actor_label().startswith('DCC_V13_Prop') and a.get_class().get_name()=='StaticMeshActor']
L.append('total props %d' % len(props))
inscav=[a for a in props if -2048<=a.get_actor_location().x<=1536 and -8745<=a.get_actor_location().y<=-6697]
L.append('props in scav box: %d' % len(inscav))
for a in inscav[:15]:
    l=a.get_actor_location(); o,e=a.get_actor_bounds(False); c=a.static_mesh_component
    L.append('%-46s loc=(%.0f,%.0f,%.0f) ext=(%.0f,%.0f,%.0f) vis=%s hidden=%s' % (a.get_actor_label(),l.x,l.y,l.z,e.x,e.y,e.z,c.is_visible(),a.get_editor_property('hidden')))
import collections
zs=collections.Counter(round(a.get_actor_location().z/50)*50 for a in props)
L.append('z histogram '+str(sorted(zs.items())[:12]))
open(unreal.Paths.project_saved_dir()+'DCC_props.txt','w').write('\n'.join(L)+'\n')
unreal.SystemLibrary.execute_console_command(None,'QUIT_EDITOR')
