# usage: blender -b file.blend --python pose_test.py -- <outprefix>
import bpy, sys, math
from mathutils import Matrix, Vector
me=bpy.data.objects['Mesh_0']; arm=bpy.data.objects['PrincessDonut_Rig']
for pb in arm.pose.bones: pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=(1,0,0,0); pb.location=(0,0,0)
def rw(n,axis,deg):  # rotate bone about a world axis through its head (rest-frame)
    pb=arm.pose.bones[n]; R=Matrix.Rotation(math.radians(deg),3,axis); rest=pb.bone.matrix_local.to_3x3()
    pb.rotation_quaternion=(rest.inverted()@R@rest).to_quaternion()
# pose: lifted front-left (shoulder swing fwd, elbow folded), rear-right stepping (hip fwd, knee/hock flex), tail curl, head up
rw('Front_L_Upper','X',-35); rw('Front_L_Lower','X',70); rw('Front_L_Paw','X',-25)
rw('Rear_R_Hip','X',-30);   rw('Rear_R_Upper','X',45); rw('Rear_R_Lower','X',-50)
for i,d in enumerate((18,22,25,25,20,15),1): rw('Tail_0%d'%i,'X',d)
rw('Neck_01','X',8)
dg=bpy.context.evaluated_depsgraph_get(); bpy.context.view_layer.update()
import numpy as np
ev=me.evaluated_get(dg); em=ev.to_mesh()
rest=np.array([v.co[:] for v in me.data.vertices]); pos=np.array([v.co[:] for v in em.vertices])
ed=np.array([e.vertices[:] for e in me.data.edges])
r=np.linalg.norm(pos[ed[:,0]]-pos[ed[:,1]],axis=1)/np.maximum(np.linalg.norm(rest[ed[:,0]]-rest[ed[:,1]],axis=1),1e-6)
print('STRETCH max=%.2f p99.9=%.2f n>1.8=%d n>2.5=%d'%(r.max(),np.percentile(r,99.9),(r>1.8).sum(),(r>2.5).sum()))
bad=ed[r>1.8]; 
if len(bad): 
    c=rest[bad[:,0]]; print('STRETCH_BBOX',c.min(0).round(2),c.max(0).round(2))
sc=bpy.context.scene
sc.render.engine='BLENDER_WORKBENCH'; sc.render.resolution_x=1200; sc.render.resolution_y=800
sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='SINGLE'; sh.single_color=(0.78,0.78,0.8); sh.show_xray=False
arm.hide_render=True
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
def shot(name,loc,rot,scale):
    co.location=loc; co.rotation_euler=[math.radians(a) for a in rot]; cam.ortho_scale=scale
    sc.render.filepath=sys.argv[-1]+name; bpy.ops.render.render(write_still=True)
shot('pose_side_L.png',(6,0,0.0),(90,0,90),1.6)     # from +X side? looks toward -X => sees right side
shot('pose_side_R.png',(-6,0,0.0),(90,0,-90),1.6)
shot('pose_front.png',(0,-6,0),(90,0,0),1.4)
