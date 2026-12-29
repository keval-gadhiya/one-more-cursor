"""Opening: one blank canvas on a hill at first light. usage: hill.py out wide|tall scale samples main|near"""
import sys, math, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage import *
out,shape,k,samples,part=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
W,H=(2240,1260) if shape=='wide' else (1260,2240)
s=new(int(W*k),int(H*k),samples); R=np.random.default_rng(4)
AIR=('#f3e3c6',18,210)
def height(x,y):
    x,y=np.asarray(x,float),np.asarray(y,float)
    knoll=2.6*np.exp(-(((x-.5)/9)**2+((y-17)/8)**2))
    roll=.45*np.sin(x*.16+1)*np.cos(y*.13)+.1*np.sin(x*.7+y*.4)
    far=np.clip((y-34)/60,0,1)
    ridge=(7+5*np.sin(x*.035+.6)+3.5*np.sin(x*.081+2.)+4*np.sin(y*.05+x*.012))*far
    dip=-3.2*np.exp(-((y-38)/12)**2)
    return knoll+roll+ridge+dip
def land(x0,x1,y0,y1,nx,ny,m):
    X,Y=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y0,y1,ny)); v=np.stack([X,Y,height(X,Y)],-1).reshape(-1,3)
    i=np.arange(nx*(ny-1)).reshape(ny-1,nx)[:,:-1].ravel(); mesh('land',v,np.stack([i,i+1,i+nx+1,i+nx],1),m,True)
land(-160,160,-6,260,420,420,mat('land','#9aa867',haze=AIR,vary=.16,scale=.35))
# Grass: thin blades, thicker near the camera; colour groups give the dabs of paint.
def grass(n,y0,y1,x,size,color,lean=.35,up=0):
    px=R.uniform(-x,x,n); py=y0+(y1-y0)*R.random(n)**1.35; pz=height(px,py)+up; a=R.uniform(0,math.pi,n); L=size*R.uniform(.5,1.35,n); w=L*.055+.004
    dx,dy=np.cos(a)*w,np.sin(a)*w; tx,ty=L*(lean+R.normal(0,.25,n)),L*R.normal(0,.25,n)
    v=np.empty((n*3,3)); v[0::3]=np.stack([px-dx,py-dy,pz-.02],1); v[1::3]=np.stack([px+dx,py+dy,pz-.02],1); v[2::3]=np.stack([px+tx,py+ty,pz+L],1)
    mesh('grass',v,np.arange(n*3).reshape(-1,3),mat('g'+color,color,haze=AIR))
for c,n in (('#93a35c',80000),('#b2b76c',70000),('#7b935a',50000),('#d8c987',30000)): grass(n,-3,32,17,.24,c)
# Poppies and small white flowers, in drifts.
def bloom(n,cx,cy,sx,sy,r,color):
    px=R.normal(cx,sx,n); py=np.maximum(R.normal(cy,sy,n),-2.6); pz=height(px,py)+R.uniform(.2,.36,n); v=[];f=[]
    for x,y,z in zip(px,py,pz):
        q=len(v); t=R.uniform(-.5,.5); rr=r*R.uniform(.7,1.3)
        v+= [(x,y,z)]+[(x+rr*math.cos(a+t),y+rr*math.sin(a+t)*.8,z+rr*(.55 if i%2 else .3)) for i,a in enumerate(np.linspace(0,2*math.pi,8,endpoint=False))]
        f+= [(q,q+1+i,q+1+(i+1)%8) for i in range(8)]
    mesh('bloom',v,f,mat('b'+color,color,haze=AIR))
bloom(170,-4.8,6,2.4,4,.065,'#e4573d'); bloom(120,6.5,8,2,4,.065,'#e4573d'); bloom(60,3,1,1.6,1.2,.055,'#ee7a55'); bloom(260,1.5,8,5.5,5,.035,'#fff6e0'); bloom(90,-3,2,2.4,2,.035,'#f2c14e')
# Trees: a trunk and leaf cards packed into a few round crowns.
def tree(x,y,h,colors,leaves=15000):
    z=float(height(x,y)); bark=mat('bark','#6b5144',haze=AIR); rod((x,y,z-.3),(x+.05*h,y,z+h*.55),.035*h,bark,.016*h)
    blobs=[(x+R.normal(0,.17)*h,y+R.normal(0,.14)*h,z+h*R.uniform(.5,.95),h*R.uniform(.14,.25)) for _ in range(17)]
    for ci,c in enumerate(colors):
        n=leaves//len(colors); b=np.array([blobs[i] for i in R.integers(0,len(blobs),n)]); d=R.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]
        if ci: d[:,2]=np.abs(d[:,2])*(1 if ci==len(colors)-1 else .6)
        p=b[:,:3]+d*b[:,3:]*R.uniform(.72,1.05,(n,1)); u=R.normal(size=(n,3)); u/=np.linalg.norm(u,axis=1)[:,None]; w=np.cross(u,d); q=.0125*h if leaves>2000 else .026*h
        v=np.stack([p-u*q,p+w*q*.7,p+u*q,p-w*q*.7],1).reshape(-1,3); mesh('leaf',v,np.arange(n*4).reshape(-1,4),mat('l'+c,c,haze=AIR))
G=('#4f6f52','#6f8a55','#a9ad62'); C=('#a2543c','#d0704a','#ecA05f')
tree(-12.2,19,6.2,G,26000); tree(-15.6,24,6.0,C,18000); tree(13.4,24,5.4,G); tree(17.5,29,6.5,G)
for _ in range(46):
    x,y=R.uniform(-90,90),R.uniform(52,170); tree(x,y,R.uniform(5,9),G if R.random()<.8 else C,1500)
# The easel and its canvas: the only straight lines in the picture.
base=np.array([.6,16.]); g=float(height(*base)); wood=mat('wood','#a86f47',vary=.15,scale=6); cloth=mat('cloth','#fffaf0',vary=.012,scale=1.2); side=mat('side','#e7d7bb')
CW,CH,Z=6.4,3.6,g+1.45; tilt=math.radians(-7); y=base[1]
def on(u,v,d=0): return (base[0]+u,y+math.sin(-tilt)*v+d,Z+math.cos(tilt)*v)
box(on(0,CH/2,0),(CW,.14,CH),side,(tilt,0,0),.02)
mesh('face',[on(-CW/2+.02,.02,-.078),on(CW/2-.02,.02,-.078),on(CW/2-.02,CH-.02,-.078),on(-CW/2+.02,CH-.02,-.078)],[(0,1,2,3)],cloth)
for sx in (-1,1): rod((base[0]+sx*2.3,y+.2,float(height(base[0]+sx*2.3,y+.2))-.2),on(sx*.42,CH+.95,.2),.085,wood,.065)
rod((base[0],y+3,float(height(base[0],y+3))-.2),on(0,CH+.75,.3),.08,wood,.06)
box(on(0,-.1,-.12),(CW*.86,.42,.13),wood,(tilt,0,0),.02); box(on(0,CH+.08,-.02),(.62,.3,.2),wood,(tilt,0,0),.02); rod(on(-.55,CH+.72,.12),on(.55,CH+.72,.12),.05,wood)
# Paint pots on the tray, unopened: nothing has been painted yet.
for i,c in enumerate(('#e4573d','#efb23e','#4f8f86','#8a6fa8')): px=1.45+i*.33; a=on(px,.03,-.24); rod(a,(a[0],a[1],a[2]+.24),.11,mat('p'+c,c)); rod((a[0],a[1],a[2]+.24),(a[0],a[1],a[2]+.29),.12,mat('lid','#f4ead6'))
# Low sun from the right, a warm sky and a soft cool fill.
light('SUN',(26,2,13),(0,17,2),4.6,'#ffecd2',.02)
w=s.world.node_tree; n,l=w.nodes,w.links; n.clear(); tc=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); rp=n.new('ShaderNodeValToRGB'); bg=n.new('ShaderNodeBackground'); o=n.new('ShaderNodeOutputWorld')
e=rp.color_ramp.elements; e[0].position=0; e[0].color=rgb('#f7e2bd'); e[1].position=.62; e[1].color=rgb('#a9c6bd')
for p,c in ((.1,'#f6e0ba'),(.24,'#e9dfc0'),(.4,'#c9d6c2')): q=e.new(p); q.color=rgb(c)
l.new(tc.outputs['Generated'],sp.inputs[0]); l.new(sp.outputs['Z'],rp.inputs[0]); l.new(rp.outputs[0],bg.inputs[0]); l.new(bg.outputs[0],o.inputs[0]); bg.inputs[1].default_value=1.25
if shape=='wide': camera((-1.1,-7.2,2.5),(.45,16,5.75),29)
else: camera((.2,-9.5,2.6),(.55,16,6.3),46)
print('canvas',[spot(on(a*CW/2,b*CH,-.08)) for a,b in ((-1,1),(1,1),(1,0),(-1,0))])
if part=='near':
    # A fringe of tall grass and poppies just in front of the camera, on a layer of its own.
    for o in list(s.collection.objects):
        if o.type=='MESH': o.visible_camera=False
    y0=s.camera.location.y; n0=set(s.collection.objects)
    for c,n in (('#7f9152',2600),('#a9b065',1900),('#5f7f55',1500)): grass(n,y0+1.7,y0+3.6,5,.62,c,.22,1.0)
    for cx in (-2.3,-1.7,2.1,2.7):
        for _ in range(5):
            x,y=cx+R.normal(0,.35),y0+R.uniform(2.1,3.3); z=float(height(x,y))+1.; t=z+R.uniform(.5,.95); rod((x,y,z),(x+.04,y,t),.004,mat('stem','#6f8a55'))
            for j in range(5):
                a=j*2*math.pi/5+x*9; ball((x+.04+.042*math.cos(a),y+.042*math.sin(a),t+.03),(.048,.042,.009),mat('petal',('#e4573d','#ee6f4c')[j%2]),(0,-.75,a))
            ball((x+.04,y-.03,t+.022),.017,mat('heart','#4a3340'))
shoot(out,True)
