"""The desk where the idea starts: a pool of water inside a browser, its light on the wall. Two empty chairs, no people.
usage: desk.py out wide|tall scale samples room|chairs|all"""
import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cast import *
out,shape,part,s=setup(); wide=shape=='wide'
UPZ=0 if wide else 3.1; SC=(0,.55,1.36); WY=.98
wins=[(-2.0,1.28,1.25,1.75),(2.0,1.28,1.25,1.75)] if wide else [(0,2.42,1.7,1.35)]
plaster=paint('#96697c',vary=.05,scale=1.2); H=3.1 if wide else 4.5
# the wall, as pieces around its windows
def wallbox(x0,x1,z0,z1):
    if x1-x0>.01 and z1-z0>.01: box(((x0+x1)/2,WY+.1,(z0+z1)/2),(x1-x0,.2,z1-z0),plaster,bevel=.001)
x=-4.
for cx,z0,w,h in wins: wallbox(x,cx-w/2,0,H); wallbox(cx-w/2,cx+w/2,0,z0); wallbox(cx-w/2,cx+w/2,z0+h,H); x=cx+w/2
wallbox(x,4,0,H); box((0,-1.5,H+.05),(8,5.2,.1),paint('#7f5a70')); box((0,-1.5,-.05),(8,6,.1),paint('#64414f',vary=.1,scale=2)); box((0,WY-.03,H-.1),(8,.08,.18),paint('#b58d90'))
fr=paint('#d3a89c')
for cx,z0,w,h in wins:
    for q in (-1,1): box((cx+q*w/2,WY,z0+h/2),(.09,.2,h+.1),fr); 
    for z in (z0,z0+h): box((cx,WY,z),(w+.18,.2,.09),fr)
    box((cx,WY+.05,z0+h/2),(.045,.06,h),fr); box((cx,WY+.05,z0+h*.5),(w,.06,.045),fr); box((cx,WY-.08,z0-.06),(w+.34,.32,.06),fr)
# outside: the campus at night-fall
mesh('sky',[(-20,14,-3),(20,14,-3),(20,14,12),(-20,14,12)],[(0,1,2,3)],glow(((0,'#f6b98f'),(.42,'#e59b93'),(.7,'#b0809f'),(1,'#84709c')),.2+UPZ,6.5+UPZ)); dk=paint('#7a4f66',1,.25)
with group((0,0,UPZ)):
 pass
_was=things()
for x,w,h in ((-7,2.6,2.2),(-4.6,2.,2.9),(5.2,3.,2.5),(7.6,2,3.1),(0,5.4,2.7),(-2.6,1.2,1.9)): box((x,12,h/2),(w,.5,h),dk)
for x,w,h in ((-7,2.6,2.2),(-4.6,2.,2.9),(5.2,3.,2.5),(7.6,2,3.1),(0,5.4,2.7)):
    for i in range(int(w/.42)):
        for j in range(int((h+1.2)/.55)): box((x-w/2+.3+i*.42,11.7,h-.4-j*.55),(.17,.05,.27),paint('#ffc77c',1,1.3) if R.random()<.5 else paint('#94708a',1,.3),bevel=.001)
rod((0,12,2.7),(0,12,3.5),.32,dk); ball((0,12,3.5),(.34,.34,.34),dk); rod((0,12,3.8),(0,12,4.4),.03,dk)
crown(-5.6,9,0,4.2,('#8a4d53','#b56a55','#d99a62'),9000); crown(4,9.4,0,3.9,('#8a4d53','#b56a55','#d99a62'),9000)
for o in things()-_was: o.location.z+=UPZ
# --- the desk
Z=.76; wood=paint('#9a604c',.6,vary=.16,scale=3); box((0,.42,Z-.03),(4.4 if wide else 2.6,1.02,.06),wood,bevel=.015)
for q in (-1,1): box((q*(1.9 if wide else 1.12),.5,Z/2),(.07,.8,Z),wood)
MW,MH=(1.5,.88) if wide else (1.24,.9); cz=SC[2] if wide else 1.4; case=paint('#d9cbc4',.5)
box((0,SC[1]+.035,cz),(MW+.09,.05,MH+.09),case,bevel=.02); box((0,SC[1]+.12,cz-.38),(.18,.05,.5),case); box((0,SC[1]+.05,Z+.01),(.56,.3,.02),case,bevel=.008)
mesh('screen',[(-MW/2,SC[1]+.006,cz-MH/2),(MW/2,SC[1]+.006,cz-MH/2),(MW/2,SC[1]+.006,cz+MH/2),(-MW/2,SC[1]+.006,cz+MH/2)],[(0,1,2,3)],mat('scr','#8cc4b8',1,1.))
box((0,.12,Z+.012),(.62,.2,.02),paint('#efe2d6'),bevel=.008)
for r in range(4):
    for c in range(13): box((-.27+c*.045,.055+r*.043,Z+.026),(.036,.034,.012),paint('#cdb9b4'),bevel=.004)
ball((.45,.12,Z+.018),(.035,.055,.02),paint('#efe2d6'))
# papers with first ideas, pinned and lying about
def sheet(p,rot,k,draw):
    with group(p,0): 
        box((0,0,0),(.3*k,.003,.38*k),paint('#fbecd6'),(0,rot,0),.0005); m=paint('#7a3f52'); ca,sa=math.cos(rot),math.sin(rot)
        f=lambda a,b: ((a*ca+b*sa)*k,-.006,(-a*sa+b*ca)*k)
        for ln in draw: tube([f(*q) for q in ln],.0032*k,m)
        ball(f(0,.16),.011*k,paint('#d9604a'))
circ=lambda x,y,r,a=0,b=6.4: [(x+r*math.cos(t),y+r*math.sin(t)) for t in np.linspace(a,b,12)]
drone=[circ(-.08,.05,.035),circ(.08,.05,.035),circ(-.08,-.07,.035),circ(.08,-.07,.035),[(-.08,.05),(.08,-.07)],[(.08,.05),(-.08,-.07)]]; smile=[circ(0,0,.09),circ(0,0,.05,3.5,5.95),circ(-.03,.03,.008),circ(.03,.03,.008)]; curve=[[(-.1,-.08),(-.05,.07),(.05,-.07),(.1,.08)],[(-.1,-.08),(-.1,.03)],[(.1,.08),(.1,-.03)]]; wave=[[(-.11+.022*i,.05-.05*j+.014*math.sin(i*1.4+j)) for i in range(11)] for j in range(3)]
for (x,z),r,d in zip(((-1.02,1.95),(-.6,2.2),(1.05,1.98),(.62,2.24)) if wide else ((-.52,2.12),(-.17,2.16),(.19,2.11),(.54,2.17)),(-.06,.05,.07,-.04),(drone,smile,curve,wave)): sheet((x,WY-.01,z),r,.86 if wide else .8,d)
# a small drone, a lamp, books, mugs, a plant
k=1 if wide else .6
with group((-1.25*k if wide else -.78,.18,Z+.06),.35,1. if wide else .8):
    m=paint('#e6d3c2'); d=paint('#5a4350'); loft([(0,0,q,a,a*.8) for q,a in ((-.02,.03),(0,.07),(.03,.06),(.045,.02))],m,16)
    for a in (.78,2.36,3.93,5.5): x,y=.19*math.cos(a),.19*math.sin(a); rod((0,0,.01),(x,y,.015),.011,m); rod((x,y,0),(x,y,.04),.016,d); bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.1,depth=.003,location=(x,y,.045)); take(paint('#cbb0b2')); rod((x,y,-.05),(x,y,.0),.006,d)
lx=1.38 if wide else .92; br=paint('#c98a4e',.4); rod((lx,.55,Z),(lx,.55,Z+.02),.1,br); tube([(lx,.55,Z),(lx+.1,.55,Z+.32),(lx-.1,.48,Z+.6)],.011,br); rod((lx-.1,.48,Z+.6),(lx-.2,.44,Z+.52),.035,br,.1); ball((lx-.19,.445,Z+.525),.05,mat('bulb','#ffd9a0',1,5)); light('SPOT',(lx-.2,.44,Z+.5),(lx-.45,.25,Z),16,'#ffc07a',.04,spot_size=1.9,spot_blend=.8)
def books(x,y,cs,t=0):
    z=Z
    for i,c in enumerate(cs): h=R.uniform(.03,.05); box((x+R.uniform(-.02,.02),y,z+h/2),(.3,.21,h),paint(c),(0,0,t+R.uniform(-.2,.2)),.004); z+=h
    return z
bz=books(-1.72 if wide else -.98,.55,('#5f8f86','#e6b04f','#b8564c','#efe0c4')); leaves(-1.72 if wide else -.98,.55,bz,26,.34,'#d9785a',.055)
def mug(x,y,c): rod((x,y,Z),(x,y,Z+.1),.042,paint(c)); tube([(x+.04,y,Z+.08),(x+.078,y,Z+.05),(x+.04,y,Z+.02)],.008,paint(c)); rod((x,y,Z+.092),(x,y,Z+.101),.036,paint('#5a3a34'))
mug(-.62*k-.05,.2,'#c8574a'); mug(.72*k+.1,.24,'#5f8f86')
for i in range(5): box((.98*k+.0+R.uniform(-.05,.05),.1+R.uniform(-.03,.05),Z+.003+i*.003),(.21,.29,.002),paint('#fff3dc'),(0,0,R.uniform(-.5,.5)),.0005)
room=things()
# --- two chairs, pushed back; a blue fleece over one, a dark hoodie over the other
def chair(x,y,t):
    """A New England Windsor chair: a bent hoop, thin spindles, a carved seat."""
    with group((x,y,0),t):
        m=paint('#7d4d47',.55,vary=.1,scale=5); loft([(0,.16,z,a,b) for z,a,b in ((.43,.2,.19),(.45,.24,.225),(.475,.245,.23),(.485,.21,.2))],m)
        for a in (-1,1):
            for yy,k in ((-.02,-1),(.34,1)): tube([(a*.15,yy,.44),(a*.185,yy+k*.03,.24),(a*.215,yy+k*.06,0)],.019,m,[.8,1.25,.7])
        rod((-.19,.16,.2),(.19,.16,.2),.013,m)
        hoop=lambda q:(.245*math.copysign(abs(math.cos(q))**.62,math.cos(q)),-.05-.09*math.sin(q),.47+.56*math.sin(q)**.8); tube([hoop(q) for q in np.linspace(.02,math.pi-.02,17)],.017,m)
        for i in range(-4,5): u=i/5; h=hoop(math.acos(u)) if abs(u)<1 else None; rod((u*.2,-.03,.47),(h[0]*.98,h[1],h[2]),.0085,m,.007)
cx=.86 if wide else .52
chair(-cx,-.62,.3); chair(cx,-.72,-.36)
chairs=things()-room
light('AREA',(0,SC[1]-.02,cz),(0,-3,cz-.3),20,'#a6d8cc',1.1); pass
for cx_,z0,w,h in wins: light('AREA',(cx_,WY+.35,z0+h/2+.2),(cx_*.4,-1.6,.4),60 if wide else 110,'#ffb48a',1.2)
light('AREA',(-1.5,-4,3.),(0,0,1),70,'#d3a0b4',3); air('#c094ac',.75)
if wide: c=camera((0,-3.75,1.5),(0,0,1.5),30,(0,.012))
else: c=camera((0,-4.7,1.55),(0,0,1.55),62,(0,.26))
c.data.clip_end=100
corners('screen',[(-MW/2,SC[1],cz-MH/2),(MW/2,SC[1],cz-MH/2),(MW/2,SC[1],cz+MH/2),(-MW/2,SC[1],cz+MH/2)])
for o in things():
    if part=='room' and o in chairs or part=='chairs' and o not in chairs: o.visible_camera=False
shoot(out,part=='chairs')
