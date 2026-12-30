import cv2,json,numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter1d
from scipy.spatial.transform import Rotation as R
c=json.load(open('cam.json')); Rm=R.from_rotvec(c['r']).as_matrix(); t=np.array(c['t']); f=c['f'];k=c['k1'];fl=c['floor']
im=cv2.imread('D:/PROJ/TATKA/site/wwwroot/img/catalog/beds/1499.jpg').astype(np.float32)
def fwd(P):   # plane (x,z above floor) m -> px
    X=np.stack([P[:,0],0*P[:,0],P[:,1]+fl],1)@Rm.T+t; q=X[:,:2]/X[:,2:]; r2=(q**2).sum(1,keepdims=True); return q*(1+k*r2)*f+[700,525]
def inv(p):
    d=(np.asarray(p,float)-[700,525])/f; q=d.copy()
    for _ in range(40): q=d/(1+k*(q**2).sum(1,keepdims=True))
    r=np.c_[q,np.ones(len(q))]@Rm; C=-Rm.T@t; s=-C[1]/r[:,1]; X=C+r*s[:,None]; return np.c_[X[:,0],X[:,2]-fl]
def resample(P,step):
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; n=max(int(d[-1]/step),2); u=np.linspace(0,d[-1],n)
    from scipy.interpolate import PchipInterpolator as I
    m=np.r_[True,np.diff(d)>1e-9]; return np.c_[I(d[m],P[m,0])(u),I(d[m],P[m,1])(u)]
bg=np.stack([cv2.medianBlur(im[...,i].astype(np.uint8),61) for i in range(3)],2).astype(np.float32); dev=np.abs(im-bg).sum(2); dev=np.clip(dev-16,0,26)
W=[9.]
sm_=np.stack([cv2.GaussianBlur(im[...,i],(0,0),.8) for i in range(3)],2)
def snap(p,wins=(8,6,5,4),sm=3):
    p=resample(np.asarray(p,float),2.0)
    for wi,w in enumerate(wins):
        T=np.gradient(gaussian_filter1d(p,2,axis=0,mode='nearest'),axis=0); T/=np.hypot(*T.T)[:,None]; N=np.c_[-T[:,1],T[:,0]]
        o=np.arange(-24,24.1,.5); g=p[:,None]+N[:,None]*o[None,:,None]
        v=np.stack([map_coordinates(sm_[...,i],[g[...,1],g[...,0]],order=1) for i in range(3)],2); v=gaussian_filter1d(v,2.5,axis=0)
        G=np.sqrt((np.gradient(v,.5,axis=1)**2).sum(2)); G=np.minimum(G,np.percentile(G,97))
        if wi==0:   # the bar's width in the photo: the edge distance that fits best along the whole bar
            best=[]
            for wd in np.arange(6,16.1,.5):
                h=int(wd); S=np.minimum(G[:,48-h-16:48-h+17],G[:,48+h-16:48+h+17]) if wd==h else None
                h2=int(round(wd)); S=np.minimum(np.roll(G,h2,1),np.roll(G,-h2,1))[:,48-16:48+17] if True else S
                best.append((np.median(S.max(1)),wd))
            # roll by h2 samples of .5 px on each side = a width of h2 px
            wd=int(round(max(best)[1])); W[0]=wd
        S=np.minimum(np.roll(G,wd,1),np.roll(G,-wd,1)); m=np.abs(o)<=w; S=S[:,m]*np.exp(-(o[m]/w)**2*.5); q=S/np.maximum(S.max(1,keepdims=True),1e-6); q=q**6; sh=(q*o[m]).sum(1)/q.sum(1)
        from scipy.ndimage import median_filter
        sh=gaussian_filter1d(median_filter(sh,9,mode='nearest'),sm,mode='nearest'); p=p+N*sh[:,None]
    return p
bar=[[150,346],[165,364],[185,381],[200,390],[230,404],[260,410],[290,412],[320,410],[350,404],[380,394],[410,381],[440,367],[470,349],[500,330],[530,312],[560,299],[590,292],[620,292],[650,302],[680,315],[704,327],[717,340],[737,360],[748,380],[755,400],[759,420],[760,440],[758,460],[753,480],[744,500],[731,520],[718,538],[707,548],[690,560],[680,566],[650,578],[620,584],[590,583],[560,578],[526,562],[499,538],[477,514],[454,490],[426,466],[403,454],[380,446],[351,443],[320,446],[295,454],[269,466],[254,478],[240,490],[227,514],[221,538],[220,550],[223,574],[231,598],[243,614],[253,625],[269,637],[290,646],[314,649],[340,647],[363,637],[378,624],[387,610],[390,590],[384,566],[373,551],[358,541],[340,536],[322,539],[310,548],[305,562],[308,576],[318,587],[330,590],[340,588],[346,580],[347,570],[342,563],[334,561],[327,565],[327,571]]
half=[[701,237],[690,256],[677,275],[661,297],[642,320],[628,340],[616,360],[607,380],[600,400],[596,420],[594,440],[593,460],[593,480],[595,500],[598,520],[604,540],[612,560],[620,580],[634,602],[655,620],[675,631],[692,636],[707,637]]
top=[[185,350.5],[200,354],[240,355],[270,349],[300,338],[350,304],[400,275],[450,248],[500,228],[550,211],[600,199],[650,191],[700,188]]
rail=[[212,658],[330,655.5],[500,650.5],[704,647]]
C0={'bar':bar,'oval':half,'top':top,'rail':rail}; out={}; vis=im.copy()
