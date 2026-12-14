import unreal
L=[]
m = unreal.load_asset('/Game/Dungeon/Meshes/Props/SM_Arch')
L.append('StaticMesh attrs: ' + ', '.join(sorted(a for a in dir(m) if any(k in a.lower() for k in ('desc','vert','tri','lod','section')))))
for cn in ('StaticMeshEditorSubsystem','EditorStaticMeshLibrary','StaticMeshDescription','MeshDescription'):
    c = getattr(unreal, cn, None)
    L.append('%s: %s' % (cn, (', '.join(sorted(a for a in dir(c) if not a.startswith('_') and any(k in a.lower() for k in ('vert','position','tri','desc','mesh')))[:40])) if c else None))
for n in dir(unreal):
    if 'GeometryScript' in n and ('Mesh' in n or 'Vertex' in n): L.append('geo: '+n); 
open(unreal.Paths.project_saved_dir()+'DCC_api.txt','w').write('\n'.join(L[:80])+'\n')
unreal.SystemLibrary.execute_console_command(None,'QUIT_EDITOR')
