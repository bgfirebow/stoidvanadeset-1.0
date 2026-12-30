import bpy,os,math,bmesh
D=os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.open_mainfile(filepath=D+'/bed.blend'); sc=bpy.context.scene; M=bpy.data.materials
import time; t0=time.time()
for n,c,r in(('mattress',(.9,.88,.84),1),('linen',(.77,.72,.61),1),('pillow',(.96,.95,.92),1)):
    if n not in M: x=M.new(n); x.use_nodes=True; b=x.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r
def add(n,m,f):
    me=bpy.data.meshes.new(n); bm=bmesh.new(); f(bm); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); me.materials.append(M[m]); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); return o
def apply(o):
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me; me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
# mattress: rounded block with a piped edge at top and bottom
x0,y0,y1,z0,z1=.785,-.052,-2.0,.203,.425
def fm(bm):
    bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=(v.co.x*2*x0,(y0+y1)/2+v.co.y*(y0-y1),(z0+z1)/2+v.co.z*(z1-z0))
    vert=[e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z)>.1]; bmesh.ops.bevel(bm,geom=vert,offset=.07,segments=6,affect='EDGES',profile=.5)
    e=[e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z)<1e-5 and len(e.link_faces)==2 and abs(e.link_faces[0].normal.z-e.link_faces[1].normal.z)>.5]; bm.normal_update()
    e=[e for e in bm.edges if len(e.link_faces)==2 and abs(abs(e.link_faces[0].normal.z)-abs(e.link_faces[1].normal.z))>.5]; bmesh.ops.bevel(bm,geom=e,offset=.028,segments=4,affect='EDGES',profile=.5)
mt=add('mattress','mattress',fm); mt.modifiers.new('c','COLLISION'); mt.collision.thickness_outer=.004; mt.collision.cloth_friction=20
# cover: a cloth dropped over the bed
nx,ny=76,70; X=.785+.165; ya,yb=-.66,-2.0-.165
def fc(bm):
    import random; random.seed(4)
    g=[[bm.verts.new((-X+2*X*i/nx,ya+(yb-ya)*j/ny,z1+.030+.012*math.sin(i*.35+j*.12)*math.sin(j*.23)+random.uniform(-.002,.002))) for i in range(nx+1)] for j in range(ny+1)]
    for j in range(ny):
        for i in range(nx):
            cx=abs((g[j][i].co.x+g[j][i+1].co.x)/2)-(X-.24); cy=(yb+.24)-(g[j][i].co.y+g[j+1][i].co.y)/2
            if not(cx>0 and cy>0 and math.hypot(cx,cy)>.24): bm.faces.new((g[j][i],g[j+1][i],g[j+1][i+1],g[j][i+1]))
    for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
cv=add('cover','linen',fc); m=cv.modifiers.new('cloth','CLOTH'); s=m.settings; s.quality=6; s.mass=.45; s.tension_stiffness=20; s.compression_stiffness=20; s.shear_stiffness=8; s.bending_stiffness=1.6; s.tension_damping=s.compression_damping=10; s.air_damping=2; m.collision_settings.distance_min=.006; m.collision_settings.use_self_collision=False
# pillows: full in the middle, pinched at the corners, with a few soft creases running into them
def pil(cx,seed):
    def f(bm):
        a,b,H=.315,.215,.075; n,k=36,26; R=[]
        def q(i,j,s):
            u=-1+2*i/n; v=-1+2*j/k; u=math.copysign(1-(1-abs(u))**1.35,u); v=math.copysign(1-(1-abs(v))**1.35,v)
            h=H*((1-abs(u)**2.6)*(1-abs(v)**2.6))**.62; x=a*u*(1-.055*(1-u*u)*0-.075*(1-v*v)*abs(u)**3); y=b*v*(1-.085*(1-u*u)*abs(v)**3)
            c=max(0,abs(u)-.45)*max(0,abs(v)-.35); h*=1+.35*c*math.sin(9*(abs(u)-abs(v))*2+seed)+.035*math.sin(5*u+seed)*math.cos(4*v-seed)
            z=h if s>0 else -h*.62
            t=.05*(1 if seed<1 else -1); return (cx+x*math.cos(t)-y*math.sin(t),-.30+x*math.sin(t)+y*math.cos(t),z1+H*.60+z+.10*max(0,y)*.9)
        T=[[bm.verts.new(q(i,j,1)) for i in range(n+1)] for j in range(k+1)]; B=[[T[j][i] if i in(0,n) or j in(0,k) else bm.verts.new(q(i,j,-1)) for i in range(n+1)] for j in range(k+1)]
        for j in range(k):
            for i in range(n): bm.faces.new((T[j][i],T[j][i+1],T[j+1][i+1],T[j+1][i])); bm.faces.new((B[j][i],B[j+1][i],B[j+1][i+1],B[j][i+1]))
    return f
ps=[add('pillow%d'%i,'pillow',pil(cx,sd)) for i,(cx,sd) in enumerate(((-.385,.4),(.385,2.1)))]
N=48
for o in[cv]: o.modifiers['cloth'].point_cache.frame_start=1; o.modifiers['cloth'].point_cache.frame_end=N
sc.frame_start=1; sc.frame_end=N
for f in range(1,N+1): sc.frame_set(f)
print('sim s',round(time.time()-t0,1))
apply(cv)
mt.modifiers.clear()
s=cv.modifiers.new('sm','SMOOTH'); s.factor=.4; s.iterations=2; s=cv.modifiers.new('s','SOLIDIFY'); s.thickness=.014; s.offset=1; apply(cv)
for o in[mt,cv]+ps: z=[v.co for v in o.data.vertices]; print(o.name,len(o.data.polygons),[tuple(round(f(c[i] for c in z),3) for f in(min,max)) for i in range(3)])
for o in list(sc.objects):
    if o.type!='MESH': bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=D+'/bed_full.blend')
bpy.ops.export_scene.gltf(filepath=D+'/b-knot.glb',export_format='GLB',export_yup=True,export_apply=True,export_texcoords=False,export_animations=False,export_cameras=False,export_lights=False)
print('glb KB',os.path.getsize(D+'/b-knot.glb')//1024)
sc.frame_set(1)
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); co.location=(2.3,-4.3,1.75); from mathutils import Vector; co.rotation_euler=(Vector((0,-.95,.42))-co.location).to_track_quat('-Z','Y').to_euler(); c.lens=48; sc.camera=co
l=bpy.data.lights.new('s','SUN'); l.energy=3.2; l.angle=.2; lo=bpy.data.objects.new('s',l); lo.rotation_euler=(math.radians(45),math.radians(25),0); sc.collection.objects.link(lo)
w=sc.world or bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=w.node_tree.nodes.get('Background'); b.inputs[0].default_value=(.8,.8,.82,1); b.inputs[1].default_value=.7
sc.render.engine='BLENDER_EEVEE'; sc.render.film_transparent=False; sc.render.resolution_x=1300; sc.render.resolution_y=900; sc.render.filepath=D+'/r_full.png'; bpy.ops.render.render(write_still=True); print('total s',round(time.time()-t0,1))
