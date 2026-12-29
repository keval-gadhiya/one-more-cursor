"""The founders' room: a leather sofa, a wall of big drawn shapes, evening sun through a window. The people are painted separately; hidden stand-ins cast their shadows.
usage: sofa.py out wide|tall scale samples room|table|all"""
import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cast import *
out,shape,part,s=setup(); wide=shape=='wide'
WY=.95
def cushion(c,size,m,r=.07,puff=.0,rot=(0,0,0)):
    o=box(c,size,m,rot,r); o.modifiers['b'].segments=6; o.data.shade_smooth(); return o
wall=paint('#ecd3c6',vary=.03,scale=1.); box((0,WY+.1,1.6),(12,.2,4.4),wall); box((0,WY-.03,.09),(12,.05,.18),paint('#f6e3d0'))
floor=paint('#8d5a4c',.6,vary=.16,scale=2.2); box((0,-2,-.05),(12,6.2,.1),floor)
# --- the drawings: long pen strokes, handles, dashes; our own shapes
P1,P2,P3,P4=(paint(c) for c in ('#5a3350','#c98f92','#d98d74','#e0b479'))
def band(pts,w,m,y=WY-.004):
    p=np.array(pts,float); d=np.gradient(p,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.stack([-d[:,1],d[:,0]],1); v=np.concatenate([p+n*w/2,p-n*w/2]); k=len(p); mesh('band',[(x,y,z) for x,z in v],[(i,i+1,k+i+1,k+i) for i in range(k-1)],m)
def bez(a,b,c,d,n=40): t=np.linspace(0,1,n)[:,None]; a,b,c,d=map(np.array,(a,b,c,d)); return (1-t)**3*a+3*t*(1-t)**2*b+3*t*t*(1-t)*c+t**3*d
def disc(x,z,r,m,y): bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=.004,location=(x,y,z),rotation=(math.pi/2,0,0)); take(m)
def dashes(cx,cz,r,a0,a1,n,w,m,y):
    for i in range(n):
        a=a0+(a1-a0)*(i+.5)/n; h=(a1-a0)/n*.38; band([(cx+r*math.cos(q),cz+r*math.sin(q)) for q in np.linspace(a-h,a+h,8)],w,m,y)
band(bez((-.35,2.6),(-.95,1.6),(.75,2.35),(.28,1.0)),.17,P2,WY-.004)
band(bez((-3.4,1.1),(-2.4,2.9),(-1.9,.4),(-.95,2.4)),.15,P1,WY-.005)
dashes(-1.28,1.18,.42,-.4,3.5,9,.13,P3,WY-.006); disc(-1.28,1.18,.17,P1,WY-.006)
band(bez((.95,2.6),(1.05,1.2),(2.1,2.5),(2.5,1.0)),.13,P1,WY-.005); disc(1.42,1.22,.2,P4,WY-.004); dashes(2.75,2.05,.5,1.2,4.9,9,.13,P3,WY-.006)
for a,b in (((-.05,1.86),(.62,2.12)),): band([a,b],.018,P1,WY-.008); [box((x,WY-.01,z),(.07,.01,.07),paint('#fff4e2'),bevel=.002) for x,z in (a,b)]; [box((x,WY-.006,z),(.1,.006,.1),P1,bevel=.002) for x,z in (a,b)]
# --- the sofa
L=paint('#9c5f4f',.42,vary=.09,scale=3); Ld=paint('#835046',.45,vary=.09,scale=3); lt=lambda: L
x0,x1=-1.2,.86; cushion(((x0+x1)/2,-.0,.225),(x1-x0+.5,.86,.2),Ld,.03)
n=3
for i in range(n):
    w=(x1-x0)/n; cx=x0+(i+.5)*w; cushion((cx,-.1,.43),(w-.012,.74,.2),L,.075); cushion((cx,.33,.7),(w-.012,.22,.5),L,.09,rot=(-.13,0,0))
    for k in (-1,1): tube([(cx+k*(w/2-.03),-.47,.35),(cx+k*(w/2-.05),-.475,.43),(cx+k*(w/2-.09),-.43,.52)],.005,Ld)
    tube([(cx-w/2+.06,-.455,.505),(cx,-.462,.512),(cx+w/2-.06,-.455,.505)],.0055,Ld)
for q in (x0-.13,x1+.13): cushion((q,-.03,.44),(.26,.9,.5),L,.1)
for q in (x0-.1,x1+.1):
    for y in (-.36,.34): rod((q,y,0),(q,y,.13),.022,paint('#4a3038'),.03)
def pillow(x,y,z,k,t,cs):
    with group((x,y,z),0): 
        v=[];N=14
        for sy in (-1,1):
            for j in range(N+1):
                for i in range(N+1): a,b=i/N*2-1,j/N*2-1; e=(1-a**4)*(1-b**4); v.append((a*.24*k*(1-.07*(1-b*b)),sy*.085*k*e**.6,b*.24*k*(1-.07*(1-a*a))))
        M=(N+1)**2; fs=[[],[],[]]
        for s_ in (0,1):
            for j in range(N):
                for i in range(N): q=s_*M+j*(N+1)+i; fs[(0 if i+j<N*.8 else 1 if i+j<N*1.25 else 2)].append((q,q+1,q+N+2,q+N+1))
        for f,c in zip(fs,cs): mesh('pillow',v,f,paint(c,vary=.05,scale=12),True)
    bpy.context.view_layer.update()
    e=[o for o in bpy.context.scene.collection.objects if o.type=='EMPTY'][-1]; e.rotation_euler=(-.25,t,.12)
pillow(-.98,.08,.74,1.,.5,('#8f3a35','#d99a55','#efd2a2')); pillow(-1.08,.2,.76,.9,-.1,('#efd9b8','#efd9b8','#e3b98d'))
# a rug, a plant, a lamp
rg=[paint(c,vary=.12,scale=8) for c in ('#7b4a55','#c98f74','#e3c29a','#5f4a5c')]; box((-.1,-1.25,.006),(3.6,2.0,.012),rg[0],bevel=.002)
Rg=[Bricks(m) for m in rg[1:]]
for i in range(60):
    for j in range(33):
        d=abs((i%12)-6)+abs((j%12)-6); 
        if d in (2,3,6): Rg[(0,1,2)[(2,3,6).index(d)]].add(((-1.87,-2.22),(1,0),(0,1)),i*.06+.03,j*.06+.03,.014,.056,.056,.004)
for b in Rg: b.lay()
leaves(1.62,.45,0,26,1.15,'#d9785a',.15); leaves(-2.0,.4,0,22,1.0,'#e6c69a',.15)
br=paint('#c98a4e',.4); rod((-1.72,.55,0),(-1.72,.55,.02),.15,br); rod((-1.72,.55,0),(-1.72,.55,1.52),.012,br); lo=loft([(-1.72,.55,z,r,r) for z,r in ((1.46,.21),(1.6,.18),(1.78,.13))],mat('shade','#ffd6a4',1,.62),28,0)
light('POINT',(-1.72,.45,1.5),(0,0,0),10,'#ffbe78',.12)
room=things()
# --- the low table in front
g=things(); tw=paint('#9a604c',.55,vary=.14,scale=3); ty,tz=(-1.32,.36) if wide else (-1.3,.3)
o=box((0,ty,tz),(2.05,.62,.05),tw,bevel=.02)
for q in (-1,1):
    for y in (-.22,.22): rod((q*.88,ty+y,0),(q*.92,ty+y*.9,tz),.02,tw,.028)
for i,(x,y,t) in enumerate(((-.42,.04,.2),(-.3,-.06,-.12),(.62,.05,.1))): box((x,ty+y,tz+.028+i*.002),(.3,.21,.003),paint(('#fbecd6','#f3d3bd','#fbecd6')[i]),(0,0,t),.0005)
for x,c in ((-.72,'#c4574a'),(.27,'#4f7c86')):
    rod((x,ty,tz+.025),(x,ty,tz+.115),.038,paint(c,.5),.043); tube([(x+.04,ty,tz+.1),(x+.078,ty,tz+.07),(x+.038,ty,tz+.045)],.007,paint(c,.5)); ball((x,ty,tz+.108),(.037,.037,.004),paint('#4a2f2a'))
rod((.5,ty-.08,tz+.034),(.68,ty-.02,tz+.034),.005,paint('#e6b04f')); rod((-.12,ty-.1,tz+.034),(-.3,ty-.14,tz+.034),.005,paint('#c4574a'))
table=things()-g; g=things()
# --- stand-ins for the two, only for their shadows
for x in (-.27,.42):
    b=paint('#c9a08a'); ball((x,.0,.93),(.22,.13,.3),b); ball((x,-.1,1.36),(.1,.11,.14),b)
    for k in (-1,1): tube([(x+k*.1,-.02,.62),(x+k*.2,-.5,.62),(x+k*.2,-.55,.05)],.075,b); tube([(x+k*.23,0,1.1),(x+k*.29,-.15,.8),(x+k*.06,-.36,.72)],.05,b)
stand=things()-g
# --- evening sun through a window with bars, soft light from the room
hx,hz,hw,hh=4.3,3.62,2.7,1.8; bl=paint('#ffffff')
for x,z,w,h in ((hx,hz+hh/2+3,16,6),(hx,hz-hh/2-3,16,6),(hx-hw/2-4,hz,8,hh),(hx+hw/2+4,hz,8,hh),(hx,hz,.09,hh),(hx,hz+.1,hw,.08)): box((x,-4.2,z),(w,.05,h),bl)
light('SUN',(4.2,-4.2,3.0),(.2,.6,1.15),2.5,'#ffc391',.014); light('AREA',(-1.2,-3.6,2.6),(0,0,.8),64,'#d3b0d0',2.6); light('AREA',(2.6,-2.6,2.2),(0,.2,.9),24,'#ffd6bc',1.4); air('#a988ac',.5)
if wide: camera((0,-3.6,1.15),(0,0,1.15),37.9,(0,-.078))
else: camera((.08,-3.6,1.15),(.08,0,1.15),48,(0,.11))
print('seat',spot((0,-.45,.52)),'back',spot((0,.3,.92)),'m',round(spot((1,-.1,1))[0]-spot((0,-.1,1))[0],4),'origin',spot((0,-.1,1)),flush=True)
show={'room':room,'table':table,'all':things()}[part]
for o in things():
    if (o not in show or o in stand) and o.type in ('MESH','CURVE'): o.visible_camera=False
shoot(out,part=='table')
