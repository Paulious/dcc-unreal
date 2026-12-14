import unreal
L=[]
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/DCC/L_DCC_HybridWorld_v16')
ss=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for path in ('/Game/DCC/Goblin/Mesh/SK_Goblin','/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple'):
    mesh=unreal.load_asset(path)
    a=ss.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(0,0,9000))
    c=a.skeletal_mesh_component; c.set_skeletal_mesh_asset(mesh) if hasattr(c,'set_skeletal_mesh_asset') else c.set_editor_property('skeletal_mesh_asset', mesh)
    n=c.get_num_bones()
    names=[str(c.get_bone_name(i)) for i in range(n)]
    L.append('%s: %d bones\n   %s' % (path, n, ', '.join(names)))
    ss.destroy_actor(a)
for p in unreal.EditorAssetLibrary.list_assets('/Game/Characters', True, False):
    if any(k in p for k in ('IK_','RTG_','Rigs','Anim')) and not p.endswith('_C'): L.append('asset: '+p)
open(unreal.Paths.project_saved_dir()+'DCC_goblin_bones.txt','w').write('\n'.join(L)+'\n')
unreal.SystemLibrary.execute_console_command(None,'QUIT_EDITOR')
