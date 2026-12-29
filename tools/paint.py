"""Turn the lit 3D stages into paintings: soft dabs, warmer shadows, paper grain. usage: paint.py renders-folder art-folder [names]"""
import sys, cv2, numpy as np
R,O=sys.argv[1:3]; only=sys.argv[3:]
rng=np.random.default_rng(3)
c=lambda h: np.float32([int(h[i:i+2],16) for i in (5,3,1)])/255
def rd(n):
    a=cv2.imread(f'{R}/{n}.png',cv2.IMREAD_UNCHANGED); assert a is not None,n; a=a.astype(np.float32)/(65535 if a.dtype==np.uint16 else 255)
    return a if a.shape[2]==4 else np.dstack([a,np.ones(a.shape[:2],np.float32)])
def wr(n,a,q=86):
    u=(np.clip(a,0,1)*255+.5).astype(np.uint8); u=u[...,:3] if a.shape[2]==3 or (u[...,3]==255).all() else u
    cv2.imwrite(f'{O}/{n}.webp',u,[cv2.IMWRITE_WEBP_QUALITY,q]); print(n,u.shape[1],u.shape[0],flush=True)
def brush(a,r):
    """Generalised Kuwahara: each pixel takes the calmest of eight round sectors, which leaves dabs with clean edges."""
    y,x=np.mgrid[-r:r+1,-r:r+1].astype(np.float32); d=np.hypot(x,y); ang=np.arctan2(y,x); fall=np.exp(-(d/(r*.62))**2)*(d<=r+.3)
    p=a.copy(); p[...,:3]*=a[...,3:]; g=p[...,:3]@np.float32([.11,.59,.3])+.35*p[...,3]; num=np.zeros_like(a); den=np.zeros(a.shape[:2],np.float32)
    for k in range(8):
        w=np.clip(1.25-np.abs(np.angle(np.exp(1j*(ang-k*np.pi/4))))/(np.pi/5),0,1)*fall; w[r,r]=.35; w=(w/w.sum()).astype(np.float32); f=lambda v: cv2.filter2D(v,-1,w,borderType=cv2.BORDER_REFLECT)
        m,mg=f(p),f(g); q=1/(.0021+(np.sqrt(np.maximum(f(g*g)-mg*mg,0))*28)**6); num+=m*q[...,None]; den+=q
    o=num/den[...,None]; o[...,:3]/=np.maximum(o[...,3:],1e-3); return o
def noise(h,w,cell,oct=4,sx=1.):
    n=np.zeros((h,w),np.float32); amp=1
    for i in range(oct):
        s=max(2,cell/2**i); g=rng.normal(size=(int(h/s)+3,int(w/(s*sx))+3)).astype(np.float32); n+=amp*cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC); amp*=.5
    return n/n.std()
def grade(a,sat=1.,gamma=1.,lift='#4a3a52',amount=.12,warm=(1,1,1)):
    x=np.clip(a[...,:3],0,1)**gamma; g=(x@np.float32([.11,.59,.3]))[...,None]; x=(g+(x-g)*sat)*np.float32(warm[::-1]); k=amount*(1-np.clip(g,0,1))**2; a[...,:3]=x*(1-k)+c(lift)*k; return a
def grain(a,s=.016):
    """Uneven pigment and paper tooth, strongest in the middle tones."""
    h,w=a.shape[:2]; n=noise(h,w,3,1)*.6+noise(h,w,42,3)*.7; g=a[...,:3].mean(2); a[...,:3]*=(1+s*n*(1.2-np.abs(g-.5)))[...,None]; return a
def sky(name,w,h):
    y=np.linspace(0,1,h,dtype=np.float32)[:,None,None]; stops=((0,'#9fc3bd'),(.22,'#bdd3c2'),(.42,'#e3dfc0'),(.62,'#f6e2bb'),(1,'#f8dfb6')); a=np.zeros((h,w,3),np.float32)
    for (p,q),(r,s) in zip(stops,stops[1:]): m=(y>=p)&(y<=r); t=(y-p)/(r-p); t=t*t*(3-2*t); a=np.where(m,c(q)*(1-t)+c(s)*t,a)
    X=np.linspace(0,1,w,dtype=np.float32)[None,:,None]; glow=np.exp(-((X-.93)/.38)**2-((y-.5)/.3)**2); a=a*(1-.55*glow)+c('#ffe9bd')*.55*glow
    # Clouds: long banks of soft noise, lit from the right.
    for cell,sx,cut,band,wide,al in ((250,2.6,.62,.2,.15,.8),(170,3.2,.75,.45,.1,.6)):
        n=noise(h,w,cell,6,sx)-((y[...,0]-band)/wide)**2*.9; d=np.clip((n-cut)/.5,0,1); d=d*d*(3-2*d); lit=np.clip(.5+(n-np.roll(np.roll(n,-34,1),20,0))*1.1,0,1)[...,None]; col=c('#d9bfae')*(1-lit)+c('#fff4dd')*lit; k=d[...,None]*al; a=a*(1-k)+col*k
    a=brush(np.dstack([a,np.ones((h,w),np.float32)]),8); wr(name,grain(a,.012)[...,:3],84)
def paper(name,n=512):
    a=np.ones((n,n,3),np.float32)*c('#fbf4e6'); f=np.zeros((n,n),np.float32)
    for s in (1,2,5,16): b=cv2.GaussianBlur(np.tile(rng.normal(size=(n,n)).astype(np.float32),(3,3)),(0,0),s)[n:2*n,n:2*n]; f+=b/b.std()
    wr(name,a*(1+.004*f)[...,None],90)
def leaf(n,r,**g): return grain(grade(brush(rd(n),r),**g))
jobs={
 'sky-wide':lambda: sky('sky-wide',1680,945), 'sky-tall':lambda: sky('sky-tall',945,1680), 'paper':lambda: paper('paper'),
 **{f'hill-{s}':(lambda s=s: wr(f'hill-{s}',leaf(f'hill-{s}',4,sat=.86,gamma=.94,warm=(1.03,1,.97)))) for s in ('wide','tall')},
 **{f'hill-near-{s}':(lambda s=s: wr(f'hill-near-{s}',leaf(f'hill-near-{s}',4,sat=.86,gamma=1.05,warm=(1.02,1,.95)))) for s in ('wide','tall')},
 **{f'room-{s}-back':(lambda s=s: wr(f'room-{s}-back',leaf(f'room-{s}-back',5,sat=.95,gamma=.78,lift='#5a3a52',amount=.3))) for s in ('wide','tall')},
 **{f'room-{s}-front':(lambda s=s: wr(f'room-{s}-front',leaf(f'room-{s}-front',4,sat=.95,gamma=.8,lift='#5a3a52',amount=.25))) for s in ('wide','tall')},
 'pool':lambda: wr('pool',cv2.resize(leaf('pool2',4,sat=.92,gamma=.92),(1680,1022),interpolation=cv2.INTER_AREA)[...,:3]),
}
for k,f in jobs.items():
    if not only or k in only: f()
