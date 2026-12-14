import unreal, traceback
L=[]
def step(name, fn):
    try:
        r = fn(); L.append('OK   %s %s' % (name, r if r is not None else '')); return r
    except Exception as ex:
        L.append('FAIL %s: %s' % (name, ex)); L.append(traceback.format_exc()[-600:]); return None
AT = unreal.AssetToolsHelpers.get_asset_tools()
D = '/Game/DCC/Goblin'
SK = unreal.load_asset(D + '/Mesh/SK_Goblin')
MANNY = unreal.load_asset('/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple')

def make_material():
    ml = unreal.MaterialEditingLibrary
    if unreal.EditorAssetLibrary.does_asset_exist(D + '/M_Goblin'):
        return 'exists'
    m = AT.create_asset('M_Goblin', D, unreal.Material, unreal.MaterialFactoryNew())
    def tex(name, x, y, normal=False):
        t = unreal.load_asset(D + '/Textures/goblin_base_DefaultMaterial_' + name)
        n = ml.create_material_expression(m, unreal.MaterialExpressionTextureSample, x, y)
        n.set_editor_property('texture', t)
        if normal: n.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        return n
    bc = tex('BaseColor', -500, -200); nm = tex('Normal', -500, 100, True); ro = tex('Roughness', -500, 400)
    mt = tex('Metallic', -500, 650)
    ml.connect_material_property(bc, 'RGB', unreal.MaterialProperty.MP_BASE_COLOR)
    ml.connect_material_property(nm, 'RGB', unreal.MaterialProperty.MP_NORMAL)
    ml.connect_material_property(ro, 'R', unreal.MaterialProperty.MP_ROUGHNESS)
    ml.connect_material_property(mt, 'R', unreal.MaterialProperty.MP_METALLIC)
    ml.recompile_material(m)
    unreal.EditorAssetLibrary.save_asset(D + '/M_Goblin', False)
    return 'created'
step('material', make_material)

def assign_mat():
    m = unreal.load_asset(D + '/M_Goblin')
    mats = SK.get_editor_property('materials')
    sm = mats[0]
    sm.set_editor_property('material_interface', m)
    mats[0] = sm
    SK.set_editor_property('materials', mats)
    unreal.EditorAssetLibrary.save_asset(D + '/Mesh/SK_Goblin', False)
    return 'assigned'
step('assign material', assign_mat)

def make_rig(name, mesh):
    path = D + '/Retarget/' + name
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        return unreal.load_asset(path)
    rig = AT.create_asset(name, D + '/Retarget', unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
    c = unreal.IKRigController.get_controller(rig)
    c.set_skeletal_mesh(mesh)
    L.append('     %s auto-characterize: %s' % (name, c.apply_auto_generated_retarget_definition()))
    L.append('     %s chains: %s' % (name, [str(ch) for ch in c.get_retarget_chains()] if hasattr(c, 'get_retarget_chains') else 'n/a'))
    unreal.EditorAssetLibrary.save_asset(path, False)
    return rig
rig_m = step('IK rig Manny', lambda: make_rig('IK_Manny', MANNY))
rig_g = step('IK rig Goblin', lambda: make_rig('IK_Goblin', SK))

def make_rtg():
    path = D + '/Retarget/RTG_Manny_To_Goblin'
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        return unreal.load_asset(path)
    r = AT.create_asset('RTG_Manny_To_Goblin', D + '/Retarget', unreal.IKRetargeter, unreal.IKRetargetFactory())
    c = unreal.IKRetargeterController.get_controller(r)
    c.set_ik_rig(unreal.RetargetSourceOrTarget.SOURCE, rig_m)
    c.set_ik_rig(unreal.RetargetSourceOrTarget.TARGET, rig_g)
    L.append('     add default ops: %s' % c.add_default_ops())
    L.append('     auto map chains: %s' % c.auto_map_chains(unreal.AutoMapChainType.FUZZY, True))
    unreal.EditorAssetLibrary.save_asset(path, False)
    return r
rtg = step('retargeter', make_rtg)

ANIMS = ['Unarmed/MM_Idle', 'Unarmed/Walk/MF_Unarmed_Walk_Fwd', 'Unarmed/Jog/MF_Unarmed_Jog_Fwd', 'Unarmed/Attack/MM_Attack_01',
         'Unarmed/Attack/MM_Attack_02', 'Death/MM_Death_Front_01', 'Rifle/HitReact/MM_HitReact_Front_Lgt_01']
def retarget():
    src = [unreal.EditorAssetLibrary.find_asset_data('/Game/Characters/Mannequins/Anims/' + a) for a in ANIMS]
    src = [a for a in src if a.is_valid()]
    L.append('     source anims: %d' % len(src))
    res = unreal.IKRetargetBatchOperation.duplicate_and_retarget(src, MANNY, SK, rtg, '', '', 'Gob_', '', D + '/Anims', False)
    unreal.EditorAssetLibrary.save_directory(D, True, True)
    return [str(a.get_full_name()) for a in res]

step('retarget animations', retarget)
open(unreal.Paths.project_saved_dir() + 'DCC_goblin_setup.txt', 'w').write('\n'.join(L) + '\n')
unreal.SystemLibrary.execute_console_command(None, 'QUIT_EDITOR')
