# shrink a GLB: 16-bit positions, 8-bit normals (KHR_mesh_quantization, which three.js reads without extra decoders)
import json,struct,sys,numpy as np
src,dst=sys.argv[1:3]; b=open(src,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; g=json.loads(b[20:20+n]); bn=b[28+n:]
def acc(i):
    a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]; t={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]; c={'SCALAR':1,'VEC3':3}[a['type']]
    return np.frombuffer(bn,t,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
out=bytearray(); views=[]; accs=[]; nodes=[]; meshes=[]
def put(arr,target,stride=None):
    while len(out)%4: out.append(0)
    views.append({'buffer':0,'byteOffset':len(out),'byteLength':arr.nbytes,'target':target,**({'byteStride':stride} if stride else {})}); out.extend(arr.tobytes()); return len(views)-1
tri=0
for nd in g['nodes']:
    if 'mesh' not in nd: continue
    assert not({'rotation','scale','matrix'}&nd.keys()); tr=np.array(nd.get('translation',[0,0,0]),float); prs=[]
    P0=[acc(p['attributes']['POSITION']) for p in g['meshes'][nd['mesh']]['primitives']]; lo=np.min([p.min(0) for p in P0],0); hi=np.max([p.max(0) for p in P0],0); c=(lo+hi)/2; s=float((hi-lo).max()/2)
    for p,P in zip(g['meshes'][nd['mesh']]['primitives'],P0):
        q=np.round((P-c)/s*32767).astype('<i2'); N=np.round(acc(p['attributes']['NORMAL'])*127).astype('i1'); I=acc(p['indices']).ravel()
        # merge vertices that became identical
        key=np.c_[q,N.astype('<i2')]; U,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); order=np.argsort(ix); rank=np.empty(len(order),int); rank[order]=np.arange(len(order)); q=q[ix[order]]; N=N[ix[order]]; I=rank[inv[I]]
        T=I.reshape(-1,3); T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]; I=T.ravel(); tri+=len(T)
        pv=put(np.c_[q,np.zeros(len(q),'<i2')].astype('<i2'),34962,8); nv=put(np.c_[N,np.zeros(len(N),'i1')].astype('i1'),34962,4); small=len(q)<65536; iv=put(I.astype('<u2' if small else '<u4'),34963)
        k=len(accs); accs+=[{'bufferView':pv,'componentType':5122,'normalized':True,'count':len(q),'type':'VEC3','min':q.min(0).tolist(),'max':q.max(0).tolist()},{'bufferView':nv,'componentType':5120,'normalized':True,'count':len(q),'type':'VEC3'},{'bufferView':iv,'componentType':5123 if small else 5125,'count':len(I),'type':'SCALAR'}]
        prs.append({'attributes':{'POSITION':k,'NORMAL':k+1},'indices':k+2,'material':p['material']})
    meshes.append({'name':nd['name'],'primitives':prs}); nodes.append({'name':nd['name'],'mesh':len(meshes)-1,'translation':(tr+c).tolist(),'scale':[s]*3})
while len(out)%4: out.append(0)
G={'asset':{'version':'2.0','generator':'Blender + pack.py'},'extensionsUsed':['KHR_mesh_quantization'],'extensionsRequired':['KHR_mesh_quantization'],'scene':0,'scenes':[{'nodes':list(range(len(nodes)))}],'nodes':nodes,'meshes':meshes,'materials':g['materials'],'accessors':accs,'bufferViews':views,'buffers':[{'byteLength':len(out)}]}
j=json.dumps(G,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); open(dst,'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(out))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(out),0x004E4942)+out)
import os; print('KB',os.path.getsize(src)//1024,'->',os.path.getsize(dst)//1024,'triangles',tri,[n['name'] for n in nodes],[m['name'] for m in G['materials']])
