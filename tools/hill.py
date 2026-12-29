"""Two friends on a bench above the city at evening, a laptop between them. Imagined; seen from behind.
usage: hill.py out wide|tall scale samples view|main|near|all"""
import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cast import *
out,shape,part,s=setup(); wide=shape=='wide'; HZ=('#e8a99a',16,210); T=lambda c,r=.9,e=0,**k: paint(c,r,e,haze=HZ,**k)
# the city below: roofs down the slope, towers far off, the bay and hills
gz=lambda y: -9.5-.05*max(0,y-20)
W_=[T(c) for c in ('#e9c9a6','#d99a78','#c67f6a','#f1dcbc','#a98a9c','#c9a58c')]; R_=[T(c) for c in ('#8f5a55','#6f4f63','#a56a55')]
wn,dk=Bricks(T('#ffd590',1,1.5)),Bricks(T('#6a6480',.5))
for i,y in enumerate(np.arange(21,125,5.4)):
    for x in np.arange(-y*1.05-14,y*1.05+14,4.3):
        w,d,h=R.uniform(3.2,4.1),R.uniform(3.6,4.6),R.uniform(3.0,6.2)*(1 if y<80 else 1.5); x_=x+R.uniform(-.4,.4); z=gz(y); wall=W_[R.integers(6)]; box((x_,y,z+h/2),(w,d,h),wall,bevel=.001)
        if R.random()<.6: mesh('roof',[(x_-w/2-.15,y-d/2-.15,z+h),(x_+w/2+.15,y-d/2-.15,z+h),(x_+w/2+.15,y+d/2+.15,z+h),(x_-w/2-.15,y+d/2+.15,z+h),(x_,y-d/2-.15,z+h+1.2),(x_,y+d/2+.15,z+h+1.2)],[(0,1,4),(2,3,5),(1,2,5,4),(3,0,4,5)],R_[R.integers(3)])
        else: box((x_,y,z+h+.1),(w+.25,d+.25,.2),R_[R.integers(3)],bevel=.001)
        f=((x_-w/2,y-d/2),(1,0),(0,-1))
        for a in range(3):
            for b in range(int(h/1.6)): (wn if R.random()<.42 else dk).add(f,w*(a+.5)/3,.02,1.0+b*1.6+z,.55,.08,.85)
    for _ in range(3): crown(R.uniform(-y,y),y-2.6,gz(y),R.uniform(3,5),('#5c6b56','#8a8358','#c08a55'),500,HZ)
for _ in range(74):
    x,y=R.normal(24,30),R.uniform(130,190); w=R.uniform(4.5,8.5); h=(10+30*math.exp(-((x-24)/20)**2))*R.uniform(.6,1.15); z=-15; box((x,y,z+h/2),(w,w,h),W_[R.integers(6)],bevel=.001); f=((x-w/2,y-w/2),(1,0),(0,-1))
    for a in range(int(w/1.5)):
        for b in range(int(h/2)): (wn if R.random()<.27 else dk).add(f,.8+a*1.5,.02,z+1.2+b*2,.8,.1,1.15)
mesh('pyr',[(25,128,-14),(34,128,-14),(34,137,-14),(25,137,-14),(29.5,132.5,42)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],T('#f3dcc0')); wn.lay(); dk.lay()
box((0,300,-15.2),(1400,300,.4),T('#b98ca6',.35))
def ridge(y,h,c,seed):
    r=np.random.default_rng(seed); X=np.linspace(-y*1.2,y*1.2,170); p=r.uniform(0,6,5); Z=-15+h*(1+.45*sum(np.sin(X/y*(3+3*i)+p[i])/(1+i) for i in range(5))); mesh('r',[(x,y,-16) for x in X]+[(x,y+5,z) for x,z in zip(X,Z)],[(i,i+1,171+i,170+i) for i in range(169)],paint(c),True)
ridge(430,30,'#c08aa4',3); ridge(360,15,'#a87896',8)
view=things()
# the hill
hz=lambda x,y: .10*math.sin(x*.8+1)+.05*math.sin(y*1.7)-.05*max(0,y-1.3)**2-.012*x*x*.6
X,Y=np.linspace(-12,12,90),np.linspace(-6,9,60); mesh('hill',[(x,y,hz(x,y)) for y in Y for x in X],[(j*90+i,j*90+i+1,(j+1)*90+i+1,(j+1)*90+i) for j in range(59) for i in range(89)],paint('#6f7a4c',vary=.16,scale=.9),True)
for c,n in (('#7f8a50',22000),('#b09a55',16000),('#d9b566',8000),('#6c7f46',16000)):
    v=[]
    for _ in range(n):
        x,y=R.uniform(-8,8),R.uniform(-4.6,3.6)
        if abs(x)<1.5 and -.9<y<.75 and R.random()<.75: continue
        z=hz(x,y); h=R.uniform(.06,.24); a=R.uniform(-.06,.12); v+=[(x-.009,y,z),(x+.009,y,z),(x+a,y,z+h)]
    mesh('grass',v,np.arange(len(v)).reshape(-1,3),paint(c))
for _ in range(110):
    x,y=R.uniform(-6,6),R.uniform(-3.8,2.4); z=hz(x,y)+R.uniform(.12,.26); ball((x,y,z),(.022,.022,.016),paint(str(R.choice(['#fbe6cb','#e8694c','#f2b04e','#c79ad0']))))
# the bench: a low back, so both can be seen
Wd=paint('#a8684a',vary=.14,scale=5); Ir=paint('#4a3a4c'); z0=hz(0,0)
for y in (-.02,.14,.3): box((0,y,z0+.44),(2.7,.135,.045),Wd,bevel=.012)
for z in (.6,): box((0,-.13,z0+z),(2.7,.035,.105),Wd,bevel=.012)
for x in (-1.2,1.2): box((x,-.12,z0+.3),(.055,.055,.7),Ir); box((x,.32,z0+.2),(.055,.055,.46),Ir); box((x,.1,z0+.4),(.055,.5,.05),Ir)
def friend(x,turn,shirt,hair,style,hands,hood=None,skin='#f0c3a0',tall=1.):
    """Sitting, from behind; more carefully made than the small people."""
    S_=paint(skin,.7); C=paint(shirt,vary=.07,scale=7); H=paint(hair); L=paint('#3f4a63',vary=.08,scale=8)
    with group((x,.12,z0-.38),turn,1.):
        loft([(0,0,z,a,b) for z,a,b in ((.82,.2,.15),(.9,.205,.15),(1.02,.18,.13),(1.18,.195,.13),(1.31,.222,.12),(1.39,.19,.1),(1.44,.11,.078),(1.47,.068,.064))],C,36,2)
        # a few folds, so the cloth is not a tube
        for a,b,c_ in (((-.15,-.1,1.24),(-.1,-.127,1.12),(-.02,-.138,1.05)),((.16,-.1,1.2),(.12,-.12,1.08),(.05,-.137,1.0)),((-.17,-.1,1.02),(-.05,-.142,.955),(.12,-.13,.95))): tube([a,b,c_],.011,C,[.2,1,.2])
        for q in (-1,1): tube([(q*.1,.05,.88),(q*.13,.36,.9),(q*.14,.52,.86),(q*.13,.56,.42)],.088,L,[1.1,1,.85,.6]); ball((q*.13,.62,.41),(.055,.13,.055),paint('#f1e4cb'))
        c=(0,.015,1.625); rod((0,.0,1.42),(0,.01,1.57),.053,S_,.05); ball(c,(.09,.105,.124),S_)
        for q in (-1,1): ball((q*.092,.012,1.61),(.014,.024,.033),S_)
        if hood: loft([(0,-.05-.02*i,1.44-.05*i,.12-.012*i,.075+.01*i) for i in range(4)],paint(hood),24,2); tube([(-.115,.03,1.45),(-.1,-.07,1.46),(0,-.105,1.45),(.1,-.07,1.46),(.115,.03,1.45)],.028,paint(hood))
        else: tube([(-.075,.05,1.475),(-.085,-.02,1.48),(0,-.078,1.485),(.085,-.02,1.48),(.075,.05,1.475)],.021,C)
        if style=='curly':
            ball((0,-.005,1.665),(.1,.108,.112),H); tones=[H,paint('#5a3d34'),paint('#2f201f')]
            for i in range(230):
                t=math.acos(R.uniform(-.42,1)); a=R.uniform(math.pi*.86,math.pi*2.14) if t>.9 else R.uniform(0,6.28); p=np.array((.108*math.sin(t)*math.cos(a),-.005+.116*math.sin(t)*math.sin(a),1.665+.122*math.cos(t))); k=R.uniform(.013,.021); w=R.uniform(0,6)
                tube([tuple(p+k*1.25*np.array((math.cos(w+u),.55*math.sin(u*1.3+w),math.sin(w+u)))) for u in (0,1.5,3,4.4)],k*.62,tones[int(R.integers(3))],[.55,1,1,.4])
        else:
            ball((0,.004,1.64),(.097,.107,.115),H); locks(c,(.094,.107,.118),hair,420,.075,.005,.012,2.0); [ball((q*.083,.0,1.6),(.018,.05,.045),H) for q in (-1,1)]
        for q,h in zip((-1,1),hands):
            sh=np.array([q*.195,.0,1.36]); h=np.array(h); d=h-sh; ln=np.linalg.norm(d); mid=sh+d*.5; bend=math.sqrt(max(0,.31**2-(ln/2)**2)); el=mid+np.array([q*bend*.55,-.25*bend,-bend*.8])
            tube([tuple(sh),tuple(el),tuple(h)],.057,C,[1.15,.92,.68]); ball((q*.19,0,1.35),(.068,.07,.066),C); e=(h-el)/np.linalg.norm(h-el); ball(tuple(h+e*.045),(.036,.042,.045),S_)
            if h[2]>1.35: tube([tuple(h+e*.06),tuple(h+e*.16)],.0125,S_,[1,.7])
friend(-.62,-.13,'#4d4658','#a87848','short',((-.33,.22,.9),(.25,.32,.95)),'#5d5468')
friend(.6,.16,'#6f8fb0','#43302c','curly',((-.27,.3,.93),(.44,.36,1.6)))
# the laptop between them, our own shapes on its screen, light on the wood
a=.0; box((-.02,.2,z0+.475),(.36,.25,.016),paint('#cfc6c6',.4),bevel=.006)
with group((-.02,.325,z0+.485),0,1.):
    box((0,.045,.125),(.36,.012,.25),paint('#b9b0b4',.4),(-.3,0,0),.006); box((0,.036,.125),(.335,.004,.225),paint('#fff3dc',1,1.7),(-.3,0,0),.001)
    for x,z,c,k in ((-.09,.15,'#e8694c',.035),(.0,.1,'#7d62c4',.03),(.09,.16,'#5f9c86',.035)): ball((x,.032-(.125-z)*.31,z),(k,.004,k),paint(c,1,1.1))
    arrow((.03,.0,.185),.07,'#e8694c',(math.pi/2,0,0),.1,.5)
# a bag, a cup
with group((-1.08,-.02,z0+.47),.2,1.): ball((0,.1,.16),(.15,.1,.18),paint('#d9905a',vary=.1,scale=8)); box((0,.0,.12),(.18,.03,.13),paint('#b9704a'),bevel=.02); tube([(-.04,.08,.33),(0,.08,.38),(.04,.08,.33)],.012,Ir)
rod((1.12,.1,z0+.465),(1.12,.1,z0+.57),.033,paint('#fbe6cb'),.04)
main=things()-view
# close to us: a branch above, tall grass below
v=[[],[]]
for _ in range(3600): x,y=R.uniform(-4,4),R.uniform(-3.75,-3.0); h=R.uniform(.12,.5)*(.55+.45*min(1,abs(x)/1.7)); a=R.uniform(-.1,.16); v[R.integers(2)].extend([(x-.006,y,-.35),(x+.006,y,-.35),(x+a,y,-.35+h)])
for q,c in zip(v,('#4f5a3c','#7c7a46')): mesh('g',q,np.arange(len(q)).reshape(-1,3),paint(c))
B=paint('#4a3336'); bx=2.0 if wide else 1.0; tz=2.12 if wide else 2.95
tube([(bx+1.2,-1.7,tz+.25),(bx+.2,-1.7,tz),(bx-.7,-1.65,tz+.02),(bx-1.5,-1.6,tz-.12)],.05,B,[1.6,1.1,.7,.25]); tube([(bx,-1.7,tz),(bx-.45,-1.6,tz-.28),(bx-.75,-1.6,tz-.5)],.028,B,[1,.7,.3])
for x0,z,sp,n in ((bx+.5,tz+.1,.5,2600),(bx-.35,tz-.02,.42,1900),(bx-1.05,tz+.03,.36,1300),(bx-.6,tz-.4,.25,700)):
    for c in ('#a5583f','#d98a4a','#f0b45e'):
        p=np.array((x0,-1.65,z))+R.normal(0,1,(n//3,3))*(sp*.6,.18,sp*.36); u=R.normal(size=p.shape); u/=np.linalg.norm(u,axis=1)[:,None]; w=np.cross(u,R.normal(size=p.shape)); w/=np.linalg.norm(w,axis=1)[:,None]; mesh('leaf',np.stack([p-u*.024,p+w*.014,p+u*.024,p-w*.014],1).reshape(-1,3),np.arange(len(p)*4).reshape(-1,4),paint(c))
near=things()-main-view
light('SUN',(-9,8,3.6),(0,0,.6),5.0,'#ffcb94',.02); light('SUN',(3,-8,5),(0,0,.5),1.5,'#d9a8c0',.7); light('AREA',(-.02,.05,z0+.72),(-.02,-.6,z0+1.0),2.2,'#ffe9c4',.3); air('#c795ac',.72)
if wide: camera((0,-4.1,1.28),(0,4,1.42),29)
else: camera((0,-3.75,1.3),(0,4,1.78),41)
print('heads',spot((-.62,.12,z0+1.42)),spot((.6,.12,z0+1.42)),flush=True)
G={'view':view,'main':main,'near':near}
for o in things():
    if part in G and o not in G[part]: o.visible_camera=False
if part in ('view','main'):
    for o in near: o.hide_render=o.type!='EMPTY'
shoot(out,True)
