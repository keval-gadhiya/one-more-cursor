"""The opening: 760 Market Street, San Francisco, the 1908 Phelan Building where Figma has its headquarters. Modelled from its published facts and by eye; no photo is used.
usage: office.py out wide|tall scale samples main|far|near|tram"""
import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cast import *
out,shape,part,s=setup(); s.view_settings.view_transform='Standard'
AIR=('#e9b3a6',95,900)
def tone(c,**k): return mat('t'+c,c,.9,haze=AIR,**k)
class Bricks:
    """Many boxes as one mesh."""
    U=np.array([(-.5,-.5,-.5),(.5,-.5,-.5),(.5,.5,-.5),(-.5,.5,-.5),(-.5,-.5,.5),(.5,-.5,.5),(.5,.5,.5),(-.5,.5,.5)]); F=np.array([(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def __init__(self,m): self.m=m; self.v=[]; self.n=0
    def add(self,frame,x,y,z,sx,sy,sz):
        """frame: origin and direction of a wall; x runs along it, y out of it."""
        (ox,oy),(dx,dy),(nx,ny)=frame; p=self.U*(sx,sy,sz)+(x,y,z); self.v.append(np.stack([ox+p[:,0]*dx+p[:,1]*nx,oy+p[:,0]*dy+p[:,1]*ny,p[:,2]],1)); self.n+=1
    def lay(self):
        if self.n: mesh('bricks',np.concatenate(self.v),(self.F[None]+np.arange(self.n)[:,None,None]*8).reshape(-1,4),self.m)
def frame(a,b,out_):
    a,b=np.array(a,float),np.array(b,float); d=(b-a)/np.linalg.norm(b-a); n=np.array([-d[1],d[0]]); n=n if n@np.array(out_)>0 else -n; return (tuple(a),tuple(d),tuple(n)),np.linalg.norm(b-a)
WORLD=((0,0),(1,0),(0,1))
cream=tone('#f0dcc0',vary=.06,scale=.25); trim=tone('#f8e8cd'); shade=tone('#cfae98'); bronze=tone('#3d3038'); base=tone('#4b3a40',vary=.1,scale=.4)
def pane(name,c,emit): m=mat(name,c,.25,emit); return m
glassA,glassB,lit=pane('ga','#5f6c80',.05),pane('gb','#8b8194',.08),pane('gl','#ffc27c',.95); shoplit=pane('sl','#f7b878',.72)
# --- the building: a triangle with a round prow towards us
RAD=4.3; HALF=math.radians(31); FL=3.62; Z0=9.6; N=9; TOP=Z0+FL*N; L=(66,56)
if True:
    C,T,S_,B,D,GA,GB,GL,SL=[Bricks(m) for m in (cream,trim,shade,bronze,base,glassA,glassB,lit,shoplit)]
    def bay_window(fr,x,z,w,h,arch=False):
        g=GL if R.random()<(.3 if z<Z0+FL*7 else .8) else (GA if R.random()<.6 else GB)      # the upper floors are at work
        g.add(fr,x,-.42,z,w,.06,h); B.add(fr,x,-.36,z+h*.08,w,.08,.09)
        for sx in (-1,1): B.add(fr,x+sx*w/2,-.34,z,.08,.14,h)
        T.add(fr,x,-.12,z-h/2-.09,w+.34,.42,.16)
    def wall(fr,length):
        bays=int(length/5.15); w=length/bays
        S_.add(fr,length/2,-.75,(Z0+TOP)/2,length,.55,TOP-Z0)
        for i in range(bays+1):
            C.add(fr,i*w,-.05,(Z0+TOP-FL)/2,1.02,.75,TOP-FL-Z0); T.add(fr,i*w,.32,(Z0+TOP-FL)/2+.6,.34,.12,TOP-FL-Z0-1.8)
            T.add(fr,i*w,.12,TOP-FL-.35,1.35,.95,.55); D.add(fr,i*w,.05,Z0/2,1.15,.8,Z0)
            C.add(fr,i*w,-.05,TOP-FL/2,.9,.7,FL)
        for i in range(bays):
            x=(i+.5)*w; C.add(fr,x,-.16,(Z0+TOP-FL)/2,.42,.5,TOP-FL-Z0)
            for f in range(N):
                z=Z0+f*FL
                C.add(fr,x,-.3,z+.42,w-1.,.5,.95)                                             # the panel between two floors
                if f<N-1: T.add(fr,x,-.02,z+.42,w-1.7,.1,.42)
                for sx in (-1,1): bay_window(fr,x+sx*w*.2,z+FL*.6,w*.3,FL*.66)
            # shops: dark bronze, tall lit glass, a second row above
            SL.add(fr,x,-.4,2.5,w-1.3,.08,4.4); (SL if R.random()<.5 else GA).add(fr,x,-.4,7.1,w-1.3,.08,2.9)
            for q in (-.17,.17): D.add(fr,x+q*w,-.33,4.6,.12,.16,9)
            D.add(fr,x,-.2,5.2,w,.5,.75); D.add(fr,x,-.1,.3,w,.6,.6)
            if i%2==0: Bricks_awn.add(fr,x,.75,4.55,w-1.2,1.7,.12)
        for z,h,o in ((Z0-.25,.7,.62),(Z0+.35,.3,.3),(Z0+FL+.0,.22,.2),(TOP-FL,.38,.62),(TOP-FL+.34,.2,.35)): T.add(fr,length/2,o-.35,z,length+.4,1.,h)
        # the great cornice, on brackets
        T.add(fr,length/2,.35,TOP+.35,length+.6,1.9,.7); T.add(fr,length/2,.95,TOP+.95,length+1.6,3.2,.5); T.add(fr,length/2,.6,TOP+1.45,length+1.2,2.4,.5); C.add(fr,length/2,-.2,TOP+2.2,length,.7,1.1)
        for i in range(int(length/1.28)): S_.add(fr,(i+.5)*1.28,.85,TOP+.45,.42,2.2,.6)
        for i in range(bays+1): T.add(fr,i*w,-.15,TOP+2.9,.7,.75,.8)
    awn=mat('awn','#b85f52',haze=AIR); Bricks_awn=Bricks(awn)
    cy=0.; ends=[]
    for sx,length in ((-1,L[0]),(1,L[1])):
        # Tangent to the prow: the wall leaves the circle where its normal points outwards.
        n=np.array([sx*math.cos(HALF),-math.sin(HALF)]); a=np.array([0,RAD])+n*RAD; d=np.array([sx*math.sin(HALF),math.cos(HALF)]); fr,_=frame(a,a+d,n); wall(fr,length); ends.append(a+d*length)
    # the prow itself: five faces of three-part windows between round piers
    ang=np.linspace(-math.pi/2-(math.pi/2-HALF),-math.pi/2+(math.pi/2-HALF),4); 
    for a0,a1 in zip(ang,ang[1:]):
        p=np.array([0,RAD])+RAD*np.array([math.cos(a0),math.sin(a0)]); q=np.array([0,RAD])+RAD*np.array([math.cos(a1),math.sin(a1)]); fr,ln=frame(p,q,(p+q)/2-np.array([0,RAD]))
        S_.add(fr,ln/2,-.8,(Z0+TOP)/2,ln,.6,TOP-Z0); D.add(fr,ln/2,-.1,.3,ln,.6,.6); SL.add(fr,ln/2,-.45,2.6,ln-.5,.08,4.5); SL.add(fr,ln/2,-.45,7.1,ln-.6,.08,2.9); D.add(fr,ln/2,-.2,5.2,ln+.3,.6,.75)
        for f in range(N): bay_window(fr,ln/2,Z0+f*FL+FL*.6,ln-.95,FL*.68)
    def ring(r,z,h,m,seg=48): 
        bpy.ops.mesh.primitive_cylinder_add(vertices=seg,radius=r,depth=h,location=(0,RAD,z)); take(m,True).data.polygons.foreach_set('use_smooth',[len(p.vertices)<5 for p in bpy.context.object.data.polygons])
    for f in range(N): ring(RAD+.05,Z0+f*FL+.42,1.0,cream); ring(RAD+.22,Z0+f*FL+.93,.16,trim)
    for a in ang: x,y=RAD*math.cos(a),RAD+RAD*math.sin(a); rod((x,y,Z0),(x,y,TOP),.5,cream); rod((x,y,0),(x,y,Z0),.5,base); rod((x,y,TOP-FL-.7),(x,y,TOP-FL-.1),.62,trim)
    for r,z,h in ((RAD+.65,Z0-.25,.7),(RAD+.35,Z0+.35,.3),(RAD+.6,TOP-FL,.38),(RAD+.9,TOP+.35,.7),(RAD+2.1,TOP+.95,.5),(RAD+1.5,TOP+1.45,.5),(RAD+.1,TOP+2.3,1.3)): ring(r,z,h,trim)
    ball((0,RAD,TOP+2.8),(RAD-.1,RAD-.1,2.7),tone('#a9777a',vary=.05,scale=.5)); ring(RAD+.2,TOP+2.95,.35,trim); ring(.9,TOP+5.5,.7,trim); rod((0,RAD,TOP+5.6),(0,RAD,TOP+16.5),.13,tone('#f8e8cd'),.07); ball((0,RAD,TOP+16.6),.28,tone('#f0b541'))
    for b in (C,T,S_,B,D,GA,GB,GL,SL,Bricks_awn): b.lay()
    mesh('roof',[(0,RAD,TOP+1),(ends[0][0],ends[0][1],TOP+1),(ends[1][0],ends[1][1],TOP+1)],[(0,1,2)],shade)
hero=things()
# --- the neighbours: simple blocks with a grid of windows, paler as they go back
def block(a,b,out_,h,color,depth=46,fl=3.7,bw=4.2,first=5.5,lights=.22):
    a,b=np.array(a),np.array(b); u=(b-a)/np.linalg.norm(b-a); n_=np.array(out_)/np.linalg.norm(out_)
    M=tone(color,vary=.05,scale=.1); G1=Bricks(mat('nb'+color,'#8b8496',.5,.05,haze=AIR)); G2=Bricks(mat('nl'+color,'#f8bd84',.5,.62,haze=AIR)); W=Bricks(M); K=Bricks(tone('#5a464e')); Tn=Bricks(tone('#efd6bf'))
    fr,ln=frame(a,b,out_); W.add(fr,ln/2,-depth/2,h/2,ln,depth,h)
    for fr,ln in (frame(a,b,out_),frame(a,a-n_*depth,-u)):                                     # its front, and the end that faces us
        n=max(1,int(ln/bw)); w=ln/n
        for i in range(n):
            for z in np.arange(first+1.2,h-2.2,fl):
                g=G2 if R.random()<lights else G1
                for q in (-.19,.19): g.add(fr,(i+.5+q)*w,.02,z+fl*.45,w*.27,.12,fl*.6); K.add(fr,(i+.5+q)*w,.07,z+fl*.47,w*.27,.06,.1)
                Tn.add(fr,(i+.5)*w,.2,z+fl*.1,w*.8,.5,.16)
            W.add(fr,i*w,.2,h/2,.6,.5,h); K.add(fr,(i+.5)*w,.05,first*.45,w*.82,.14,first*.8)
            if R.random()<.7: G2.add(fr,(i+.5)*w,.14,first*.42,w*.6,.06,first*.62)
        for z in np.arange(first+.6,h-1,fl): W.add(fr,ln/2,.1,z,ln,.4,.5)
        Tn.add(fr,ln/2,.5,h+.1,ln+1.4,2.6,.8); Tn.add(fr,ln/2,.2,h-1.1,ln,.9,.35); Tn.add(fr,ln/2,.3,first+.3,ln,.9,.5)
    for q in (W,G1,G2,K,Tn): q.lay()
lf=np.array([-math.sin(HALF),math.cos(HALF)]); rt=np.array([math.sin(HALF),math.cos(HALF)])
nl=np.array([-math.cos(HALF),-math.sin(HALF)]); nr=np.array([math.cos(HALF),-math.sin(HALF)])
def row(side,start,gap,items):
    """Buildings along the far side of a street, from the corner back."""
    d,n=(lf,nl) if side<0 else (rt,nr); o=np.array([0,RAD])+n*(RAD+gap); t=start
    for w,h,c,li in items: block(o+d*t,o+d*(t+w),-n,h,c,lights=li); t+=w+.6
row(-1,17,31,[(26,31,'#c98f7c',.25),(30,24,'#b98083',.12),(26,29,'#d6a596',.12),(40,22,'#c99a90',.1),(50,30,'#d9aca0',.1),(60,24,'#cf9f9a',.1)])
row(1,22,17,[(28,24,'#dcb9a0',.2),(24,31,'#c9958a',.15),(30,48,'#c9988f',.2),(40,38,'#d8aa9c',.2),(60,52,'#cda09a',.15)])
blocks=things()-hero
# --- the ground: a wide crossing, tracks, brick pavements
road=tone('#8d6c74',vary=.05,scale=.05); mesh('road',[(-400,-140,0),(400,-140,0),(400,900,0),(-400,900,0)],[(0,1,2,3)],road)
P=Bricks(tone('#b98577',vary=.06,scale=.2)); Wp=Bricks(tone('#f0d9c4')); K=Bricks(tone('#6d525c'))
for d,n,ln in ((lf,nl,150),(rt,nr,130)):
    fr=((n*(RAD)+(0,RAD))[0],(n*(RAD)+(0,RAD))[1]),tuple(d),tuple(n); P.add(fr,ln/2-3,3.0,.1,ln,6.,.24); far=24.5 if n is nl else 11.5; P.add(fr,ln/2-46,far+4,.1,ln+80,6.,.24)
bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=RAD+6,depth=.24,location=(0,RAD,.1)); take(tone('#b98577',vary=.06,scale=.2))
fr=(tuple(nl*(RAD)+(0,RAD)),tuple(lf),tuple(nl))
for y in (12.6,14.05,17.2,18.65): K.add(fr,40,y,.02,420,.12,.05)
fm=WORLD
for i in range(15): Wp.add(fm,-19+i*2.75,-14.5,.015,1.25,6.4,.03)
for i in range(12): Wp.add(fm,-17+i*2.75,-33,.015,1.25,6.4,.03)
for i in range(9): Wp.add(fr,-12,8.6+i*2.05,.015,5.2,1.0,.03)
for q in (P,Wp,K): q.lay()
# --- lamps with three gold globes, trees, people
def lamp(x,y,k=1.):
    m=tone('#4a3a3a'); g=mat('globe','#ffdf9e',1,2.4,haze=AIR); rod((x,y,0),(x,y,1.2*k),.3*k,m,.2*k); rod((x,y,1.2*k),(x,y,6.6*k),.13*k,m,.09*k)
    for sx,z in ((-1,6.3),(1,6.3),(0,7.3)):
        if sx: tube([(x,y,5.6*k),(x+sx*.5*k,y,5.65*k),(x+sx*.75*k,y,z*k-.3*k)],.06*k,m)
        ball((x+sx*.75*k,y,z*k+.15*k),(.3*k,.3*k,.42*k),g); rod((x+sx*.75*k,y,z*k+.5*k),(x+sx*.75*k,y,z*k+.85*k),.12*k,m,.01)
on=lambda side,t,o: tuple((lf if side<0 else rt)*t+(nl if side<0 else nr)*(RAD+o)+(0,RAD))
for t in (8,30,54,80,110): lamp(*on(-1,t,4.9))
for t in (12,38,66): lamp(*on(1,t,4.9))
g0=things()
for t in (-20,4): lamp(*on(-1,t,26))
near=things()-g0
TR=('#6a5a52','#94794f','#d09a5c')
for t in (19,42,67,95,125): x,y=on(-1,t,4.6); crown(x,y,0,9.5,TR,16000,AIR)
g0=things()
for t in (-30,-9,13): x,y=on(-1,t,27.5); crown(x,y,0,10.5,TR,20000,AIR)
near|=things()-g0
for t in (25,52,84): x,y=on(1,t,4.4); crown(x,y,0,8,TR,12000,AIR)
def walk(n):
    for _ in range(n):
        q=R.random()
        if q<.45: x,y=on(-1,R.uniform(-3,60),R.uniform(1.5,4.4))
        elif q<.75: x,y=on(1,R.uniform(-3,40),R.uniform(1.5,4.2))
        else: x,y=R.uniform(-19,20),R.uniform(-17,-12)
        tiny(x,y,.2,R.uniform(0,6.28),1.12)
walk(30)
# overhead wires, thin as pencil
w=tone('#5a464e')
for y in (13.3,17.9): 
    a=on(-1,-60,y); b=on(-1,180,y); rod((*a,6.6),(*b,6.6),.03,w)
for t in range(-10,130,20): a=on(-1,t,4.9); b=on(-1,t,26); rod((*a,7.0),(*b,7.0),.022,w)
# --- the hills at the end of Market Street, with Sutro Tower
def ridge(y,c,f,x0=-900,x1=900):
    X=np.linspace(x0,x1,240); Zz=f(X); v=[(x,y,-5) for x in X]+[(x,y,z) for x,z in zip(X,Zz)]; n=len(X); mesh('ridge',v,[(i,i+1,n+i+1,n+i) for i in range(n-1)],mat('r'+c,'#c98f9c',1,.42))
ground=things()-hero-blocks
ridge(830,'#dca3a4',lambda x: 70+58*np.exp(-((x+330)/140)**2)+50*np.exp(-((x-420)/200)**2)+26*np.sin(x/170)+6*np.sin(x/31))
sx,sy=-330,815; tw=mat('sutro','#a8727f',1,.25)
for q in (-1,1): rod((sx+q*15,sy,110),(sx+q*7,sy,215),2.2,tw); rod((sx+q*7,sy,215),(sx+q*8,sy,300),1.9,tw)
rod((sx,sy,200),(sx,sy,295),1.8,tw)
for z in (160,212,250): rod((sx-10,sy,z),(sx+10,sy,z),2.2,tw)
for _ in range(60):
    x=R.uniform(-520,560); y=R.uniform(320,640); h=R.uniform(22,52)*(1.5 if x>60 else .8); box((x,y,h/2),(R.uniform(18,40),18,h),paint(('#c48b95','#bd8492','#cd979b')[int(R.integers(3))],1,.32),bevel=.01)
farset=things()-hero-blocks-ground
ground-=near; lone=things()
# --- evening light from the right, cool sky from above
lone=lone if 'lone' in dir() else things()
light('SUN',(70,-60,30),(0,10,20),3.0,'#ffc796',.03); light('SUN',(-60,-60,60),(0,0,10),.75,'#b7a3d6',.6)
air('#d9a3b8',.72)
if shape=='wide': c=camera((0,-88,9),(0,0,9),27.5,(0,.165))
else: c=camera((0,-104,9),(0,0,9),63,(0,.47))
# --- a streetcar for the tracks, on its own
def car():
    body=tone('#f3dcc0'); red=tone('#c4574a'); dk=tone('#46343c'); w=Bricks(mat('cw','#f9c07f',.4,.75,haze=AIR)); b=Bricks(body); r_=Bricks(red); d=Bricks(dk); c=on(-1,-6,13.3); fr=(c,tuple(lf),tuple(nl))
    b.add(fr,0,0,1.9,14,2.55,2.6); r_.add(fr,0,0,1.15,14.12,2.64,.95); r_.add(fr,0,0,3.12,14.1,2.6,.16); d.add(fr,0,0,.42,11.6,2.2,.5); b.add(fr,0,0,3.36,13.2,2.2,.34); d.add(fr,1,0,3.6,2.2,.8,.2)
    for i in range(9):
        for q in (-1,1): w.add(fr,-5.6+i*1.4,q*1.28,2.3,1.08,.06,.95)
    for q in (-1,1): w.add(fr,q*7.02,0,2.35,.06,1.9,1.05); d.add(fr,q*7.05,0,2.35,.06,.1,1.1); ball(tuple(np.array(c)+np.array(lf)*q*7.1)+(1.35,),.2,mat('hl','#fff0c4',1,2.2))
    for q in (w,b,r_,d): q.lay()
    a=np.array(c)+np.array(lf)*2; rod((a[0],a[1],3.6),(a[0]+lf[0]*4,a[1]+lf[1]*4,6.6),.05,dk)
if part in ('tram','all'): car()
tramset=things()-lone
print('top',spot((0,RAD,TOP+16.6)),'roof',spot((0,0,TOP)),'floor10',spot((0,0,Z0+FL*8.1)),'ground',spot((0,-3,0)),'rail',spot((*on(-1,-20,13.3),0)),spot((*on(-1,60,13.3),0)))
show={'main':hero|blocks|ground,'far':farset,'near':near,'tram':tramset,'all':things()}[part]
print('track',[(t,spot((*on(-1,t,13.3),0)),round(1/math.dist((*on(-1,t,13.3),0),c.location),5)) for t in (-30,-18,-6,10,30,60,100)])
for o in things():
    if o not in show and o.type=='MESH': o.visible_camera=False
shoot(out,part!='all')
