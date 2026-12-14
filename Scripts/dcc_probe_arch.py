import unreal
L=[]
m = unreal.load_asset('/Game/Dungeon/Meshes/Props/SM_Arch')
sd = m.get_static_mesh_description(0)
n = sd.get_vertex_count()
L.append('vertices %d; methods with position: %s' % (n, [a for a in dir(sd) if 'position' in a.lower()]))
pts = []
for i in range(n):
    try:
        p = sd.get_vertex_position(unreal.VertexID(i))
        pts.append((p.x, p.y, p.z))
    except Exception as ex:
        L.append('err %s' % ex); break
if pts:
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]; zs=[p[2] for p in pts]
    L.append('x %.1f..%.1f  y %.1f..%.1f  z %.1f..%.1f' % (min(xs),max(xs),min(ys),max(ys),min(zs),max(zs)))
    for zlo,zhi in ((0,5),(5,60),(100,200),(250,330),(330,420),(420,520)):
        band = sorted(set(round(p[0]) for p in pts if zlo<=p[2]<zhi))
        # find the biggest gap in x within the band (the opening)
        gaps = sorted(((b-a, a, b) for a,b in zip(band, band[1:])), reverse=True)[:3]
        L.append('z %3d-%3d: x range %s..%s  biggest gaps (width, from, to): %s' % (zlo, zhi, band[0] if band else None, band[-1] if band else None, [(g[0],g[1],g[2]) for g in gaps]))
    # opening height at x=0 and x=-30: highest z of any vertex with |x-x0|<8 below the lintel region
    for x0 in (-60,-30,0,30,60):
        zz = sorted(set(round(p[2]) for p in pts if abs(p[0]-x0) < 6))
        L.append('x=%d: vertex z levels %s' % (x0, zz[:6]))
open(unreal.Paths.project_saved_dir()+'DCC_arch.txt','w').write('\n'.join(L)+'\n')
unreal.SystemLibrary.execute_console_command(None,'QUIT_EDITOR')
