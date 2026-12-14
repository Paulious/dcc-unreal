import bpy, sys, math
sys.argv=[sys.argv[0],'--']+[a for a in sys.argv if a.startswith('OUT=')]
OUT=[a for a in sys.argv if a.startswith('OUT=')][0][4:]
exec(open(r'D:/Projects/DCC-Unreal/DCC_Unreal_poc/PrincessDonut/scripts/pose_walk.py').read().split("sc=bpy.context.scene")[0])
k=0.7
reset(); L('Front_#_Shoulder','X',-10*k);L('Front_#_Upper','X',-20*k);L('Front_#_Lower','X',15*k);R('Front_#_Shoulder','X',8*k);R('Front_#_Upper','X',18*k)
L('Rear_#_Hip','X',-25*k);L('Rear_#_Upper','X',20*k);L('Rear_#_Lower','X',-30*k);R('Rear_#_Hip','X',20*k);R('Rear_#_Upper','X',-10*k)
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sc.render.resolution_x=800; sc.render.resolution_y=500
sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='SINGLE'; sh.single_color=(0.78,0.78,0.8); arm.hide_render=True
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
def shot(nm,loc,rot,scale):
    co.location=loc; co.rotation_euler=[math.radians(a) for a in rot]; cam.ortho_scale=scale; sc.render.filepath=OUT+nm; bpy.ops.render.render(write_still=True)
shot('_side.png',(6,0,-0.05),(90,0,90),1.3)            # near-side (right) view
shot('_under.png',(0,0,-6),(180,0,0),1.2)                # from below: belly between the legs
