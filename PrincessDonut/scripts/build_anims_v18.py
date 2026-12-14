# Build Donut_Idle and Donut_Walk_Royal on the v15b rig; save as v17. Planar IK legs, baked to deform bones.
import bpy, math, os, sys, numpy as np
from mathutils import Matrix, Vector
SRC=bpy.data.filepath; DST=os.path.join(os.path.dirname(SRC),'PrincessDonut_Rig_v18.blend'); assert not os.path.exists(DST)
me=bpy.data.objects['Mesh_0']; arm=bpy.data.objects['PrincessDonut_Rig']; scn=bpy.context.scene
scn.render.fps=30
B=arm.data.bones; PB=arm.pose.bones
def H(n): return Vector(B[n].head_local)
def T(n): return Vector(B[n].tail_local)
def yz(v): return np.array([v[1],v[2]])
def ang(v): return math.atan2(v[1],v[0])
def dirv(a): return np.array([math.cos(a),math.sin(a)])
for pb in PB: pb.rotation_mode='QUATERNION'
def reset():
    for pb in PB: pb.rotation_quaternion=(1,0,0,0); pb.location=(0,0,0)
def setrel(n,R):   # R = 3x3 desired rotation (world-axes) relative to parent frame
    rest=B[n].matrix_local.to_3x3(); PB[n].rotation_quaternion=(rest.inverted()@R@rest).to_quaternion()
def RX(a): return Matrix.Rotation(a,3,'X')
def RY(a): return Matrix.Rotation(a,3,'Y')
def RZ(a): return Matrix.Rotation(a,3,'Z')
d2r=math.radians
def ss(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def mj(x): x=min(1,max(0,x)); return x*x*x*(10-15*x+6*x*x)   # min-jerk
# ---- rest geometry per leg (planar y,z) ----
def leg_rest(side,kind):
    p='%s_%s_'%(kind,side)
    if kind=='Front':
        return dict(S=yz(H(p+'Shoulder')),J0=yz(H(p+'Upper')),J1=yz(H(p+'Lower')),J2=yz(H(p+'Paw')),J3=yz(T(p+'Paw')))
    return dict(J0=yz(H(p+'Hip')),J1=yz(H(p+'Upper')),J2=yz(H(p+'Lower')),J3=yz(H(p+'Paw')),J4=yz(T(p+'Paw')))
def ik2(j0,tgt,a,b,bend):
    d=np.linalg.norm(tgt-j0); d=min(max(d,abs(a-b)+1e-4),a+b-1e-4)
    A=math.acos(max(-1,min(1,(a*a+d*d-b*b)/(2*a*d)))); th=ang(tgt-j0)
    j1=j0+a*dirv(th+bend*A); return j1
def bend_sign(j0,j1,j2):
    c=(j2-j0)[0]*(j1-j0)[1]-(j2-j0)[1]*(j1-j0)[0]; return 1 if c>0 else -1
# gait parameters (royal: slow, deliberate, high lifts)
CFG={'Front':dict(s=0.18,lift=0.060,flex=d2r(38)),'Rear':dict(s=0.18,lift=0.050,flex=d2r(28))}
def toe_path(kind,rest_toe,c,off,duty=0.64):
    u=(c-off)%1.0; s=CFG[kind]['s']; yn=rest_toe[0]; zg=rest_toe[1]
    if u<duty: y=yn-s/2+s*(u/duty); z=zg; sw=0.0
    else:
        w=(u-duty)/(1-duty); y=yn+s/2-s*mj(w); z=zg+CFG[kind]['lift']*math.sin(math.pi*ss(w) if False else math.pi*w)**1.2; sw=math.sin(math.pi*w)
    return np.array([y,z]),sw
def pose_leg(side,kind,c,off,walking=True):
    p='%s_%s_'%(side,kind) if False else '%s_%s_'%(kind,side)
    G=leg_rest(side,kind)
    if kind=='Front':
        S,J0,J1,J2,J3=G['S'],G['J0'],G['J1'],G['J2'],G['J3']
        a=np.linalg.norm(J1-J0); b=np.linalg.norm(J2-J1); Lp=np.linalg.norm(J3-J2); phi0=ang(J3-J2)
        toe0=J3
        if walking: toe,sw=toe_path('Front',toe0,c,off)
        else: toe,sw=toe0,0.0
        # scapula glides with leg reach
        beta=0.5*math.atan2(toe[0]-toe0[0],0.5)
        setrel(p+'Shoulder',RX(beta)); bpy.context.view_layer.update()
        J0p=yz(PB[p+'Upper'].head)
        phi=phi0+CFG['Front']['flex']*sw
        W=toe-Lp*dirv(phi)
        bend=bend_sign(J0,J1,J2)
        J1n=ik2(J0p,W,a,b,bend)
        a1=ang(J1n-J0p)-ang(J1-J0); a2=ang(W-J1n)-ang(J2-J1); a3=phi-phi0
        setrel(p+'Upper',RX(a1-beta)); setrel(p+'Lower',RX(a2-a1)); setrel(p+'Paw',RX(a3-a2))
        return toe
    J0,J1,J2,J3,J4=G['J0'],G['J1'],G['J2'],G['J3'],G['J4']
    a=np.linalg.norm(J1-J0); b=np.linalg.norm(J2-J1); Lm=np.linalg.norm(J3-J2); Lp=np.linalg.norm(J4-J3)
    phim0=ang(J3-J2); phip0=ang(J4-J3)
    if walking: toe,sw=toe_path('Rear',J4,c,off)
    else: toe,sw=J4,0.0
    phip=phip0+CFG['Rear']['flex']*sw; phim=phim0-0.5*CFG['Rear']['flex']*sw
    A=toe-Lp*dirv(phip); Hk=A-Lm*dirv(phim)
    bend=bend_sign(J0,J1,J2)
    J1n=ik2(J0,Hk,a,b,bend)
    a1=ang(J1n-J0)-ang(J1-J0); a2=ang(Hk-J1n)-ang(J2-J1); a3=phim-phim0; a4=phip-phip0
    setrel(p+'Hip',RX(a1)); setrel(p+'Upper',RX(a2-a1)); setrel(p+'Lower',RX(a3-a2)); setrel(p+'Paw',RX(a4-a3))
    return toe
def body(c,walking=True,idle_t=0.0,mode='walk'):
    TAU=2*math.pi
    if mode=='walk':
        ph=lambda x,o=0:TAU*(c-o)
        # lateral spine flex travelling forward, counter-yaw to keep the head calm
        ys=[('Spine_01',2.0,0.00),('Spine_02',2.0,-0.08),('Chest',1.6,-0.16)]
        tot=0
        for n,A,o in ys:
            yaw=d2r(A)*math.sin(ph(0,o)); tot+=yaw
            setrel(n,RZ(yaw)@RY(d2r(1.6)*math.sin(ph(0,o+0.25))))
        setrel('Pelvis',RZ(d2r(1.6)*math.sin(ph(0,0.5)))@RY(d2r(1.8)*math.sin(ph(0,0.5+0.25))))
        PB['Pelvis'].location=(0,0,0.0035*math.sin(TAU*2*c+0.6))
        setrel('Neck_01',RZ(-0.5*tot)@RX(d2r(-2))); setrel('Neck_02',RZ(-0.4*tot)@RX(d2r(-3)))
        setrel('Head',RZ(-0.3*tot+d2r(2.0)*math.sin(ph(0,0.3)))@RX(d2r(-4)))
        tails=[(5,0.00),(6,0.06),(7,0.12),(8,0.18),(8,0.24),(9,0.30)]
        for i,(A,o) in enumerate(tails,1):
            setrel('Tail_0%d'%i,RZ(d2r(A)*math.sin(ph(0,o)))@RX(d2r(1.6)*math.sin(2*ph(0,o+0.1))))
    else:  # idle, c in [0,1): breathing, slow gaze, lazy tail
        TAU=2*math.pi
        br=math.sin(TAU*c)
        setrel('Spine_01',RX(d2r(0.5)*br)); setrel('Spine_02',RX(d2r(0.7)*br)); setrel('Chest',RX(d2r(-0.9)*br))
        PB['Pelvis'].location=(0,0,0.0018*br)
        setrel('Neck_01',RZ(d2r(2.5)*math.sin(TAU*c))@RX(d2r(-2.0))); setrel('Neck_02',RZ(d2r(3.0)*math.sin(TAU*c-0.2))@RX(d2r(-3.0)+d2r(0.8)*math.sin(2*TAU*c)))
        setrel('Head',RZ(d2r(4.0)*math.sin(TAU*c-0.4))@RX(d2r(-4.0)+d2r(1.2)*math.sin(2*TAU*c+0.5)))
        for i,(A,o) in enumerate([(3,0),(4,.05),(5,.1),(6,.15),(7,.2),(8,.25)],1):
            setrel('Tail_0%d'%i,RZ(d2r(A)*math.sin(TAU*(c-o)))@RX(d2r(1.2)*math.sin(2*TAU*(c-o))))
GAIT=[('L','Rear',0.00),('L','Front',0.25),('R','Rear',0.50),('R','Front',0.75)]
rest_mesh=np.array([v.co[:] for v in me.data.vertices]); ed=np.array([e.vertices[:] for e in me.data.edges]); rl=np.linalg.norm(rest_mesh[ed[:,0]]-rest_mesh[ed[:,1]],axis=1)
def stretch():
    em=me.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); pos=np.array([v.co[:] for v in em.vertices])
    return (np.abs(np.linalg.norm(pos[ed[:,0]]-pos[ed[:,1]],axis=1)-rl)).max()*100
def make(name,nframes,fn):
    act=bpy.data.actions.new(name); act.use_fake_user=True
    arm.animation_data_create(); arm.animation_data.action=act
    log=[]
    for f in range(nframes+1):
        c=(f%nframes)/nframes
        reset(); toes=fn(c); bpy.context.view_layer.update()
        for pb in PB:
            pb.keyframe_insert('rotation_quaternion',frame=f+1)
            if pb.name=='Pelvis': pb.keyframe_insert('location',frame=f+1)
        tip={k:np.array(PB['%s_Paw'%k].tail[:]) for k in ('Front_L','Front_R','Rear_L','Rear_R')} 
        log.append((f,tip,stretch()))
    act.frame_range=(1,nframes+1)
    return act,log
def walk(c):
    reset(); body(c,mode='walk'); bpy.context.view_layer.update()
    for side,kind,off in GAIT: pose_leg(side,kind,c,off)
def idle(c):
    reset(); body(c,mode='idle'); bpy.context.view_layer.update()
    for side,kind,off in GAIT: pose_leg(side,kind,c,off,walking=False)
NF=48
act_i,log_i=make('Donut_Idle',90,idle)
act_w,log_w=make('Donut_Walk_Royal',NF,walk)
# ---- metrics ----
print('IDLE   max edge growth %.2f cm'%max(l[2] for l in log_i))
print('WALK   max edge growth %.2f cm  mean %.2f'%(max(l[2] for l in log_w),np.mean([l[2] for l in log_w])))
# foot slip: during stance the toe must be on the ground (z const) and move back at constant speed
for k,kind,off in (('Front_L','Front',0.25),('Front_R','Front',0.75),('Rear_L','Rear',0.00),('Rear_R','Rear',0.50)):
    ys=np.array([l[1][k][1] for l in log_w]); zs=np.array([l[1][k][2] for l in log_w]); cs=np.array([(l[0]%NF)/NF for l in log_w])
    st=np.array([((c-off)%1.0)<0.64 for c in cs]); idx=np.nonzero(st)[0]
    z0=zs[idx].mean(); v=np.diff(ys[idx]); v=v[np.abs(v)<0.05]
    print('FOOT %-8s stance z spread=%.2f cm (z mean %.3f) | toe speed mean %.2f cm/f  min %.2f max %.2f | peak lift %.1f cm'%(k,(zs[idx].max()-zs[idx].min())*100,z0,v.mean()*100,v.min()*100,v.max()*100,(zs.max()-z0)*100))
arm.animation_data.action=act_w; scn.frame_start=1; scn.frame_end=NF+1
bpy.ops.wm.save_as_mainfile(filepath=DST); print('SAVED',DST)
