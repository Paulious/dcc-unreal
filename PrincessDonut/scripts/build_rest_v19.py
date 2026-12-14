# v18 -> v19: adds Donut_Run, Donut_Sit, Donut_Jump, Donut_Turn_Left, Donut_Turn_Right. Full 3D two-bone leg solver.
import bpy, math, os, sys, numpy as np
from mathutils import Matrix, Vector
SRC=bpy.data.filepath; DST=os.path.join(os.path.dirname(SRC),'PrincessDonut_Rig_v19.blend'); assert not os.path.exists(DST)
me=bpy.data.objects['Mesh_0']; arm=bpy.data.objects['PrincessDonut_Rig']; scn=bpy.context.scene
B=arm.data.bones; PB=arm.pose.bones
for pb in PB: pb.rotation_mode='QUATERNION'
d2r=math.radians
def ss(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def mj(x): x=min(1,max(0,x)); return x*x*x*(10-15*x+6*x*x)
def RX(a): return Matrix.Rotation(a,3,'X')
def RY(a): return Matrix.Rotation(a,3,'Y')
def RZ(a): return Matrix.Rotation(a,3,'Z')
def H(n): return Vector(B[n].head_local)
def Tl(n): return Vector(B[n].tail_local)
def upd(): bpy.context.view_layer.update()
def reset():
    for pb in PB: pb.rotation_quaternion=(1,0,0,0); pb.location=(0,0,0)
def setrel(n,R):
    rest=B[n].matrix_local.to_3x3(); PB[n].rotation_quaternion=(rest.inverted()@R@rest).to_quaternion()
def setloc(n,v):   # world-axis offset for a bone whose parent is unposed
    rest=B[n].matrix_local.to_3x3(); PB[n].location=rest.inverted()@Vector(v)
def aim(name,target):
    pb=PB[name]; par=pb.parent; Rc=B[name].matrix_local.to_3x3()
    if par: Rc0=PB[par.name].matrix.to_3x3().normalized()@B[par.name].matrix_local.to_3x3().inverted()@Rc
    else: Rc0=Rc
    cur=(Rc0@Vector((0,1,0))).normalized(); q=cur.rotation_difference(Vector(target).normalized()).to_matrix()
    pb.rotation_quaternion=(Rc0.inverted()@(q@Rc0)).to_quaternion(); upd()
def ik3(J0,W,a,b,pole):
    v=W-J0; d=min(max(v.length,abs(a-b)+1e-3),a+b-1e-3); u=v.normalized()
    al=(a*a-b*b+d*d)/(2*d); h=math.sqrt(max(a*a-al*al,0)); pr=pole-u*pole.dot(u)
    pr=(pr if pr.length>1e-6 else pole).normalized(); return J0+u*al+pr*h, J0+u*d
def pole_of(J0,J1,J2):
    ax=(J2-J0).normalized(); v=J1-J0; return (v-ax*v.dot(ax)).normalized()
GEO={}
for s in ('L','R'):
    p='Front_%s_'%s
    GEO[p]=dict(kind='F',J0=H(p+'Upper'),J1=H(p+'Lower'),J2=H(p+'Paw'),J3=Tl(p+'Paw'),toe=Tl(p+'Paw'))
    p='Rear_%s_'%s
    GEO[p]=dict(kind='R',J0=H(p+'Hip'),J1=H(p+'Upper'),J2=H(p+'Lower'),J3=H(p+'Paw'),J4=Tl(p+'Paw'),toe=Tl(p+'Paw'))
def rest_toe(p): return Vector(GEO[p]['toe'])
def leg(p,toe,flex=0.0,fy=0.0,pd_over=None,md_over=None,glide=True):
    """Pose leg p ('Front_L_' etc.) so the toe tip reaches `toe` (armature space, Root-local). Returns achieved toe."""
    g=GEO[p]; toe=Vector(toe)
    if g['kind']=='F':
        a=(g['J1']-g['J0']).length; b=(g['J2']-g['J1']).length; Lp=(g['J3']-g['J2']).length
        if glide: setrel(p+'Shoulder',RX(0.5*math.atan2(toe.y-g['toe'].y,0.5))); upd()
        J0p=Vector(PB[p+'Upper'].head)
        v0=(g['J3']-g['J2']).normalized(); pd=(RZ(fy)@RX(flex)@v0) if pd_over is None else Vector(pd_over).normalized()
        W=toe-Lp*pd; J1n,Wc=ik3(J0p,W,a,b,pole_of(g['J0'],g['J1'],g['J2']))
        aim(p+'Upper',J1n-J0p); aim(p+'Lower',Wc-J1n); aim(p+'Paw',pd)
        return Vector(PB[p+'Paw'].tail)
    a=(g['J1']-g['J0']).length; b=(g['J2']-g['J1']).length; Lm=(g['J3']-g['J2']).length; Lp=(g['J4']-g['J3']).length
    J0p=Vector(PB[p+'Hip'].head)
    m0=(g['J3']-g['J2']).normalized(); p0=(g['J4']-g['J3']).normalized()
    md=(RZ(fy)@RX(-0.5*flex)@m0) if md_over is None else Vector(md_over).normalized()
    pd=(RZ(fy)@RX(flex)@p0) if pd_over is None else Vector(pd_over).normalized()
    A=toe-Lp*pd; Hk=A-Lm*md; J1n,Hc=ik3(J0p,Hk,a,b,pole_of(g['J0'],g['J1'],g['J2']))
    aim(p+'Hip',J1n-J0p); aim(p+'Upper',Hc-J1n); aim(p+'Lower',md); aim(p+'Paw',pd)
    return Vector(PB[p+'Paw'].tail)
rest_mesh=np.array([v.co[:] for v in me.data.vertices]); ed=np.array([e.vertices[:] for e in me.data.edges]); rl=np.linalg.norm(rest_mesh[ed[:,0]]-rest_mesh[ed[:,1]],axis=1)
def evalpos(): return np.array([v.co[:] for v in me.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices])
def stretch(pos): return np.abs(np.linalg.norm(pos[ed[:,0]]-pos[ed[:,1]],axis=1)-rl).max()*100
TAU=2*math.pi
FL=['Front_L_','Front_R_','Rear_L_','Rear_R_']
def tail_set(rx,rz,lag=0.05,sway=0.0,c=0.0):
    for i in range(1,7): setrel('Tail_0%d'%i,RX(d2r(rx))@RZ(d2r(rz)+d2r(sway)*math.sin(TAU*(c-lag*i))))
def head_level(total_pitch_deg,extra_chin=-4,yaw=0.0):
    # distribute compensation across Neck_01/Neck_02/Head so the head stays level (+ chin up)
    need=-total_pitch_deg+extra_chin
    setrel('Neck_01',RX(d2r(need*0.35))@RZ(0.3*yaw)); setrel('Neck_02',RX(d2r(need*0.30))@RZ(0.3*yaw)); setrel('Head',RX(d2r(need*0.35))@RZ(0.4*yaw))
# ---------------- ACTIONS ----------------
def run_frame(f,NF=24,duty=0.42,s=0.36,lift=0.095,flex=d2r(45)):
    c=(f%NF)/NF; offs={'Rear_L_':0.0,'Rear_R_':0.10,'Front_R_':0.45,'Front_L_':0.55}
    F=d2r(7)*math.sin(TAU*(c-0.5)); pit=math.degrees(-F)
    setrel('Pelvis',RX(-0.35*F)); setrel('Spine_01',RX(-0.4*F)); setrel('Spine_02',RX(-0.4*F)); setrel('Chest',RX(-0.3*F))
    setloc('Pelvis',(0,0,0.018*math.sin(TAU*(c-0.15))))
    head_level(math.degrees(-1.45*F),extra_chin=-6)
    tail_set(-6,0,0.06,4.0,c*2)
    upd(); tg={}
    for p in FL:
        r=rest_toe(p); u=(c-offs[p])%1.0
        if u<duty: y=r.y-s/2+s*(u/duty); z=r.z; sw=0
        else: w=(u-duty)/(1-duty); y=r.y+s/2-s*mj(w); z=r.z+lift*math.sin(math.pi*w)**1.2; sw=math.sin(math.pi*w)
        tg[p]=(Vector((r.x,y,z)),flex*sw)
    ach={p:leg(p,tg[p][0],tg[p][1]) for p in FL}
    return tg,ach
def sit_params(u,drop,tp=0.0):
    return u
def sit_frame(f,drop=0.20,NT=24,NF=84):
    u=ss(f/(NT-1)) if f<NT else 1.0; c=((f-NT)%(NF-NT))/(NF-NT) if f>=NT else 0.0
    br=math.sin(TAU*c)*(1 if f>=NT else 0)
    pp=-16*u; s1=-4*u; s2=-2*u
    setrel('Pelvis',RX(d2r(pp)+d2r(0.4)*br)); setrel('Spine_01',RX(d2r(s1)+d2r(0.5)*br)); setrel('Spine_02',RX(d2r(s2)+d2r(0.6)*br)); setrel('Chest',RX(d2r(-0.8)*br))
    setloc('Pelvis',(0,0.06*u,-drop*u+0.002*br))
    yaw=d2r(5)*math.sin(TAU*c-0.4)*(1 if f>=NT else 0)
    setrel('Neck_01',RX(d2r(9*u))@RZ(0.3*yaw)); setrel('Neck_02',RX(d2r(7*u)+d2r(0.8)*br)@RZ(0.3*yaw)); setrel('Head',RX(d2r(2*u))@RZ(yaw))
    for i in range(1,7): setrel('Tail_0%d'%i,RX(d2r(3*u))@RZ(d2r(13*u+3*math.sin(TAU*(c-0.07*i)))))
    upd(); tg={}
    for p in FL:
        r=rest_toe(p)
        if p.startswith('Front'): ach=leg(p,r)
        else:
            toe=Vector((r.x,r.y+(0.08-r.y)*u,r.z)); md=Vector((0,0.0,0)).lerp(Vector((0,0,0)),0)
            m0=(GEO[p]['J3']-GEO[p]['J2']).normalized(); p0=(GEO[p]['J4']-GEO[p]['J3']).normalized()
            flat=Vector((0,-1,0))
            ach=leg(p,toe,pd_over=p0.lerp(flat,u),md_over=m0.lerp(flat,u))
        tg[p]=(rest_toe(p),0)
    return tg
def jump_keys():
    # frame: (root_z, pelvis_dz, pelvis_pitch, spine_flex, front_toe(dy,dz), rear_toe(dy,dz), flex_deg, tail_rx)
    return [(0,(0,0,0,0,(0,0),(0,0),0,0)),
            (7,(0,-0.12,6,10,(0.02,0),(0.05,0),10,0)),
            (11,(0.04,-0.02,-8,-12,(-0.10,0.14),(0.12,-0.04),25,-6)),
            (19,(0.42,0.0,-6,-8,(-0.10,0.22),(0.12,0.10),38,-10)),
            (27,(0.10,0.0,-3,-2,(-0.16,0.02),(0.06,0.06),22,-4)),
            (31,(0,-0.09,5,8,(-0.06,0),(0.0,0),8,2)),
            (35,(0,-0.03,1,2,(0,0),(0,0),0,0)),
            (39,(0,0,0,0,(0,0),(0,0),0,0))]
def jump_interp(f):
    K=jump_keys()
    for i in range(len(K)-1):
        f0,p0=K[i]; f1,p1=K[i+1]
        if f0<=f<=f1:
            w=ss((f-f0)/(f1-f0)); fl=lambda a,b:a+(b-a)*w
            return (fl(p0[0],p1[0]),fl(p0[1],p1[1]),fl(p0[2],p1[2]),fl(p0[3],p1[3]),(fl(p0[4][0],p1[4][0]),fl(p0[4][1],p1[4][1])),(fl(p0[5][0],p1[5][0]),fl(p0[5][1],p1[5][1])),fl(p0[6],p1[6]),fl(p0[7],p1[7]))
    return K[-1][1]
def jump_frame(f):
    rz,pdz,pp,sf,ft,rt,fx,trx=jump_interp(f)
    setrel('Pelvis',RX(d2r(pp))); setrel('Spine_01',RX(d2r(sf*0.4))); setrel('Spine_02',RX(d2r(sf*0.35))); setrel('Chest',RX(d2r(sf*0.25)))
    setloc('Pelvis',(0,0,pdz)); head_level(pp+sf,extra_chin=-6)
    tail_set(trx,0,0.06,6.0*(1 if 11<f<30 else 0.3),f/40)
    upd(); tg={}
    for p in FL:
        r=rest_toe(p); o=ft if p.startswith('Front') else rt
        toe=Vector((r.x,r.y+o[0],r.z+o[1])); tg[p]=(toe,d2r(fx)); leg(p,toe,d2r(fx))
    return rz,tg
def turn_frame(f,sg,N=62):
    pf=ss((f-2)/56.0); psi=sg*d2r(90)*pf; lead=sg*d2r(24)*math.sin(math.pi*min(1,max(0,(f-2)/56.0)))
    setrel('Spine_02',RZ(0.12*lead)); setrel('Chest',RZ(0.12*lead))
    setrel('Neck_01',RZ(0.28*lead)@RX(d2r(-2))); setrel('Neck_02',RZ(0.28*lead)@RX(d2r(-3))); setrel('Head',RZ(0.42*lead)@RX(d2r(-4)))
    for i in range(1,7): setrel('Tail_0%d'%i,RZ(-sg*d2r(5)*math.sin(math.pi*min(1,max(0,(f-6)/56.0)))*(1+0.1*i))@RX(d2r(1)))
    upd()
    return psi
def turn_feet_plan(sg):
    base={'Rear_L_':0.0,'Front_L_':4.5,'Rear_R_':9.0,'Front_R_':13.5}; SW=8; plan={}
    for p in FL:
        r=rest_toe(p); steps=[]; prev=(Vector((r.x,r.y)),0.0)
        for j in range(3):
            st=base[p]+2+18*j; en=st+SW
            psi_t=sg*d2r(90) if j==2 else sg*d2r(90)*ss((en-2)/56.0)+sg*d2r(12)
            steps.append((st,en,prev,(RZ(psi_t)@Vector((r.x,r.y,0)))[:2],psi_t)); prev=(Vector(steps[-1][3]),psi_t)
        plan[p]=steps
    return plan
def turn_world_toe(p,f,plan):
    r=rest_toe(p); pos=Vector((r.x,r.y)); yaw=0.0; z=r.z; sw=0.0
    for (st,en,prev,newp,psi_t) in plan[p]:
        if f<st: break
        if f>=en: pos=Vector(newp); yaw=psi_t
        else:
            w=(f-st)/(en-st); pos=Vector(prev[0]).lerp(Vector(newp),mj(w)); yaw=prev[1]+(psi_t-prev[1])*mj(w); z=r.z+0.06*math.sin(math.pi*w); sw=math.sin(math.pi*w); break
    return pos,yaw,z,sw
# ---------------- builders / metrics ----------------
def keyall(f):
    for pb in PB:
        pb.keyframe_insert('rotation_quaternion',frame=f)
        if pb.name in ('Pelvis','Root'): pb.keyframe_insert('location',frame=f)
def newact(name):
    a=bpy.data.actions.new(name); a.use_fake_user=True; arm.animation_data_create(); arm.animation_data.action=a; return a
R={}
# RUN (loop, 24 frames + duplicate end)
act=newact('Donut_Run'); NF=24; rows=[]
for f in range(NF+1):
    reset(); tg,ach=run_frame(f); upd(); keyall(f+1)
    err=max((ach[p]-tg[p][0]).length for p in FL); rows.append((f,stretch(evalpos()),err,{p:(Vector(ach[p]),) for p in FL}))
act.frame_range=(1,NF+1)
print('RUN    frames=%d  stretch max %.2f cm mean %.2f | toe reach error max %.2f cm'%(NF,max(r[1] for r in rows),np.mean([r[1] for r in rows]),max(r[2] for r in rows)*100))
offs={'Rear_L_':0.0,'Rear_R_':0.10,'Front_R_':0.45,'Front_L_':0.55}
for p in FL:
    idx=[r[0] for r in rows if ((r[0]%NF)/NF-offs[p])%1.0<0.42]
    ys=np.array([rows[i][3][p][0].y for i in idx]); zs=np.array([rows[i][3][p][0].z for i in idx]); v=np.diff(ys)
    print('RUN FOOT %-9s stance z spread %.2f cm | toe speed %.2f..%.2f cm/f'%(p,(zs.max()-zs.min())*100,v.min()*100,v.max()*100))
# SIT: find pelvis drop so the haunch touches the ground
def haunch_min(drop):
    reset(); sit_frame(30,drop=drop); upd(); P=evalpos(); m=(rest_mesh[:,1]>0.12)&(rest_mesh[:,2]>-0.25); return P[m,2].min()
lo,hi=0.05,0.45
for _ in range(9):
    mid=(lo+hi)/2
    if haunch_min(mid)>-0.495: lo=mid
    else: hi=mid
DROP=(lo+hi)/2; print('SIT    pelvis drop %.3f -> haunch low point z %.3f (ground -0.505)'%(DROP,haunch_min(DROP)))
act=newact('Donut_Sit'); NFS=84; rows=[]
for f in range(NFS):
    reset(); sit_frame(f,drop=DROP); upd(); keyall(f+1); rows.append(stretch(evalpos()))
act.frame_range=(1,NFS); 
try:
    for fr,nm in ((1,'Sit_Start'),(24,'Sit_Loop_Start'),(NFS,'Sit_Loop_End')): act.pose_markers.new(nm).frame=fr
except Exception as e: print('markers n/a',e)
print('SIT    stretch max %.2f cm mean %.2f (loop frames 24-84)'%(max(rows),np.mean(rows)))
# JUMP
act=newact('Donut_Jump'); NFJ=40; rows=[]; maxerr=0
for f in range(NFJ):
    reset(); rz,tg=jump_frame(f); setloc('Root',(0,0,rz)); upd(); keyall(f+1); rows.append(stretch(evalpos()))
act.frame_range=(1,NFJ)
print('JUMP   stretch max %.2f cm mean %.2f | peak height %.2f'%(max(rows),np.mean(rows),max(jump_interp(f)[0] for f in range(NFJ))))
# TURNS
for sg,nm in ((1,'Donut_Turn_Left'),(-1,'Donut_Turn_Right')):
    act=newact(nm); NFT=62; plan=turn_feet_plan(sg); rows=[]; drift=0; errmax=0
    for f in range(NFT):
        reset(); psi=turn_frame(f,sg); 
        loc={}
        for p in FL:
            pos,yaw,z,sw=turn_world_toe(p,f,plan); lt=RZ(-psi)@Vector((pos.x,pos.y,0)); tgt=Vector((lt.x,lt.y,z)); 
            a_=leg(p,tgt,d2r(32)*sw,yaw-psi); loc[p]=(a_,tgt,pos,sw)
        setrel('Root',RZ(psi)); upd()
        for p in FL:
            a_,tgt,pos,sw=loc[p]; errmax=max(errmax,(a_-tgt).length)
            if sw<1e-6:
                w=Vector(PB[p+'Paw'].tail); drift=max(drift,(Vector((w.x,w.y))-pos).length)
        keyall(f+1); rows.append(stretch(evalpos()))
    act.frame_range=(1,NFT)
    print('%-16s stretch max %.2f cm mean %.2f | planted-foot drift max %.2f cm | reach error max %.2f cm'%(nm.upper(),max(rows),np.mean(rows),drift*100,errmax*100))
arm.animation_data.action=bpy.data.actions['Donut_Walk_Royal']
bpy.ops.wm.save_as_mainfile(filepath=DST); print('SAVED',DST,[a.name for a in bpy.data.actions])
