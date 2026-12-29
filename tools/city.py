"""Figma today: San Francisco from the air at blue hour, a light in every window. Simplified. usage: city.py out wide|tall scale samples main|all"""
import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cast import *
out,shape,part,s=setup(); wide=shape=='wide'; HZ=('#b98aa6',60,420); T=lambda c,r=.9,e=0,**k: paint(c,r,e,haze=HZ,**k)
hz=lambda x,y: 7.5*math.exp(-((x+34)/17)**2-((y-46)/20)**2)+5*math.exp(-((x-4)/16)**2-((y-78)/16)**2)+3.2*math.exp(-((x-30)/14)**2-((y-34)/14)**2)
SH=112
X,Y=np.linspace(-150,150,200),np.linspace(-14,SH+4,90); mesh('land',[(x,y,hz(x,y) if y<SH else -1) for y in Y for x in X],[(j*200+i,j*200+i+1,(j+1)*200+i+1,(j+1)*200+i) for j in range(89) for i in range(199)],T('#5a4668',vary=.08,scale=.2),True)
w=T('#7a6d9c',.16); bp=[q for q in w.node_tree.nodes if q.type=='BSDF_PRINCIPLED'][0]; bp.inputs['Specular IOR Level'].default_value=.6; mesh('sea',[(-900,-60,-.3),(900,-60,-.3),(900,1200,-.3),(-900,1200,-.3)],[(0,1,2,3)],w)
W_=[Bricks(T(c,vary=.03)) for c in ('#c99aa0','#b07f92','#e0b3a6','#9a7796','#d6a596','#8a6d92')]; Rf=[Bricks(T(c)) for c in ('#7a5f86','#8f6d8c','#a27c8f')]; Lw=[Bricks(T(c,1,e)) for c,e in (('#ffc070',1.15),('#ffd99a',1.2),('#ff9f6a',.9))]; Dw=Bricks(T('#5a5580',.3)); St=Bricks(T('#ffcf8a',1,.7))
r=np.random.default_rng(5); th=-.2; ct,st=math.cos(th),math.sin(th); U,V=(ct,st),(-st,ct); BL=7.2; BW=5.0
def build(cx,cy,a,b,h,lit=.42):
    z=hz(cx,cy)-1.2; k=r.integers(6); o=(cx-U[0]*a/2-V[0]*b/2,cy-U[1]*a/2-V[1]*b/2); f0=(o,U,(-V[0],-V[1])); W_[k].add(f0,a/2,-b/2,z+(h+1.2)/2,a,b,h+1.2); Rf[r.integers(3)].add(f0,a/2,-b/2,z+h+1.22,a*.86,b*.86,.1)
    if r.random()<.4: W_[k].add(f0,a*r.uniform(.3,.7),-b*r.uniform(.3,.7),z+h+1.4,a*.3,b*.3,.5)
    fl=.52 if h<9 else .6; n=max(1,int(a/.42)); m=max(1,int(b/.42)); oR=(o[0]+U[0]*a,o[1]+U[1]*a); oL=o; near=cy<62
    for fr,ln,c in ((f0,a,n),((oR,V,U),b,m) if cx<0 else ((oL,V,(-U[0],-U[1])),b,m)):
        for j in range(int(h/fl)):
            for i in range(c):
                if near or r.random()<.55: q=r.random(); (Lw[r.choice(3,p=(.55,.3,.15))] if q<lit else Dw).add(fr,(i+.5)*ln/c,.0,z+1.2+(j+.5)*fl,ln/c*.56,.05,fl*.56)
dt=(24,58)
for i in range(-26,27):
    for j in range(-3,24):
        bx,by=i*BL,j*BW+4; cx,cy=bx*U[0]+by*V[0]+4,bx*U[1]+by*V[1]
        if cy>SH-3 or cy<-9 or abs(cx)>(cy+34)*1.15+8: continue
        d=math.hypot((cx-dt[0])/20,(cy-dt[1])/17); 
        if abs(cx+34)<9 and abs(cy-46)<8: 
            for _ in range(7): crown(cx+r.uniform(-3,3),cy+r.uniform(-2,2),hz(cx,cy)-.3,r.uniform(1.5,2.6),('#4f5a5e','#6a6a62','#85706a'),160,HZ,False)
            continue
        x=-BL/2+.7
        while x<BL/2-.9:
            wd=min(r.uniform(1.2,2.5),BL/2-.6-x)
            for q in (-1,1):
                b=BW/2-.75; px,py=x+wd/2,q*(b/2+.12); h=r.uniform(.9,2.1) if d>1 else r.uniform(3,9)+(1-d)*r.uniform(0,15)*(r.random()<.5); 
                if r.random()<.96: build(cx+px*U[0]+py*V[0],cy+px*U[1]+py*V[1],wd-.12,b,h,.36 if d>1 else .46)
            x+=wd
        for q in (-1.5,.5,2.5): St.add(((cx,cy),U,V),q,-BW/2+.02,hz(cx,cy)-1.2+1.75 if False else hz(cx,cy)+.32,.1,.1,.1)
for b in W_+Rf+Lw+[Dw,St]: b.lay()
# the pyramid
px,py,pz=17,60,hz(17,60); Pm=T('#f3d6c6'); mesh('pyr',[(px-2.2,py-2.2,pz),(px+2.2,py-2.2,pz),(px+2.2,py+2.2,pz),(px-2.2,py+2.2,pz),(px,py,pz+30)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],Pm); g=Bricks(T('#ffc98a',1,1.1)); 
for j in range(24): z=1.2+j*.95; q=2.2*(1-z/30); [g.add(((px,py-q),(1,0),(0,-1)),(i-(4)/2)*q*.4,.03,pz+z,q*.26,.05,.42) for i in range(5) if r.random()<.75]
g.lay(); ball((px,py,pz+30.2),.16,T('#fff0c8',1,4))
# a tower on the green hill
rod((-34,46,hz(-34,46)),(-34,46,hz(-34,46)+5),.7,T('#f0cfbf'),.6); [box((-34+.62*math.cos(a),46+.62*math.sin(a),hz(-34,46)+4.3),(.2,.2,.7),T('#ffcf8a',1,1.2),(0,0,a)) for a in np.linspace(math.pi,2*math.pi,6)]
# piers, ferries, the long bridge to the east, far hills
for x in np.arange(-64,66,7.5): box((x,SH+4,.1),(3,9,.9),T('#b98a98'),(0,0,.05)); box((x,SH+4,.8),(2.4,8,.7),T('#d9aea6'),(0,0,.05)); [box((x+q,SH-.6,.8),(.3,.1,.4),T('#ffc98a',1,1.4)) for q in (-.7,0,.7)]
for x,y in ((-34,140),(6,152),(-8,190),(40,176)): box((x,y,.3),(4.5,1.3,.8),T('#f0d3c4'),bevel=.2); box((x,y,1),(3,1,.7),T('#ffd59a',1,1.),bevel=.1)
A,B=np.array([44.,118.]),np.array([150.,250.]); u=(B-A)/np.linalg.norm(B-A); L=np.linalg.norm(B-A); at=lambda d,z:(A[0]+u[0]*d,A[1]+u[1]*d,z); Cc=T('#e6c0b8')
rod(at(-20,5),at(L,5),.35,Cc)
for d in (10,54,98,142): rod(at(d,-1),at(d,17),.5,Cc); ball(at(d,17.4),.35,T('#ff8a6a',1,3))
for d0 in (10,54,98): P=[at(d0+t*44,5.6+11*(2*t-1)**2) for t in np.linspace(0,1,22)]; [rod(a,b,.13,Cc) for a,b in zip(P,P[1:])]; [rod(at(d0+t*44,5),at(d0+t*44,5.6+11*(2*t-1)**2),.06,Cc) for t in np.linspace(.06,.94,14)]; [ball(at(d0+t*44,5.7+11*(2*t-1)**2),.2,T('#ffe0a8',1,2.5)) for t in np.linspace(0,1,17)]
for y,h,c,sd in ((560,30,'#a585ac',3),(420,17,'#96769f',8)):
    q=np.random.default_rng(sd); Xs=np.linspace(-700,700,200); p=q.uniform(0,6,6); Z=h*(.7+.3*sum(np.sin(Xs/90*(1+i*.8)+p[i])/(1+i*.7) for i in range(5))); mesh('r',[(x,y,-2) for x in Xs]+[(x,y+20,max(1,z)) for x,z in zip(Xs,Z)],[(i,i+1,201+i,200+i) for i in range(199)],mat('h'+c,c,.9,haze=('#d9a0a8',200,1500)),True)
light('SUN',(-9,7,3.0),(0,20,0),2.3,'#ff9f7a',.05); light('SUN',(3,-7,8),(0,20,0),1.15,'#a99be0',.6); air('#9a86c4',.8)
if wide: camera((0,-32,30),(2,70,3),30)
else: camera((8,-32,33),(12,70,8),38)
print('pyramid',spot((px,py,pz+30)),'shore',spot((0,SH,0)),'horizon',spot((0,560,0)),flush=True)
shoot(out,True)
