import unreal
L=[]
sk=unreal.load_asset('/Game/DCC/Goblin/Mesh/SK_Goblin')
skel=sk.get_editor_property('skeleton')
L.append('mesh bone methods: %s' % [a for a in dir(sk) if 'bone' in a.lower()])
L.append('skeleton bone methods: %s' % [a for a in dir(skel) if 'bone' in a.lower()])
L.append('AnimationLibrary: %s' % [a for a in dir(unreal.AnimationLibrary) if 'bone' in a.lower() or 'skeleton' in a.lower()][:20])
# material
mat=unreal.load_asset('/Game/DCC/Goblin/Mesh/Goblin')
L.append('material asset: %s' % (mat.get_class().get_name() if mat else None))
if mat:
    L.append('mat textures: %s' % [ (str(p.parameter_info.name), p.parameter_value.get_name() if p.parameter_value else None) for p in mat.get_editor_property('texture_parameter_values')] if mat.get_class().get_name()=='MaterialInstanceConstant' else 'material (not instance)')
# manny skeleton candidates
for p in unreal.EditorAssetLibrary.list_assets('/Game/Characters', True, False):
    if 'Skeleton' in p or p.endswith('SKM_Manny') or 'SKM_' in p: L.append('char asset: '+p)
open(unreal.Paths.project_saved_dir()+'DCC_goblin_inspect.txt','w').write('\n'.join(L)+'\n')
unreal.SystemLibrary.execute_console_command(None,'QUIT_EDITOR')
