"""New York, the last morning of July: blue sky, one side of the street in the sun, a tower at the end, the exchange with its columns. Simplified. usage: wall.py out wide|tall scale samples main|cab|all"""
import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cast import *
out,shape,part,s=setup(); wide=shape=='wide'; HZ=('#bcd8e6',45,330); T=lambda c,r=.9,e=0,**k: paint(c,r,e,haze=HZ,**k)
ST=[('#d9b28c','#b98c6c'),('#a9685a','#87504a'),('#f2d3a4','#d9ae7c'),('#8f6a72','#73535f'),('#e6bd8a','#c79868')]
def block(x0,x1,y0,y1,h,k,seed,side,step=None):
    r=np.random.default_rng(seed); a,b=ST[k]; box(((x0+x1)/2,(y0+y1)/2,h/2),(x1-x0,y1-y0,h),T(a,vary=.04,scale=.3)); G,L,C,D=Bricks(T('#4f6f92',.3)),Bricks(T('#ffd392',1,.8)),Bricks(T(a)),Bricks(T(b))
    fs=[frame((side_x:=(x1 if side<0 else x0),y0),(side_x,y1),(-side,0)),frame((x0,y0),(x1,y0),(0,-1))]
    for f,ln in fs:
        n=max(2,int(ln/2.1)); bw=ln/n
        for j in range(int((h-6)/2.9)):
            z=6.4+j*2.9
            for i in range(n):
                if r.random()<.97: (L if r.random()<.04 else G).add(f,(i+.5)*bw,-.02,z,1.05,.12,1.8); C.add(f,(i+.5)*bw,.1,z-1.0,1.4,.28,.16)
            if j%4==3: C.add(f,ln/2,.18,z+1.45,ln+.4,.5,.3)
        for i in range(n+1): D.add(f,i*bw,.06,h/2+2,.3,.2,h-4.5)
        for z,o,q in ((4.7,.4,.5),(h-.2,.8,.7),(h-1.1,.45,.4)): C.add(f,ln/2,o/2,z,ln+o,o+.1,q)
        for i in range(n): (L if r.random()<.55 else G).add(f,(i+.5)*bw,0,2.3,1.45,.14,3.2)
    for q in (G,L,C,D): q.lay()
    if step: m=step; block2=box(((x0+x1)/2,(y0+y1)/2+1,h+m/2),((x1-x0)*.7,(y1-y0)*.7,m),T(a)); g=Bricks(T('#5a7898',.4)); [g.add(((x0+(x1-x0)*.15,y0+1+(y1-y0)*.15),(1,0),(0,-1)),1+i*1.9,.0,h+2+j*2.8,.95,.1,1.7) for i in range(int((x1-x0)*.7/1.9)) for j in range(int(m/2.8))]; g.lay()
ground=T('#77758a',.8,vary=.08,scale=.8); box((0,70,-.05),(200,220,.1),ground); K=6.6
for q in (-1,1): box((q*(K+30),70,.08),(60-.0,220,.18),T('#cdbcb6',vary=.05,scale=1.2))
for i in range(9): box((0,-6+i*.0,.012),(.01,.01,.001),ground)
for i in range(8): box((-5.2+i*1.5,3.2,.012),(.85,2.6,.012),T('#f3e2cb'),bevel=.001)
XL=-11.; XR=11.
block(-34,XL,6,20,42,1,3,-1,14); block(-36,XL,21,38,58,0,4,-1,20); block(-38,XL,39,62,40,3,5,-1); block(-40,XL,63,92,74,2,6,-1,18)
block(XR,34,36,56,52,3,8,1,16); block(XR,36,57,84,38,2,9,1); block(XR,40,85,120,66,1,10,1,20); block(XR-1,40,-18,3.5,34,4,11,1)
# a tower of our own at the end of the street, in steps, with ribs of light stone and a needle
P,Q=T('#f3d9ae'),T('#d3a878'); Gl,Ri=Bricks(T('#5d80a2',.35)),Bricks(P)
z=0
for w,h in ((21,20),(16.5,42),(12.5,12),(9,7),(6,4)):
    box((.6,140,z+h/2),(w,w,h),Q); box((.6,140,z+h),(w+.7,w+.7,.7),P); f_=((.6-w/2,140-w/2),(1,0),(0,-1)); n=max(2,int(w/1.9))
    for i in range(n): Gl.add(f_,(i+.5)*w/n,.02,z+h/2-.3,.95,.12,h-1.6)
    for i in range(n+1): Ri.add(f_,i*w/n,.2,z+h/2,.62,.5,h)
    z+=h
Gl.lay(); Ri.lay(); rod((.6,140,z),(.6,140,z+6),2.0,P,1.0); rod((.6,140,z+6),(.6,140,z+19),.42,T('#cfd3d8'),.06)
# the exchange: steps, six columns, a pediment, tall lit windows, long flags
C=T('#fbeed8',vary=.03); D=T('#e2c49e'); f,ln=frame((XR,5),(XR,35),(-1,0)); B1,B2,Lw=Bricks(C),Bricks(D),Bricks(T('#54718f',.3)); B1.add(f,ln/2,-6,10,ln,12,20.4)
for i in range(7): B1.add(f,ln/2,1.75-i*.24,.15+i*.24,ln-1,.5,.26)
B1.add(f,ln/2,.6,3.9,ln,2.6,.7); B2.add(f,ln/2,.35,2.6,ln-.6,1.6,2.4)
for i in range(5): Lw.add(f,ln*(i+.5)/5,1.2,2.5,2.0,.1,2.2)
for i in range(7):
    q=2.2+(ln-4.4)*i/6; p=lambda y,z: (f[0][0]+f[2][0]*y,f[0][1]+q,z); rod(p(1.25,4.4),p(1.25,14.6),.62,C,.52); [rod(p(1.25,z),p(1.25,z+.4),w,C) for z,w in ((4.2,.78),(14.4,.66))]; B1.add(f,q,1.25,15.0,1.7,1.5,.5)
    if i<6: Lw.add(f,q+(ln-4.4)/12,.05,9.4,2.5,.1,8.6); [B2.add(f,q+(ln-4.4)/12,.12,z,2.6,.1,.14) for z in (6.4,8.6,10.8,12.6)]; B2.add(f,q+(ln-4.4)/12,.12,9.4,.12,.1,8.6)
B1.add(f,ln/2,.9,15.9,ln+.8,2.7,1.3); B2.add(f,ln/2,1.0,16.7,ln+1.6,3.2,.4); [b.lay() for b in (B1,B2,Lw)]
y0,y1=f[0][1]-.6,f[0][1]+ln+.6; xf=XR-2.2
mesh('ped',[(xf,y0,16.9),(xf,y1,16.9),(xf,(y0+y1)/2,21.6),(xf+4,y0,16.9),(xf+4,y1,16.9),(xf+4,(y0+y1)/2,21.6)],[(0,1,2),(3,5,4),(0,2,5,3),(1,4,5,2)],C); 
for a,b in (((y0-.2,16.9),((y0+y1)/2,21.8)),((y1+.2,16.9),((y0+y1)/2,21.8))): rod((xf-.2,*a),(xf-.2,*b),.24,D)
for i in range(9): q=y0+4+(y1-y0-8)*i/8; h=1.0+2.0*(1-abs(i-4)/4.4); loft([(xf-.25,q,17.1+z*h,w,.2) for z,w in ((0,.34),(.5,.3),(.8,.36),(.9,.14),(1,.16))],D,12)
def flag(x,y,z,cols,w=2.2,h=5.4):
    n=len(cols)
    for i,c in enumerate(cols):
        v=[];K_=9
        for j in range(K_+1):
            t=j/K_
            for u in (i/n,(i+1)/n): v.append((x-.25*math.sin(t*4+y),y-w/2+u*w+.12*math.sin(t*5+u*3),z-t*h))
        mesh('flag',v,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(K_)],T(c),True)
for i,c in enumerate((('#e8694c','#fbeeda'),('#f2b04e','#fbeeda'),('#5f9c86','#fbeeda'))): q=9.5+i*10.5; rod((XR-1.4,q,14.6),(XR-3.4,q,15.2),.07,T('#8a6a4a')); flag(XR-3.2,q,15.0,c)
for i in range(4): flag(XL+1.0,12+i*13,17-R.uniform(0,2),(str(R.choice(['#c4574a','#3f5f8c','#e6b04f','#5f8f86'])),'#fbeeda'),1.7,3.6)
# street things
for i,(y,c) in enumerate(((8,'#c4574a'),(12.5,'#e6b04f'),(17,'#3f7f7a'),(23,'#c4574a'),(28,'#e9d8b6'),(33,'#5f6fa0'),(41,'#d9785a'),(47,'#3f7f7a'),(54,'#e6b04f'))):
    mesh('awn',[(XL,y-1.7,4.1),(XL,y+1.7,4.1),(XL+1.7,y+1.7,3.2),(XL+1.7,y-1.7,3.2),(XL+1.7,y+1.7,2.9),(XL+1.7,y-1.7,2.9)],[(0,1,2,3),(3,2,4,5)],T(c)); [mesh('st',[(XL+.01,y-1.7+k*.85,4.12),(XL+.01,y-1.7+k*.85+.4,4.12),(XL+1.71,y-1.7+k*.85+.4,3.22),(XL+1.71,y-1.7+k*.85,3.22)],[(0,1,2,3)],T('#fbeeda')) for k in range(4)]
    if i%3==1: box((XL+.8,y+2.2,8.2),(1.1,.16,4.2),T(c))
for x,y in ((-K-.3,5.6),(K+.3,5.6),(-K-.3,37),(K+.3,37)):
    q=-np.sign(x); M=T('#3f4654'); rod((x,y,0),(x,y,6.2),.09,M); rod((x,y,6),(x+q*3.2,y,6.3),.06,M); box((x+q*3.1,y,5.7),(.36,.34,1.05),T('#e0a93c'),bevel=.05); [ball((x+q*3.1,y-.19,5.7+d),(.12,.05,.12),T(c,.6,e)) for d,c,e in ((.32,'#7a3a34',0),(0,'#8a6a30',0),(-.32,'#7fe0a0',1.6))]
for y in (9,26,43,60):
    for x in (-K-.6,K+.6): rod((x,y,0),(x,y,5),.07,T('#4a4a4c')); tube([(x,y,5),(x-np.sign(x)*.5,y,5.5),(x-np.sign(x)*1.2,y,5.4)],.05,T('#4a4a4c')); ball((x-np.sign(x)*1.2,y,5.25),(.24,.24,.14),T('#ffe2ac',1,1.4))
for y in (14,33,52,71): crown(-K-1.4,y,0,6.2,('#4f7f52','#7ba455','#b4c763'),3600,HZ)
for _ in range(74): q=R.choice((-1,1)); tiny(q*R.uniform(K+.8,K+3.4),7+70*R.random()**1.3,.17,R.choice((0,math.pi,.3)),1.05)
for _ in range(9): tiny(R.uniform(-5,5),R.uniform(2.3,4.2),.02,R.choice((1.5,-1.5))+R.uniform(-.2,.2),1.05)
def car(x,y,c,turn=0,cab=True):
    with group((x,y,0),turn,1.):
        P=paint(c,.45) if y<0 else T(c,.45); Gs=T('#5d6f82',.2); box((0,0,.62),(1.85,4.5,.62),P,bevel=.2); box((0,.25,1.16),(1.6,2.5,.62),Gs,bevel=.22); [box((a,b,1.16),(.05,.1,.6),P,bevel=.02) for a in (-.79,.79) for b in (-.75,.3,1.3)]; [box((a,b,.62),(.02,.03,.5),paint('#a8742c'),bevel=.004) for a in (-.93,.93) for b in (-.75,.3,1.3)]; [box((a,.25,.7),(.03,3.9,.1),paint('#3a3440'),bevel=.01) for a in (-.93,.93)] if cab else 0; box((0,.25,1.46),(1.45,2.0,.08),P,bevel=.05)
        for a in (-.93,.93):
            for b in (-1.4,1.45): bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=.36,depth=.22,location=(a,b,.36),rotation=(0,math.pi/2,0)); take(paint('#33303a')); bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=.2,depth=.24,location=(a,b,.36),rotation=(0,math.pi/2,0)); take(paint('#cbbfb4'))
        if cab: box((0,.2,1.6),(.7,.24,.22),paint('#fff0c4',1,1.),bevel=.04)
        for a in (-.62,.62): box((a,-2.24,.72),(.34,.06,.16),paint('#d8443a',1,.7)); box((a,2.24,.7),(.36,.06,.2),paint('#fff1cd',1,1.2))
for x,y,c in ((3.2,16,'#f0b43c'),(-3.1,24,'#f0b43c'),(3.1,31,'#5f6f86'),(-3.2,42,'#f0b43c'),(3.2,48,'#f0b43c'),(-3.,58,'#b5473c'),(3.2,66,'#f0b43c'),(-.1,21,'#f0b43c'),(-3.3,11.5,'#f0b43c'),(-.2,37,'#e9e2d6'),(-3.1,72,'#f0b43c')): car(x,y,c,0,c=='#f0b43c')
for x,y in ((-8.4,8.6),(8.3,29)): rod((x,y,.1),(x,y,1.1),.34,T('#5f8f6a'),.3)
main=things(); car(-1.8 if wide else .2,-1.0,'#f0b43c',math.pi/2); cab=things()-main
light('SUN',(-9,-13.5,12.5),(0,0,0),4.6,'#ffd9a0',.01); light('SUN',(6,-6,14),(0,8,2),.7,'#a9c4ea',.6); air('#8fb0dc',.85)
if wide: camera((-3.4,-10.5,2.3),(1.2,20,6.9),23)
else: camera((-2.4,-10.5,2.3),(1.0,20,8.6),29)
print('door',spot((XR-1.4,20,2.4)),'ped',spot((xf,20,19)),'cab',spot((0,-1,0)),'m',round(spot((1,-1,.4))[0]-spot((0,-1,.4))[0],4),flush=True)
for o in things():
    if part=='main' and o in cab or part=='cab' and o not in cab: o.visible_camera=False
if part=='main':
    for o in cab: o.hide_render=o.type!='EMPTY'
shoot(out,True)
