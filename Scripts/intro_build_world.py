import unreal, random, math, traceback
L = []
ml = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
D = '/Game/DCC/Intro'

def mat_unlit(name, rgb):
    p = D + '/' + name
    if unreal.EditorAssetLibrary.does_asset_exist(p):
        return unreal.load_asset(p)
    m = AT.create_asset(name, D, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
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
M_HOUSE = mat_unlit('M_Intro_House', (0.022, 0.022, 0.036))
M_GROUND = mat_unlit('M_Intro_Ground', (0.04, 0.043, 0.068))
M_ROAD = mat_unlit('M_Intro_Road', (0.075, 0.08, 0.115))
M_WIN = mat_unlit('M_Intro_Window', (1.0, 0.62, 0.22))
M_LAMP = mat_unlit('M_Intro_Lamp', (1.0, 0.8, 0.45))
M_STAR = mat_unlit('M_Intro_Star', (6.0, 6.0, 6.0))
M_EDGE = mat_unlit('M_Intro_GateEdge', (1.2, 2.2, 3.5))
M_RUBBLE = mat_unlit('M_Intro_Rubble', (0.03, 0.025, 0.03))
M_SKY = mat_sky('M_Intro_Sky', (0.015, 0.02, 0.07), (0.55, 0.2, 0.08))
M_SKYRED = mat_sky('M_Intro_SkyRed', (0.06, 0.0, 0.01), (1.0, 0.1, 0.03))

level = D + '/L_Intro_World'
if unreal.EditorAssetLibrary.does_asset_exist(level):
    L.append('ABORT: level exists')
else:
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).new_level(level)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    CUBE = unreal.load_asset('/Engine/BasicShapes/Cube.Cube')
    SPH = unreal.load_asset('/Engine/BasicShapes/Sphere.Sphere')
    CYL = unreal.load_asset('/Engine/BasicShapes/Cylinder.Cylinder')
    CONE = unreal.load_asset('/Engine/BasicShapes/Cone.Cone')
    def sm(mesh, mat, loc, scale, rot=(0, 0, 0), label=None, folder=None, parent=None):
        a = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*loc))
        c = a.static_mesh_component
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        c.set_static_mesh(mesh); c.set_material(0, mat)
        c.set_editor_property('cast_shadow', False)
        a.set_actor_scale3d(unreal.Vector(*scale))
        a.set_actor_rotation(unreal.Rotator(roll=rot[0], pitch=rot[1], yaw=rot[2]), False)
        if label: a.set_actor_label(label)
        if folder: a.set_folder_path(folder)
        if parent:
            a.attach_to_actor(parent, '', unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
        return a
    sky = sm(SPH, M_SKY, (0, 0, 0), (700, 700, 700), label='Sky', folder='Env')
    sky2 = sm(SPH, M_SKYRED, (0, 0, 0), (690, 690, 690), label='SkyRed', folder='Env')
    sky2.set_actor_hidden_in_game(True)
    sm(CUBE, M_GROUND, (0, 0, -5), (600, 120, 0.1), label='Ground', folder='Env')
    sm(CUBE, M_ROAD, (0, 0, -2), (600, 8, 0.1), label='Road', folder='Env')
    random.seed(7)
    houses = {}
    for side in (-1, 1):
        for i in range(10):
            x = -1800 + i * 640
            y = side * (1000 + random.randint(-60, 60))
            w, d, h = 520, 520, random.randint(430, 560)
            body = sm(CUBE, M_HOUSE, (x, y, h / 2), (w / 100, d / 100, h / 100), label='House_%d_%d' % (side, i), folder='Houses')
            sm(CUBE, M_HOUSE, (x, y, h), (w / 100 * 1.04, 3.8, 3.8), rot=(45, 0, 0), label='Roof', folder='Houses', parent=body)
            for wx in (-130, 120):
                if random.random() < 0.7:
                    sm(CUBE, M_WIN, (x + wx, y - side * (d / 2 + 2), h * 0.45), (0.85, 0.05, 1.05), label='Win', folder='Houses', parent=body)
            houses[(side, i)] = (body, x, y, h, d)
    for i in range(7):
        for side in (-1, 1):
            x = -1500 + i * 1000
            y = side * 330
            if abs(x + 520) < 220: continue
            sm(CYL, M_BLACK, (x, y, 230), (0.14, 0.14, 4.6), label='LampPole', folder='Lamps')
            sm(SPH, M_LAMP, (x, y, 470), (0.55, 0.55, 0.55), label='LampGlow', folder='Lamps')
    # ---- Carl's doorway (house -1,2 faces +Y) ----
    body, hx, hy, hh, hd = houses[(-1, 2)]
    face_y = hy + hd / 2
    sm(CUBE, M_WIN, (hx, face_y + 2, 120), (2.3, 0.05, 2.4), label='DoorLight', folder='Carl')
    sm(CUBE, M_HOUSE, (hx, face_y + 40, 8), (2.4, 1.2, 0.16), label='Step', folder='Carl')
    skm = unreal.load_asset('/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple')
    carl = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(hx - 35, face_y + 90, 16))
    carl.set_actor_label('Carl'); carl.set_folder_path('Carl')
    cc = carl.skeletal_mesh_component
    cc.set_skeletal_mesh_asset(skm)
    for s in range(len(cc.get_materials())):
        cc.set_material(s, M_BLACK)
    cc.set_editor_property('cast_shadow', False)
    cc.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    cc.set_animation(unreal.load_asset('/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle'))
    cc.play(True)
    carl.set_actor_rotation(unreal.Rotator(0, 0, 0), False)
    # ---- Donut (cat) ----
    cx, cy = hx + 60, face_y + 80
    cat = sm(SPH, M_BLACK, (cx, cy, 34), (0.01, 0.01, 0.01), label='Donut', folder='Carl')
    sm(SPH, M_BLACK, (cx, cy, 34), (0.72, 0.38, 0.40), label='DonutBody', folder='Carl', parent=cat)
    sm(SPH, M_BLACK, (cx + 36, cy, 62), (0.40, 0.38, 0.36), label='DonutHead', folder='Carl', parent=cat)
    for s2 in (-1, 1):
        sm(CONE, M_BLACK, (cx + 34, cy + s2 * 15, 79), (0.19, 0.14, 0.32), rot=(s2 * -8, 0, 0), label='DonutEar', folder='Carl', parent=cat)
        for lx in (26, -22):
            sm(CYL, M_BLACK, (cx + lx, cy + s2 * 11, 13), (0.11, 0.11, 0.30), label='DonutLeg', folder='Carl', parent=cat)
    # fluffy tail curling out to the side so it reads from front and back
    for k, (tx, ty, tz, r) in enumerate([(-30, 8, 40, 0.22), (-34, 20, 45, 0.22), (-35, 31, 52, 0.21), (-33, 41, 62, 0.21), (-29, 48, 74, 0.20), (-24, 52, 87, 0.19), (-19, 54, 100, 0.18), (-14, 52, 111, 0.16)]):
        sm(SPH, M_BLACK, (cx + tx, cy + ty, tz), (r, r, r), label='DonutTail', folder='Carl', parent=cat)
    cat.set_actor_rotation(unreal.Rotator(0, 0, 90), False)
    # ---- the neighbour's window (house +1,4 faces -Y) ----
    body, nx, ny, nh, nd = houses[(1, 4)]
    nf = ny - nd / 2
    sm(CUBE, M_WIN, (nx, nf - 2, 250), (2.2, 0.05, 2.0), label='NeighbourWindow', folder='Neighbour')
    for bx in (-110, 0, 110):
        sm(CUBE, M_HOUSE, (nx + bx, nf - 4, 250), (0.07, 0.06, 2.04), label='Frame', folder='Neighbour')
    sm(CUBE, M_HOUSE, (nx, nf - 4, 250), (2.3, 0.06, 0.07), label='Frame', folder='Neighbour')
    for k, (ox, w2, hh, rz) in enumerate([(-122, 0.16, 2.2, 2), (-104, 0.12, 2.1, -3), (-142, 0.14, 2.3, 4), (-88, 0.10, 2.0, -5), (122, 0.14, 2.2, -2), (140, 0.12, 2.3, 3)]):
        sm(CUBE, M_BLACK, (nx + ox, nf - 8 - k, 250 + (110 - hh * 50)), (w2, 0.08, hh), rot=(0, rz, 0), label='Drape', folder='Neighbour')
    wom = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(nx + 10, nf - 55, 118))
    wom.set_actor_label('Neighbour'); wom.set_folder_path('Neighbour')
    wc = wom.skeletal_mesh_component
    wc.set_skeletal_mesh_asset(skm)
    for k2 in range(len(wc.get_materials())):
        wc.set_material(k2, M_BLACK)
    wc.set_editor_property('cast_shadow', False)
    wc.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    wc.set_animation(unreal.load_asset('/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle'))
    wc.play(True)
    wom.set_actor_rotation(unreal.Rotator(0, 0, 180), False)
    wom.set_actor_scale3d(unreal.Vector(0.84, 0.9, 0.97))
    sm(SPH, M_BLACK, (nx + 10, nf - 52, 286), (0.25, 0.20, 0.27), label='NeighbourHair', folder='Neighbour')
    sm(SPH, M_BLACK, (nx + 10, nf - 56, 312), (0.15, 0.15, 0.13), label='NeighbourBun', folder='Neighbour')
    # ---- the gate at the end of the street: glowing portal frame + black star tunnel ----
    GX = 4700
    gate = sm(CUBE, M_BLACK, (GX, 0, 0), (0.05, 0.05, 0.05), label='GateRoot', folder='Gate')
    OW, OH = 315, 630          # half-width / height of the opening
    T = 55                     # frame thickness
    sm(CUBE, M_EDGE, (GX, -(OW + T / 2), (OH + T) / 2), (0.7, T / 100, (OH + T) / 100), label='GatePillarL', folder='Gate', parent=gate)
    sm(CUBE, M_EDGE, (GX, (OW + T / 2), (OH + T) / 2), (0.7, T / 100, (OH + T) / 100), label='GatePillarR', folder='Gate', parent=gate)
    sm(CUBE, M_EDGE, (GX, 0, OH + T / 2), (0.7, (2 * OW + 2 * T) / 100, T / 100), label='GateLintel', folder='Gate', parent=gate)
    # outer stone surround so the outline reads against the sky
    sm(CUBE, M_BLACK, (GX - 30, -(OW + T + 90), (OH + T + 160) / 2), (0.5, 1.8, (OH + T + 160) / 100), label='GateStoneL', folder='Gate', parent=gate)
    sm(CUBE, M_BLACK, (GX - 30, (OW + T + 90), (OH + T + 160) / 2), (0.5, 1.8, (OH + T + 160) / 100), label='GateStoneR', folder='Gate', parent=gate)
    sm(CUBE, M_BLACK, (GX - 30, 0, OH + T + 80), (0.5, (2 * OW + 2 * T + 360) / 100, 1.6), label='GateStoneTop', folder='Gate', parent=gate)
    # tunnel walls (black) so the star field is only seen through the opening
    TL = 3300
    sm(CUBE, M_BLACK, (GX + TL / 2, -OW - 10, OH / 2), (TL / 100, 0.2, OH / 100), label='TunL', folder='Gate', parent=gate)
    sm(CUBE, M_BLACK, (GX + TL / 2, OW + 10, OH / 2), (TL / 100, 0.2, OH / 100), label='TunR', folder='Gate', parent=gate)
    sm(CUBE, M_BLACK, (GX + TL / 2, 0, OH + 10), (TL / 100, 2 * OW / 100 + 0.4, 0.2), label='TunTop', folder='Gate', parent=gate)
    sm(CUBE, M_BLACK, (GX + TL / 2, 0, 6), (TL / 100, 2 * OW / 100 + 0.4, 0.1), label='TunFloor', folder='Gate', parent=gate)
    sm(CUBE, M_BLACK, (GX + TL, 0, OH / 2), (0.2, 2 * OW / 100 + 0.4, OH / 100), label='TunEnd', folder='Gate', parent=gate)
    random.seed(3)
    for k in range(1700):
        dist = random.randint(0, TL - 150)
        sx = GX + 90 + dist
        sy = random.randint(-OW + 8, OW - 8)
        sz = random.randint(12, OH - 8)
        sc = random.uniform(0.012, 0.035) * (1.0 + dist / 900.0)
        sm(SPH, M_STAR, (sx, sy, sz), (sc, sc, sc), label='Star', folder='Gate/Stars', parent=gate)
    # fog + post look
    fog = eas.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0))
    fc = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
    fc.set_editor_property('fog_density', 0.004)
    fc.set_editor_property('fog_inscattering_luminance', unreal.LinearColor(0.25, 0.12, 0.08, 1))
    pp = eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
    pp.set_actor_label('IntroLook'); pp.set_editor_property('unbound', True)
    st = pp.get_editor_property('settings')
    for k, v in (('auto_exposure_min_brightness', 0.6), ('auto_exposure_max_brightness', 0.6), ('auto_exposure_bias', -0.55),
                 ('bloom_intensity', 1.1), ('bloom_threshold', 0.6), ('vignette_intensity', 0.55), ('scene_fringe_intensity', 0.35)):
        st.set_editor_property('override_' + k, True); st.set_editor_property(k, v)
    pp.set_editor_property('settings', st)
    unreal.EditorLevelLibrary.save_current_level()
    L.append('built %s: houses=%d' % (level, len(houses)))
    L.append('carl door x=%.0f face_y=%.0f ; neighbour x=%.0f face_y=%.0f' % (hx, face_y, nx, nf))
open(unreal.Paths.project_saved_dir() + 'DCC_intro_world.txt', 'w').write('\n'.join(L) + '\n')
unreal.SystemLibrary.execute_console_command(None, 'QUIT_EDITOR')
