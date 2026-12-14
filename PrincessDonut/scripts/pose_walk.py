# walking-range pose grid + worst-edge report. usage: blender -b f.blend --python pose_walk.py -- <outprefix>
import bpy, sys, math, numpy as np
from mathutils import Matrix
me=bpy.data.objects['Mesh_0']; arm=bpy.data.objects['PrincessDonut_Rig']
def reset():
    for pb in arm.pose.bones: pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=(1,0,0,0); pb.location=(0,0,0)
def rw(n,axis,deg):
    pb=arm.pose.bones[n]; R=Matrix.Rotation(math.radians(deg),3,axis); rest=pb.bone.matrix_local.to_3x3()
    pb.rotation_quaternion=(rest.inverted()@R@rest).to_quaternion()
def L(n,axis,deg): rw(n.replace('#','L'),axis,deg)
def R(n,axis,deg): rw(n.replace('#','R'),axis,deg)
# walking-range: foreleg forward swing (shoulder 10, humerus -20, elbow +25), back swing; hind: hip -20, stifle, hock flex
POSES={
 'rest':lambda:None,
 'F_fwd':lambda:(L('Front_#_Shoulder','X',-10),L('Front_#_Upper','X',-20),L('Front_#_Lower','X',15),R('Front_#_Shoulder','X',8),R('Front_#_Upper','X',18)),
 'F_lift':lambda:(L('Front_#_Shoulder','X',-8),L('Front_#_Upper','X',-15),L('Front_#_Lower','X',55),L('Front_#_Paw','X',-20)),
 'R_fwd':lambda:(L('Rear_#_Hip','X',-25),L('Rear_#_Upper','X',20),L('Rear_#_Lower','X',-30),R('Rear_#_Hip','X',20),R('Rear_#_Upper','X',-10)),
 'R_lift':lambda:(L('Rear_#_Hip','X',-10),L('Rear_#_Upper','X',35),L('Rear_#_Lower','X',-55),L('Rear_#_Paw','X',25)),
 'spine':lambda:[rw(n,'Z',d) for n,d in (('Spine_01',5),('Spine_02',6),('Chest',5),('Neck_01',4),('Head',-8))],
}
sc=bpy.context.scene
sc.render.engine='BLENDER_WORKBENCH'; sc.render.resolution_x=700; sc.render.resolution_y=520
sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='SINGLE'; sh.single_color=(0.78,0.78,0.8); arm.hide_render=True
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
co.location=(6,0,-0.02); co.rotation_euler=(math.radians(90),0,math.radians(90)); cam.ortho_scale=1.45
rest=np.array([v.co[:] for v in me.data.vertices]); ed=np.array([e.vertices[:] for e in me.data.edges])
rl=np.maximum(np.linalg.norm(rest[ed[:,0]]-rest[ed[:,1]],axis=1),1e-6)
vg=[g.name for g in me.vertex_groups]
def wt(i): return ' '.join('%s:%.2f'%(vg[g.group],g.weight) for g in sorted(me.data.vertices[i].groups,key=lambda g:-g.weight))
for name,fn in POSES.items():
    reset(); fn(); bpy.context.view_layer.update()
    em=me.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    pos=np.array([v.co[:] for v in em.vertices]); r=np.linalg.norm(pos[ed[:,0]]-pos[ed[:,1]],axis=1)/rl
    ab=np.abs(np.linalg.norm(pos[ed[:,0]]-pos[ed[:,1]],axis=1)-rl)
    print('WALK %-7s max_edge_growth=%.1fcm  edges>1cm=%d  >2cm=%d  (ratio max %.1f)'%(name,ab.max()*100,(ab>0.01).sum(),(ab>0.02).sum(),r.max()))
    if False:
        for k in np.argsort(-r)[:3]:
            a,b=ed[k]; print('   worst %.1f at rest(%.2f,%.2f,%.2f)\n     A %s\n     B %s'%(r[k],*rest[a],wt(a),wt(b)))
    sc.render.filepath=sys.argv[-1]+name+'.png'; bpy.ops.render.render(write_still=True)
