import bpy, sys, math, numpy as np
sys.argv=[sys.argv[0],'--']
exec(open(r'D:/Projects/DCC-Unreal/DCC_Unreal_poc/PrincessDonut/scripts/pose_walk.py').read().split("sc=bpy.context.scene")[0])
rest=np.array([v.co[:] for v in me.data.vertices]); ed=np.array([e.vertices[:] for e in me.data.edges]); rl=np.linalg.norm(rest[ed[:,0]]-rest[ed[:,1]],axis=1)
def measure(fn):
    reset(); fn(); bpy.context.view_layer.update()
    em=me.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); pos=np.array([v.co[:] for v in em.vertices])
    ab=np.abs(np.linalg.norm(pos[ed[:,0]]-pos[ed[:,1]],axis=1)-rl); return ab.max()*100,(ab>0.01).sum(),(ab>0.02).sum()
for k in (1.0,0.7,0.5):
    f=lambda:(L('Front_#_Shoulder','X',-10*k),L('Front_#_Upper','X',-20*k),L('Front_#_Lower','X',15*k),R('Front_#_Shoulder','X',8*k),R('Front_#_Upper','X',18*k))
    g=lambda:(L('Rear_#_Hip','X',-25*k),L('Rear_#_Upper','X',20*k),L('Rear_#_Lower','X',-30*k),R('Rear_#_Hip','X',20*k),R('Rear_#_Upper','X',-10*k))
    print('SWEEP amp=%.1f front: max=%.1fcm >1cm=%d >2cm=%d | rear: max=%.1fcm >1cm=%d >2cm=%d'%((k,)+measure(f)+measure(g)))
