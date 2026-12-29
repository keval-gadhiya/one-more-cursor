"""College Hill, Providence: University Hall (1770) at Brown, seen through the Van Wickle Gates. Modelled from published facts and by eye; no photo is used.
usage: campus.py out wide|tall scale samples main|gates|all"""
import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cast import *
out,shape,part,s=setup(); wide=shape=='wide'
AIR=('#f3bd97',70,420)
def tone(c,**k): return mat('t'+c,c,.9,haze=AIR,**k)
def pane(n,c,e): return mat(n,c,.3,e,haze=AIR)
brick=tone('#a9604f',vary=.09,scale=.6); brickd=tone('#8d4d45',vary=.08,scale=.6); stone=tone('#ecd7bd'); white=tone('#f7e8d2'); slate=tone('#7c6470',vary=.06,scale=.5); dark=tone('#4a3a44'); green=tone('#4e6458')
class Kit:
    def __init__(q): q.b={k:Bricks(m) for k,m in dict(brick=brick,brickd=brickd,stone=stone,white=white,slate=slate,dark=dark,green=green,lit=pane('l','#ffc477',1.0),off=pane('o','#8a7f90',.1),dim=pane('d','#e0a273',.5)).items()}
    def __getattr__(q,k): return q.b[k]
    def lay(q): [x.lay() for x in q.b.values()]
K=Kit(); UP=lambda ox,oy: ((ox,oy),(1,0),(0,-1))          # a wall that faces us
def sash(fr,x,z,w,h,p=.5,arch=None):
    r=R.random(); g=K.lit if r<p else K.dim if r<p+.15 else K.off; g.add(fr,x,.0,z,w,.1,h); K.white.add(fr,x,.08,z,.05,.05,h); K.white.add(fr,x,.09,z,w,.06,.09)
    for q in (-.25,.25): K.white.add(fr,x,.07,z+q*h,w,.04,.045)
    for q in (-1,1): K.white.add(fr,x+q*w*.25,.07,z,.04,.04,h); K.white.add(fr,x+q*(w/2+.05),.08,z,.13,.12,h+.1)
    K.stone.add(fr,x,.1,z+h/2+.17,w+.5,.14,.3); K.stone.add(fr,x,.14,z-h/2-.1,w+.4,.26,.16)
# --- University Hall
FLO=3.5; Z0=1.0; TOP=Z0+4*FLO
def face(ox,oy,n,bw,door=None):
    fr=UP(ox,oy); ln=n*bw; K.brick.add(fr,ln/2,-.6,TOP/2,ln,1.1,TOP); K.stone.add(fr,ln/2,.1,.45,ln,.25,.9)
    for i in range(n):
        for f in range(4):
            if f==0 and i==door:
                K.green.add(fr,(i+.5)*bw,.06,Z0+1.25,1.35,.14,2.6); K.white.add(fr,(i+.5)*bw,.12,Z0+2.75,1.9,.3,.35); K.lit.add(fr,(i+.5)*bw,.1,Z0+2.4,1.1,.1,.35)
                for q in (-1,1): K.white.add(fr,(i+.5)*bw+q*.85,.12,Z0+1.3,.24,.25,2.7)
                for q in range(4): K.stone.add(fr,(i+.5)*bw,.5+q*.35,Z0-.12-q*.24,2.6,1.+q*.0+.4,.24)
            else: sash(fr,(i+.5)*bw,Z0+f*FLO+1.95,1.18,2.0 if f<3 else 1.75,.42)
    for f in (1,2,3): K.stone.add(fr,ln/2,.06,Z0+f*FLO+.28,ln,.14,.2)
    K.white.add(fr,ln/2,.35,TOP+.1,ln+.6,.95,.45); K.white.add(fr,ln/2,.15,TOP-.25,ln,.5,.3)
    for i in range(int(ln/.62)): K.white.add(fr,(i+.5)*.62,.4,TOP-.12,.24,.5,.2)
B=2.95; W=6*B; C=3*3.5
face(-C/2-W,0,6,B,4); face(C/2,0,6,B,1); face(-C/2,-2.6,3,3.5,1)
for q in (-1,1): K.brickd.add(((q*C/2,-2.6),(0,1),(q,0)),1.3,-.2,TOP/2,2.6,.5,TOP); K.brickd.add(((q*(C/2+W),0),(0,1),(q,0)),6.5,-.3,TOP/2,13,.6,TOP)
def hip(x0,x1,y0,y1,z,h,m,cut=.62):
    w=(y1-y0)/2; mesh('hip',[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),(x0+w*cut,y0+w*cut,z+h),(x1-w*cut,y0+w*cut,z+h),(x1-w*cut,y1-w*cut,z+h),(x0+w*cut,y1-w*cut,z+h)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],m)
X=C/2+W; hip(-X-.5,X+.5,-.6,13.4,TOP+.3,2.9,slate)
mesh('ped',[(-C/2-.6,-3.2,TOP+.35),(C/2+.6,-3.2,TOP+.35),(0,-3.2,TOP+3.5),(-C/2-.6,7,TOP+.35),(C/2+.6,7,TOP+.35),(0,7,TOP+3.5)],[(0,2,5,3),(1,4,5,2)],slate); mesh('pedf',[(-C/2,-2.9,TOP+.3),(C/2,-2.9,TOP+.3),(0,-2.9,TOP+3.2)],[(0,1,2)],brick)
for q in (-1,1): a=(q*(C/2+.7),-3.1,TOP+.42); b=(0,-3.1,TOP+3.55); rod(a,b,.24,white); 
bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.85,depth=.2,location=(0,-2.95,TOP+1.35),rotation=(math.pi/2,0,0)); take(white); bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.66,depth=.24,location=(0,-2.98,TOP+1.35),rotation=(math.pi/2,0,0)); take(pane('rl','#ffc477',1.1))
fr=UP(-X+3,2.2); 
for i in range(int((2*X-6)/.5)): K.white.add(fr,i*.5,0,TOP+3.75,.1,.1,.8)
K.white.add(fr,X-3,0,TOP+4.2,2*X-6,.22,.14); K.white.add(fr,X-3,0,TOP+3.3,2*X-6,.22,.14)
for x in (-X+4.5,-9.2,9.2,X-4.5): K.brickd.add(UP(x,6),0,0,TOP+4,1.7,1.1,5.4); K.stone.add(UP(x,6),0,0,TOP+6.8,2.,1.4,.3)
# the cupola
cx,cyy=0,6.; z=TOP+3.2
box((0,cyy,z+1.1),(4.2,4.2,2.2),white,bevel=.03); box((0,cyy,z+2.3),(4.7,4.7,.3),white,bevel=.03)
bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=1.35,depth=3.2,location=(0,cyy,z+4),rotation=(0,0,math.pi/8)); take(pane('cl','#ffcf8a',.9))
for i in range(8): t=math.pi/8+i*math.pi/4; rod((1.5*math.cos(t),cyy+1.5*math.sin(t),z+2.4),(1.5*math.cos(t),cyy+1.5*math.sin(t),z+5.6),.2,white)
bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=1.95,depth=.35,location=(0,cyy,z+5.75),rotation=(0,0,math.pi/8)); take(white); ball((0,cyy,z+5.9),(1.55,1.55,1.5),tone('#8fa196',vary=.05)); rod((0,cyy,z+7.2),(0,cyy,z+10.),.09,dark,.04); ball((0,cyy,z+8.1),.2,tone('#eebb62')); mesh('vane',[(-1.,cyy,z+9.5),(.75,cyy,z+9.42),(.75,cyy,z+9.2),(1.25,cyy,z+9.55),(.75,cyy,z+9.9),(.75,cyy,z+9.68),(-1.,cyy,z+9.6),(-1.35,cyy,z+9.95),(-1.35,cyy,z+9.15)],[(0,1,2,3,4,5,6,7,8)],dark)
# --- its neighbours: a stone temple (Manning Hall) and a brick house on each side
tx=-X-15; ty=5
box((tx,ty+8,5.4),(12.5,17,9.),tone('#cdb39f',vary=.05,scale=.4)); box((tx,ty-.8,.8),(14.5,3.6,1.6),stone); box((tx,ty-.6,10.3),(13.6,2.8,1.5),stone)
for q in (-1.5,-.5,.5,1.5): rod((tx+q*3.6,ty-1.3,1.6),(tx+q*3.6,ty-1.3,9.6),.68,tone('#ead3bb'),.54)
mesh('tym',[(tx-7,ty-2.1,11),(tx+7,ty-2.1,11),(tx,ty-2.1,13.8),(tx-7,ty+17,11),(tx+7,ty+17,11),(tx,ty+17,13.8)],[(0,1,2),(0,2,5,3),(1,4,5,2)],stone); K.lit.add(UP(tx,ty-.6),0,.1,4.2,2.2,.1,5)
def house(x,y,n,fl,bw,m):
    fr=UP(x,y); ln=n*bw; h=fl*3.6+1; m.add(fr,ln/2,-5,h/2,ln,10,h); K.stone.add(fr,ln/2,.2,h,ln+.6,.8,.4)
    for i in range(n):
        for f in range(fl): sash(fr,(i+.5)*bw,1+f*3.6+1.9,1.2,2.1,.35)
    hip(x-.4,x+ln+.4,y-.4,y+10.4,h+.2,3.2,slate)
    for q in (.22,.78): K.brickd.add(UP(x+ln*q,y+5),0,0,h+3.4,1.5,1.2,4)
house(-X-48,8,8,4,3.,K.brickd); house(X+8.5,4,5,4,3.2,K.brickd); house(X+31,8,8,4,3.,K.brick)
K.lay(); hall=things()
# --- the green, its paths, leaves on the grass
grass=tone('#a08a52',vary=.14,scale=.12); path=tone('#d9b195',vary=.05,scale=.4); mesh('g',[(-260,-140,0),(260,-140,0),(260,260,0),(-260,260,0)],[(0,1,2,3)],grass)
def way(a,b,w):
    a,b=np.array(a,float),np.array(b,float); d=(b-a)/np.linalg.norm(b-a); n=np.array([-d[1],d[0]])*w/2; mesh('w',[(*(a-n),.03),(*(a+n),.03),(*(b+n),.03),(*(b-n),.03)],[(0,1,2,3)],path)
way((0,-140),(0,-2.6),4.6); way((-90,-4.6),(90,-4.6),3.4); way((0,-46),(-46,-5),2.8); way((0,-46),(46,-5),2.8)
for ci,c in enumerate(('#d98c4a','#c96f45','#e8b25a')):
    m=8200; p=np.stack([R.normal(0,26,m),R.uniform(-97,-6,m),R.uniform(.05,.09,m)],1); t=R.uniform(0,6.28,m); u=np.stack([np.cos(t),np.sin(t),R.uniform(-.3,.3,m)],1)*.13; w=np.stack([-np.sin(t),np.cos(t),R.uniform(-.2,.4,m)],1)*.1
    mesh('fall',np.stack([p-u,p+w,p+u,p-w],1).reshape(-1,3),np.arange(m*4).reshape(-1,4),tone(c))
GOLD=('#a5603f','#d4894a','#efb75c'); RUST=('#8f4a40','#c2653f','#e39a55')
for x,y,h,c in ((-24,-13,19,GOLD),(25,-15,18,RUST),(-41,-22,21,RUST),(43,-20,22,GOLD),(-58,-8,20,GOLD),(62,-6,19,RUST),(-19.5,-31,17,RUST),(20.5,-33,17.5,GOLD),(-75,14,24,RUST),(78,16,24,GOLD)): crown(x,y,0,h,c,26000,AIR)
def lamp(x,y,k=1.):
    rod((x,y,0),(x,y,3.4*k),.07*k,dark); ball((x,y,3.75*k),(.24*k,.24*k,.32*k),mat('gl','#ffdf9e',1,3.,haze=AIR)); rod((x,y,4.05*k),(x,y,4.35*k),.2*k,dark,.02)
for y in (-48,-34,-20): lamp(-3.4,y); lamp(3.4,y)
for x in (-22,-12,12,22): lamp(x,-7.2)
# two friends, far up the path, seen from behind
someone((-.55,-31,0),0,1.12,shirt='#3a3340',legs='#4a5568',skin='#e2a583',hair='#2d211e',style='curly',step=.13); someone((.5,-30.7,0),0,1.2,shirt='#4f6690',legs='#5a4a48',skin='#f0c3a0',hair='#c98d50',style='short',step=-.13)
for x,y in ((-26,-7),(-21.4,-6.4),(17,-6),(31,-5.4),(9.5,-24),(-13,-19)): tiny(x,y,0,R.uniform(0,6.28),1.1)
main=things()
# --- the gates: brick piers with stone, iron leaves standing open
GY=-58; iron=tone('#3b3038'); G=Bricks(brick); T=Bricks(tone('#ecd7bd')); I=Bricks(iron); fr=UP(0,GY)
for x,w,h in ((-4.3,1.7,6.2),(4.3,1.7,6.2),(-8.6,1.25,4.5),(8.6,1.25,4.5)):
    G.add(fr,x,0,h/2,w,w,h); T.add(fr,x,0,.35,w+.3,w+.3,.7); T.add(fr,x,0,h,w+.45,w+.45,.3); T.add(fr,x,0,h+.25,w+.1,w+.1,.25); T.add(fr,x,0,h*.72,w+.08,w+.08,.2); T.add(fr,x,w/2,h*.45,w*.62,.12,h*.24)
    ball((x,GY,h+.85*w/1.7+.1),.52*w/1.7,tone('#ecd7bd'))
for i in range(1,60):                                                       # the fence on both sides
    for q in (-1,1): x=q*(9.3+i*.22); I.add(fr,x,0,1.6,.045,.045,3.1); 
for q in (-1,1):
    for z in (.4,2.8): I.add(fr,q*15.8,0,z,13,.07,.09)
    for i in range(14): I.add(fr,q*(5.35+i*.2),0,1.6+.35*math.sin(i/13*math.pi),.04,.04,3.1+.7*math.sin(i/13*math.pi))
    for z in (.4,2.7): I.add(fr,q*6.6,0,z,2.7,.07,.09)
    a=1.18; f2=((q*3.45,GY),(-q*math.cos(a),math.sin(a)),(q*math.sin(a),math.cos(a)))       # the open leaf
    for i in range(16): h=4.1+.9*(i/15); I.add(f2,.1+i*.2,0,h/2+.1,.045,.045,h)
    for z in (.35,1.5,3.6): I.add(f2,1.6,0,z,3.2,.08,.1)
    tube([(q*3.45,GY,5.2),(q*2.4,GY,6.35),(q*1.1,GY,6.95),(0,GY,7.1)],.075,iron); tube([(q*3.45,GY,5.8),(q*2.4,GY,6.95),(q*1.1,GY,7.55),(0,GY,7.7)],.06,iron)
    for t in np.linspace(.08,.95,9): x=q*3.45*(1-t); zz=5.2+1.9*math.sin(t*math.pi/2); rod((x,GY,zz),(x,GY,zz+.6),.035,iron)
    for x0,z0,r in ((2.9,6.55,.34),(1.6,7.55,.3)): tube([(q*x0+r*math.cos(t)*(1-t/9),GY,z0+r*math.sin(t)*(1-t/9)) for t in np.linspace(0,7,14)],.035,iron)
ball((0,GY,7.95),(.24,.1,.27),tone('#e2b062')); rod((0,GY,8.2),(0,GY,8.75),.04,iron,.01)
for q in (G,T,I): q.lay()
gy=things()
crown(-15.5 if wide else -12,GY+1.5,0,15 if wide else 19,GOLD,40000,AIR); crown(15.5 if wide else 12,GY+2.5,0,14 if wide else 18,RUST,40000,AIR)
gates=things()-main
for o in things()-gy: pass
light('SUN',(-60,-46,24),(0,0,8),3.1,'#ffbd84',.03); light('SUN',(60,-60,60),(0,0,8),.7,'#b9a4d2',.6); air('#dba7a8',.72)
if wide: camera((0,-72,2.6),(0,0,2.6),27.5,(0,.135))
else: camera((0,-100,2.8),(0,0,2.8),80,(0,.5))
print('window',spot((0,-2.6,Z0+2*FLO+1.95)),'base',spot((0,-2.6,0)),'gate',spot((4.3,GY,6.2)),'top',spot((0,6,TOP+13)))
if part=='all': mesh('sky',[(-900,900,-50),(900,900,-50),(900,900,700),(-900,900,700)],[(0,1,2,3)],glow(((0,'#fbdcae'),(.4,'#f3b79f'),(1,'#a58ab2')),0,500))
for o in things():
    if part=='main' and o in gates or part=='gates' and o not in gates: o.visible_camera=False
shoot(out,part!='all')
