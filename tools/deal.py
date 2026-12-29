"""The deal that never closed: two glass towers in the rain and a bridge between them that is one piece short. usage: deal.py out wide|tall scale samples far|main|piece|all"""
import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cast import *
out,shape,part,s=setup(); wide=shape=='wide'; HZ=('#a9a7bd',60,330); T=lambda c,r=.9,e=0,**k: paint(c,r,e,haze=HZ,**k)
def tower(cx,cy,w,d,h,turn,fin,glass,seed,floor=1.35,bay=1.15,p=.2,cap=True):
    r=np.random.default_rng(seed); q=np.array([(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]); c_,s_=math.cos(turn),math.sin(turn); q=[(cx+a*c_-b*s_,cy+a*s_+b*c_) for a,b in q]
    F=Bricks(T(fin)); G=[Bricks(T(g,.25)) for g in glass]; L=Bricks(T('#ffc27a',1,1.0)); L2=Bricks(T('#ffe0ae',1,1.1)); Sl=Bricks(T('#5d5a7c'))
    box((cx,cy,h/2-30),(w-.3,d-.3,h+60),T('#4c4a6b'),(0,0,turn))
    for k in range(4):
        a,b=q[k],q[(k+1)%4]; f,ln=frame(a,b,((a[0]+b[0])/2-cx,(a[1]+b[1])/2-cy)); n=int(ln/bay); bw=ln/n
        for j in range(-16,int(h/floor)):
            z=(j+.5)*floor; glow_=r.random()<.3
            for i in range(n):
                on=r.random()<(p*2.4 if glow_ else p*.25); (((L if r.random()<.7 else L2) if on else G[r.integers(len(G))])).add(f,(i+.5)*bw,-.06,z,bw*.93,.14,floor*.78)
            Sl.add(f,ln/2,.02,j*floor,ln,.18,floor*.2)
        for i in range(n+1): F.add(f,i*bw,.13,h/2-11,.13,.3,h+22)
        if cap: F.add(f,ln/2,.1,h+.5,ln+.3,.5,1.4)
    for b in [F,L,L2,Sl]+G: b.lay()
    return q
AX,BX=(-15.5,14.5) if wide else (-8.6,8.6)
tower(AX,30,15 if wide else 10,14,62,.0,'#b8707a',('#5c6d8f','#6c7fa0','#52607f'),2); tower(BX,31,11 if wide else 8.6,13,41,.0,'#e6bfa0',('#6f86a2','#7f97ac','#5f7494'),5)
box((AX+2,31,65),(5,5,5),T('#8b5a6b'),bevel=.1); rod((AX+2,31,67),(AX+2,31,78),.12,T('#8b5a6b')); box((BX,31,43),(4,5,3),T('#c79f8b'),bevel=.1)
# roof garden on the smaller tower
for i in range(9): crown(BX-4+i*1.0,25.5+R.uniform(0,2),41.6,R.uniform(1.6,2.8),('#7f8a62','#a08a58','#c98a5a'),700)
# the bridge: a glazed steel box, from each side towards the middle, with a gap
BZ=24.5; e0=AX+(7.5 if wide else 5); e1=BX-(5.5 if wide else 4.3); gap=3.9 if wide else 3.0; mid=(e0+e1)/2; W_,De=Bricks(T('#f0d9bf')),Bricks(T('#8d5566')); Gl=Bricks(T('#ffcf92',1,.95)); 
def span(x0,x1,z=BZ,y=24.6):
    n=max(1,int(round((x1-x0)/1.3))); bw=(x1-x0)/n; F=((0,y),(1,0),(0,-1))
    for z_,h in ((z-1.55,.42),(z+1.55,.36)): W_.add(F,(x0+x1)/2,0,z_,x1-x0,3.0,h)
    Gl.add(F,(x0+x1)/2,-.6,z,x1-x0-.1,1.4,2.7); De.add(F,(x0+x1)/2,1.2,z-.95,x1-x0,.08,.09)
    for i in range(n+1): W_.add(F,x0+i*bw,1.4,z,.17,.2,2.8)
    for i in range(n): a=(x0+i*bw,y-1.42,z-1.3 if i%2 else z+1.3); b=(x0+(i+1)*bw,y-1.42,z+1.3 if i%2 else z-1.3); rod(a,b,.07,T('#f0d9bf'))
span(e0,mid-gap/2); span(mid+gap/2,e1)
for x,q in ((mid-gap/2,1),(mid+gap/2,-1)):
    for z in (BZ-1.4,BZ-.5,BZ+.6,BZ+1.4): rod((x,23.4,z),(x+q*R.uniform(.3,.65),23.4,z),.05,T('#c9604f'))
    box((x+q*.1,23.05,BZ-1.2),(.12,.1,.5),T('#ffb14a',1,1.6))
for b in (W_,De,Gl): b.lay()
# two people waiting at the two ends, dark against the light
for x,q in ((mid-gap/2-.6,1),(mid+gap/2+.6,-1)): 
    ball((x,23.0,BZ+.62),(.17,.14,.2),T('#3a2f4a')); loft([(x,23.0,BZ-1.3+z,a,b) for z,a,b in ((0,.16,.12),(.8,.18,.14),(1.45,.27,.16),(1.65,.12,.1))],T('#3a2f4a'),14)
main=things()
# --- the last piece, hanging from a crane somewhere above
W_,De,Gl=Bricks(T('#f0d9bf')),Bricks(T('#8d5566')),Bricks(T('#ffcf92',1,.95)); PZ=BZ+(9.5 if wide else 9.5); g2=gap-.5; span(mid-g2/2,mid+g2/2,PZ)
for b in (W_,De,Gl): b.lay()
for x in (-1,1): rod((mid+x*g2*.42,24.6,PZ+1.7),(mid,24.6,PZ+4.4),.05,T('#4a3f5c'))
box((mid,24.6,PZ+4.7),(.5,.4,.7),T('#c9604f'),bevel=.08); rod((mid,24.6,PZ+4.9),(mid,24.6,PZ+70),.05,T('#4a3f5c'))
piece=things()-main; g=things()
# --- the city behind, sinking in the rain
r=np.random.default_rng(9)
for i in range(74):
    y=r.uniform(70,300); x=r.uniform(-.62,.62)*(y+34)*(1 if wide else .55); 
    if y<95 and abs(x)<8: continue
    h=r.uniform(12,44)*(1.2 if abs(x)>14 else .8); w=r.uniform(7,13); c=str(r.choice(['#8a86a5','#9b8fa9','#7f86a3','#a89aa9','#b9a0a4'])); box((x,y,h/2-40),(w,9,h+80),T(c)); Lb=Bricks(T('#ffcd90',1,.9)); Db=Bricks(T('#6d6c90'))
    for j in range(-14 if y<150 else -8,int(h/2)):
        for k in range(int(w/1.4)): 
            q=r.random(); (Lb if q<.13 else Db).add(((x-w/2,y-4.5),(1,0),(0,-1)),.7+k*1.4,.02,1+j*2,.75,.1,1.1) if q<.8 else None
    Lb.lay(); Db.lay()
far=things()-g
light('SUN',(-6,-8,9),(0,4,0),1.5,'#c9c4e6',.6); light('SUN',(9,-3,3),(0,6,0),1.3,'#ffb58c',.3); air('#9aa0c4',.85)
if wide: camera((0,-22,20.5),(0,30,25.2),33)
else: camera((0,-22,19.5),(0,30,25.6),58)
print('gap',spot((mid,23.1,BZ)),'left',spot((mid-gap/2,23.1,BZ)),'piece',spot((mid,23.1,PZ)),flush=True)
show={'far':far,'main':main,'piece':piece,'all':things()}[part]
for o in things():
    if o not in show: o.visible_camera=False
    if part!='all' and o not in show and part!='main': o.hide_render=o.type not in('LIGHT','CAMERA')
shoot(out,True)
