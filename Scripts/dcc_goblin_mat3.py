import unreal
ml=unreal.MaterialEditingLibrary
m=unreal.load_asset('/Game/DCC/Goblin/M_Goblin')
L=[]
mul=ml.get_material_property_input_node(m, unreal.MaterialProperty.MP_BASE_COLOR)
em=ml.get_material_property_input_node(m, unreal.MaterialProperty.MP_EMISSIVE_COLOR)
ins=ml.get_inputs_for_material_expression(m, mul)
tex=[e for e in ins if isinstance(e, unreal.MaterialExpressionTextureSample)][0]
tint=[e for e in ins if isinstance(e, unreal.MaterialExpressionVectorParameter)][0]
lum=ml.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -420, -500); lum.set_editor_property('constant', unreal.LinearColor(0.3,0.59,0.11,1))
dot=ml.create_material_expression(m, unreal.MaterialExpressionDotProduct, -250, -450)
ml.connect_material_expressions(tex,'RGB',dot,'A'); ml.connect_material_expressions(lum,'',dot,'B')
g3=ml.create_material_expression(m, unreal.MaterialExpressionMultiply, -80, -450)
ml.connect_material_expressions(dot,'',g3,'A'); ml.connect_material_expressions(tint,'',g3,'B')
gain=ml.create_material_expression(m, unreal.MaterialExpressionConstant, -80, -330); gain.set_editor_property('r',1.8)
boost=ml.create_material_expression(m, unreal.MaterialExpressionMultiply, 90, -420)
ml.connect_material_expressions(g3,'',boost,'A'); ml.connect_material_expressions(gain,'',boost,'B')
st=ml.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -80, -250)
st.set_editor_property('parameter_name','TintStrength'); st.set_editor_property('default_value',0.0)
lerp=ml.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, 280, -300)
ml.connect_material_expressions(tex,'RGB',lerp,'A'); ml.connect_material_expressions(boost,'',lerp,'B'); ml.connect_material_expressions(st,'',lerp,'Alpha')
ml.connect_material_property(lerp,'',unreal.MaterialProperty.MP_BASE_COLOR)
# emissive: re-source from the new colour
ems=ml.get_inputs_for_material_expression(m, em)
k=[e for e in ems if isinstance(e, unreal.MaterialExpressionConstant)][0]
em2=ml.create_material_expression(m, unreal.MaterialExpressionMultiply, 460, -200)
ml.connect_material_expressions(lerp,'',em2,'A'); ml.connect_material_expressions(k,'',em2,'B')
ml.connect_material_property(em2,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
ml.recompile_material(m)
unreal.EditorAssetLibrary.save_asset('/Game/DCC/Goblin/M_Goblin',False)
open(unreal.Paths.project_saved_dir()+'DCC_mat3.txt','w').write('ok')
unreal.SystemLibrary.execute_console_command(None,'QUIT_EDITOR')
