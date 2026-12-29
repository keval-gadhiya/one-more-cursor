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
def dusk(name,w,h):
    """A San Francisco evening: rose above, peach below, thin clouds drawn out by the wind."""
    y=np.linspace(0,1,h,dtype=np.float32)[:,None,None]; X=np.linspace(0,1,w,dtype=np.float32)[None,:,None]; stops=((0,'#a68fb4'),(.2,'#c79bb4'),(.42,'#e6a5a9'),(.62,'#f3b7a2'),(.8,'#f9cfa8'),(1,'#fbdcb4')); a=np.zeros((h,w,3),np.float32)
    for (p,q),(r,s) in zip(stops,stops[1:]): m=(y>=p)&(y<=r); t=(y-p)/(r-p); a=np.where(m,c(q)*(1-t)+c(s)*t,a)
    g=np.exp(-((X-1.02)/.5)**2-((y-.72)/.34)**2); a=a*(1-.6*g)+c('#ffe0a8')*.6*g
    k0=min(w,h)/945; yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    for cell,sx,cut,band,wide,al,hi,lo,sl in ((210,4.6,.35,.16,.2,.75,'#f7b3ae','#a98bb0',.16),(120,5.5,.5,.38,.17,.7,'#ffc9b0','#c892a6',.12),(60,7,.75,.3,.3,.5,'#ffd6bd','#d59dac',.14)):
        n=noise(h*2,w,cell*k0,6,sx); n=cv2.remap(n,xx,yy+h*.3+xx*sl,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); d=np.clip((n-cut-((y[...,0]-band)/wide)**2*.9)/.9,0,1); d=d**1.3*(1.6-.6*d); lit=np.clip(.45+(n-np.roll(np.roll(n,int(-26*k0),1),int(-14*k0),0))*1.0,0,1)[...,None]; k=d[...,None]*al; a=a*(1-k)+(c(lo)*(1-lit)+c(hi)*lit)*k
    a=brush(np.dstack([a,np.ones((h,w),np.float32)]),5); wr(name,grain(a,.014)[...,:3],84)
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
def bright(name,w,h):
    """A clear San Francisco day: soft blue above, pale and warm towards the roofs, brushed wisps."""
    y=np.linspace(0,1,h,dtype=np.float32)[:,None,None]; stops=((0,'#5d9fc9'),(.3,'#86bbd3'),(.55,'#b5d6d8'),(.75,'#dfe6d3'),(1,'#f6e7c8')); a=np.zeros((h,w,3),np.float32)
    for (p,q),(r,s) in zip(stops,stops[1:]): m=(y>=p)&(y<=r); a=np.where(m,c(q)*(1-(y-p)/(r-p))+c(s)*(y-p)/(r-p),a)
    k0=min(w,h)/945; yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    n=noise(h*2,w,120*k0,6,6); n=cv2.remap(n,xx,yy+h*.4-xx*.28,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); d=np.clip((n-.9-((y[...,0]-.3)/.3)**2*.6)/.9,0,1)[...,None]*.55; a=a*(1-d)+c('#f3f3e6')*d
    wr(name,grain(brush(np.dstack([a,np.ones((h,w),np.float32)]),5),.014)[...,:3],84)
def night(name,w,h):
    """Plum night: stars, a thin veil of cloud, the glow of the city low down."""
    y=np.linspace(0,1,h,dtype=np.float32)[:,None,None]; stops=((0,'#2c2750'),(.35,'#43366a'),(.6,'#65487c'),(.8,'#8f6386'),(1,'#bd8587')); a=np.zeros((h,w,3),np.float32)
    for (p,q),(r,s) in zip(stops,stops[1:]): m=(y>=p)&(y<=r); a=np.where(m,c(q)*(1-(y-p)/(r-p))+c(s)*(y-p)/(r-p),a)
    k0=min(w,h)/945; n=noise(h,w,190*k0,6,4); d=np.clip((n-.5)/1.4,0,1)[...,None]*.4; a=a*(1-d)+c('#7d5c8c')*d; a=brush(np.dstack([a,np.ones((h,w),np.float32)]),5)[...,:3]
    st=np.zeros((h,w),np.float32)
    for _ in range(int(230*w*h/1.6e6*1.4)): cv2.circle(st,(int(rng.uniform(0,w)*16),int(rng.beta(1,2.2)*h*16)),int(rng.uniform(.5,1.7)*k0*16),float(rng.uniform(.35,1)),-1,cv2.LINE_AA,4)
    st=np.clip(st+cv2.GaussianBlur(st,(0,0),3*k0)*.8,0,1)[...,None]; a=a*(1-st)+c('#ffeed2')*st; wr(name,grain(a,.012),84)
def heap(name,seed,w=1300,h=620):
    """A white summer cloud: round heaps on a flat, wind-torn base, cream in the sun and blue in the shade."""
    global rng; rng=np.random.default_rng(seed); y,x=np.mgrid[0:h,0:w].astype(np.float32); n=noise(h,w,52,4); n2=noise(h,w,150,3); px,py=x+n*7+n2*9,y+np.roll(n,37,1)*7+np.roll(n2,61,0)*8
    al=np.zeros((h,w),np.float32); col=np.ones((h,w,3),np.float32)*c('#a9c8d8'); base=h*.77
    balls=[]
    for _ in range(74): u=rng.normal(0,.36); u=np.clip(u,-.8,.8); hi=(1-abs(u)**1.4)*(.35+.65*rng.random()); r=(.062+.075*(1-abs(u)))*h*rng.uniform(.8,1.5); balls.append((w/2+u*w*.52,base-hi*h*.5,r))
    balls.sort(key=lambda b:b[1])
    for bx,by,r in balls:
        dx,dy=(px-bx)/r,(py-by)/r; d=np.hypot(dx,dy); m=np.clip((1-d)*r/3.2,0,1); lit=np.clip(.5+(dx*.55-dy*.8)*.62,0,1); lit=np.clip((np.floor(lit*4)+np.clip((lit*4)%1*3-1,0,1))/4,0,1); q=(c('#9fc0d4')*(1-lit)[...,None]+c('#fff8e8')*lit[...,None]); q=q*.92+.08*c('#fff2dc'); col=col*(1-m[...,None])+q*m[...,None]; al=np.maximum(al,m)
    f=np.clip((base+n2*7+n*4-y)/(h*.11),0,1); low=np.clip((y-base+h*.2)/(h*.24),0,1)[...,None]*.6; col=col*(1-low)+c('#b7d0da')*low; al*=f; wr(name,grain(brush(np.dstack([col,al]).astype(np.float32),4),.012),84)
def ripple(name,seed,n=900):
    """Light thrown on a wall by moving water: thin bright lines where soft waves cross, fading outwards."""
    global rng; rng=np.random.default_rng(seed); a=np.zeros((n,n),np.float32)
    for cell,am in ((150,1.),(95,.7)): q=noise(n,n,cell,2)+.25*noise(n,n,cell*.4,1); a+=am*np.exp(-(np.abs(q)/.13)**1.1)
    a=cv2.GaussianBlur(a,(0,0),2.2); y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j].astype(np.float32); a*=np.clip(1-np.hypot(x,y),0,1)**1.1; wr(name,np.dstack([np.ones((n,n,3),np.float32)*c('#c9efdc'),np.clip(a*.8,0,1)]).astype(np.float32),82)
def new(names,shapes=('wide','tall'),r=3,**k): return {f'{n}-{s}':(lambda n=n,s=s: wr(f'{n}-{s}',office(f'{n}-{s}',r,**k))) for n in names for s in shapes}
def rainy(name,w,h):
    """Rain over a city at dusk: slate and mauve, heavy banks of cloud, a little warmth low down."""
    y=np.linspace(0,1,h,dtype=np.float32)[:,None,None]; stops=((0,'#4f5277'),(.3,'#6c6a92'),(.6,'#9486a6'),(.82,'#bf9fab'),(1,'#dbb4a8')); a=np.zeros((h,w,3),np.float32)
    for (p,q),(r,s) in zip(stops,stops[1:]): m=(y>=p)&(y<=r); a=np.where(m,c(q)*(1-(y-p)/(r-p))+c(s)*(y-p)/(r-p),a)
    k0=min(w,h)/945
    for cell,sx,cut,al,hi,lo in ((240,3,.1,.7,'#8f88ae','#4c4c72'),(110,4,.5,.6,'#b3a0b8','#5d5a84')):
        n=noise(h,w,cell*k0,6,sx); d=np.clip((n-cut)/.9,0,1); lit=np.clip(.45-(n-np.roll(n,int(20*k0),0))*1.0,0,1)[...,None]; k=(d*al)[...,None]; a=a*(1-k)+(c(lo)*(1-lit)+c(hi)*lit)*k
    wr(name,grain(brush(np.dstack([a,np.ones((h,w),np.float32)]),5),.014)[...,:3],84)
jobs={
 'rain-wide':lambda: rainy('rain-wide',1680,945),'rain-tall':lambda: rainy('rain-tall',945,1680),
 **new(('bay-main','bay-near'),sat=.9,gamma=.94,lift='#4d5a78',amount=.18), **new(('hall-main','hall-walk'),sat=.84,gamma=.92,lift='#5a3a5c',amount=.2),
 **new(('stage-main','stage-crowd'),sat=.95,gamma=.86,lift='#3a3468',amount=.25), **new(('honours-main','honours-near'),('wide',),sat=.86,gamma=.9,lift='#5a3a5c',amount=.22),
 **new(('deal-main','deal-piece','deal-far'),sat=.86,gamma=.92,lift='#4a4470',amount=.25), **new(('wall-main','wall-cab'),sat=.88,gamma=.92,lift='#5a3a5c',amount=.24),
 **new(('bell-main','bell-front','bell-bell'),sat=.88,gamma=.9,lift='#4a3a6c',amount=.2), **new(('city-main',),r=2,sat=.9,gamma=.88,lift='#4a3a6c',amount=.2), **new(('me-room','me-front'),sat=.92,gamma=.74,lift='#5a3a5c',amount=.25),
 **{f'cursor-{i}':(lambda i=i: wr(f'cursor-{i}',cv2.resize(grain(brush(rd(f'cursor-{i}'),2),.01),(320,320),interpolation=cv2.INTER_AREA))) for i in range(6)},
 **{f'sofa-{q}-{s}':(lambda q=q,s=s: wr(f'sofa-{q}-{s}',office(f'sofa-{q}-{s}',3,sat=.86,gamma=.9,lift='#5a3a5c',amount=.26))) for q in ('room','table') for s in ('wide','tall')},
 'bright-wide':lambda: bright('bright-wide',1680,945),'bright-tall':lambda: bright('bright-tall',945,1680),'night-wide':lambda: night('night-wide',1680,945),'night-tall':lambda: night('night-tall',945,1680),**{f'heap-{i}':(lambda i=i: heap(f'heap-{i}',[4,12,23][i])) for i in range(3)},
 **{f'street-{n}-{d}-{s}':(lambda n=n,d=d,s=s: wr(f'street-{n}-{d}-{s}',office(f'street-{n}-{d}-{s}',3,**(dict(sat=.86,gamma=.94,lift='#4d5a78',amount=.2) if d=='day' else dict(sat=.95,gamma=.84,lift='#4a3a6c',amount=.3))))) for n in ('main','city','near') for d in ('day','night') for s in ('wide','tall')},
 'gold-wide':lambda: gold('gold-wide',1920,1080),'gold-tall':lambda: gold('gold-tall',1080,1920),'cloud-0':lambda: cloud('cloud-0',5),'cloud-1':lambda: cloud('cloud-1',9),'cloud-2':lambda: cloud('cloud-2',14),'ripple-0':lambda: ripple('ripple-0',3),'ripple-1':lambda: ripple('ripple-1',8),
 **{f'{n}-{s}':(lambda n=n,s=s: wr(f'{n}-{s}',office(f'{n}-{s}',3,sat=.84,gamma=.9,amount=.22))) for n in ('campus-main','campus-gates') for s in ('wide','tall')},
 **{f'{n}-{s}':(lambda n=n,s=s: wr(f'{n}-{s}',office(f'{n}-{s}',3,sat=.92,gamma=.7,amount=.18))) for n in ('desk-room','desk-chairs') for s in ('wide','tall')},
 **{f'fog-{i}':(lambda i=i: fog(f'fog-{i}',1200,760,20+i)) for i in range(3)},
 'dusk-wide':lambda: dusk('dusk-wide',1680,945), 'dusk-tall':lambda: dusk('dusk-tall',945,1680),
 **{f'office-{q}-{s}':(lambda q=q,s=s: wr(f'office-{q}-{s}',office(f'office-{q}-{s}',3 if q!='near' else 4))) for q in ('main','far','near','tram') for s in ('wide','tall')},
}
for k,f in jobs.items():
    if not only or k in only: f()
