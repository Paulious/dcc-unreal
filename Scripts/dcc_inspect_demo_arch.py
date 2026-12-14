import unreal
L=[]
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/Dungeon/Levels/Dungeon_Demo_00')
ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = ss.get_all_level_actors()
def mesh(a):
    c=a.get_component_by_class(unreal.StaticMeshComponent)
    return c.static_mesh.get_name() if c and c.static_mesh else None
arches=[a for a in acts if mesh(a)=='SM_Arch']
L.append('arches: %d' % len(arches))
for a in arches[:8]:
    t=a.get_actor_transform(); l=t.translation; r=a.get_actor_rotation(); s=t.scale3d
    L.append('ARCH loc=(%.0f,%.0f,%.0f) yaw=%.0f scale=(%.2f,%.2f,%.2f)' % (l.x,l.y,l.z,r.yaw,s.x,s.y,s.z))
    for b in acts:
        m=mesh(b)
        if b is a or m is None: continue
        bl=b.get_actor_location()
        if abs(bl.x-l.x)<420 and abs(bl.y-l.y)<420 and abs(bl.z-l.z)<200 and m.startswith(('SM_Wall','SM_Arch','SM_Pillar')):
            br=b.get_actor_rotation(); bs=b.get_actor_scale3d()
            L.append('    near %s loc=(%.0f,%.0f,%.0f) yaw=%.0f scale=(%.2f,%.2f,%.2f)' % (m,bl.x,bl.y,bl.z,br.yaw,bs.x,bs.y,bs.z))
tor=[a for a in acts if mesh(a)=='SM_Torch'][:4]
for a in tor:
    l=a.get_actor_location(); r=a.get_actor_rotation(); s=a.get_actor_scale3d()
    L.append('TORCH loc=(%.0f,%.0f,%.0f) yaw=%.0f scale=%.2f' % (l.x,l.y,l.z,r.yaw,s.x))
    for b in acts:
        if b is a: continue
        bl=b.get_actor_location()
        if (bl-l).length()<80 and 'Fire' in b.get_class().get_name()+b.get_actor_label()+str(mesh(b)):
            L.append('    flame %s offset=(%.0f,%.0f,%.0f)' % (b.get_class().get_name(), bl.x-l.x, bl.y-l.y, bl.z-l.z))
fl=[a for a in acts if 'Fire' in a.get_class().get_name() or 'Flame' in a.get_class().get_name()]
L.append('fire actors: %d, classes %s' % (len(fl), sorted(set(a.get_class().get_name() for a in fl))))
open(unreal.Paths.project_saved_dir()+'DCC_demo.txt','w').write('\n'.join(L)+'\n')
unreal.SystemLibrary.execute_console_command(None,'QUIT_EDITOR')
