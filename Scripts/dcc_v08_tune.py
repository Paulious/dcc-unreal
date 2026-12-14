"""Fix torch colours in v08 (unreal.Color is B,G,R,A) and re-tune exposure. Edits v08 in place (v08 is new and unreleased)."""
import unreal
EXPOSURE_BIAS, MIN_B, MAX_B = -1.0, 0.5, 1.5
INTENS = {'torch': 700.0, 'safetorch': 450.0, 'glow': 220.0}
ss = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/DCC/L_DCC_HybridWorld_v08')
n = 0
for a in ss.get_all_level_actors():
    lab = a.get_actor_label()
    if lab.startswith('DCC_V08_Torch') or lab.startswith('DCC_V08_SafeRoom_Torch') or lab.startswith('DCC_HYB_SafeGlow'):
        c = a.get_component_by_class(unreal.PointLightComponent)
        c.set_editor_property('light_color', unreal.Color(r=255, g=140, b=60, a=255))
        c.set_editor_property('intensity', INTENS['torch' if 'Torch_' in lab and 'SafeRoom' not in lab else ('safetorch' if 'SafeRoom_Torch' in lab else 'glow')])
        n += 1
    if lab == 'DCC_V08_DungeonPostProcess':
        st = a.get_editor_property('settings')
        st.set_editor_property('auto_exposure_bias', EXPOSURE_BIAS)
        st.set_editor_property('auto_exposure_min_brightness', MIN_B)
        st.set_editor_property('auto_exposure_max_brightness', MAX_B)
        a.set_editor_property('settings', st)
unreal.EditorLoadingAndSavingUtils.save_current_level()
open(unreal.Paths.project_saved_dir() + 'DCC_v08_tune.txt', 'w').write('recoloured %d lights\n' % n)
unreal.SystemLibrary.execute_console_command(None, 'QUIT_EDITOR')
