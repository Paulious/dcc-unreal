import unreal, collections
L=[]
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/DCC/L_DCC_HybridWorld_v14')
ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
cnt=collections.Counter(); ex={}
for a in ss.get_all_level_actors():
    lab=a.get_actor_label()
    if lab.startswith(('DCC_V09','DCC_V10','DCC_V12','DCC_V13','DCC_V14')): continue
    o,e=a.get_actor_bounds(False)
    if -3072<=o.x<=3072 and -3625<=o.y<=2519 and o.z<500 and e.x<2500:
        c=a.get_component_by_class(unreal.StaticMeshComponent)
        m=c.static_mesh.get_name() if c and c.static_mesh else '-'
        key=(lab.rstrip('0123456789_')[:28], m[:26])
        cnt[key]+=1; ex.setdefault(key,(lab,o.x,o.y,o.z,e.x,e.y,e.z))
for k,v in cnt.most_common(30):
    l=ex[k]; L.append('%3d  %-28s %-26s e.g. %s at (%.0f,%.0f,%.0f) ext (%.0f,%.0f,%.0f)' % ((v,)+k+l))
open(unreal.Paths.project_saved_dir()+'DCC_plazarocks.txt','w').write('\n'.join(L)+'\n')
unreal.SystemLibrary.execute_console_command(None,'QUIT_EDITOR')
