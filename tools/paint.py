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
def dusk(name,w,h):
    """A San Francisco evening: rose above, peach below, thin clouds drawn out by the wind."""
    y=np.linspace(0,1,h,dtype=np.float32)[:,None,None]; X=np.linspace(0,1,w,dtype=np.float32)[None,:,None]; stops=((0,'#a68fb4'),(.2,'#c79bb4'),(.42,'#e6a5a9'),(.62,'#f3b7a2'),(.8,'#f9cfa8'),(1,'#fbdcb4')); a=np.zeros((h,w,3),np.float32)
    for (p,q),(r,s) in zip(stops,stops[1:]): m=(y>=p)&(y<=r); t=(y-p)/(r-p); a=np.where(m,c(q)*(1-t)+c(s)*t,a)
    g=np.exp(-((X-1.02)/.5)**2-((y-.72)/.34)**2); a=a*(1-.6*g)+c('#ffe0a8')*.6*g
    k0=min(w,h)/945; yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    for cell,sx,cut,band,wide,al,hi,lo,sl in ((210,4.6,.35,.16,.2,.75,'#f7b3ae','#a98bb0',.16),(120,5.5,.5,.38,.17,.7,'#ffc9b0','#c892a6',.12),(60,7,.75,.3,.3,.5,'#ffd6bd','#d59dac',.14)):
        n=noise(h*2,w,cell*k0,6,sx); n=cv2.remap(n,xx,yy+h*.3+xx*sl,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); d=np.clip((n-cut-((y[...,0]-band)/wide)**2*.9)/.9,0,1); d=d**1.3*(1.6-.6*d); lit=np.clip(.45+(n-np.roll(np.roll(n,int(-26*k0),1),int(-14*k0),0))*1.0,0,1)[...,None]; k=d[...,None]*al; a=a*(1-k)+(c(lo)*(1-lit)+c(hi)*lit)*k
    a=brush(np.dstack([a,np.ones((h,w),np.float32)]),5); wr(name,grain(a,.014)[...,:3],84)
def paper(name,n=512):
    a=np.ones((n,n,3),np.float32)*c('#fbf4e6'); f=np.zeros((n,n),np.float32)
    for s in (1,2,5,16): b=cv2.GaussianBlur(np.tile(rng.normal(size=(n,n)).astype(np.float32),(3,3)),(0,0),s)[n:2*n,n:2*n]; f+=b/b.std()
    wr(name,a*(1+.004*f)[...,None],90)
def leaf(n,r,**g): return grain(grade(brush(rd(n),r),**g))
def office(n,r=3,**k):
    a=rd(n); return grain(grade(brush(a,r),**{**dict(sat=.9,gamma=.93,lift='#5a3a5c',amount=.25),**k}),.014)
def fog(name,w,h,seed,hi='#ffe9d6',lo='#eab9b6'):
    """One bank of San Francisco fog: dense in the middle, wisps at the edge."""
    global rng; rng=np.random.default_rng(seed); y,x=np.mgrid[0:h,0:w].astype(np.float32); u,v=x/w*2-1,y/h*2-1; n=noise(h,w,210,6,1.7); d=1.25-(u*u*.95+v*v*1.15)*1.35+n*.3; k=np.clip(d/.75,0,1); k=k*k*(3-2*k); k*=np.clip((1-np.abs(u))/.14,0,1)*np.clip((1-np.abs(v))/.14,0,1)
    lit=np.clip(.52+(n-np.roll(np.roll(n,-30,1),24,0))*.7-v*.22,0,1)[...,None]; a=np.dstack([c(lo)*(1-lit)+c(hi)*lit,k]).astype(np.float32); wr(name,grain(brush(a,5),.012),80)
def gold(name,w,h):
    """A New England autumn evening: plum above, apricot at the roofs, a few slow clouds."""
    y=np.linspace(0,1,h,dtype=np.float32)[:,None,None]; stops=((0,'#9b87ae'),(.25,'#bb93ad'),(.48,'#dd9fa0'),(.68,'#f3b48f'),(.85,'#fccf94'),(1,'#fee0ac')); a=np.zeros((h,w,3),np.float32)
    for (p,q),(r,s) in zip(stops,stops[1:]): m=(y>=p)&(y<=r); a=np.where(m,c(q)*(1-(y-p)/(r-p))+c(s)*(y-p)/(r-p),a)
    k0=min(w,h)/945; yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    for cell,sx,cut,band,al,hi,lo in ((200,5,.5,.12,.6,'#e9a9ae','#9c83a8'),(110,7,.7,.4,.6,'#ffc79f','#cb92a0')):
        n=noise(h*2,w,cell*k0,6,sx); n=cv2.remap(n,xx,yy+h*.2-xx*.06,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); d=np.clip((n-cut-((y[...,0]-band)/.25)**2*.9)/.9,0,1)**1.3; lit=np.clip(.4+(n-np.roll(n,int(-24*k0),0)),0,1)[...,None]; k=d[...,None]*al; a=a*(1-k)+(c(lo)*(1-lit)+c(hi)*lit)*k
    wr(name,grain(brush(np.dstack([a,np.ones((h,w),np.float32)]),5),.014)[...,:3],84)
def cloud(name,seed,hi='#ffd3b4',lo='#b98aa6',w=1300,h=420):
    """A single long cloud that can drift on its own: flat underneath, heaped on top, lit from below by a low sun."""
    global rng; rng=np.random.default_rng(seed); y,x=np.mgrid[0:h,0:w].astype(np.float32); u,v=x/w*2-1,y/h*2-1; n=noise(h,w,150,6,2.2); n2=noise(h,w,420,2,1.5); top=np.where(v<.25,((v-.25)/1.05)**2,((v-.25)/.42)**2); d=1.05-(np.abs(u)**2.4*1.15+top)*1.25+n*.24+n2*.16; k=np.clip(d/.42,0,1); k=k*k*(3-2*k); k*=np.clip((1-np.abs(u))/.1,0,1)*np.clip((1-np.abs(v))/.1,0,1)
    lit=np.clip(.42+v*.5+(n-np.roll(np.roll(n,26,0),14,1))*.55,0,1)[...,None]; wr(name,grain(brush(np.dstack([c(lo)*(1-lit)+c(hi)*lit,k*.92]).astype(np.float32),5),.012),82)
def ripple(name,seed,n=900):
    """Light thrown on a wall by moving water: thin bright lines where soft waves cross, fading outwards."""
    global rng; rng=np.random.default_rng(seed); a=np.zeros((n,n),np.float32)
    for cell,am in ((150,1.),(95,.7)): q=noise(n,n,cell,2)+.25*noise(n,n,cell*.4,1); a+=am*np.exp(-(np.abs(q)/.13)**1.1)
    a=cv2.GaussianBlur(a,(0,0),2.2); y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j].astype(np.float32); a*=np.clip(1-np.hypot(x,y),0,1)**1.1; wr(name,np.dstack([np.ones((n,n,3),np.float32)*c('#c9efdc'),np.clip(a*.8,0,1)]).astype(np.float32),82)
def view(s):
    """The city from the window, with a morning sky behind it."""
    a=office(f'talk-view-{s}',4,sat=.95,gamma=.98,amount=.1); h,w=a.shape[:2]; y=np.linspace(0,1,h,dtype=np.float32)[:,None,None]; m=.66 if s=='wide' else .62; y=y/m
    sky_=np.zeros((h,w,3),np.float32); stops=((0,'#b896b8'),(.3,'#dca5b2'),(.6,'#f5bda4'),(.85,'#fdd9a4'),(3,'#ffe6b8'))
    for (p,q),(r_,t_) in zip(stops,stops[1:]): k=(y>=p)&(y<=r_); t=(y-p)/(r_-p); sky_=np.where(k,c(q)*(1-t)+c(t_)*t,sky_)
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    for cell,sx,cut,al,hi,lo in ((150,4.5,.25,.7,'#ffd2b0','#cf9bb0'),(70,6,.6,.6,'#ffe3c0','#e2a8a8')):
        n=noise(h*2,w,cell,6,sx); n=cv2.remap(n,xx,yy+xx*.13,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); d=np.clip((n-cut)/.9,0,1); lit=np.clip(.5+(n-np.roll(np.roll(n,-20,1),-12,0)),0,1)[...,None]; k=(d*al)[...,None]; sky_=sky_*(1-k)+(c(lo)*(1-lit)+c(hi)*lit)*k
    sky_=grain(brush(np.dstack([sky_,np.ones((h,w),np.float32)]),4))[...,:3]; k=a[...,3:]; return sky_*(1-k)+a[...,:3]*k
def person(n):
    """The painted people: edges that wander like a flat brush, dry streaks inside the colour, light from the window side."""
    global rng; rng=np.random.default_rng(4); a=rd(n); h,w=a.shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); a[...,:3]*=a[...,3:]
    wob=lambda s: noise(h,w,60,2)*1.3+noise(h,w,14,2)*.22
    a=cv2.remap(a,xx+wob(0),yy+wob(1),cv2.INTER_LINEAR); a[...,:3]/=np.maximum(a[...,3:],1e-3)
    st=noise(h*2,w,5,2,16.); st=cv2.remap(st,xx,yy+h*.5-xx*.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); v=noise(h,w,120,3)
    X=np.linspace(0,1,w,dtype=np.float32)[None,:,None]; Y=np.linspace(0,1,h,dtype=np.float32)[:,None,None]; q=np.clip(X*1.0+.45-Y*.5,0,1)
    a[...,:3]*=(1+.022*st+.02*v)[...,None]*(c('#b48c9c')*(1-q)+c('#fff3e2')*q)**.5; return grain(brush(a,2),.012)
jobs={
 'gold-wide':lambda: gold('gold-wide',1920,1080),'gold-tall':lambda: gold('gold-tall',1080,1920),'cloud-0':lambda: cloud('cloud-0',5),'cloud-1':lambda: cloud('cloud-1',9),'cloud-2':lambda: cloud('cloud-2',14),'ripple-0':lambda: ripple('ripple-0',3),'ripple-1':lambda: ripple('ripple-1',8),
 **{f'{n}-{s}':(lambda n=n,s=s: wr(f'{n}-{s}',office(f'{n}-{s}',3,sat=.84,gamma=.9,amount=.22))) for n in ('campus-main','campus-gates') for s in ('wide','tall')},
 **{f'{n}-{s}':(lambda n=n,s=s: wr(f'{n}-{s}',office(f'{n}-{s}',3,sat=.92,gamma=.7,amount=.18))) for n in ('desk-room','desk-chairs') for s in ('wide','tall')},
 **{f'fog-{i}':(lambda i=i: fog(f'fog-{i}',1200,760,20+i)) for i in range(3)},
 **{f'talk-view-{s}':(lambda s=s: wr(f'talk-view-{s}',view(s))) for s in ('wide','tall')},
 **{f'talk-{q}-{s}':(lambda q=q,s=s: wr(f'talk-{q}-{s}',office(f'talk-{q}-{s}',4,sat=.92,gamma=.86,lift='#5a3a5c',amount=.3))) for q in ('room','table') for s in ('wide','tall')},
 **{n:(lambda n=n: wr(n,person(n))) for n in ('dylan-body','dylan-arm','dylan-head','dylan-head-talk','dylan-head-blink','evan-body','evan-arm','evan-head','evan-head-talk','evan-head-blink')},
 'dusk-wide':lambda: dusk('dusk-wide',1680,945), 'dusk-tall':lambda: dusk('dusk-tall',945,1680),
 **{f'office-{q}-{s}':(lambda q=q,s=s: wr(f'office-{q}-{s}',office(f'office-{q}-{s}',3 if q!='near' else 4))) for q in ('main','far','near','tram') for s in ('wide','tall')},
 'sky-wide':lambda: sky('sky-wide',1680,945), 'sky-tall':lambda: sky('sky-tall',945,1680), 'paper':lambda: paper('paper'),
 **{f'hill-{s}':(lambda s=s: wr(f'hill-{s}',leaf(f'hill-{s}',4,sat=.86,gamma=.94,warm=(1.03,1,.97)))) for s in ('wide','tall')},
 **{f'hill-near-{s}':(lambda s=s: wr(f'hill-near-{s}',leaf(f'hill-near-{s}',4,sat=.86,gamma=1.05,warm=(1.02,1,.95)))) for s in ('wide','tall')},
 **{f'room-{s}-back':(lambda s=s: wr(f'room-{s}-back',leaf(f'room-{s}-back',5,sat=.95,gamma=.78,lift='#5a3a52',amount=.3))) for s in ('wide','tall')},
 **{f'room-{s}-front':(lambda s=s: wr(f'room-{s}-front',leaf(f'room-{s}-front',4,sat=.95,gamma=.8,lift='#5a3a52',amount=.25))) for s in ('wide','tall')},
 'pool':lambda: wr('pool',cv2.resize(leaf('pool2',4,sat=.92,gamma=.92),(1680,1022),interpolation=cv2.INTER_AREA)[...,:3]),
}
for k,f in jobs.items():
    if not only or k in only: f()
