import bpy, math, sys, os
OUT=[a for a in sys.argv if a.startswith('OUT=')][0][4:]; ACT=[a for a in sys.argv if a.startswith('ACT=')][0][4:]
arm=bpy.data.objects['PrincessDonut_Rig']; me=bpy.data.objects['Mesh_0']; sc=bpy.context.scene
arm.animation_data.action=bpy.data.actions[ACT]; a=arm.animation_data.action
f0,f1=int(a.frame_range[0]),int(a.frame_range[1])
sc.render.engine='BLENDER_WORKBENCH'; sc.render.resolution_x=720; sc.render.resolution_y=450
sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='SINGLE'; sh.single_color=(0.82,0.80,0.78); sh.show_shadows=True; arm.hide_render=True
for v in ('SIDE','UNDER','THREEQ'): pass
cam=bpy.data.cameras.new('c'); cam.type='PERSP'; cam.lens=50; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
views={'side':((4.2,0,0.0),(90,0,90)),'threeq':((3.0,-3.0,1.1),(72,0,45)),'under':((0.0,-0.2,-3.2),(180,0,0))}
which=[a for a in sys.argv if a.startswith('VIEWS=')][0][6:].split(',')
step=int([a for a in sys.argv if a.startswith('STEP=')][0][5:]) if any(a.startswith('STEP=') for a in sys.argv) else 1
for vn in which:
    loc,rot=views[vn]; co.location=loc; co.rotation_euler=[math.radians(x) for x in rot]
    if vn=='under': cam.type='ORTHO'; cam.ortho_scale=1.25
    else: cam.type='PERSP'
    for f in range(f0,f1+1,step):
        sc.frame_set(f); sc.render.filepath='%s_%s_%03d.png'%(OUT,vn,f); bpy.ops.render.render(write_still=True)
