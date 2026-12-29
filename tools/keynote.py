"""Config on stage: a dark hall, bars of light, one small speaker under a very big picture. The picture is our own. usage: keynote.py out wide|tall scale samples main|crowd|all"""
import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cast import *
out,shape,part,s=setup(); wide=shape=='wide'
dk=paint('#2c2350'); box((0,14.4,5),(60,.2,20),dk); box((0,2,-.05),(60,40,.1),paint('#2a2148',.35)); box((0,12.2,.45),(17,4.2,.9),paint('#3a2c5e',.3),bevel=.04); box((0,10.05,.86),(17,.06,.05),paint('#9fc4ff',1,3))
sw,sh=(11.6,5.6) if wide else (7.0,6.6); cz=1.5+sh/2+.35; Y=14
box((0,Y+.12,cz),(sw+.3,.12,sh+.3),paint('#1d1740'))
PAL=('#f0604a','#f7ab45','#33a57a','#8a6fe0','#4aa3ea','#f6bfca','#fff1dc','#4a2546'); g=lambda i,k=1.0: paint(PAL[i],1,k)
def poly(p,m,y): mesh('p',[(x,y,z) for x,z in p],[tuple(range(len(p)))],m)
def arc(x,z,r,a0,a1,m,y,n=40): poly([(x,z)]+[(x+r*math.cos(q),z+r*math.sin(q)) for q in np.linspace(a0,a1,n)],m,y)
# a grid of tiles, each a simple big shape
nx,nz=(4,2) if wide else (2,2); q=sw/nx; h=sh/nz; P=math.pi
tiles=[(0,'c',6),(3,'q',1),(6,'t',0),(2,'h',5),(1,'q',7),(4,'c',6),(7,'a',1),(5,'h',0)] if wide else [(0,'c',6),(3,'q',1),(4,'a',6),(1,'h',7)]
for i,(bg,k,fg) in enumerate(tiles):
    x0=-sw/2+(i%nx)*q; z0=cz-sh/2+(i//nx)*h; e=.0; y=Y; poly([(x0,z0),(x0+q,z0),(x0+q,z0+h),(x0,z0+h)],g(bg,.8),y); m=g(fg,.9); r=min(q,h); mx,mz=x0+q/2,z0+h/2
    if k=='c': arc(mx,mz,r*.4,0,2*P,m,y-.01); arc(mx,mz,r*.2,0,2*P,g(bg,.8),y-.02)
    if k=='q': arc(x0,z0,r*.98,0,P/2,m,y-.01); arc(x0,z0,r*.5,0,P/2,g(bg,.8),y-.02)
    if k=='t': poly([(x0,z0),(x0+q,z0),(x0+q,z0+h)],m,y-.01)
    if k=='h': arc(mx,z0,r*.49,0,P,m,y-.01); arc(mx,z0+h/2,r*.49,0,P,m,y-.01)
    if k=='a': K=r*.72; poly([(mx-K*.45+a*K,mz+K*.5+b*K) for a,b in ((0,0),(1,-.42),(.52,-.6),(.36,-1.08))],m,y-.01)
light('AREA',(0,13.2,cz),(0,0,1.2),760 if wide else 620,'#ffc7b0',sw*.8)
# bars of light on both sides and above
for i in range(9):
    for sx in (-1,1):
        x=sx*(sw/2+1.1+i*.95); box((x,13.6-.42*i,4.6),(.07,.07,7.6),paint(('#8fb8ff','#a99bff','#7fd0ff')[i%3],1,3.2-.2*i))
for i in range(5): box((0,12.6-2.4*i,8.8),(22,.07,.07),paint('#8fa8ff',1,1.7))
for i,x in enumerate(np.linspace(-8,8,9)): rod((x,9,8.6),(x*.98,9.1,8.25),.13,paint('#171232')); light('SPOT',(x,9,8.3),(x*.15,11.6,1),170,'#bcd0ff' if i%2 else '#ffd9b8',.2,spot_size=.5)
# the speaker
with group((0,11.4,.9),0,1.0):
    S=paint('#e2a583',.7); C=paint('#8c3a4a'); L=paint('#33304a')
    for q in (-1,1): tube([(q*.085,0,.92),(q*.11,-.02,.5),(q*.13,0,.05)],.075,L,[1.1,.85,.66]); ball((q*.135,-.06,.045),(.05,.12,.05),paint('#f1e4cb'))
    loft([(0,0,z,a,b) for z,a,b in ((.84,.165,.115),(1.05,.155,.108),(1.2,.18,.115),(1.32,.2,.108),(1.39,.17,.09),(1.455,.062,.058))],C); rod((0,0,1.42),(0,0,1.56),.05,S); ball((0,-.01,1.62),(.088,.1,.12),S)
    [ball((.075*math.sin(t)*math.cos(a),.02+.085*math.sin(t)*math.sin(a),1.655+.09*math.cos(t)),.042,paint('#2d211e')) for t,a in zip(np.arccos(R.uniform(-.2,1,60)),R.uniform(-.1,math.pi+.1,60))]
    tube([(-.17,0,1.36),(-.33,-.05,1.16),(-.45,-.2,1.32)],.05,C); ball((-.47,-.23,1.36),.045,S); tube([(.17,0,1.36),(.32,-.05,1.12),(.36,-.22,1.02)],.05,C); ball((.37,-.26,1.02),.045,S)
main=things()
# --- the audience: rows of heads and shoulders, darker towards us
rows=((6.8,.62),(5.2,.62),(3.7,.6),(2.2,.58),(.8,.54),(-.5,.5))+(() if wide else ((-1.45,.44),)); 
for j,(y,z) in enumerate(rows):
    w=7.5+.95*(y+1); xs=np.arange(-w,w,.74)+R.uniform(-.1,.1)+(j%2)*.37
    for x in xs:
        if R.random()<.06: continue
        t=str(R.choice(['#3a2f5c','#4a3868','#54406a','#3b3a66','#5e4468'])); up=R.random()<.07; k=R.uniform(.95,1.07); X=x+R.uniform(-.08,.08)
        if y<2: k*=1.02
        loft([(X,y,z+q*k,a,b) for q,a,b in ((0,.2,.13),(.2,.2,.13),(.38,.24,.13),(.47,.22,.12),(.53,.13,.09),(.57,.065,.06),(.62,.06,.06))],paint(t),14); hz=z+.75*k; ball((X,y,hz),(.088,.1,.12),paint('#7a5560')); st=R.integers(4); hr=paint(str(R.choice(['#241c38','#33243c','#4a3040','#5e4040','#2b2440'])))
        ball((X,y-.012,hz+.03),(.1,.108,.105),hr)
        if st==1: ball((X,y-.03,hz-.06),(.105,.075,.14),hr)
        if st==2: ball((X,y-.05,hz+.15),.05,hr)
        if st==3: [ball((X+.08*math.cos(a)*math.sin(b),y-.02+.05*math.sin(a),hz+.05+.09*math.cos(b)),.045,hr) for a,b in R.uniform(-1.4,1.4,(16,2))]
        if up: tube([(X+.18,y,z+.45),(X+.27,y,z+.75),(X+.2,y,z+1.12)],.045,paint(t)); box((X+.19,y+.02,z+1.22),(.085,.012,.16),paint('#1d1740'),bevel=.01); box((X+.19,y-.002,z+1.22),(.07,.012,.14),paint('#ffd2b8',1,1.2))
crowd=things()-main
air('#3b2f72',.42); light('AREA',(0,-5,6),(0,6,1),90,'#8a7ae0',6)
if wide: camera((0,-3.4,1.95),(0,14,3.55),25)
else: camera((0,-3.4,2.0),(0,14,3.15),45)
print('screen',spot((-sw/2,Y,cz+sh/2)),spot((sw/2,Y,cz-sh/2)),'speaker',spot((0,11.4,1.9)),flush=True)
for o in things():
    if part=='main' and o in crowd or part=='crowd' and o not in crowd: o.visible_camera=False
shoot(out,part=='crowd')
