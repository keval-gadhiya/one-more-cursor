"""Config by day: a bright hall with great hanging banners. All shapes on the banners are our own. usage: hall.py out wide|tall scale samples main|walk|all"""
import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cast import *
out,shape,part,s=setup(); wide=shape=='wide'; FONT=os.environ['CAPRASIMO']  # fonts/caprasimo.woff2 as a .ttf
W,H,Y1=9.,9.,62
fl=paint('#ead8c6',.28,vary=.05,scale=.6); box((0,28,-.05),(2*W+10,90,.1),fl)
[bp.inputs.__getitem__('Specular IOR Level').__setattr__('default_value',.4) for bp in fl.node_tree.nodes if bp.type=='BSDF_PRINCIPLED']
wh,cr,wd=paint('#f7ead9'),paint('#efd9c4'),paint('#b9805a',vary=.12,scale=1.5)
Wt,Wg=Bricks(wh),Bricks(wd)
# right wall: two levels, a gallery with a rail, doors of light
box((W+.2,28,H/2),(.4,90,H),cr); box((W-1.1,28,4.3),(2.4,90,.35),wh); 
for y in np.arange(-6,64,.36): Wg.add(((0,0),(1,0),(0,1)),W-2.28,y,5.0,.05,.05,.95)
box((W-2.28,28,5.5),(.1,90,.08),wd)
for y in np.arange(1,64,6): box((W-.06,y,1.6),(.12,2.6,3.0),paint('#ffcf96',1,.5)); box((W-.06,y,6.7),(.12,3.2,2.2),paint('#ffd9ac',1,.45)); Wt.add(((0,0),(1,0),(0,1)),W-1.1,y+3,2.1,.34,.34,4.2)
# left wall: a great window front that lets the sun in, the town behind it
for y in np.arange(-9,66,3): Wt.add(((0,0),(1,0),(0,1)),-W,y,H/2,.22,.16,H)
for z in (.2,3,6,8.9): Wt.add(((0,0),(1,0),(0,1)),-W,28,z,.2,90,.14)
sk=glow([(0,'#f7dfc2'),(.35,'#cfe0da'),(1,'#8fc0d2')],0,14,1.05); pl=mesh('out',[(-W-9,-20,-2),(-W-9,90,-2),(-W-9,90,16),(-W-9,-20,16)],[(0,1,2,3)],sk); pl.visible_shadow=False
for y in np.arange(0,80,5.5): h=R.uniform(3,7.5); o=box((-W-7,y,h/2),(2,R.uniform(3.6,5),h),paint(str(R.choice(['#e3b79c','#efd2b2','#c99a8c','#f3e2c8'])))); o.visible_shadow=False
for y in np.arange(3,60,4.4): crown(-W-3.2,y,0,4.4,('#7f9a5a','#a3b366','#c6c274'),1800)
# ceiling: white beams and soft light panels
box((0,28,H+.3),(2*W+1,90,.2),paint('#e2cdbd'))
for y in np.arange(-8,64,2.6): Wt.add(((0,0),(1,0),(0,1)),0,y,H-.1,2*W,.35,.7)
for y in np.arange(-6.7,64,5.2): box((0,y,H+.12),(6,.9,.05),paint('#fff2d8',1,2.2))
Wt.lay(); Wg.lay()
# the banners: big flat shapes
PAL=('#e8573f','#f3a73f','#2f8f6b','#7d62c4','#3d8fd0','#f2b9c4','#fbeeda','#4a2546')
def disc(x,y,z,r,m,a0=0,a1=2*math.pi,n=48): t=np.linspace(a0,a1,n); mesh('d',[(x,y,z)]+[(x+r*math.cos(q),y,z+r*math.sin(q)) for q in t],[(0,i+1,i+2) for i in range(n-1)],m)
def quad(x,y,z,w,h,m): mesh('q',[(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2)],[(0,1,2,3)],m)
def banner(x,y,z,w,h,bg,kind,cs):
    b=lambda i: paint(PAL[cs[i]],1,.12); box((x,y+.04,z),(w,.05,h),paint(PAL[bg],1,.12),bevel=.004); [rod((x+q*w*.45,y+.04,z+h/2),(x+q*w*.45,y+.04,H),.012,paint('#8a7468')) for q in (-1,1)]
    if kind==0: r=w/2*.92; n_=max(1,int(h/w+.5)); [disc(x,y-i*.004-.01,z-h/2+(i+.5)*h/n_,min(r,h/n_/2*.94),b(i%len(cs))) for i in range(n_)]; [quad(x+w/4*.92,y-.03,z-h/2+(i+.5)*h/n_,w*.46,min(r,h/n_/2*.94)*2,b((i+1)%len(cs))) for i in range(n_)]
    if kind==1:
        for i in range(5): q=h/5; v=z-h/2+(i+.5)*q; mesh('t',[(x-w/2,y-.01,v-q/2),(x+w/2,y-.01,v-q/2),(x+(w/2 if i%2 else -w/2),y-.01,v+q/2)],[(0,1,2)],b(i%len(cs)))
    if kind==2:
        for i in range(4): q=h/4; v=z-h/2+i*q; disc(x-w/2+.01,y-.01,v+.01,min(w,q)*.97,b(i%len(cs)),0,math.pi/2); disc(x+w/2-.01,y-.014,v+q-.01,min(w,q)*.55,b((i+1)%len(cs)),math.pi,1.5*math.pi)
    if kind==3:
        k=min(w*.8,h*.62); v=np.array([(0,0),(1,-.42),(.52,-.6),(.36,-1.08)])*k+(x-k*.45,z+k*.5); mesh('a',[(p[0],y-.01,p[1]) for p in v],[(0,1,2,3)],b(0)); quad(x-k*.45,y-.02,z+k*.5,w*.09,w*.09,b(1))
B=[(-5.6,5,6.0,1.9,4.6,0,0,(6,1,7)),(5.0,7.5,6.2,1.7,4.2,4,1,(6,1,5)),(-3.2,14,6.5,1.7,3.8,1,2,(7,0,6)),(4.2,17,6.6,1.9,3.6,3,3,(6,1)),(-5.4,23,6.4,1.9,4,2,1,(1,6,5)),(3.2,29,6.8,1.8,3.4,5,0,(0,7,6)),(-3.6,35,6.8,1.9,3.4,3,2,(5,1,6)),(4.6,40,6.6,2,3.8,0,2,(6,5,1)),(-5,48,6.6,2.2,4,4,3,(1,6)),(2.6,52,6.8,2.2,3.6,2,0,(6,1,5))]
for b in B: banner(*b) if wide or abs(b[0])<9 else None
# the sign over the way in
box((0,24,4.9),(6.6,.35,1.75),paint(PAL[7]),bevel=.12); [rod((q*2.7,24,5.7),(q*2.7,24,H),.03,paint('#8a7468')) for q in (-1,1)]
words('Config',(0,23.8,4.92),1.5,paint('#ffe9cf',1,.5),font=FONT,depth=.03)
# kiosks and plants
for x,y,c in ((-3.4,19,'#e8573f'),(3.6,24,'#f3a73f'),(-2.8,31,'#7d62c4')): rod((x,y,0),(x,y,1.05),.8,paint(c)); rod((x,y,1.05),(x,y,1.12),.86,wh)
for x,y in ((-7.6,4),(-7.6,12),(-7.6,20),(7.2,11),(7.2,22)): leaves(x,y,0,22,1.5,'#f3e2c8',.26)
# people all the way down
for _ in range(92):
    y=11+52*R.random()**.75; tiny(R.uniform(-6,5.6),y,0,R.choice((0,0,math.pi*.0,.6,-.6)),1.05)
box((0,63,H/2),(2*W,.2,H),paint('#f3d9bf',1,.35)); box((0,62.8,2.4),(7,.1,4.8),paint('#fff0d6',1,.9))
main=things()
# --- people near the camera who walk past: a strip of their own
WX=[-4.6,-3.9,-1.5,1.1,1.75,4.3]; cfg=[('#e0704e','bob'),('#5f8f86','short'),('#f6ead0','long'),('#7b5877','curly'),('#e6b04f','bun'),('#3f5f73','short')]
if part!='main':
    for x,(c,st) in zip(WX,cfg):
        a=R.uniform(-.05,.05); someone((x,-1.2+R.uniform(-.25,.25),0),(-1.25 if x<0 else -1.15)+a,1.06,shirt=c,style=st,step=.19)
        with group((x,-1.2,0),-1.2): box((0,-.17,1.16),(.3,.16,.42),paint(str(R.choice(['#4a2546','#c4574a','#d9a24c']))),bevel=.06)
walk=things()-main
light('SUN',(-14,2,11),(0,9,0),3.5,'#ffe2c2',.02); light('AREA',(0,-6,7),(0,8,1.5),330,'#f3dcdc',6); light('AREA',(0,30,8),(0,30,0),700,'#fff0dc',10); air('#cfc4d6',.55)
if wide: camera((0,-7.4,1.75),(0,20,3.15),25)
else: camera((0,-7.4,1.9),(0,20,3.6),44)
print('sign',spot((0,24,4.9)),'end',spot((0,60,1.6)),'floor at walkers',spot((0,-1.2,0)),'m',round(spot((1,-1.2,1))[0]-spot((0,-1.2,1))[0],4),flush=True)
for o in things():
    if part=='main' and o in walk or part=='walk' and o not in walk: o.visible_camera=False
shoot(out,part=='walk')
