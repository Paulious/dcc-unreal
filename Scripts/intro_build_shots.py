import unreal, random, math, traceback
L = []
D = '/Game/DCC/Intro'
FPS = 30
AT = unreal.AssetToolsHelpers.get_asset_tools()

def log(m): L.append(str(m))

def key(ch, f, v, interp='LINEAR'):
    try:
        ip = getattr(unreal.MovieSceneKeyInterpolation, interp)
        ch.add_key(unreal.FrameNumber(int(f)), float(v), 0.0, unreal.SequenceTimeUnit.DISPLAY_RATE, ip)
    except Exception:
        ch.add_key(unreal.FrameNumber(int(f)), float(v))

def xform_section(binding, nframes):
    tr = binding.add_track(unreal.MovieScene3DTransformTrack)
    sec = tr.add_section(); sec.set_range(0, nframes)
    return sec.get_all_channels()

def put(ch, f, loc=None, rot=None, scale=None, interp='LINEAR'):
    for base, v in ((0, loc), (3, rot), (6, scale)):
        if v is None: continue
        for i in range(3):
            if v[i] is not None: key(ch[base + i], f, v[i], interp)

def run():
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(D + '/L_Intro_World')
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actors = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    houses = {}
    for k, a in actors.items():
        if k.startswith('House_'):
            _, s, i = k.split('_'); houses[(int(s), int(i))] = a
    carl, cat, gate, skyred = actors['Carl'], actors['Donut'], actors['GateRoot'], actors['SkyRed']
    skyred.set_actor_hidden_in_game(False)
    carl0 = (carl.get_actor_location(), carl.get_actor_rotation())
    cat0 = (cat.get_actor_location(), cat.get_actor_rotation())
    idle = unreal.load_asset('/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle')
    jog = unreal.load_asset('/Game/Characters/Mannequins/Anims/Unarmed/Jog/MF_Unarmed_Jog_Fwd')
    HIDE_Z = -1500.0
    H = {}
    for k, a in houses.items():
        sc = a.get_actor_scale3d(); loc = a.get_actor_location()
        H[k] = (a, loc, sc)

    def vec(v): return (v.x, v.y, v.z)

    def new_seq(name, secs):
        p = D + '/' + name
        if unreal.EditorAssetLibrary.does_asset_exist(p):
            raise RuntimeError('exists: ' + name)
        seq = AT.create_asset(name, D, unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
        seq.set_display_rate(unreal.FrameRate(FPS, 1))
        n = int(secs * FPS)
        seq.set_playback_start(0); seq.set_playback_end(n)
        return seq, n

    def add_cam(seq, n, focal):
        cam = eas.spawn_actor_from_class(unreal.CineCameraActor, unreal.Vector(0, 0, 200))
        cam.set_actor_label('Cam_' + seq.get_name())
        cam.get_cine_camera_component().set_editor_property('current_focal_length', focal)
        b = seq.add_possessable(cam)
        ch = xform_section(b, n)
        ct = seq.add_track(unreal.MovieSceneCameraCutTrack)
        cs = ct.add_section(); cs.set_range(0, n)
        cs.set_camera_binding_id(seq.get_binding_id(b))
        return ch

    def anim_track(seq, n, anim):
        b = seq.add_possessable(carl)
        tr = b.add_track(unreal.MovieSceneSkeletalAnimationTrack)
        sec = tr.add_section(); sec.set_range(0, n)
        sec.params.animation = anim
        return b

    def carl_cat(seq, n, carl_loc, carl_rot, cat_loc, cat_rot, anim=None):
        """constant placement for Carl and Donut; every transform channel is keyed (incl. scale)."""
        bc = seq.add_possessable(carl)
        put(xform_section(bc, n), 0, carl_loc or vec(carl0[0]), carl_rot or (0, 0, carl0[1].yaw), (1, 1, 1))
        if anim:
            tr = bc.add_track(unreal.MovieSceneSkeletalAnimationTrack)
            sec = tr.add_section(); sec.set_range(0, n); sec.params.animation = anim
        bk = seq.add_possessable(cat)
        put(xform_section(bk, n), 0, cat_loc or vec(cat0[0]), cat_rot or (0, 0, cat0[1].yaw), vec(cat.get_actor_scale3d()))
        return bc, bk

    def sky_keys(seq, n, red_from):
        b = seq.add_possessable(skyred)
        ch = xform_section(b, n)
        if red_from is None:
            put(ch, 0, scale=(0.001, 0.001, 0.001))
        else:
            put(ch, 0, scale=(0.001, 0.001, 0.001) if red_from > 0 else (690, 690, 690))
            if red_from > 0:
                put(ch, red_from - 1, scale=(0.001, 0.001, 0.001), interp='CONSTANT')
                put(ch, red_from, scale=(690, 690, 690), interp='CONSTANT')
        put(ch, 0, loc=(0, 0, 0))

    def gate_keys(seq, n, pts):
        b = seq.add_possessable(gate)
        ch = xform_section(b, n)
        for f, z in pts: put(ch, f, loc=(4700 - 4700, 0, z))   # root actor sits at x=GX via actor loc; keys are absolute so keep x
        return ch

    def houses_flat(seq, n):
        for k, (a, loc, sc) in H.items():
            b = seq.add_possessable(a)
            ch = xform_section(b, n)
            put(ch, 0, loc=(loc.x, loc.y, loc.z * 0.05), scale=(sc.x, sc.y, sc.z * 0.05))

    def finish(seq):
        unreal.EditorAssetLibrary.save_asset(seq.get_path_name().split('.')[0], False)

    gate0 = gate.get_actor_location()

    def gate_track(seq, n, pts):
        b = seq.add_possessable(gate)
        ch = xform_section(b, n)
        for f, z in pts: put(ch, f, loc=(gate0.x, gate0.y, z), rot=(0, 0, 0), scale=(0.05, 0.05, 0.05))

    def set_cam(ch, f, loc, rot): put(ch, f, loc=loc, rot=rot)

    cx, cy, cz = vec(carl0[0])
    # ---------------- S1: quiet street, dolly in (12 s)
    seq, n = new_seq('LS_Intro_S1_Street', 12)
    ch = add_cam(seq, n, 28)
    set_cam(ch, 0, (-2600, -120, 210), (0, 0, 0)); set_cam(ch, n, (-1250, -120, 190), (0, 0, 0))
    sky_keys(seq, n, None); gate_track(seq, n, [(0, HIDE_Z)])
    carl_cat(seq, n, None, None, None, None, idle)
    finish(seq); log('S1 ok')

    # ---------------- S2: Carl and Donut at the door (18 s)
    seq, n = new_seq('LS_Intro_S2_Doorway', 18)
    ch = add_cam(seq, n, 40)
    set_cam(ch, 0, (cx - 60, cy + 1250, 150), (0, 0, -90)); set_cam(ch, n, (cx - 20, cy + 520, 160), (0, 2, -90))
    sky_keys(seq, n, None); gate_track(seq, n, [(0, HIDE_Z)])
    carl_cat(seq, n, None, None, None, None, idle)
    finish(seq); log('S2 ok')

    # ---------------- S3: neighbour's window (15 s)
    wx, wy = vec(actors['NeighbourWindow'].get_actor_location())[:2]
    seq, n = new_seq('LS_Intro_S3_Window', 15)
    ch = add_cam(seq, n, 40)
    set_cam(ch, 0, (wx - 10, wy - 720, 235), (0, 0, 90)); set_cam(ch, n, (wx + 4, wy - 470, 245), (0, 1, 90))
    sky_keys(seq, n, None); gate_track(seq, n, [(0, HIDE_Z)])
    carl_cat(seq, n, (cx, cy, HIDE_Z), (0, 0, 0), (cx + 85, cy, HIDE_Z), (0, 0, 90), idle)
    finish(seq); log('S3 ok')

    # ---------------- S4: the collapse (20 s)
    seq, n = new_seq('LS_Intro_S4_Collapse', 20)
    ch = add_cam(seq, n, 28)
    pts = [(0, (-1700, -60, 180), (0, 0, 0)), (240, (-1000, 0, 210), (0, -1, 0)), (n, (-600, 0, 760), (0, -14, 2))]
    random.seed(11)
    def base(f):
        for (f0, l0, r0), (f1, l1, r1) in zip(pts, pts[1:]):
            if f0 <= f <= f1:
                u = (f - f0) / float(f1 - f0)
                return [l0[k] + (l1[k] - l0[k]) * u for k in range(3)], [r0[k] + (r1[k] - r0[k]) * u for k in range(3)]
        return list(pts[-1][1]), list(pts[-1][2])
    for f in range(0, n + 1, 2):
        l, r = base(f)
        amp = 0.0
        if f >= 45: amp = max(0.0, 1.0 - (f - 45) / 330.0)
        if 45 <= f <= 62: amp = 2.2
        l = [l[0] + random.uniform(-6, 6) * amp, l[1] + random.uniform(-9, 9) * amp, l[2] + random.uniform(-7, 7) * amp]
        r = [r[0] + random.uniform(-0.5, 0.5) * amp, r[1] + random.uniform(-0.7, 0.7) * amp, r[2] + random.uniform(-0.9, 0.9) * amp]
        set_cam(ch, f, tuple(l), tuple(r))
    sky_keys(seq, n, 45); gate_track(seq, n, [(0, HIDE_Z)])
    carl_cat(seq, n, (cx, cy, HIDE_Z), (0, 0, 0), (cx + 85, cy, HIDE_Z), (0, 0, 90), idle)
    for (s, i), (a, loc, sc) in H.items():
        b = seq.add_possessable(a)
        hch = xform_section(b, n)
        t0 = int((2.0 + (9 - i) * 0.42 + (0.15 if s > 0 else 0.0)) * FPS)
        t1 = t0 + int(1.1 * FPS)
        tilt = random.choice([-1, 1]) * random.uniform(3, 9)
        put(hch, 0, loc=vec(loc), rot=(0, 0, 0), scale=vec(sc))
        put(hch, t0, loc=vec(loc), rot=(0, 0, 0), scale=vec(sc))
        put(hch, (t0 + t1) // 2, loc=(loc.x, loc.y, loc.z * 0.5), rot=(tilt, 0, 0), scale=(sc.x, sc.y, sc.z * 0.45))
        put(hch, t1, loc=(loc.x, loc.y, loc.z * 0.05), rot=(0, 0, 0), scale=(sc.x, sc.y, sc.z * 0.05))
    finish(seq); log('S4 ok')

    # ---------------- S5: Carl alone in the dust, the voice (15 s)
    seq, n = new_seq('LS_Intro_S5_Wasteland', 15)
    ch = add_cam(seq, n, 32)
    set_cam(ch, 0, (950, 20, 150), (0, 0, 180)); set_cam(ch, n, (1500, 60, 330), (0, -7, 180))
    sky_keys(seq, n, 0); gate_track(seq, n, [(0, HIDE_Z)]); houses_flat(seq, n)
    carl_cat(seq, n, (300, 0, 0), (0, 0, -90), (385, -45, 30), (0, 0, 0), idle)
    finish(seq); log('S5 ok')

    # ---------------- S6: the gate rises (20 s)
    seq, n = new_seq('LS_Intro_S6_Gate', 20)
    ch = add_cam(seq, n, 24)
    set_cam(ch, 0, (3300, 0, 200), (0, 0, 0)); set_cam(ch, 210, (3900, 0, 250), (0, 3, 0)); set_cam(ch, n, (4330, 0, 300), (0, 2, 0))
    sky_keys(seq, n, 0); houses_flat(seq, n)
    gate_track(seq, n, [(0, HIDE_Z), (30, HIDE_Z), (210, 0)])
    carl_cat(seq, n, (cx, cy, HIDE_Z), (0, 0, 0), (cx + 85, cy, HIDE_Z), (0, 0, 90), idle)
    finish(seq); log('S6 ok')

    # ---------------- S7: the run (15 s)
    seq, n = new_seq('LS_Intro_S7_Run', 15)
    ch = add_cam(seq, n, 26)
    X0, X1 = 400, 4380
    sky_keys(seq, n, 0); houses_flat(seq, n); gate_track(seq, n, [(0, 0)])
    bc = seq.add_possessable(carl)
    cch = xform_section(bc, n)
    put(cch, 0, loc=(X0, 0, 0), rot=(0, 0, -90), scale=(1, 1, 1)); put(cch, n, loc=(X1, 0, 0), rot=(0, 0, -90), scale=(1, 1, 1))
    tr = bc.add_track(unreal.MovieSceneSkeletalAnimationTrack)
    sec = tr.add_section(); sec.set_range(0, n); sec.params.animation = jog
    bk = seq.add_possessable(cat)
    kch = xform_section(bk, n)
    for f in range(0, n + 1, 5):
        x = X0 + (X1 - X0) * f / n
        put(kch, f, loc=(x + 60, -105, 30 + (14 if (f // 5) % 2 else 0)), rot=(0, 0, 0), scale=vec(cat.get_actor_scale3d()), interp='LINEAR')
    set_cam(ch, 0, (X0 - 720, 90, 250), (0, -4, 0)); set_cam(ch, n - 60, (X1 - 900, 70, 270), (0, -4, 0)); set_cam(ch, n, (X1 - 640, 20, 290), (0, -2, 0))
    finish(seq); log('S7 ok')
    unreal.EditorLevelLibrary.save_current_level()

try:
    run()
except Exception:
    L.append(traceback.format_exc())
open(unreal.Paths.project_saved_dir() + 'DCC_intro_shots.txt', 'w').write('\n'.join(L) + '\n')
unreal.SystemLibrary.execute_console_command(None, 'QUIT_EDITOR')
