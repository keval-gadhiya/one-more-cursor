"""The launch: the Golden Gate on a clear morning, seen from the headland. usage: bay.py out wide|tall scale samples main|near|all"""
import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cast import *
out,shape,part,s=setup(); wide=shape=='wide'
HZ=('#d6e3de',90,620); T=lambda c,**k: paint(c,haze=HZ,**k)
O,Od=T('#d8623f',vary=.03,scale=.3),T('#b84c36'); A,B=np.array([-26.,34.]),np.array([64.,122.]); u=(B-A)/np.linalg.norm(B-A); n=np.array([-u[1],u[0]]); L=np.linalg.norm(B-A)
at=lambda d,q,z: (*(A+u*d+n*q),z); rot=(0,0,math.atan2(u[1],u[0])); DZ=7.2; TZ=23.4
fr=(tuple(A),tuple(u),tuple(n)); M,D=Bricks(O),Bricks(Od)
# towers: stepped legs, ribbed portal struts, bracing under the deck
for d in (0,L):
    for q in (-1.42,1.42):
        for z0,z1,w,k in ((-1,DZ,1.5,1.0),(DZ,12.2,1.32,.9),(12.2,16.4,1.14,.8),(16.4,20,.98,.7),(20,TZ,.84,.6)):
            M.add(fr,d,q,(z0+z1)/2,w,k,z1-z0); D.add(fr,d,q,(z0+z1)/2,w*.5,k+.1,z1-z0-.3)
        M.add(fr,d,q,TZ+.12,.95,.75,.25)
    for z,h in ((11.6,1.5),(15.8,1.3),(19.5,1.15),(22.7,1.0)):
        M.add(fr,d,0,z,.6,2.2,h)
        for q in np.linspace(-.85,.85,7): D.add(fr,d,q,z,.72,.12,h*.8)
        for q in (-.95,.95): M.add(fr,d,q,z-h*.62,.5,.32,.5)
    for z0,z1 in ((0,3.4),(3.4,6.6)): rod(at(d,-1.2,z0),at(d,1.2,z1),.13,Od); rod(at(d,1.2,z0),at(d,-1.2,z1),.13,Od)
    M.add(fr,d,0,3.4,.5,2.2,.4); box(at(d,0,.1),(4.2,6.4,1.4),T('#cdbfae'),rot,.3)
# deck and its truss
SA,SB=-46,L+34; M.add(fr,(SA+SB)/2,0,DZ,SB-SA,2.6,.22); D.add(fr,(SA+SB)/2,0,DZ-.75,SB-SA,2.2,.12)
for q in (-1.25,1.25):
    for i,d in enumerate(np.arange(SA,SB,1.5)):
        M.add(fr,d,q,DZ-.38,.09,.09,.75); a=at(d,q,DZ-.7*(i%2)); b=at(d+1.5,q,DZ-.7*((i+1)%2)); rod(a,b,.045,O)
        if i%2: M.add(fr,d,q,DZ+.24,.05,.05,.3)
    M.add(fr,(SA+SB)/2,q,DZ+.36,SB-SA,.05,.05)
# cables and hangers
z_=lambda d: DZ+.9+(TZ-DZ-.9)*((d-L/2)/(L/2))**2 if 0<=d<=L else (TZ+(d/34)*(TZ-DZ-.2) if d<0 else TZ-((d-L)/34)*(TZ-DZ-.2))
for q in (-1.42,1.42):
    P=[at(d,q,max(DZ,z_(d))) for d in np.linspace(-34,L+34,190)]
    for a,b in zip(P,P[1:]): rod(a,b,.14,O)
    for d in np.arange(-32,L+32,1.55):
        if min(abs(d),abs(d-L))>.9: rod(at(d,q,DZ),at(d,q,max(DZ,z_(d))),.026,O)
M.lay(); D.lay()
# cars, a bus
for i in range(46): c=str(R.choice(['#f3e6cf','#5f7d8c','#d9a24c','#a34a3e','#8a9a8c','#3f4a5e'])); d=R.uniform(SA,L*.9); box(at(d,R.choice((-.6,.6)),DZ+.24),(.46,.2,.15),T(c),rot,.04)
# water, two ferries, sails
w=paint('#4d93a6',.32,haze=('#d3e3df',60,520),vary=.13,scale=.09); wm=mesh('sea',[(-900,-60,0),(900,-60,0),(900,900,0),(-900,900,0)],[(0,1,2,3)],w)
nt=w.node_tree; bp=[q for q in nt.nodes if q.type=='BSDF_PRINCIPLED'][0]; no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=.55; no.inputs['Detail'].default_value=5; tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.45,1.6,1); bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.5; bu.inputs['Distance'].default_value=.6; nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],no.inputs['Vector']); nt.links.new(no.outputs[0],bu.inputs['Height']); nt.links.new(bu.outputs[0],bp.inputs['Normal']); bp.inputs['Specular IOR Level'].default_value=.5
def boat(x,y,k):
    with group((x,y,0),.5,k): box((0,0,.3),(3.4,.9,.6),T('#f4ead8'),bevel=.2); box((-.2,0,.85),(2.2,.7,.5),T('#fbf3e2'),bevel=.08); box((-.2,-.36,.86),(2.,.02,.2),T('#4d6a7c')); rod((-.8,0,1.1),(-.8,0,1.7),.12,T('#c4574a')); [mesh('wake',[(-1.7,0,.02),(-9,q*1.6,.02),(-9,q*.9,.02)],[(0,1,2)],T('#e6f0ea')) for q in (-1,1)]
def sail(x,y,k,c='#fff6e4'):
    with group((x,y,0),R.uniform(-.3,.3),k): box((0,0,.1),(1.3,.35,.2),T('#8d4a3c'),bevel=.08); mesh('s',[(0,0,.25),(0,0,2.4),(-.9,.05,.3)],[(0,1,2)],T(c)); mesh('s',[(.08,0,2.),(.08,0,.3),(.75,-.05,.3)],[(0,1,2)],T('#f3dcc0'))
boat(6,50,.75); boat(52,150,.8)
for x,y,k in ((-4,62,.8),(12,86,.9),(22,64,.8),(30,120,1),(-10,100,1),(2,130,1),(38,92,.9),(16,150,1.1)): sail(x,y,k,str(R.choice(['#fff6e4','#fff6e4','#f6c9a6'])))
# far shore: hills and the city
def hills(y,x0,x1,h,c,seed,rough_=.05):
    r=np.random.default_rng(seed); X=np.linspace(x0,x1,220); ph=r.uniform(0,6,6); t=(X-x0)/(x1-x0); Z=h*(.55+.45*sum(np.sin(t*(3+i*5)*2+ph[i])/(1.3+i*1.1) for i in range(5)))*np.clip(np.minimum(t,1-t)*9,0,1); Z=np.maximum(Z,.2); v=[];f=[]
    for j,(dy,q) in enumerate(((0,0),(6,.55),(16,.9),(34,1),(60,.9))): v+=[(x,y+dy,z*q) for x,z in zip(X,Z)]
    N=len(X); f=[(j*N+i,j*N+i+1,(j+1)*N+i+1,(j+1)*N+i) for j in range(4) for i in range(N-1)]; mesh('hill',v,f,T(c,vary=.1,scale=.12),True); return X,Z
hills(420,-420,460,26,'#8fa7a0',3); hills(330,-60,420,13,'#94a583',8); X,Z=hills(230,20,300,11,'#8c9f72',5)
C=[Bricks(T(c)) for c in ('#f3e2cb','#e6c9b2','#d9b3a0','#cfd5cf','#f7edda')]
for _ in range(1500):
    x=R.uniform(48,250); y=R.uniform(212,262); g=np.interp(x,X,Z)*(.3+.6*min(1,max(0,(y-226)/22))); dn=math.exp(-((x-150)/26)**2); C[R.integers(5)].add(((0,0),(1,0),(0,1)),x,y,g+.6,R.uniform(1,2.3),R.uniform(1,2),R.uniform(1,2.4)+dn*R.uniform(0,13)*(R.random()<.3))
for q in C: q.lay()
mesh('pyr',[(158,226,2),(163,226,2),(163,231,2),(158,231,2),(160.5,228.5,25)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],T('#f8f0e0'))
# the south end lands on a green shore
mesh('shore',[(72,128,0),(120,112,0),(170,190,0),(80,200,0),(88,140,6.8),(120,135,6.9),(150,180,8),(95,185,7)],[(0,1,5,4),(1,2,6,5),(4,5,6,7),(0,4,7,3)],T('#86986a',vary=.12,scale=.2))
main=things()
# --- the headland in front: grass, poppies, a path with a fence
nh=lambda x,y: (7.2 if wide else 4.6)-.012*(x+3)**2-.2*max(0,y+30)-.0+.35*math.sin(x*.5+y*.3)+.2*math.sin(x*1.3)
GX,GY=np.linspace(-34,30,110),np.linspace(-46,-14,60); mesh('head',[(x,y,nh(x,y)) for y in GY for x in GX],[(j*110+i,j*110+i+1,(j+1)*110+i+1,(j+1)*110+i) for j in range(59) for i in range(109)],paint('#8a9a5c',vary=.18,scale=.7),True)
for ci,c in enumerate(('#7f9455','#a3a862','#c2b36c')):
    v=[];
    for _ in range(26000):
        x,y=R.uniform(-22,20),R.uniform(-44,-18); z=nh(x,y); h=R.uniform(.1,.34); a=R.uniform(-.16,.16); v+=[(x-.012,y,z),(x+.012,y,z),(x+a,y+.05,z+h)]
    mesh('grass',v,np.arange(len(v)).reshape(-1,3),paint(c))
for c,m in (('#ef8a3c',520),('#f6c04e',260),('#b98ac0',240)):
    for _ in range(m//3):
        x0,y0=R.uniform(-16,15),R.uniform(-42,-24)
        for _ in range(3): x,y=x0+R.normal(0,.5),y0+R.normal(0,.5); z=nh(x,y)+R.uniform(.24,.42); bpy.ops.mesh.primitive_cone_add(vertices=7,radius1=.012,radius2=R.uniform(.05,.085),depth=.08,location=(x,y,z),rotation=(R.uniform(-.4,.6),R.uniform(-.4,.4),0)); take(paint(c))
near=things()-main
light('SUN',(-8,-6,7),(0,4,0),4.3,'#ffe9c4',.02); air('#a9cbd8',.85)
if wide: camera((-9,-52,15.5),(6,60,8.2),33)
else: camera((-9,-52,15.),(-3,60,8.8),50)
print('deck',spot(at(0,0,DZ)),'top',spot(at(0,0,TZ)),'far',spot(at(L,0,TZ)),flush=True)
for o in things():
    if part=='main' and o in near or part=='near' and o not in near: o.visible_camera=False
if part=='main':
    for o in near: o.hide_render=True
shoot(out,True)
