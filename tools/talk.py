"""Inside the round corner room, tenth floor: the view down Market Street to the Ferry Building and the bay.
usage: talk.py out wide|tall scale samples view|room|table|all"""
import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cast import *
out,shape,part,s=setup()
AIR=('#fbcf9f',-60,560)
def tone(c,**k): return mat('t'+c,c,.9,haze=AIR,**k)
# --- outside: a street running to the water
Zf=-38.
def tower(x,y,w,d,h,c,lights=.18):
    h*=.86; box((x,y,Zf+h/2),(w,d,h),tone(c,vary=.05,scale=.1),bevel=.05); box((x,y,Zf+h+.5),(w+1.4,d+1.4,1.),tone('#f3d6bc'),bevel=.05); v=[[],[]]
    for face in (0,1):
        L=w if face==0 else d; n=max(2,int(L/2.6))
        for i in range(n):
            for z in np.arange(3,h-3,3.9):
                g=int(R.random()<lights); u=(i+.5)/n*L-L/2; a=.3*L/n; q=Zf+z
                if face==0: p=[(x+u-a,y-d/2-.08,q),(x+u+a,y-d/2-.08,q),(x+u+a,y-d/2-.08,q+2.3),(x+u-a,y-d/2-.08,q+2.3)]
                else: sx=-1 if x>0 else 1; X=x+sx*(w/2+.08); p=[(X,y+u-a,q),(X,y+u+a,q),(X,y+u+a,q+2.3),(X,y+u-a,q+2.3)]
                v[g]+=p
    for g,m in zip(v,(mat('w0','#a8848f',.6,.1,haze=AIR),mat('w1','#ffd08e',.6,.9,haze=AIR))):
        if g: mesh('win',g,np.arange(len(g)).reshape(-1,4),m)
for side,rowz in ((-1,((24,22,'#c98f7c'),(26,34,'#e0b79a'),(22,36,'#b98083'),(28,58,'#d6a596'),(26,44,'#c99a90'),(34,66,'#d9aca0'),(30,40,'#cf9f9a'))),(1,((26,22,'#e6c4a4'),(22,30,'#c78f83'),(26,40,'#ddb096'),(24,32,'#c9988f'),(32,44,'#d8aa9c'),(30,36,'#cda09a')))):
    y=62
    for d,h,c in rowz: tower(side*(15+R.uniform(9,13)),y+d/2,R.uniform(20,26),d-1,h,c); y+=d+1.5
for _ in range(70):
    x=R.uniform(-330,330); y=R.uniform(130,300)
    if abs(x)<62: continue
    tower(x,y,R.uniform(18,34),20,(R.uniform(26,70)*(1.35 if R.random()<.2 else 1) if x<0 else R.uniform(18,40)),str(R.choice(['#d3a196','#c9938d','#dcb3a0'])),.1)
mesh('street',[(-400,20,Zf),(400,20,Zf),(400,322,Zf),(-400,322,Zf)],[(0,1,2,3)],tone('#a07880'))
for i in range(26): box((0,40+i*13,Zf+.05),(.5,5,.05),tone('#f3d9c0'),bevel=0.001)
for sx in (-1,1):
    for i in range(16): crown(sx*11.5,46+i*20,Zf,8.5,('#7d6a52','#a08a55','#d3a765'),2500,AIR)
# the Ferry Building and its clock
fy=300; fb=tone('#f4e3cd'); fs=tone('#d9b7a4'); dk=tone('#9a7580')
box((0,fy,Zf+6),(150,16,12),fb); box((0,fy,Zf+13),(152,18,1.4),fs)
for i in range(33): x=-72+i*4.5; box((x,fy-8.1,Zf+5.5),(2.2,.3,7.5),dk)
for z,w in ((22,11),(38,10.4),(52,9.6)): box((0,fy,Zf+z),(w,w,16),fb,bevel=.2); box((0,fy,Zf+z+8),(w+1.6,w+1.6,1.),fs,bevel=.1)
g_=things()
ball((0,fy-5.4,Zf+52),(3.5,.3,3.5),tone('#fff4dd')); rod((0,fy-5.9,Zf+52),(0,fy-5.9,Zf+54.8),.22,dk); rod((0,fy-5.9,Zf+52),(1.8,fy-5.9,Zf+52.6),.22,dk)
for z,w in ((64,7.),(71,5.2),(77,3.6)): box((0,fy,Zf+z),(w,w,6.4),fb,bevel=.15); box((0,fy,Zf+z+3.3),(w+1,w+1,.7),fs,bevel=.1)
rod((0,fy,Zf+80),(0,fy,Zf+96),.35,dk,.1)
# the bay, the hills on the other side, the Bay Bridge
mesh('bay',[(-1600,322,Zf-1),(1600,322,Zf-1),(1600,2600,Zf-1),(-1600,2600,Zf-1)],[(0,1,2,3)],tone('#c9a0a6'))
def ridge(y,c,f,e):
    X=np.linspace(-2600,2600,260); Zz=f(X); v=[(x,y,Zf-6) for x in X]+[(x,y,Zf+z) for x,z in zip(X,Zz)]; n=len(X); mesh('ridge',v,[(i,i+1,n+i+1,n+i) for i in range(n-1)],mat('r'+c,c,1,e))
ridge(2500,'#cf9a9c',lambda x: 120+50*np.sin(x/310+1)+22*np.sin(x/97)+30*np.sin(x/700),.42); ridge(1500,'#b98792',lambda x: 6+70*np.exp(-((x-300)/190)**2)+16*np.exp(-((x-120)/60)**2),.36)
br=tone('#8d6572'); D=Zf+52
A=np.array([900,560.]); B=np.array([250,1450.]); at=lambda t: A+(B-A)*t
for t in (.16,.42,.68,.94):
    p=at(t); [box((p[0]+q*5,p[1],Zf+72),(3.2,3.2,144),br,bevel=.1) for q in (-1,1)]; [box((p[0],p[1],Zf+z),(12,2.4,3),br,bevel=.1) for z in (60,90,118,142)]
rod((*at(-.1),D),(*at(1.05),D),2.6,br)
for t0,t1 in ((-.1,.16),(.16,.42),(.42,.68),(.68,.94)):
    P_=[(*at(t0+(t1-t0)*q),D+6+(86 if True else 0)*(2*q-1)**2) for q in np.linspace(0,1,15)]; tube(P_,1.0,br)
    for q,p in zip(np.linspace(0,1,15),P_): rod(p,(p[0],p[1],D),.35,br)
view=things()
# --- the room: the inside of the round corner, three tall windows
wall=paint('#8f6484',vary=.05,scale=1.1); trimm=paint('#d8b0a8'); wood=paint('#8a5358',.55,vary=.16,scale=4); sill=paint('#d9ab9f'); RR=3.3; CY=.2
arcs=[(-math.pi*.985,-math.pi*.80),(-math.pi*.20,-math.pi*.015)]
Hh,W1=(3.6,3.04) if shape=='wide' else (4.9,4.3); W0=.78
def arc(a,b,r0,r1,z0,z1,m,n=14):
    v=[];f=[]
    for i,t in enumerate(np.linspace(a,b,n)):
        for r in (r0,r1):
            for z in (z0,z1): v.append((r*math.cos(t),CY+r*math.sin(t),z))
    for i in range(n-1): k=i*4; f+=[(k,k+4,k+5,k+1),(k+2,k+3,k+7,k+6),(k+1,k+5,k+7,k+3),(k,k+2,k+6,k+4)]
    f+=[(0,1,3,2),((n-1)*4,(n-1)*4+2,(n-1)*4+3,(n-1)*4+1)]; return mesh('arc',v,f,m)
edges=[math.pi*q for q in (.955,.715,.665,.335,.285,.045)]          # three openings, the middle one widest
spans=[(math.pi*1.12,edges[0]),(edges[1],edges[2]),(edges[3],edges[4]),(edges[5],-math.pi*.12)]
for a,b in spans: arc(a,b,RR,RR+.34,0,Hh,wall); 
arc(math.pi*1.12,-math.pi*.12,RR,RR+.34,0,W0,wall,60); arc(math.pi*1.12,-math.pi*.12,RR,RR+.34,W1,Hh,wall,60)
arc(math.pi*1.12,-math.pi*.12,RR-.16,RR+.3,W0-.05,W0,sill,60); arc(math.pi*1.12,-math.pi*.12,RR-.1,RR,Hh-.34,Hh-.2,trimm,60); arc(math.pi*1.12,-math.pi*.12,RR-.03,RR,W0-.62,W0-.12,paint('#7d5676'),60)
for a,b in ((edges[0],edges[1]),(edges[2],edges[3]),(edges[4],edges[5])):
    arc(a,b,RR-.04,RR+.05,W1,W1+.1,trimm); arc(a,b,RR+.08,RR+.14,W0+(W1-W0)*.68,W0+(W1-W0)*.68+.05,trimm); arc(a,b,RR+.06,RR+.16,W0,W0+.07,trimm); arc(a,b,RR+.06,RR+.16,W1-.07,W1,trimm)
    k=3 if abs(a-b)>.9 else 2
    for i in range(k+1): t=a+(b-a)*i/k; x,y=(RR+.1)*math.cos(t),CY+(RR+.1)*math.sin(t); rod((x,y,W0),(x,y,W1),.036 if 0<i<k else .055,trimm)
box((0,-2,-.05),(9,12,.1),paint('#6d4560',vary=.12,scale=1.5)); box((0,-1.5,Hh+.05),(9,11,.1),paint('#a87a95'))
def bk(x,y,z,n,turn):
    with group((x,y,z),turn):
        q=0
        for _ in range(n): w=R.uniform(.03,.06); h=R.uniform(.19,.3); box((q+w/2,0,h/2),(w,.17,h),paint(str(R.choice(['#c8574a','#e6b04f','#5f8f86','#efe0c4','#7b5877']))),bevel=.004); q+=w+.003
def ps(t,r=RR-.02): return r*math.cos(t),CY+r*math.sin(t)
for t,n,L,c in ((.69,30,.62,'#5f8f86'),(.31,26,.5,'#efe0c4'),(.93,26,.6,'#d9785a'),(.09,30,.66,'#e6b04f')): x,y=ps(math.pi*t); leaves(x,y,W0,n,L,c,.085)
x,y=ps(math.pi*.79); bk(x,y,W0,5,.7); x,y=ps(math.pi*.16); bk(x,y,W0,4,-.9)
# a paper globe lamp
gz=2.95 if shape=='wide' else 4.0; gx=0. if shape=='wide' else 0.; rod((gx,.7,gz),(gx,.7,Hh),.008,paint('#5a464e')); ball((gx,.7,gz),(.21,.21,.19),mat('globe','#fff0d2',1,.75))
room=things()-view
# --- the table in front of them
TZ=.76; TY0,TY1=(-3.4,-.85); TW=4.4 if shape=='wide' else 2.5
box((0,(TY0+TY1)/2,TZ-.035),(TW,TY1-TY0,.07),wood,bevel=.02)
def laptop(x,y,t):
    with group((x,y,TZ),t): m=paint('#d9cfcb',.4); box((0,0,.012),(.36,.25,.018),m,bevel=.006); box((0,.155,.125),(.36,.012,.235),m,(-.28,0,0),.006); ball((0,.172,.13),(.018,.004,.018),paint('#8b7a80'))
def mug(x,y,c): rod((x,y,TZ),(x,y,TZ+.1),.042,paint(c)); tube([(x+.04,y,TZ+.08),(x+.078,y,TZ+.05),(x+.04,y,TZ+.02)],.008,paint(c)); rod((x,y,TZ+.092),(x,y,TZ+.101),.036,paint('#5a3a34'))
k=1. if shape=='wide' else .55
mug(-.3*k,-1.16,'#c8574a'); mug(.36*k,-1.12,'#5f8f86')
for i in range(5): box((.08*k+R.uniform(-.06,.06),-1.42+R.uniform(-.05,.05),TZ+.003+i*.003),(.21,.29,.002),paint('#fff3dc'),(0,0,R.uniform(-.5,.5)),.0005)
for q,c in ((0,'#c8574a'),(1,'#5f8f86'),(2,'#e6b04f')): rod((.2*k+q*.05,-1.55,TZ+.022),(.34*k+q*.05,-1.38,TZ+.022),.007,paint(c))
table=things()-view-room
mesh('sky',[(-4000,3000,-300),(4000,3000,-300),(4000,3000,2600),(-4000,3000,2600)],[(0,1,2,3)],glow(((0,'#fbdcae'),(.3,'#f8c9a2'),(.55,'#ecaaa4'),(.8,'#c795b0'),(1,'#a58ab2')),-60,1250)); skyset=things()-view-room-table; view|=skyset if part=='all' else set()
# morning sun through the glass, a soft warm room
light('SUN',(9,16,8.5),(0,0,0),6.5,'#ffc98c',.02); light('AREA',(0,3.4,2.),(0,-1,1),150,'#ffc79c',3.4); light('AREA',(0,-5,2.8),(0,0,1.2),75,'#c79bd0',4); air('#c79ab8',.75)
if shape=='wide': c=camera((0,-4.15,1.52),(0,0,1.52),27,(0,.035))
else: c=camera((0,-4.6,1.52),(0,0,1.52),44,(0,.25))
print('table back',spot((0,TY1,TZ)),'front',spot((0,TY0,TZ)),'left',spot((-TW/2,TY1,TZ)))
show={'view':view,'room':room,'table':table,'all':things()}[part]
for o in things():
    if o not in show and o.type=='MESH': o.visible_camera=False
    if o not in show and o.type=='CURVE': o.visible_camera=False
s.camera.data.clip_end=9000
shoot(out,part!='all')
