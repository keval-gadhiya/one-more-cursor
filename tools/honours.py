"""The awards: three great painted numbers on a hill at evening, with visitors. usage: honours.py out wide|tall scale samples main|near|all"""
import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cast import *
out,shape,part,s=setup(); wide=shape=='wide'; FONT=os.environ['CAPRASIMO']; HZ=('#f0b9a2',30,240); T=lambda c,r=.9,e=0,**k: paint(c,r,e,haze=HZ,**k)
hz=lambda x,y: 1.3*math.exp(-((x+7)/9)**2)+1.9*math.exp(-((x-9)/10)**2)-.03*max(0,-y)+.12*math.sin(x*.9+y*.4)
X,Y=np.linspace(-46,46,150),np.linspace(-14,40,80); mesh('hill',[(x,y,hz(x,y)-.0022*max(0,y-6)**2) for y in Y for x in X],[(j*150+i,j*150+i+1,(j+1)*150+i+1,(j+1)*150+i) for j in range(79) for i in range(149)],T('#a88a55',vary=.16,scale=.6),True)
for c,n in (('#c7a25c',26000),('#e0bb70',20000),('#8d8a52',14000)):
    v=[]
    for _ in range(n): x,y=R.uniform(-24,24),R.uniform(-13,14); z=hz(x,y); h=R.uniform(.12,.42); a=R.uniform(-.1,.2); v+=[(x-.014,y,z),(x+.014,y,z),(x+a,y,z+h)]
    mesh('grass',v,np.arange(len(v)).reshape(-1,3),T(c))
# the numbers, thick as houses
def number(t,x,y,size,face,side,turn):
    c=bpy.data.curves.new('n','FONT'); c.body=t; c.size=size; c.align_x='CENTER'; c.extrude=size*.11; c.bevel_depth=size*.012; c.bevel_resolution=3; c.font=bpy.data.fonts.load(FONT,check_existing=True); c.materials.append(T(side,vary=.03)); o=bpy.data.objects.new('n',c); o.location=(x,y,hz(x,y)-.1); o.rotation_euler=(math.pi/2,0,turn); bpy.context.scene.collection.objects.link(o)
    d=bpy.data.curves.new('f','FONT'); d.body=t; d.size=size; d.align_x='CENTER'; d.extrude=.012; d.offset=-size*.012; d.font=c.font; d.materials.append(T(face,vary=.05,scale=.7)); p=bpy.data.objects.new('f',d); k=size*.124; p.location=(x+k*math.sin(turn),y-k*math.cos(turn),hz(x,y)-.1); p.rotation_euler=o.rotation_euler; bpy.context.scene.collection.objects.link(p); return o
N=[('7',-9.2,3.2,8.2,'#e8694c','#a8403a',.16),('26',.2,7.5,7.4,'#f2b04e','#b5703a',0),('35',9.6,3.4,7.4,'#5f9c86','#386a66',-.16)] if wide else [('7',-3.0,1.2,5.6,'#e8694c','#a8403a',.12),('26',2.4,8.5,6.2,'#f2b04e','#b5703a',-.04),('35',-1.9,17,8.0,'#5f9c86','#386a66',0)]
if not wide:
    old=hz; hz=lambda x,y: old(x,y)
for q in N: number(*q)
# scaffolding of small flags, visitors, a dog's worth of life
for i in range(26):
    x,y=(R.uniform(-15,15),R.uniform(-3.4,2)) if wide else (R.uniform(-5.5,5.5),R.uniform(-3.4,0)); 
    if wide and min(abs(x-q[1]) for q in N)<1.2 and y>1: continue
    tiny(x,y,hz(x,y),R.uniform(-.7,.7),.92,int(R.random()<.25)*2)
for x in np.arange(-20,21,3.2):
    y=11+R.uniform(-1,1); h=R.uniform(6,9); rod((x,y,hz(x,y)),(x,y,hz(x,y)+h),.035,T('#8a5a4a')); mesh('flag',[(x,y,hz(x,y)+h),(x+1.3,y,hz(x,y)+h-.28),(x,y,hz(x,y)+h-.62)],[(0,1,2)],T(str(R.choice(['#e8694c','#f2b04e','#5f9c86','#9a7ab8','#fbe6cb']))))
# far hills
def ridge(y,h,c,seed):
    r=np.random.default_rng(seed); Xs=np.linspace(-y*1.1,y*1.1,160); p=r.uniform(0,6,5); Z=h*(1+.4*sum(np.sin(Xs/y*(3+3*i)+p[i])/(1+i) for i in range(5))); mesh('r',[(x,y,-8) for x in Xs]+[(x,y+5,z) for x,z in zip(Xs,Z)],[(i,i+1,161+i,160+i) for i in range(159)],T(c),True)
ridge(230,9,'#b98a9c',4); ridge(150,5,'#a97a86',7); ridge(80,1.6,'#96705f',11)
for i in range(16): x=R.uniform(-40,40); y=R.uniform(24,52); crown(x,y,-1.8,R.uniform(3,5.5),('#8a6a4a','#b98548','#d9a25a'),1100,HZ)
main=things()
for i in range(3 if wide else 2):
    x,y=((-6.4,-9.2),(6.6,-9.4),(8.1,-9.0))[i] if wide else ((-1.9,-9.0),(2.3,-9.2))[i]
    leaves(x,y,-.6,24,1.5,None)
v=[[],[]]
for _ in range(5200): x,y=R.uniform(-8,8),R.uniform(-11,-8.4); h=R.uniform(.35,.95); a=R.uniform(-.2,.35); v[R.integers(2)].extend([(x-.012,y,-.55),(x+.012,y,-.55),(x+a,y,-.55+h)])
for q,c in zip(v,('#b08a4c','#d9ae62')): mesh('g',q,np.arange(len(q)).reshape(-1,3),paint(c))
near=things()-main
light('SUN',(9,-5,3.4),(0,3,0),4.0,'#ffd3a6',.02); light('SUN',(-8,-6,6),(0,3,0),.8,'#c9a0c4',.5); air('#c39ab4',.75)
if wide: camera((0,-13.6,1.75),(0,4,3.55),24)
else: camera((0,-13.6,2.0),(0,4,4.4),32)
for q in N: print(q[0],spot((q[1],q[2],hz(q[1],q[2])+q[3]*.36)),flush=True)
for o in things():
    if part=='main' and o in near or part=='near' and o not in near: o.visible_camera=False
shoot(out,True)
