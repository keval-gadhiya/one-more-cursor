"""2012: two students, one screen, water in a browser. usage: room.py pool.png out wide|tall scale samples all|back|front"""
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage import *
pool,out,shape,k,samples,part=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4]),int(sys.argv[5]),sys.argv[6]
W,H=(2240,1260) if shape=='wide' else (1260,2240)
s=new(int(W*k),int(H*k),samples); R=np.random.default_rng(7)
BACK=[]; root=s.collection
def mark(): return set(root.objects)
start=mark()
# --- the room
wall=mat('wall','#9a6c78',vary=.07,scale=1.4); wood=mat('wood','#8d5a3f',.6,vary=.16,scale=5); pale=mat('pale','#e9d3b4'); dark=mat('dark','#4a3340')
box((0,2.0,1.6),(9,.1,3.6),wall) if False else None
WX0,WX1,WZ0,WZ1=-1.75,1.75,1.02,2.62
for x0,x1,z0,z1 in ((-4.5,WX0,0,3.6),(WX1,4.5,0,3.6),(WX0,WX1,0,WZ0),(WX0,WX1,WZ1,3.6)): box(((x0+x1)/2,2.05,(z0+z1)/2),(x1-x0,.16,z1-z0),wall,bevel=.001)
box((0,0,3.5),(9,9,.1),mat('ceil','#a57d80')); box((0,0,-.05),(9,9,.1),mat('floor','#6d463c',vary=.1)); box((-3.9,0,1.7),(.1,9,3.6),wall); box((3.9,0,1.7),(.1,9,3.6),wall)
for x in (WX0,-.585,.585,WX1): box((x,1.96,(WZ0+WZ1)/2),(.07,.1,WZ1-WZ0+.06),pale)
for z in (WZ0,2.08,WZ1): box((0,1.96,z),(WX1-WX0+.1,.1,.07),pale)
box((0,1.9,WZ0-.05),(WX1-WX0+.3,.28,.05),pale)
# --- dusk outside: a painted sky, roofs, a steeple and trees
def glow(name,stops,z0,z1,strength):
    m=bpy.data.materials.new(name); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; n.clear(); g=n.new('ShaderNodeNewGeometry'); sp=n.new('ShaderNodeSeparateXYZ'); mr=n.new('ShaderNodeMapRange'); r=n.new('ShaderNodeValToRGB'); e=n.new('ShaderNodeEmission'); o=n.new('ShaderNodeOutputMaterial')
    mr.inputs['From Min'].default_value=z0; mr.inputs['From Max'].default_value=z1; q=r.color_ramp.elements; q[0].color=rgb(stops[0][1]); q[1].color=rgb(stops[-1][1])
    for p,c in stops[1:-1]: q.new(p).color=rgb(c)
    e.inputs[1].default_value=strength; l.new(g.outputs['Position'],sp.inputs[0]); l.new(sp.outputs['Z'],mr.inputs[0]); l.new(mr.outputs[0],r.inputs[0]); l.new(r.outputs[0],e.inputs[0]); l.new(e.outputs[0],o.inputs[0]); return m
mesh('sky',[(-30,30,-6),(30,30,-6),(30,30,22),(-30,30,22)],[(0,1,2,3)],glow('dusk',((0,'#f6b98a'),(.35,'#f2a988'),(.55,'#c98a93'),(1,'#6f6488')),0,14,1.))
def flat(c): return mat('f'+c,c,1,.55)
far,near,lit=flat('#a87584'),flat('#6d4c63'),mat('lit','#ffd48a',1,1.6)
for i in range(26):
    x=-22+i*1.75+R.uniform(-.4,.4); h=R.uniform(.7,2.0); w=R.uniform(1.3,2.0); m=far if i%2 else near; y=24 if i%2 else 20
    box((x,y,h/2-1),(w,1,h+2),m,bevel=.001); mesh('roof',[(x-w/2-.1,y-.5,h),(x+w/2+.1,y-.5,h),(x,y-.5,h+w*.42)],[(0,1,2)],m)
    if not i%2:
        for _ in range(3): a=x+R.uniform(-.4,.4)*w; b=R.uniform(.3,max(.4,h-.3)); box((a,y-.55,b),(.16,.05,.25),lit,bevel=.001)
box((-5.2,22,1.2),(.95,1,5.6),near,bevel=.001); box((-5.2,21.6,4.0),(1.15,1,.14),near,bevel=.001); mesh('spire',[(-5.72,21.4,4.05),(-4.68,21.4,4.05),(-5.2,21.4,6.3)],[(0,1,2)],near); box((-5.2,21.4,3.4),(.24,.05,.5),lit,bevel=.001)
for _ in range(9):
    x=R.uniform(-13,13); 
    for _ in range(7): ball((x+R.normal(0,.7),15+R.normal(0,.3),.35+R.uniform(-.4,.8)),R.uniform(.3,.6),near)
# --- shelves, pictures and a hanging plant on the walls
box((2.85,1.75,1.55),(1.5,.32,.05),wood); box((2.85,1.75,2.2),(1.5,.32,.05),wood)
def books(x0,x1,z,y=1.72):
    x=x0
    while x<x1:
        w=R.uniform(.03,.065); h=R.uniform(.2,.33); c=R.choice(['#d9694a','#e6b04f','#5f8f86','#efe0c4','#7b5877','#b9804f','#92a06b']); box((x+w/2,y,z+h/2+.03),(w,.2,h),mat('bk',str(c)),(0,R.uniform(-.03,.03),0),.004); x+=w+.004
books(2.15,2.95,1.55); books(2.6,3.5,2.2); 
def plant(x,y,z,n,L,pot):
    rod((x,y,z),(x,y,z+.17),.075,mat('pot',pot),.1); g=[mat('g1','#5f8a5c'),mat('g2','#89a765')]
    for i in range(n):
        a=R.uniform(0,6.28); l=L*R.uniform(.6,1.1); p=[np.array([x+math.cos(a)*q*l*.75,y+math.sin(a)*q*l*.5,z+.17+l*(1.1*q-.95*q*q)]) for q in np.linspace(0,1,7)]; sd=np.array([-math.sin(a),math.cos(a),0])
        v=[];f=[]
        for j,q in enumerate(p): w=.035*math.sin(math.pi*min(1,(j+.6)/6.6)); v+=[q-sd*w,q+sd*w]
        f=[(2*j,2*j+1,2*j+3,2*j+2) for j in range(6)]; mesh('leaf',v,f,g[i%2],True)
plant(3.2,1.72,1.58,16,.42,'#d9785a'); plant(-1.45,1.86,1.02,18,.42,'#efe0c4'); plant(1.5,1.86,1.02,12,.3,'#5f8f86')
def picture(x,z,w,h,c,sun): box((x,1.95,z),(w,.04,h),pale); box((x,1.925,z),(w-.09,.02,h-.09),mat('pc',c)); ball((x+w*.1,1.92,z+h*.08),(w*.17,.01,w*.17),mat('ps',sun))
picture(-2.55,1.95,.62,.8,'#5f8f86','#f0c26a'); picture(-3.3,1.75,.5,.62,'#e08a63','#f6e7cc')
back=mark()-start; start2=mark()
# --- desk
DZ=.76; box((0,.62,DZ-.03),(3.7,.95,.06),wood,bevel=.015)
for x in (-1.75,1.75): box((x,.62,.36),(.08,.8,.72),wood)
# the screen: the brightest thing in the room
MW,MH=1.06,.645; mz=DZ+.2+MH/2; my=.86
box((0,my+.035,mz),(MW+.06,.05,MH+.06),dark,bevel=.02); rod((0,my+.05,DZ),(0,my+.05,mz),.03,dark); box((0,my,DZ+.012),(.36,.24,.02),dark)
o=mesh('screen',[(-MW/2,my,mz-MH/2),(MW/2,my,mz-MH/2),(MW/2,my,mz+MH/2),(-MW/2,my,mz+MH/2)],[(0,1,2,3)],None); u=o.data.uv_layers.new()
for i,q in enumerate(((0,0),(1,0),(1,1),(0,1))): u.data[i].uv=q
m=bpy.data.materials.new('scr'); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; n.clear(); t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath(pool)); e=n.new('ShaderNodeEmission'); e.inputs[1].default_value=1.15; oo=n.new('ShaderNodeOutputMaterial'); l.new(t.outputs[0],e.inputs[0]); l.new(e.outputs[0],oo.inputs[0]); o.data.materials.append(m)
box((.03,.5,DZ+.012),(.44,.15,.022),pale,bevel=.008)
for r in range(4):
    for c in range(12): box((.03-.193+c*.035,.45+r*.034,DZ+.027),(.028,.026,.01),mat('key','#fff7e6') if (r+c)%7 else mat('key2','#d9785a'),bevel=.004)
def mug(x,y,c): rod((x,y,DZ),(x,y,DZ+.1),.042,mat('mug',c)); tube([(x+.04,y,DZ+.08),(x+.078,y,DZ+.05),(x+.04,y,DZ+.02)],.008,mat('mug',c))
mug(-1.12,.5,'#e6b04f'); mug(.98,.72,'#d9694a')
z=DZ
for w,h,c in ((.34,.05,'#5f8f86'),(.3,.04,'#efe0c4'),(.32,.06,'#d9694a'),(.26,.035,'#e6b04f')): box((-1.42,.78,z+h/2),(w,.24,h),mat('bk',c),(0,0,R.uniform(-.2,.2)),.006); z+=h
for i in range(5): box((1.13+R.uniform(-.1,.1),.42+R.uniform(-.05,.05),DZ+.003+i*.003),(.21,.29,.002),mat('paper','#fff3dc'),(0,0,R.uniform(-.4,.4)),.0005)
# a warm lamp
lx=1.5; brass=mat('brass','#e6a64a',.4); rod((lx,.8,DZ),(lx,.8,DZ+.025),.1,brass); rod((lx,.8,DZ),(lx+.1,.82,DZ+.42),.012,brass); rod((lx+.1,.82,DZ+.42),(lx-.12,.72,DZ+.66),.012,brass); rod((lx-.09,.735,DZ+.68),(lx-.2,.67,DZ+.52),.045,brass,.125); ball((lx-.19,.675,DZ+.535),.05,mat('bulb','#ffe2a6',1,14))
# --- two people, seen from behind
def loft(rings,m,seg=36):
    v=[];f=[]
    for cx,cy,cz,a,b in rings:
        for i in range(seg): t=2*math.pi*i/seg; ct,st=math.cos(t),math.sin(t); v.append((cx+a*math.copysign(abs(ct)**.86,ct),cy+b*math.copysign(abs(st)**.86,st),cz))
    n=len(rings)
    for j in range(n-1):
        for i in range(seg): f.append((j*seg+i,j*seg+(i+1)%seg,(j+1)*seg+(i+1)%seg,(j+1)*seg+i))
    f+= [tuple(range(seg))[::-1],tuple((n-1)*seg+i for i in range(seg))]; o=mesh('body',v,f,m,True); q=o.modifiers.new('s','SUBSURF'); q.levels=q.render_levels=2; return o
SK=mat('skin','#e2a583',.7)
def person(x,y,turn,shirt,shade,hair,style,hands,lean=.13):
    c=mat('shirt',shirt,vary=.05,scale=9); c2=mat('shade',shade); L=lambda z: y+lean*max(0,z-.5)/.6
    loft([(x,L(z),z,a,b) for z,a,b in ((.44,.19,.145),(.52,.195,.15),(.66,.178,.13),(.8,.187,.128),(.94,.21,.128),(1.03,.222,.115),(1.085,.195,.095),(1.12,.125,.078),(1.145,.075,.066))],c)
    hx,hy,hz=x+turn*.02,L(1.12)+.035,1.325
    rod((x,L(1.1),1.08),(hx,hy,hz-.05),.056,SK,.052)
    tube([(x-.115,L(1.1)+.05,1.115),(x-.085,L(1.1)-.055,1.105),(x,L(1.1)-.1,1.07),(x+.085,L(1.1)-.055,1.105),(x+.115,L(1.1)+.05,1.115)],.036,c2)
    ball((hx,hy,hz),(.084,.102,.124),SK,(-.12,0,-turn*.5))
    for sx in (-1,1): ball((hx+sx*.083,hy+.005,hz-.012),(.013,.024,.033),SK,(0,0,sx*.35))
    # hair: overlapping locks that start at the crown
    H=[mat('h%d'%i,q) for i,q in enumerate(hair)]; ball((hx,hy-.012,hz+.022),(.086,.1,.112),H[0],(-.12,0,0)); n=520 if style=='wavy' else 620
    for i in range(n):
        a=R.uniform(0,2*math.pi); t=R.uniform(.02,1)**.7*(1.95 if math.sin(a)<.15 else 1.15); L0=R.uniform(.05,.085) if style=='wavy' else R.uniform(.035,.055)
        d=np.array([math.sin(t)*math.cos(a),math.sin(t)*math.sin(a),math.cos(t)]); p=np.array([hx,hy-.008,hz+.02])+d*np.array([.088,.103,.114]); down=np.array([math.cos(t)*math.cos(a),math.cos(t)*math.sin(a),-math.sin(t)])
        sd=np.cross(d,down); v=[];w0=.011 if style=='wavy' else .008; ph=R.uniform(0,6); am=.012 if style=='wavy' else .003
        for j in range(6):
            q=j/5; w=w0*math.sin(math.pi*(.12+.86*q)); r=p+down*L0*q+d*(.016*math.sin(q*2.6)*(1.5 if style=='wavy' else .7)+.003)+sd*am*math.sin(ph+q*5); v+=[r-sd*w,r+sd*w]
        mesh('lock',v,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(5)],H[min(len(H)-1,int(R.random()**1.5*len(H)))],True)
    for sx,hand in zip((-1,1),hands):
        sh=(x+sx*.19,L(1.04),1.035); el=(x+sx*.285,y+.2 if hand[2]<.9 else y+.3,.80 if hand[2]<.9 else .98); tube([sh,((sh[0]+el[0])/2+sx*.02,(sh[1]+el[1])/2,(sh[2]+el[2])/2),el,tuple((np.array(el)+np.array(hand))/2),hand],.062,c,[1.05,.95,.82,.72,.6])
        ball(hand,(.036,.05,.026),SK); e=np.array(hand)-np.array(el); e/=np.linalg.norm(e)
        for j in range(4): rod(np.array(hand)+np.array([(j-1.5)*.016,0,0]),np.array(hand)+e*.085+np.array([(j-1.5)*.018,0,-.012]),.0095,SK,.007)
def chair(x,y,c):
    m=mat('chair',c,.6)
    for sx in (-1,1): rod((x+sx*.2,y-.2,0),(x+sx*.215,y-.27,.98),.02,m)
    for z in (.62,.76,.9): tube([(x-.21,y-.24-z*.02,z),(x,y-.29-z*.02,z+.012),(x+.21,y-.24-z*.02,z)],.024,m)
    box((x,y,.45),(.46,.44,.04),m)
person(-.5,-.22,.5,'#e0704e','#b9553c',('#4b2f26','#6b4433','#85583f'),'wavy',((-.72,.42,.79),(-.17,.55,1.02)))
person(.56,-.22,-.5,'#e9d8b6','#c9b48e',('#33241f','#4b352b','#5f4436'),'short',((.2,.42,.79),(.36,.44,.79)),.17)
chair(-.5,-.22,'#5a7f72'); chair(.56,-.22,'#5a7f72')
front=mark()-start2
# --- light: screen, lamp, dusk, and ripples of pool light on the walls
light('AREA',(0,my-.03,mz),(0,-2,mz+.12),13,'#8fe6d6',.85); light('POINT',(lx-.2,.64,DZ+.47),(0,0,0),11,'#ffb968',.06); light('AREA',(0,3,3.0),(0,0,.8),34,'#ffb596',3.2)
light('AREA',(0,-4.2,2.3),(0,.6,1.3),62,'#f5bfae',4.); light('AREA',(-1.6,1.2,3.3),(-1.6,1.9,1.6),7,'#ffb9a0',1.6)
q=light('SPOT',(0,.35,1.85),(0,2.4,2.75),300,'#7fe8d2',.004,spot_size=2.6,spot_blend=.8); d=q.data; d.use_nodes=True; n,l=d.node_tree.nodes,d.node_tree.links; e=n['Emission']; g=n.new('ShaderNodeTexCoord'); a=n.new('ShaderNodeTexVoronoi'); a.feature='SMOOTH_F1'; a.inputs['Scale'].default_value=15; nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=3; mx=n.new('ShaderNodeMixRGB'); mx.inputs[0].default_value=.16; pw=n.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=4
l.new(g.outputs['Normal'],mx.inputs[1]); l.new(g.outputs['Normal'],nz.inputs[0]); l.new(nz.outputs['Color'],mx.inputs[2]); l.new(mx.outputs[0],a.inputs['Vector']); ml=n.new('ShaderNodeMath'); ml.operation='MULTIPLY'; ml.inputs[1].default_value=1.5; l.new(a.outputs['Distance'],ml.inputs[0]); l.new(ml.outputs[0],pw.inputs[0]); l.new(pw.outputs[0],e.inputs[1])
bg=s.world.node_tree.nodes['Background']; bg.inputs[0].default_value=rgb('#8a6274'); bg.inputs[1].default_value=.5
if shape=='wide': camera((.0,-3.25,1.62),(.0,.9,1.52),31)
else: camera((.02,-3.9,1.62),(.03,.9,1.72),50)
print('screen',[spot(p) for p in ((-MW/2,my,mz+MH/2),(MW/2,my,mz+MH/2),(MW/2,my,mz-MH/2),(-MW/2,my,mz-MH/2))],'heads',spot((-.5,-.1,1.5)),spot((.56,-.1,1.5)))
# For the page, the people and desk are a layer of their own, lit by the room they sit in.
if part=='back':
    for o in front: o.visible_camera=False
if part=='front':
    for o in back: o.visible_camera=False
shoot(out,part=='front')
