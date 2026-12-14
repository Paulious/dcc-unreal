import bpy, sys
me=bpy.data.objects['Mesh_0']; mw=me.matrix_world
pts=[mw@v.co for v in me.data.vertices]
def tab(name,sel):
    print(name)
    for zi in range(-26,8,2):
        z0=zi*0.02; z1=z0+0.02
        s=[p for p in pts if z0<=p.z<z1 and sel(p)]
        if len(s)>20:
            n=len(s); cx=sum(p.x for p in s)/n; cy=sum(p.y for p in s)/n
            print('  z %.2f..%.2f n=%d  cx=%.3f cy=%.3f  x[%.2f,%.2f] y[%.2f,%.2f]'%(z0,z1,n,cx,cy,min(p.x for p in s),max(p.x for p in s),min(p.y for p in s),max(p.y for p in s)))
tab('FRONT_L',lambda p:p.x<-0.03 and p.y<-0.12 and p.y>-0.5)
tab('REAR_L',lambda p:p.x<-0.03 and p.y>0.1 and p.y<0.5)
# tail: verts with y>0.2 and z>0.05 ; centroid by y slice
print('TAIL by along-axis: slices by angle approx using z')
for zi in range(0,28,2):
    z0=zi*0.02; s=[p for p in pts if z0<=p.z<z0+0.02 and p.y>0.2]
    if len(s)>20:
        n=len(s); print('  z %.2f n=%d cy=%.3f cx=%.3f y[%.2f,%.2f]'%(z0,n,sum(p.y for p in s)/n,sum(p.x for p in s)/n,min(p.y for p in s),max(p.y for p in s)))
print('HEAD: verts y<-0.3 z>0.15 -> bbox centroid')
s=[p for p in pts if p.y<-0.3 and p.z>0.12]; n=len(s)
print(n,sum(p.x for p in s)/n,sum(p.y for p in s)/n,sum(p.z for p in s)/n, min(p.z for p in s),max(p.z for p in s))
