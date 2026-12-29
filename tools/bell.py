"""The opening bell: a white stone balcony, a big golden bell, a wall of blue light, people who clap and cheer. No portraits. usage: bell.py out wide|tall scale samples main|front|bell|all"""
import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cast import *
out,shape,part,s=setup(); wide=shape=='wide'; FONT=os.environ['CAPRASIMO']
stn=paint('#f7ead9',.6,vary=.04,scale=2); st2=paint('#e6d0bb',.7); wallm=paint('#5a4a78'); 
box((0,3.4,3),(16,.2,20),wallm)
ZT=5.9 if wide else 9.4
# the wall of screens: deep blue light with drifting shapes of our own, two quiet words
bl=glow([(0,'#2446a8'),(.45,'#3a74dc'),(1,'#5aa0f0')],1.0,5.6 if wide else 7.6,1.05); mesh('screen',[(-6.2,3.2,1.2),(6.2,3.2,1.2),(6.2,3.2,ZT),(-6.2,3.2,ZT)],[(0,1,2,3)],bl)
def flat(p,m,y): mesh('p',[(x,y,z) for x,z in p],[tuple(range(len(p)))],m)
for x,z,k,c in ((-5.0,4.9,.62,'#7ab8ff'),(-3.6,3.3,.36,'#8fc6ff'),(5.1,3.4,.6,'#7ab8ff'),(4.0,5.1,.4,'#a5d2ff'),(-4.6,2.2,.3,'#6aa8f4'),(3.4,2.3,.28,'#6aa8f4')): flat([(x+a*k,z+b*k) for a,b in ((-.45,.5),(.55,.08),(.07,-.1),(-.09,-.58))],paint(c,1,.85),3.17)
words('FIG',(0,3.14,4.55 if wide else 4.9),1.5,paint('#fff6e6',1,1.1),font=FONT); words('31 July 2025',(0,3.14,3.62 if wide else 3.9),.38,paint('#d9ecff',1,1.),font=FONT)
for x in np.arange(-6.2,6.3,2.07): box((x,3.19,5.2),(.03,.02,8.2),paint('#2a4aa0'))
for q in (-1,1):
    box((q*6.75,2.6,3),(.9,1.2,8),stn,bevel=.03)
    for i in range(5): box((q*6.75-.3+i*.15,1.98,3),(.05,.04,7),st2)
# the people behind the rail: one in the middle in a burgundy jacket, friends on both sides
BASE=.55; P=[(-2.95,.72,'#d9c1a0','#a56a48','#2d211e','bob','clap',None),(-2.38,.98,'#5f8f86','#f0c3a0','#6b4433','short','up',None),(-1.82,.7,'#e9d8b6','#7a4b35','#2d211e','curly','clap','#4a5f86'),(-1.36,.95,'#e6b04f','#e2a583','#4b2f26','long','one',None),(-.86,.72,'#f6ead0','#c98a63','#2d211e','bun','clap','#6f8a6a'),(.86,.62,'#33303f','#f0c3a0','#33241e','curly','up','#7c2f42'),(1.42,.92,'#f2c9b0','#f0c3a0','#d9a55c','long','clap',None),(0.02,1.05,'#3f5f73','#5d382a','#2d211e','short','up',None),(1.9,.7,'#c8432a','#e2a583','#8b8380','short','clap',None),(2.38,.95,'#a9c4c0','#c98a63','#4b2f26','bob','one',None),(2.95,.72,'#7b5877','#f0c3a0','#b8553a','short','clap','#33405e')]
if not wide: P=[p for p in P if abs(p[0])<1.9]
for x,y,sh,sk,hr,st,ar,jk in P: facing(x,y,BASE,-x*.06,1.0+R.uniform(-.04,.04),sh,sk,hr,st,ar,jacket=jk)
main=things()
# --- the balcony itself, near the viewer
Bk=Bricks(stn); fx=((0,0),(1,0),(0,1))
for z,h,d in ((1.5,.14,.44),(1.4,.08,.34),(.6,.2,.42),(.32,.46,.5),(.02,.16,.62)): Bk.add(fx,0,-.05,z,9.4,d,h)
Bk.add(fx,0,-.2,-1.1,9.0,.3,2.2)
for x in (-4.4,-2.2,2.2,4.4) if wide else (-2.2,2.2): Bk.add(fx,x,-.05,1.0,.42,.42,1.0); Bk.add(fx,x,-.08,1.62,.5,.5,.12)
Bk.lay()
for x in np.arange(-4.05,4.1,.27):
    if min(abs(x-q) for q in (-4.4,-2.2,2.2,4.4))<.24 or abs(x)<.62: continue
    loft([(x,-.05,z,r,r) for z,r in ((.68,.07),(.74,.075),(.78,.045),(.86,.06),(.95,.085),(1.05,.075),(1.18,.042),(1.28,.05),(1.31,.075),(1.38,.075))],stn,16)
for x in np.arange(-4.2,4.3,.6): box((x,-.42,-.35),(.42,.03,.6),st2,bevel=.02)
# the bell's stand
box((0,-.38,.98),(1.0,.5,1.2),stn,bevel=.04); box((0,-.38,1.62),(1.14,.62,.1),st2,bevel=.02); box((0,-.65,1.0),(.62,.03,.7),st2,bevel=.02)
wood=paint('#7a4636',.5); 
for q in (-1,1): tube([(q*.62,-.38,1.66),(q*.62,-.38,2.35),(q*.5,-.38,2.62)],.045,wood)
rod((-.55,-.38,2.62),(.55,-.38,2.62),.05,wood)
front=things()-main; g=things()
# --- the bell: turns on its own in the page, so it is a piece of its own
gm=bpy.data.materials.new('gold'); gm.use_nodes=True; b=gm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=rgb('#e9a63c'); b.inputs['Metallic'].default_value=.75; b.inputs['Roughness'].default_value=.28
loft([(0,-.38,2.56+z,r,r) for z,r in ((-.86,.40),(-.85,.47),(-.79,.47),(-.72,.41),(-.6,.35),(-.42,.3),(-.25,.27),(-.14,.22),(-.07,.13),(-.04,.05))],gm,48,2); ball((0,-.38,1.72),.085,paint('#8a5a2c',.4)); rod((0,-.38,2.5),(0,-.38,2.62),.03,gm)
for z,r in ((-.7,.405),(-.33,.29)): tube([(r*math.cos(a),-.38+r*math.sin(a),2.56+z) for a in np.linspace(0,2*math.pi,40)],.012,gm)
bell=things()-g
light('AREA',(-3.2,-5,5),(0,.4,1.6),330,'#ffd9b0',2.2); light('AREA',(3.6,-4.4,3.6),(0,.4,1.6),130,'#f2b8c4',2.4); light('AREA',(0,2.6,5.2),(0,.6,1.4),190,'#6fa8ff',5); air('#8a86b4',.5)
if wide: camera((0,-6.3,2.35),(0,.6,2.5),36)
else: camera((0,-6.3,2.3),(0,.6,2.72),47)
print('pivot',spot((0,-.38,2.62)),'mouth',spot((0,-.38,1.72)),'rail',spot((0,-.05,1.57)),'words',spot((0,3.1,4.5)),flush=True)
show={'main':main,'front':front,'bell':bell,'all':things()}[part]
for o in things():
    if o not in show: o.visible_camera=False
if part=='main':
    for o in front|bell: o.hide_render=True
shoot(out,part in('front','bell'))
