import bpy, sys, math, numpy as np
sys.argv=[sys.argv[0]]+['--']
exec(open(r'D:/Projects/DCC-Unreal/DCC_Unreal_poc/PrincessDonut/scripts/pose_walk.py').read().split("sc=bpy.context.scene")[0])
reset(); POSES['F_fwd'](); bpy.context.view_layer.update()
em=me.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
pos=np.array([v.co[:] for v in em.vertices]); rest=np.array([v.co[:] for v in me.data.vertices]); ed=np.array([e.vertices[:] for e in me.data.edges])
ab=np.abs(np.linalg.norm(pos[ed[:,0]]-pos[ed[:,1]],axis=1)-np.linalg.norm(rest[ed[:,0]]-rest[ed[:,1]],axis=1))
sel=np.nonzero(ab>0.02)[0]; c=rest[ed[sel,0]]
print('TEARS',len(sel))
for name,cond in (('x<-0.05 (L side)',c[:,0]<-0.05),('mid |x|<0.05',abs(c[:,0])<0.05),('x>0.05 (R side)',c[:,0]>0.05)):
    s=c[cond]; 
    if len(s): print('TEARS',name,len(s),'y[%.2f,%.2f] z[%.2f,%.2f] mean=(%.2f,%.2f,%.2f)'%(s[:,1].min(),s[:,1].max(),s[:,2].min(),s[:,2].max(),*s.mean(0)))
h,_=np.histogram(c[:,2],bins=[-0.6,-0.4,-0.3,-0.2,-0.1,0,0.1,0.2,0.6]); print('TEARS by z bins [-0.6,-0.4,-0.3,-0.2,-0.1,0,0.1,0.2,0.6]:',h)
