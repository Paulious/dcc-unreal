# Blend v03 (broad) weights over the torso/shoulders/hips with v15b (firm) weights on lower legs, head, tail. Saves v16<variant>.
import bpy, numpy as np, json, os, sys
VAR=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'a'
ZLO,ZHI={'a':(-0.30,-0.18),'b':(-0.36,-0.22),'c':(-0.26,-0.12)}[VAR]
me=bpy.data.objects['Mesh_0']; SRC=bpy.data.filepath
DST=os.path.join(os.path.dirname(SRC),'PrincessDonut_Rig_v16%s.blend'%VAR); assert not os.path.exists(DST)
D=os.path.join(os.path.dirname(SRC),'data'); W3=np.load(os.path.join(D,'w_v03.npy')); n3=json.load(open(os.path.join(D,'w_v03.json')))
names=[g.name for g in me.vertex_groups]; n=len(me.data.vertices)
WB=np.zeros((n,len(names)))
for v in me.data.vertices:
    for g in v.groups: WB[v.index,g.group]=g.weight
WA=np.zeros_like(WB)
for j,nm in enumerate(n3):
    if nm in names: WA[:,names.index(nm)]=W3[:,j]
if 'Root' in names: WA[:,names.index('Root')]=0
P=np.array([v.co[:] for v in me.data.vertices])
def ss(x): x=np.clip(x,0,1); return x*x*(3-2*x)
z,y=P[:,2],P[:,1]
t=ss((ZHI-z)/(ZHI-ZLO))                                   # 1 on lower legs, 0 above the belly line
head=ss((z-0.12)/0.10)*ss((-y-0.24)/0.08)                 # head zone -> firm weights
tail=ss((y-0.36)/0.05)*ss((z-0.02)/0.06)                   # tail zone -> firm weights
t=np.maximum(t,np.maximum(head,tail))[:,None]
W=t*WB+(1-t)*WA
s=W.sum(1,keepdims=True); W=W/np.where(s>1e-9,s,1)
def trunc(W,k=4):
    idx=np.argpartition(-W,k,axis=1)[:,k:]; W=W.copy(); np.put_along_axis(W,idx,0,axis=1); s=W.sum(1,keepdims=True); return W/np.where(s>0,s,1)
W=trunc(W); W[W<0.005]=0; s=W.sum(1,keepdims=True); W=W/np.where(s>0,s,1)
for g in me.vertex_groups: g.remove(range(n))
for gi in range(len(names)):
    for i in np.nonzero(W[:,gi])[0]: me.vertex_groups[gi].add([int(i)],float(W[i,gi]),'REPLACE')
print('unweighted',int((W.sum(1)<0.5).sum()))
bpy.ops.wm.save_as_mainfile(filepath=DST); print('SAVED',DST)
