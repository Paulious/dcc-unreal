import unreal
L=[]
for nm in ('SM_Ground','SM_Ground_01'):
    m = unreal.load_asset('/Game/Dungeon/Meshes/Props/'+nm)
    sd = m.get_static_mesh_description(0)
    zs=[]
    for i in range(sd.get_vertex_count()):
        zs.append(sd.get_vertex_position(unreal.VertexID(i)).z)
    zs.sort()
    n=len(zs)
    hist={}
    for z in zs: hist[round(z/2)*2]=hist.get(round(z/2)*2,0)+1
    top=sorted(hist.items(), key=lambda kv:-kv[1])[:8]
    L.append('%s verts=%d z min=%.1f max=%.1f median=%.1f p90=%.1f commonest=%s' % (nm,n,zs[0],zs[-1],zs[n//2],zs[int(n*.9)],top))
open(unreal.Paths.project_saved_dir()+'DCC_ground.txt','w').write('\n'.join(L)+'\n')
unreal.SystemLibrary.execute_console_command(None,'QUIT_EDITOR')
