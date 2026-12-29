"""The hard years: a row of San Francisco houses across a small park. The same picture by day and by night, so the page can let the years pass.
One attic window is always lit. The street is imagined. usage: street.py out wide|tall scale samples main|city|near-day|night (part-light) """
import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cast import *
out,shape,part,s=setup(); wide=shape=='wide'; part,when=part.split('-'); night=when=='night'
AIR=('#c9dbe0',70,1500) if not night else ('#4a4270',60,1300)
T_={}
def tone(c,**k):
    q=(c,tuple(sorted(k.items())))
    if q not in T_: T_[q]=mat('t'+c,c,.9,haze=AIR,**k)
    return T_[q]
trim=tone('#f7ecd8'); dark=tone('#4a3c48'); wood=tone('#8d5b48',vary=.1,scale=2)
glass=mat('glass','#7d9bb0' if not night else '#3a3757',.2,.12 if not night else .1); cur=tone('#e9ddd0'); lit=mat('lit','#ffbf73',1,.75 if not night else 1.25); some=lit if night else glass
G,L_,Tr,Dk=[Bricks(m) for m in (glass,some,trim,dark)]; HERO=Bricks(lit)
def window(fr,x,z,w,h,on=None,y=.04):
    b=HERO if on=='hero' else L_ if R.random()<.075 else G; b.add(fr,x,y,z,w,.04,h)
    for q in (-1,1): Tr.add(fr,x+q*(w/2+.05),y+.05,z,.12,.14,h+.1)
    Tr.add(fr,x,y+.05,z,w,.06,.07); Tr.add(fr,x,y+.12,z-h/2-.07,w+.42,.3,.12); Tr.add(fr,x,y+.12,z+h/2+.1,w+.36,.26,.17); Tr.add(fr,x,y+.16,z+h/2+.24,w+.5,.36,.09)
    if on!='hero' and b is G and R.random()<.5: Cur.add(fr,x-w*.3,y+.025,z,w*.26,.02,h); Cur.add(fr,x+w*.3,y+.025,z,w*.26,.02,h)
Cur=Bricks(cur)
def prism(pts,z0,z1,m):
    n=len(pts); mesh('p',[(x,y,z0) for x,y in pts]+[(x,y,z1) for x,y in pts],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(range(n))[::-1],tuple(range(n,2*n))],m)
def house(x0,w,bz,color,accent,hero=False,flip=False):
    C=tone(color,vary=.04,scale=.6); A=tone(accent); Cb=Bricks(C); Ab=Bricks(A); fr=((x0,0),(1,0),(0,-1)); fx=(lambda x: w-x) if flip else (lambda x:x); E=bz+9.5; top=E+w*.62; seam=Bricks(tone('#%02x%02x%02x'%tuple(int(int(color[i:i+2],16)*.86) for i in (1,3,5))))
    Cb.add(fr,w/2,-6,bz+4.75-3,w-.1,12,15.5)
    for z in np.arange(bz+.2,E-.2,.3): seam.add(fr,w/2,.0,z,w-.1,.05,.035)
    # garage, base course
    Ab.add(fr,w/2,.05,bz+.15,w-.1,.3,.5); Dk.add(fr,fx(w*.31),.06,bz+1.25,2.7,.1,2.1); 
    for i in range(3): 
        for j in range(3): Wd.add(fr,fx(w*.31)-.85+i*.85,.13,bz+.6+j*.65,.72,.05,.52)
    # the bay, two floors
    c=x0+fx(w*.31); pts=[(c-1.62,.05),(c-.95,-1.),(c+.95,-1.),(c+1.62,.05)]; prism(pts,bz+2.75,E-.35,C)
    for a,b in zip(pts,pts[1:]):
        f,ln=frame(a,b,(a[0]+b[0]-2*c,-1.5)); m=ln/2
        for z in (bz+4.65,bz+7.75): window(f,m,z,ln-.5 if ln>1.5 else ln-.55,1.85); Ab.add(f,m,.05,z-1.35,ln-.3,.08,.42)
        for z,h,o in ((bz+2.85,.24,.16),(bz+6.15,.2,.14),(bz+3.0,.1,.24),(E-.55,.34,.16),(E-.32,.14,.32)): Tr.add(f,m,o/2,z,ln+o*.8,o+.1,h)
        for q in np.linspace(.12,ln-.12,max(2,int(ln/.42))): Ab.add(f,q,.16,E-.62,.1,.2,.26)
    # the door, its porch and the stairs
    d=fx(w*.77); Wd.add(fr,d,.06,bz+3.95,1.05,.1,2.3); (L_ if R.random()<.2 else G).add(fr,d,.13,bz+4.35,.55,.04,1.0); G.add(fr,d,.06,bz+5.35,1.05,.08,.4)
    for q in (-1,1): Tr.add(fr,d+q*.82,.85,bz+4.15,.16,.16,2.7); Tr.add(fr,d+q*.82,.1,bz+4.15,.2,.2,2.7)
    Tr.add(fr,d,.55,bz+5.7,2.05,1.25,.3); Ab.add(fr,d,.55,bz+5.93,2.3,1.5,.12)
    Ab.add(fr,d,.55,bz+2.7,1.9,1.2,.2)
    for i in range(12): Tr.add(fr,d,1.2+i*.29,bz+2.6-i*.215,1.55,.32,.1); St.add(fr,d,1.2+i*.29,(bz+2.5-i*.215)/2,1.5,.3,max(.05,bz+2.5-i*.215))
    for q in (-1,1):
        rod((x0+d+q*.82,-1.1,bz+3.6),(x0+d+q*.82,-4.5,bz+1.05),.045,trim)
        for i in range(0,12,2): rod((x0+d+q*.82,-1.2-i*.29,bz+2.6-i*.215),(x0+d+q*.82,-1.2-i*.29,bz+3.5-i*.215),.03,trim)
    window(fr,d,bz+7.75,1.05,1.85)
    # the gable with rows of shingles, its deep boards, an attic window
    mid=x0+w/2; mesh('gable',[(x0,-.12,E),(x0+w,-.12,E),(mid,-.12,top)],[(0,1,2)],A)
    for j,z in enumerate(np.arange(E+.16,top-.35,.24)):
        half=(top-z)/(top-E)*w/2-.12; n=int(half*2/.3)
        for i in range(n): (Ab if (i+j)%3 else Cb).add(fr,w/2-half+(i+.5+(j%2)*.3)*half*2/n,.15,z,.26,.05,.2)
    for q in (-1,1):
        v=[];ex=x0+w/2+q*(w/2+.42); 
        for y0,y1,th,m in ((-.72,.0,.3,trim),(-.9,-.66,.2,A)):
            a=np.array([ex,E-.32]); b=np.array([mid,top+.24]); u=np.array([0,th]); p=[(*(a),),(*(b),),(*(b+u),),(*(a+u),)]; mesh('rake',[(x,y0,z) for x,z in p]+[(x,y1,z) for x,z in p],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],m)
        mesh('roof',[(ex,-.7,E-.02),(mid,-.7,top+.52),(mid,12,top+.52),(ex,12,E-.02)],[(0,1,2,3)],tone('#6d5862' if not hero else '#7a5a62',vary=.1,scale=2))
    Tr.add(fr,w/2,.3,E-.12,w+.3,.75,.2); Tr.add(fr,w/2,.2,E+.02,w+.1,.55,.12)
    for q in np.linspace(.25,w-.25,13): Tr.add(fr,q,.28,E-.34,.13,.42,.26)
    if hero:
        zc=E+1.35; H['p']=(mid,-.2,zc)
        for q,wd,h in ((-1.02,.62,1.25),(0,1.25,1.6),(1.02,.62,1.25)): window(fr,w/2+q,zc+(h-1.6)/2,wd,h,'hero',y=.2)
        # two friends at work, seen from the street
        sil=mat('sil','#6b3a3c',1,.12)
        for q,k in ((-.33,1),(.3,.94)): ball((mid+q,-.27,zc-.32),(.13*k,.015,.17*k),sil); ball((mid+q,-.27,zc-.72),(.27*k,.015,.26*k),sil)
        box((mid,-.275,zc-.66),(.3,.012,.22),mat('scr','#e9fff2',1,1.6),bevel=.001)
    else: window(fr,w/2,E+1.15,.95,1.35,y=.2)
    rod((mid,-.8,top+.4),(mid,-.8,top+1.5),.06,trim,.015); ball((mid,-.8,top+.85),.12,trim)
    Cb.add(fr,w*(.2 if flip else .82),-5,E+w*.5,.8,.8,2.2); Ab.add(fr,w*(.2 if flip else .82),-5,E+w*.5+1.1,1.,1.,.2)
    for b in (Cb,Ab,seam): b.lay()
H={}; Wd=Bricks(wood); St=Bricks(tone('#cdb3a5'))
W_=7.3; plan=[(-4,'#e3b7a6','#b9756c'),(-3,'#a9bfb1','#6f8f86'),(-2,'#efd9ae','#d59f62'),(-1,'#9db4c4','#5f7d95'),(0,'#efc09a','#c9705a'),(1,'#c7b4cc','#8a7096'),(2,'#dfe0c0','#8fa37b'),(3,'#dc9d85','#a35a50'),(4,'#b4c8cc','#718f9b'),(5,'#ecd2b4','#bb8a6a')]
for i,c,a in plan: house(i*(W_+.12)-W_/2,W_,1.0+i*.42,c,a,i==0,i%2==1)
for b in (G,L_,Tr,Dk,HERO,Cur,Wd,St): b.lay()
# --- the pavement, the street, the park
def slope(y0,y1,z,m,lift=0): mesh('g',[(-60,y0,z-60*.055+lift),(60,y0,z+60*.055+lift),(60,y1,z+60*.055+lift),(-60,y1,z-60*.055+lift)],[(0,1,2,3)],m)
slope(-7.6,1,.62,tone('#d9c2b2',vary=.05,scale=.5)); slope(-16.5,-7.6,.42,tone('#8f8790',vary=.05,scale=.3)); slope(-7.9,-7.55,.63,tone('#efe0d0')); mesh('curb',[(-60,-7.9,.3-3.3),(60,-7.9,.3+3.3),(60,-7.9,.64+3.3),(-60,-7.9,.64-3.3)],[(0,1,2,3)],tone('#cbb6a8')); box((0,1.2,4),(90,.2,14),dark); mesh('curb',[(-60,-16.4,.3-3.3),(60,-16.4,.3+3.3),(60,-16.4,.62+3.3),(-60,-16.4,.62-3.3)],[(0,1,2,3)],tone('#cbb6a8')); slope(-16.9,-16.4,.62,tone('#efe0d0'))
X=np.linspace(-70,70,90); Y=np.linspace(-60,-16.8,50); gx,gy=np.meshgrid(X,Y); gz=.6+gx*.055*np.clip((gy+60)/43,0,1)+.0*gx-.028*(-16.8-gy)+.25*np.sin(gx*.21+gy*.1)*np.clip((-17-gy)/8,0,1)
grass=tone('#93ab62',vary=.16,scale=.35); n=len(X); mesh('grass',np.stack([gx,gy,gz],-1).reshape(-1,3),[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(len(Y)-1) for i in range(n-1)],grass,True)
def gh(x,y): return .6+x*.055*min(1,max(0,(y+60)/43))-.028*(-16.8-y)+.25*math.sin(x*.21+y*.1)*min(1,max(0,(-17-y)/8))
for col in ('#7f9c55','#a9bd70','#c3cb84'):
    v=[]; 
    for _ in range(9000):
        x,y=R.uniform(-32,32),-17-R.random()**.8*26; z=gh(x,y); h=R.uniform(.12,.34); a=R.uniform(-.5,.5); v+=[(x-.03,y,z),(x+.03,y,z),(x+a*h,y,z+h)]
    mesh('blades',v,np.arange(len(v)).reshape(-1,3),tone(col))
path=[]; 
for i in range(40): y=-17-i*.75; cx=2.2*math.sin(i*.16)-i*.09; path.append((cx,y))
mesh('path',[(x+q*(.8+.02*i),y,gh(x,y)+.06) for i,(x,y) in enumerate(path) for q in (-1,1)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(path)-1)],tone('#e6cda6',vary=.06,scale=.8))
def lamp(x,y,z):
    m=tone('#4d4852'); rod((x,y,z),(x,y,z+.7),.14,m,.09); rod((x,y,z+.7),(x,y,z+3.9),.055,m); ball((x,y,z+4.2),(.23,.23,.3),mat('gl','#ffe2a8' if night else '#fbf1dc',1,4 if night else .5)); rod((x,y,z+4.45),(x,y,z+4.7),.16,m,.02)
    if night: light('POINT',(x,y,z+4.1),(x,y,0),260,'#ffb768',.25)
for i in range(-4,6): lamp(i*8.6+2.6,-7.95,.62+(i*8.6)*.055)
hedge=('#54784f','#7b9a56','#adba6c')
for i in range(-9,10):
    x=i*3.4+R.uniform(-.6,.6)
    if R.random()<.55: crown(x,-17.6,gh(x,-17.6)-.5,R.uniform(1.2,1.9),hedge,2600,AIR,False)
for i,k in ((-3,4.8),(-1,4.2),(2,4.6),(4,5)): x=i*7.42+3.7; crown(x,-6.9,.62+x*.055,k,('#5d8155','#8aa65c','#c4c877'),7000,AIR)
main=things()
# --- the city behind, across the hollow
def far(x,y,w,h,c,pyr=False):
    m=tone(c)
    if pyr: rod((x,y,0),(x,y,h),w*.72,m,1.2); bpy.context.object.rotation_euler[2]=.78; bpy.context.object.data.shade_flat(); return
    box((x,y,h/2),(w,w*.8,h),m,bevel=.01); f=((x-w/2,y-w*.4),(1,0),(0,-1)); 
    for i in range(int(w/7)):
        for j in range(int(h*.62/8)): (Fl if R.random()<.34 else Fg).add(f,3.6+i*7,.3,h-8-j*8,3.8,.4,4.6)
Fl=Bricks(mat('fl','#ffcb88' if night else '#9db6c2',1,1.15 if night else .5,haze=AIR)); Fg=Bricks(tone('#8fa9b8' if not night else '#38345a'))
for x,y,w,h,c in ((-330,900,60,235,'#c9b2ac'),(-262,980,52,285,'#a9b4c0'),(-196,900,48,212,'#dcc3b0'),(-120,1000,58,318,'#b8a6b4'),(-54,930,44,246,'#cfc0b8'),(12,1020,60,338,'#9fb0c0'),(84,930,46,262,'#d9b7a6'),(140,1000,50,300,'#b3b7c4'),(262,950,56,296,'#c8aeb0'),(330,1000,60,262,'#a8b6bd'),(400,930,52,232,'#dcc6b4'),(470,980,60,210,'#b9acb8'),(-410,960,62,204,'#b5b3bd'),(-480,920,50,180,'#d3bcb0')): far(x,y,w,h,c)
far(200,930,44,352,'#f0e3d2',True); Fl.lay(); Fg.lay()
def ridge(y,c,f):
    q=np.linspace(-1100,1100,240); z=f(q); n=len(q); mesh('ridge',[(x,y,-40) for x in q]+[(x,y,a) for x,a in zip(q,z)],[(i,i+1,n+i+1,n+i) for i in range(n-1)],mat('r'+c,c,1,.35 if not night else .1))
ridge(1700,'#a9b9c4' if not night else '#4b4470',lambda x:250+70*np.exp(-((x+500)/260)**2)+90*np.exp(-((x-420)/300)**2)+10*np.sin(x/60))
city=things()-main
# --- close to us: trees that lean in from both sides, and flowers
g=things(); TR=('#4d7350','#7d9f55','#bccb74')
ex,ey=(10.6,-27) if wide else (4.7,-27)
crown(-ex-.6,ey,gh(-ex,ey)-.4,8.6 if wide else 7.2,TR,24000); crown(ex+.9,ey+1,gh(ex,ey)-.4,7.6 if wide else 6.2,TR,22000)
for x,y,k in ((-ex+1.6,-30.5,1.5),(ex-1.2,-31,1.25),(-ex+3.4,-32,.95),(ex-3,-32.4,.8)) if wide else ((-3.1,-30.5,1.2),(3.2,-31,1.05)): crown(x,y,gh(x,y)-.5,k*1.35,hedge,5000,None,False)
for _ in range(90):
    x=R.choice((-1,1))*(ex-R.uniform(-.5,5 if wide else 1.6)); y=R.uniform(-33,-29); z=gh(x,y); h=R.uniform(.25,.6); rod((x,y,z),(x,y,z+h),.01,tone('#6f8f4f')); ball((x,y,z+h),R.uniform(.035,.065),tone(('#f6e4c0','#e98d6a','#f2c25e','#d98aa0')[int(R.integers(4))]))
near=things()-g
if not night: light('SUN',(50,-55,58),(0,0,5),3.1,'#ffe3b8',.02); light('SUN',(-50,-50,40),(0,0,0),.6,'#a9c6e6',.6); air('#a9cbe0',.85)
else:
    light('SUN',(-40,-50,60),(0,0,5),.62,'#9ca4e6',.05); air('#4b4580',.42); light('POINT',(H['p'][0],-1.6,H['p'][2]),(0,0,0),190,'#ffb464',.5)
if wide: c=camera((0,-46,3.4),(0,0,3.4),40,(0,.13))
else: c=camera((0,-46,3.4),(0,0,3.4),96,(0,.38))
print('window',spot(H['p']),'ground',spot((0,-17,.6)),flush=True)
show={'main':main,'city':city,'near':near,'all':things()}[part]
for o in things():
    if o not in show and o.type in ('MESH','CURVE'): o.visible_camera=False
shoot(out,True)
