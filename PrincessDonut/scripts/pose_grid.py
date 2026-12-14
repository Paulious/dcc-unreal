# usage: blender -b file.blend --python pose_grid.py -- <outprefix>
import bpy, sys, math, numpy as np
from mathutils import Matrix
me=bpy.data.objects['Mesh_0']; arm=bpy.data.objects['PrincessDonut_Rig']
def reset():
    for pb in arm.pose.bones: pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=(1,0,0,0); pb.location=(0,0,0)
def rw(n,axis,deg):
    pb=arm.pose.bones[n]; R=Matrix.Rotation(math.radians(deg),3,axis); rest=pb.bone.matrix_local.to_3x3()
    pb.rotation_quaternion=(rest.inverted()@R@rest).to_quaternion()
def both(n,axis,deg):
    rw(n.replace('#','L'),axis,deg); rw(n.replace('#','R'),axis,deg if axis=='X' else -deg)
POSES={
 'rest':lambda:None,
 'F_elbow':lambda:(both('Front_#_Upper','X',-25),both('Front_#_Lower','X',75),both('Front_#_Paw','X',-20)),
 'F_reach':lambda:(both('Front_#_Shoulder','X',-18),both('Front_#_Upper','X',-30),both('Front_#_Lower','X',10)),
 'R_stride':lambda:(both('Rear_#_Hip','X',-35),both('Rear_#_Upper','X',30),both('Rear_#_Lower','X',-30)),
 'R_hock':lambda:(both('Rear_#_Hip','X',25),both('Rear_#_Upper','X',45),both('Rear_#_Lower','X',-70),both('Rear_#_Paw','X',20)),
 'tail_up':lambda:[rw('Tail_0%d'%i,'X',d) for i,d in enumerate((-10,8,10,10,8,6),1)],
 'tail_sway':lambda:[rw('Tail_0%d'%i,'Z',d) for i,d in enumerate((8,12,14,14,12,10),1)],
 'head':lambda:(rw('Neck_01','X',-10),rw('Neck_02','X',-10),rw('Head','Z',30),rw('Spine_02','Z',8)),
}
sc=bpy.context.scene
sc.render.engine='BLENDER_WORKBENCH'; sc.render.resolution_x=700; sc.render.resolution_y=520
sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='SINGLE'; sh.single_color=(0.78,0.78,0.8); arm.hide_render=True
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
co.location=(6,0,0); co.rotation_euler=(math.radians(90),0,math.radians(90)); cam.ortho_scale=1.3
rest=np.array([v.co[:] for v in me.data.vertices]); ed=np.array([e.vertices[:] for e in me.data.edges])
rl=np.maximum(np.linalg.norm(rest[ed[:,0]]-rest[ed[:,1]],axis=1),1e-6)
for name,fn in POSES.items():
    reset(); fn(); bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get(); em=me.evaluated_get(dg).to_mesh()
    pos=np.array([v.co[:] for v in em.vertices]); r=np.linalg.norm(pos[ed[:,0]]-pos[ed[:,1]],axis=1)/rl
    print('GRID %-9s stretch max=%.2f  n>1.8=%d n>2.5=%d'%(name,r.max(),(r>1.8).sum(),(r>2.5).sum()))
    sc.render.filepath=sys.argv[-1]+name+'.png'; bpy.ops.render.render(write_still=True)
