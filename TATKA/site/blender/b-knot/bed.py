# Blender: x across, -y towards the foot of the bed, z up, metres. glTF export turns this into the site's x / y up / z towards the foot.
import bpy,json,math,sys,os,numpy as np
D=os.path.dirname(os.path.abspath(__file__)); S=json.load(open(D+'/shape.json')); cam=json.load(open(D+'/cam.json'))
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def mat(n,c,m,r):
    x=bpy.data.materials.new(n); x.use_nodes=True; b=x.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Metallic'].default_value=m; b.inputs['Roughness'].default_value=r; return x
M={'steel':mat('steel',(.045,.05,.058),.35,.5),'mattress':mat('mattress',(.9,.88,.84),0,1),'linen':mat('linen',(.77,.72,.61),0,1),'pillow':mat('pillow',(.96,.95,.92),0,1)}
steel=[]
def mesh(n,v,f,m='steel',smooth=True):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(map(float,p)) for p in v],[],f); me.validate(); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); me.materials.append(M[m])
    me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); (steel.append(o) if m=='steel' else None); return o
def thin(P,ang=2.2,mx=.03):   # keep more points only where the bar bends
    P=np.asarray(P,float); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; k=[0]; 
    for i in range(1,len(P)-1):
        if math.degrees(math.acos(min(1,float(T[i]@T[k[-1]]))))>=ang or np.linalg.norm(P[i]-P[k[-1]])>mx: k.append(i)
    return np.array(k+[len(P)-1])
def sweep(n,P,ra,rb=None,sides=24,cap=True,m='steel'):
    # P: points (x,y,z) in a plane facing the viewer; ra: half-width in the plane, rb: half-depth (y)
    P=np.asarray(P,float); N=len(P); ra=np.broadcast_to(ra,N).astype(float); rb=ra if rb is None else np.broadcast_to(rb,N).astype(float)
    T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; rows=[]
    def ring(c,t,a,b):
        y=np.array([0,1.,0]); y=y-t*(y@t); 
        if np.linalg.norm(y)<.2: y=np.array([0,0,1.])-t*t[2]
        y/=np.linalg.norm(y); u=np.cross(y,t); return [c+u*a*math.cos(q)+y*b*math.sin(q) for q in np.arange(sides)*2*math.pi/sides]
    if cap:
        for s in(.25,.7): rows.append(ring(P[0]-T[0]*ra[0]*math.sqrt(1-s*s)*.8,T[0],ra[0]*s,rb[0]*s))
    for i in range(N): rows.append(ring(P[i],T[i],ra[i],rb[i]))
    if cap:
        for s in(.7,.25): rows.append(ring(P[-1]+T[-1]*ra[-1]*math.sqrt(1-s*s)*.8,T[-1],ra[-1]*s,rb[-1]*s))
    v=[p for r in rows for p in r]; R=len(rows); f=[(i*sides+j,i*sides+(j+1)%sides,(i+1)*sides+(j+1)%sides,(i+1)*sides+j) for i in range(R-1) for j in range(sides)]
    f+=[tuple(range(sides))[::-1],tuple((R-1)*sides+j for j in range(sides))]
    return mesh(n,v,f,m)
def bars(n,xz,r,both=True,**k):
    xz=np.asarray(xz,float); i=thin(xz); q=xz[i]; r=np.broadcast_to(r,len(xz))[i]
    for s in((1,-1) if both else(1,)): sweep(n,np.c_[q[:,0]*s,0*q[:,0],q[:,1]],r,**k)
def rod(n,a,b,r,sides=24): a,b=np.array(a,float),np.array(b,float); return sweep(n,[a,(a+b)/2,b],r,sides=sides)
def box(n,a,b,m='steel'):
    a,b=np.minimum(a,b),np.maximum(a,b); v=[(x,y,z) for x in(a[0],b[0]) for y in(a[1],b[1]) for z in(a[2],b[2])]
    return mesh(n,v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,False)
def blob(x,z,r,ry=None,y=0,rz=None,seg=22):
    v=[];f=[];R=12; ry=ry or r; rz=rz or r
    for i in range(R+1):
        t=math.pi*i/R
        for j in range(seg): p=2*math.pi*j/seg; v.append((x+r*math.sin(t)*math.cos(p),y+ry*math.sin(t)*math.sin(p),z+rz*math.cos(t)))
    for i in range(R):
        for j in range(seg): f.append((i*seg+j,(i+1)*seg+j,(i+1)*seg+(j+1)%seg,i*seg+(j+1)%seg))
    o=mesh('weld',v,f); return o
# --- headboard ---------------------------------------------------------------
RB,RT,RR=.0070,.0105,.0080; bar=np.array(S['bar']); oval=np.array(S['oval']); top=np.array(S['top'])
u=np.r_[0,np.cumsum(np.hypot(*np.diff(bar,axis=0).T))]; e=u[-1]-u
bars('wave',bar,RB*np.interp(e,[0,.06,.2],[1.08,1.0,1]))      # the forged end of the scroll gets thinner
bars('oval',oval,RB,both=False)
ut=np.r_[0,np.cumsum(np.hypot(*np.diff(top,axis=0).T))]; et=np.minimum(ut,ut[-1]-ut)
bars('top',top,np.interp(et,[0,.03,.07,.12,.2],[.0040,.0055,.0070,.0090,RT]),both=False)
Zr=.358; rod('rail',(-.803,0,Zr),(.803,0,Zr),RR)
Zb=S['strut_bot'][1]
for s in(1,-1):
    sx=s*S['strut_top'][0]; bx=s*S['strut_bot'][0]; rod('strut',(sx,0,Zr),(bx,0,Zb-.004),RR); blob(sx,Zr-.004,.0125,.0115); blob(bx,Zb,.015,.012,rz=.009)
rod('strut',(0,0,Zr),(0,0,Zb-.004),RR); blob(0,Zr-.004,.0135,.012); blob(0,Zb,.017,.013,rz=.010)
# legs: round tube drawn out to a point, leaning outwards
lz=np.array([.024,.15,.33,.45,.60,.70,.765,.80,.84,.866,.884]); lx=np.interp(lz,[0,.36,.43,.765,.84,.884],[.803,.819,.825,.860,.8655,.869]); lr=np.interp(lz,[0,.36,.45,.60,.765,.84,.866,.884],[.0245,.0212,.0200,.0165,.0112,.0078,.0066,.0055])
for s in(1,-1):
    sweep('leg',np.c_[s*lx,0*lx,lz],lr,sides=36); sweep('foot',[(s*.803,0,.0012),(s*.803,0,.006),(s*.803,0,.011)],[.0265,.0275,.026],sides=36,cap=False)
    blob(s*.866,.872,.0095,.008,rz=.014); blob(s*.800,Zr,.012,.012,rz=.0125)
# welds where bars cross or touch
def cross(A,B):
    d=np.hypot(A[:,None,0]-B[None,:,0],A[:,None,1]-B[None,:,1]); out=[]
    for i,j in zip(*np.where(d<.004)):
        c=(A[i]+B[j])/2
        if all(np.hypot(*(c-q))>.03 for q in out): out.append(c)
    return out
mir=bar*[-1,1]; pts=cross(bar,oval)+cross(mir,oval)+[p for p in cross(bar,mir)]
for x,z in pts: blob(x,z,RB*1.28,RB*1.12)
print('crossings',np.round(pts,3).tolist())
i=bar[(u>.6)][:,1]; 
lo=bar[(u>2)]; lo=lo[lo[:,1].argmin()]
for s in(1,-1): blob(s*lo[0],(lo[1]+Zr)/2,.012,.0075,rz=.006)
blob(0,(oval[:,1].min()+Zr)/2,.013,.008,rz=.007)
# rosette: 12 petals with grooves and a boss in the middle, on both faces
def rosette(cx,cz,R=.0212):
    nr=[0,.10,.20,.27,.34,.55,.78,.93,1.0]; hh=[.0085,.0082,.0066,.0042,.0036,.0050,.0056,.0044,.0016]; A=72; v=[];f=[]
    for sg in(-1,1):
        b0=len(v); v.append((cx,sg*hh[0],cz))
        for r,h in zip(nr[1:],hh[1:]):
            for a in range(A):
                q=2*math.pi*a/A; g=abs(math.cos(6*q)); pet=1 if r<.3 else .42+.58*g**.55; rr=R*r*(1 if r<.9 else .955+.045*g**.5); v.append((cx+rr*math.sin(q),sg*h*pet,cz+rr*math.cos(q)))
        n=len(nr)-1
        for a in range(A):
            b=(a+1)%A; t=(b0,b0+1+a,b0+1+b); f.append(t if sg<0 else t[::-1])
            for k in range(n-1):
                p=b0+1+k*A; qd=(p+a,p+A+a,p+A+b,p+b); f.append(qd if sg<0 else qd[::-1])
        ends=(b0+1+(n-1)*A) if sg<0 else ends; 
    e2=1+(n-1)*A; b1=1+n*A
    for a in range(A): b=(a+1)%A; f.append((e2+a,b1+e2+a,b1+e2+b,e2+b))
    mesh('rosette',v,f)
# sits exactly between the wave above and the scroll below
rx=S['rosette'][0]; near=np.abs(bar[:,0]-rx)<.004; zs=np.sort(bar[near][:,1]); up=[z for z in zs if z>S['rosette'][1]]; dn=[z for z in zs if z<S['rosette'][1]]
gap=min(up)-max(dn)-2*RB; rz=(min(up)+max(dn))/2; print('rosette gap mm',gap*1000,'z',rz,S['rosette'][1])
for s in(1,-1): rosette(s*rx,rz,max(.0205,min(.0225,gap/2+.0008)))
# fleur-de-lis
cz=S['collar'][1]; mm=lambda L:np.array([(x/1000,0,cz+z/1000) for x,z in L])
def spline(L,n):
    from mathutils import Vector
    L=np.asarray(L,float); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]; T=np.gradient(L,t,axis=0); q=np.linspace(0,t[-1],n); out=[]
    for x in q:
        i=min(np.searchsorted(t,x,side='right')-1,len(t)-2); h=t[i+1]-t[i]; s=(x-t[i])/h; out.append((2*s**3-3*s*s+1)*L[i]+(s**3-2*s*s+s)*h*T[i]+(-2*s**3+3*s*s)*L[i+1]+(s**3-s*s)*h*T[i+1])
    return np.array(out),q/t[-1]
P,w=spline(mm([(0,3),(0,15),(0,27),(0,38),(0,51.5)]),16); sweep('petal',P,np.interp(w,[0,.25,.5,.65,.8,1],[.0055,.0065,.0090,.0072,.0038,.0012]),np.interp(w,[0,.25,.5,.75,1],[.0055,.0068,.0075,.0052,.0015]),sides=28)
for s in(1,-1):
    P,w=spline(mm([(s*3.5,3),(s*5.2,13),(s*8.5,21.5),(s*14,26.5),(s*20.5,26.5),(s*25.6,22),(s*26,15.5),(s*23.4,12.5)]),22)
    sweep('petal',P,np.interp(w,[0,.3,.5,.75,.92,1],[.0038,.0046,.0051,.0047,.0040,.0026]),np.interp(w,[0,.4,.75,1],[.0045,.0062,.0055,.0032]),sides=24)
for dz,r in((-3.6,.0098),(0,.0108),(3.6,.0098)): sweep('collar',[(-r,0,cz+dz/1000),(0,0,cz+dz/1000),(r,0,cz+dz/1000)],.0026,.0085,sides=20)
# --- base: two outer rails with two slat frames lying between them ----------------
L=2.02; Zt=.229
box('cross',(-.790,-.003,Zt-.042),(.790,.001,Zt)); box('cross',(-.790,-.040,Zt-.042),(.790,-.003,Zt-.038)); box('cross',(-.77,.004,.150),(.77,.024,.170))
for s in(1,-1):
    box('side',(s*.800,-.012,Zt-.042),(s*.820,-L-.02,Zt)); 
    X0,X1=s*.003,s*.797; t=.0035; w=.030; z0=Zt-.036; y0,y1=-.045,-L-.002
    for a,b in((X0,s),(X1,-s)): box('frame',(a,y0,z0),(a+b*t,y1,z0+w)); box('frame',(a,y0,z0),(a+b*w,y1,z0+t))
    for a,b in((y0,-1),(y1,1)): box('frame',(X0,a,z0),(X1,a+b*t,z0+w)); box('frame',(X0,a,z0),(X1,a+b*w,z0+t))
    for x in(.2,.4,.6): box('slat',(s*x-.0125,y0,z0+t),(s*x+.0125,y1,z0+t+.003))
    for k in range(9): y=-(.222+k*.215); box('slat',(X0,y-.009,z0+t+.003),(X1,y+.009,z0+t+.0065))
    # foot end: short straight legs with a rounded top (not visible in the photo)
    yf=-L-.02; sweep('leg',[(s*.812,yf,.024),(s*.812,yf,.12),(s*.812,yf,.232)],.0235,sides=36); sweep('foot',[(s*.812,yf,.0012),(s*.812,yf,.006),(s*.812,yf,.011)],[.0265,.0275,.026],sides=36,cap=False)
    # bolts that hold the side rail to the leg
    for y in(-.0,): blob(s*.826,.2,.006,.006,y=y-.012)
box('cross',(-.79,-L-.030,Zt-.042),(.79,-L-.010,Zt))
bpy.ops.object.select_all(action='DESELECT')
for o in steel: o.select_set(True)
bpy.context.view_layer.objects.active=steel[0]; bpy.ops.object.join(); st=bpy.context.object; st.name='steel'
import bmesh
bm=bmesh.new(); bm.from_mesh(st.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bmesh.ops.triangulate(bm,faces=bm.faces); bm.to_mesh(st.data); bm.free()
print('steel triangles',len(st.data.polygons),'size',[round(v,3) for v in st.dimensions])
if 'ONLY_STEEL' in globals(): raise SystemExit      # build.py only wants the frame
bpy.ops.wm.save_as_mainfile(filepath=D+'/bed.blend')
# --- picture from the photographer's position ---------------------------------
from mathutils import Matrix
from math import sin,cos
r=np.array(cam['r']); th=np.linalg.norm(r); k=r/th; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); R=np.eye(3)+sin(th)*K+(1-cos(th))*K@K; C=-R.T@np.array(cam['t']); C[2]-=cam['floor']
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); W=np.eye(4); W[:3,0]=R[0]; W[:3,1]=-R[1]; W[:3,2]=-R[2]; W[:3,3]=C; co.matrix_world=Matrix(W.tolist())
c.sensor_width=36; c.lens=cam['f']/1800*36; sc.camera=co; sc.render.resolution_x=1800; sc.render.resolution_y=1350
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
l=bpy.data.lights.new('s','SUN'); l.energy=3; lo_=bpy.data.objects.new('s',l); lo_.rotation_euler=(math.radians(40),math.radians(-20),0); sc.collection.objects.link(lo_)
sc.render.engine='BLENDER_EEVEE'; sc.render.film_transparent=True; sc.render.filepath=D+'/r_photo.png'; bpy.ops.render.render(write_still=True)
