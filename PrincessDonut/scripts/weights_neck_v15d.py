# Extra diffusion of weights in the jaw/neck transition only. v15b -> v15d
import bpy, numpy as np, os
me=bpy.data.objects['Mesh_0']; SRC=bpy.data.filepath; DST=os.path.join(os.path.dirname(SRC),'PrincessDonut_Rig_v15d.blend'); assert not os.path.exists(DST)
n=len(me.data.vertices); G=len(me.vertex_groups)
W=np.zeros((n,G))
for v in me.data.vertices:
    for g in v.groups: W[v.index,g.group]=g.weight
P=np.array([v.co[:] for v in me.data.vertices])
def ss(x): x=np.clip(x,0,1); return x*x*(3-2*x)
zone=(ss((P[:,2]-0.02)/0.08)*(1-ss((P[:,2]-0.34)/0.08))*ss((-P[:,1]-0.18)/0.06))[:,None]   # z .05-.34, in front of y=-0.2
ed=np.array([e.vertices[:] for e in me.data.edges]); a_=np.concatenate([ed[:,0],ed[:,1]]); b_=np.concatenate([ed[:,1],ed[:,0]])
deg=np.bincount(a_,minlength=n).astype(float); deg[deg==0]=1
names=[g.name for g in me.vertex_groups]; allow=np.array([nm in ('Head','Neck_01','Neck_02','Chest','Spine_02') for nm in names])
def trunc(W,k=4):
    idx=np.argpartition(-W,k,axis=1)[:,k:]; W=W.copy(); np.put_along_axis(W,idx,0,axis=1); s=W.sum(1,keepdims=True); return W/np.where(s>0,s,1)
for _ in range(400):
    acc=np.zeros_like(W); np.add.at(acc,a_,W[b_]); acc/=deg[:,None]
    Wn=(1-0.5*zone)*W+0.5*zone*acc
    Wn[:,~allow]=W[:,~allow]            # other bones (legs) untouched
    s=Wn.sum(1,keepdims=True); W=Wn/np.where(s>0,s,1)
W=trunc(W); W[W<0.005]=0; s=W.sum(1,keepdims=True); W=W/np.where(s>0,s,1)
for g in me.vertex_groups: g.remove(range(n))
for gi in range(G):
    for i in np.nonzero(W[:,gi])[0]: me.vertex_groups[gi].add([int(i)],float(W[i,gi]),'REPLACE')
bpy.ops.wm.save_as_mainfile(filepath=DST); print('SAVED',DST)
