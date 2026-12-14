import unreal, math, traceback
L = []
ml = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
D = '/Game/DCC/Intro'
if not unreal.EditorAssetLibrary.does_directory_exist(D):
    unreal.EditorAssetLibrary.make_directory(D)

def mat_unlit(name, rgb, two_sided=False):
    p = D + '/' + name
    if unreal.EditorAssetLibrary.does_asset_exist(p):
        return unreal.load_asset(p)
    m = AT.create_asset(name, D, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property('two_sided', two_sided)
    c = ml.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -300, 0)
    c.set_editor_property('constant', unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1))
    ml.connect_material_property(c, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    ml.recompile_material(m)
    unreal.EditorAssetLibrary.save_asset(p, False)
    return m

def mat_sky(name, top, horizon):
    p = D + '/' + name
    if unreal.EditorAssetLibrary.does_asset_exist(p):
        return unreal.load_asset(p)
    m = AT.create_asset(name, D, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property('two_sided', True)
    uv = ml.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -900, 0)
    mask = ml.create_material_expression(m, unreal.MaterialExpressionComponentMask, -700, 0)
    mask.set_editor_property('g', True); mask.set_editor_property('r', False)
    ml.connect_material_expressions(uv, '', mask, '')
    # sphere V runs 0 (top) .. 1 (bottom); horizon at 0.5. alpha = clamp(V*2) -> 0 top, 1 horizon
    mul = ml.create_material_expression(m, unreal.MaterialExpressionMultiply, -520, 0)
    two = ml.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 120); two.set_editor_property('r', 2.0)
    ml.connect_material_expressions(mask, '', mul, 'A'); ml.connect_material_expressions(two, '', mul, 'B')
    sat = ml.create_material_expression(m, unreal.MaterialExpressionSaturate, -360, 0)
    ml.connect_material_expressions(mul, '', sat, '')
    pw = ml.create_material_expression(m, unreal.MaterialExpressionPower, -220, 0)
    ex = ml.create_material_expression(m, unreal.MaterialExpressionConstant, -360, 120); ex.set_editor_property('r', 2.2)
    ml.connect_material_expressions(sat, '', pw, 'Base'); ml.connect_material_expressions(ex, '', pw, 'Exp')
    ct = ml.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -220, -150)
    ct.set_editor_property('constant', unreal.LinearColor(top[0], top[1], top[2], 1))
    ch = ml.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -220, 150)
    ch.set_editor_property('constant', unreal.LinearColor(horizon[0], horizon[1], horizon[2], 1))
    lerp = ml.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, 0, 0)
    ml.connect_material_expressions(ct, '', lerp, 'A'); ml.connect_material_expressions(ch, '', lerp, 'B')
    ml.connect_material_expressions(pw, '', lerp, 'Alpha')
    ml.connect_material_property(lerp, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    ml.recompile_material(m)
    unreal.EditorAssetLibrary.save_asset(p, False)
    return m

M_BLACK = mat_unlit('M_Intro_Black', (0.004, 0.004, 0.007))
M_HOUSE = mat_unlit('M_Intro_House', (0.012, 0.012, 0.02))
M_GROUND = mat_unlit('M_Intro_Ground', (0.02, 0.022, 0.035))
M_WIN = mat_unlit('M_Intro_Window', (1.0, 0.62, 0.22))
M_LAMP = mat_unlit('M_Intro_Lamp', (1.0, 0.8, 0.45))
M_SKY = mat_sky('M_Intro_Sky', (0.015, 0.02, 0.07), (0.55, 0.2, 0.08))

level = D + '/L_Intro_Street'
if unreal.EditorAssetLibrary.does_asset_exist(level):
    L.append('ABORT: level exists')
else:
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).new_level(level)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    CUBE = unreal.load_asset('/Engine/BasicShapes/Cube.Cube')
    SPH = unreal.load_asset('/Engine/BasicShapes/Sphere.Sphere')
    CYL = unreal.load_asset('/Engine/BasicShapes/Cylinder.Cylinder')
    CONE = unreal.load_asset('/Engine/BasicShapes/Cone.Cone')
    def sm(mesh, mat, loc, scale, rot=(0, 0, 0), label=None, folder=None):
        a = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*loc))
        c = a.static_mesh_component
        c.set_static_mesh(mesh)
        c.set_material(0, mat)
        c.set_editor_property('cast_shadow', False)
        a.set_actor_scale3d(unreal.Vector(*scale))
        a.set_actor_rotation(unreal.Rotator(roll=rot[0], pitch=rot[1], yaw=rot[2]), False)
        if label: a.set_actor_label(label)
        if folder: a.set_folder_path(folder)
        return a
    # sky dome + ground
    sm(SPH, M_SKY, (0, 0, 0), (700, 700, 700), label='Sky', folder='Env')
    sm(CUBE, M_GROUND, (0, 0, -5), (400, 120, 0.1), label='Ground', folder='Env')
    sm(CUBE, mat_unlit('M_Intro_Road', (0.035, 0.037, 0.055)), (0, 0, -2), (400, 8, 0.1), label='Road', folder='Env')
    # houses either side of the street
    import random
    random.seed(7)
    houses = []
    for side in (-1, 1):
        for i in range(9):
            x = -1800 + i * 640
            y = side * (1000 + random.randint(-60, 60))
            w, d, h = 520, 520, random.randint(430, 560)
            body = sm(CUBE, M_HOUSE, (x, y, h / 2), (w / 100, d / 100, h / 100), label='House_%d_%d' % (side, i), folder='Houses')
            # pitched roof from two slabs
            roof_h = 170
            for s2 in (-1, 1):
                sm(CUBE, M_HOUSE, (x, y + s2 * w * 0.0 + s2 * 150, h + 90), (w / 100 * 1.15, 3.2, 0.3), rot=(0, 0, 0), label='Roof_%d_%d_%d' % (side, i, s2), folder='Houses')
            houses.append((x, y, side, h))
            # lit windows facing the street (two or three per house)
            for wx in (-130, 120):
                lit = random.random() < 0.7
                if lit:
                    sm(CUBE, M_WIN, (x + wx, y - side * (d / 2 + 2), h * 0.45), (0.85, 0.05, 1.05), label='Win_%d_%d' % (side, i), folder='Windows')
    # street lamps
    for i in range(6):
        for side in (-1, 1):
            x = -1500 + i * 1000
            y = side * 330
            sm(CYL, M_BLACK, (x, y, 230), (0.14, 0.14, 4.6), label='LampPole', folder='Lamps')
            sm(SPH, M_LAMP, (x, y, 470), (0.55, 0.55, 0.55), label='LampGlow', folder='Lamps')
    # fog for depth haze
    fog = eas.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0))
    fc = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
    fc.set_editor_property('fog_density', 0.004)
    for prop in ('fog_inscattering_luminance', 'fog_inscattering_color'):
        try:
            fc.set_editor_property(prop, unreal.LinearColor(0.25, 0.12, 0.08, 1)); L.append('fog prop ' + prop); break
        except Exception as ex:
            pass
    unreal.EditorLevelLibrary.save_current_level()
    L.append('built level %s with %d houses' % (level, len(houses)))
open(unreal.Paths.project_saved_dir() + 'DCC_intro_scene.txt', 'w').write('\n'.join(L) + '\n')
unreal.SystemLibrary.execute_console_command(None, 'QUIT_EDITOR')
