"""Lighting pass: v17 -> v18 (darker, pools of torchlight, cool haze, fixed exposure).
Creates L_DCC_HybridWorld_v18 as a copy of v17 if it does not exist; if v18 already exists (this script's own earlier output)
it re-applies the same absolute values so the numbers can be tuned. v17 itself is never modified.
Only level actors are changed. No pack material or mesh asset is touched.
"""
import unreal, traceback

SRC = '/Game/DCC/L_DCC_HybridWorld_v17'
DST = '/Game/DCC/L_DCC_HybridWorld_v18'
REPORT = unreal.Paths.project_saved_dir() + 'DCC_v18_lighting.txt'
L = []

# ---- tuning values (absolute, so re-running is idempotent)
TORCH = dict(intensity=340.0, radius=560.0)      # wall torches: were 500-650 / 850-900
CANDLE = dict(intensity=120.0, radius=280.0)     # glyph / plaque lights: were 300 / 450
SAFE = dict(intensity=380.0, radius=700.0)       # safe room candlelight: was 700 / 1100
SKYLIGHT = 0.05                                  # was 0.06
FOG_DENSITY = 0.010                              # was 0.004
FOG_COLOR = unreal.LinearColor(0.020, 0.030, 0.055, 1.0)   # cool blue haze
EXPOSURE = dict(bias=-1.6, min_b=0.7, max_b=0.9)  # nearly fixed so dark rooms are not auto-brightened
GRADE = dict(saturation=0.80, vignette=0.45, bloom=0.35, indirect=0.55)


def say(s):
    L.append(s)


def setp(obj, name, val):
    try:
        obj.set_editor_property(name, val)
        return True
    except Exception as ex:
        say('  could not set %s: %s' % (name, ex))
        return False


try:
    lvl = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    if not unreal.EditorAssetLibrary.does_asset_exist(DST):
        assert unreal.EditorAssetLibrary.does_asset_exist(SRC), 'v17 missing'
        assert unreal.EditorAssetLibrary.duplicate_asset(SRC, DST), 'duplicate failed'
        unreal.EditorAssetLibrary.save_asset(DST)
        say('created v18 from v17')
    else:
        say('v18 exists: re-applying values to it')
    lvl.load_level(DST)
    cur = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name()
    say('loaded: %s' % cur)
    assert 'v18' in cur, 'v18 is not the loaded level; refusing to save into another level'

    n = dict(torch=0, candle=0, safe=0, other=0)
    for a in eas.get_all_level_actors():
        cn = a.get_class().get_name()
        lab = a.get_actor_label()
        if cn == 'PointLight':
            c = a.get_component_by_class(unreal.PointLightComponent)
            if lab == 'DCC_V09_SafeRoom_Candlelight':
                p, k = SAFE, 'safe'
            elif lab.endswith('_Light'):
                col = c.get_editor_property('light_color')
                # glyph/plaque lights are pale (215,150); torches are saturated orange
                if col.g >= 200:
                    p, k = CANDLE, 'candle'
                else:
                    p, k = TORCH, 'torch'
            else:
                n['other'] += 1
                continue
            c.set_editor_property('intensity', p['intensity'])
            c.set_editor_property('attenuation_radius', p['radius'])
            n[k] += 1
        elif cn == 'SkyLight':
            sk = a.get_component_by_class(unreal.SkyLightComponent)
            sk.set_editor_property('intensity', SKYLIGHT)
            setp(sk, 'light_color', unreal.Color(r=150, g=175, b=255, a=255))
        elif cn == 'ExponentialHeightFog':
            fc = a.get_component_by_class(unreal.ExponentialHeightFogComponent)
            setp(fc, 'fog_density', FOG_DENSITY)
            setp(fc, 'fog_inscattering_luminance', FOG_COLOR)
            say('fog props: %s' % [x for x in dir(fc) if 'volum' in x.lower()])
            for nm in ('volumetric_fog', 'b_volumetric_fog', 'enable_volumetric_fog'):
                if nm in dir(fc):
                    setp(fc, nm, True)
            setp(fc, 'volumetric_fog_scattering_distribution', 0.4)
            setp(fc, 'volumetric_fog_distance', 6000.0)
    say('lights: %s' % n)

    pp = None
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == 'DCC_V09_DungeonPostProcess':
            pp = a
    assert pp is not None, 'post process volume not found'
    st = pp.get_editor_property('settings')
    vals = {
        'auto_exposure_bias': EXPOSURE['bias'],
        'auto_exposure_min_brightness': EXPOSURE['min_b'],
        'auto_exposure_max_brightness': EXPOSURE['max_b'],
        'color_saturation': unreal.Vector4(GRADE['saturation'], GRADE['saturation'], GRADE['saturation'], 1.0),
        'vignette_intensity': GRADE['vignette'],
        'bloom_intensity': GRADE['bloom'],
        'indirect_lighting_intensity': GRADE['indirect'],
    }
    for k, v in vals.items():
        try:
            st.set_editor_property('override_' + k, True)
            st.set_editor_property(k, v)
        except Exception as ex:
            say('  post-process %s not set: %s' % (k, ex))
    pp.set_editor_property('settings', st)

    assert lvl.save_current_level(), 'save failed'
    say('saved v18')
except Exception:
    say(traceback.format_exc())
open(REPORT, 'w').write('\n'.join(L))
unreal.SystemLibrary.execute_console_command(None, 'QUIT_EDITOR')
