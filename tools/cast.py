"""People, plants, town pieces and light that several paintings share. All people are seen from behind."""
from contextlib import contextmanager
from stage import *
R=np.random.default_rng(11)
SKINS=('#f0c3a0','#e2a583','#c98a63','#a56a48','#7a4b35','#5d382a'); HAIRS=('#2d211e','#4b2f26','#6b4433','#9a6a3c','#d9a55c','#b8553a','#8b8380','#e9dcc6')
SHIRTS=('#e0704e','#e9d8b6','#5f8f86','#e6b04f','#7b5877','#f2c9b0','#3f5f73','#92a06b','#c8432a','#f6ead0','#a9c4c0','#d98aa0'); LEGS=('#3f4a5e','#5a4a48','#77675c','#2f3b46','#8a7a62')
_m={}
def paint(c,rough=.9,emit=0,**k):
    q=(c,rough,emit,tuple(sorted(k.items())))
    if q not in _m or q[0] is None: _m[q]=mat('m'+c,c,rough,emit,**k)
    return _m[q]
def fresh(): _m.clear()
@contextmanager
def group(loc=(0,0,0),turn=0,scale=1):
    """Everything made inside moves together."""
    was=set(bpy.context.scene.collection.objects); e=bpy.data.objects.new('g',None); yield e
    new_=[o for o in bpy.context.scene.collection.objects if o not in was and o.parent is None]; bpy.context.scene.collection.objects.link(e)
    for o in new_: o.parent=e
    e.location=loc; e.rotation_euler=(0,0,turn); e.scale=(scale,)*3
def loft(rings,m,seg=28,sub=1):
    v=[];f=[]
    for cx,cy,cz,a,b in rings:
        for i in range(seg): t=2*math.pi*i/seg; ct,st=math.cos(t),math.sin(t); v.append((cx+a*math.copysign(abs(ct)**.86,ct),cy+b*math.copysign(abs(st)**.86,st),cz))
    n=len(rings)
    for j in range(n-1):
        for i in range(seg): f.append((j*seg+i,j*seg+(i+1)%seg,(j+1)*seg+(i+1)%seg,(j+1)*seg+i))
    f+=[tuple(range(seg))[::-1],tuple((n-1)*seg+i for i in range(seg))]; o=mesh('body',v,f,m,True)
    if sub: q=o.modifiers.new('s','SUBSURF'); q.levels=q.render_levels=sub
    return o
def locks(c,rad,color,n,length,curl=.003,width=.009,reach=1.95):
    """Overlapping strands from the crown down, as one mesh a tone."""
    h=rgb(color); tones=[color,'#%02x%02x%02x'%tuple(min(255,int(int(color[i:i+2],16)*1.28+10)) for i in (1,3,5))]
    ball((c[0],c[1]-.012,c[2]+.02),np.array(rad)*(1.02,.98,.93),paint(color))
    for tone in tones:
        v=[];f=[]
        for _ in range(n//2):
            a=R.uniform(0,2*math.pi); t=R.uniform(.02,1)**.7*(reach if math.sin(a)<.15 else 1.1); L0=length*R.uniform(.75,1.2); d=np.array([math.sin(t)*math.cos(a),math.sin(t)*math.sin(a),math.cos(t)]); p=np.array(c)+(0,-.008,.018)+d*np.array(rad)*1.03
            down=np.array([math.cos(t)*math.cos(a),math.cos(t)*math.sin(a),-math.sin(t)]); sd=np.cross(d,down); ph=R.uniform(0,6); b=len(v)
            for j in range(5):
                q=j/4; w=width*math.sin(math.pi*(.12+.86*q)); r=p+down*L0*q+d*(.007*math.sin(q*2.6)+.002-.012*q*q)+sd*curl*math.sin(ph+q*5); v+=[r-sd*w,r+sd*w]
            f+=[(b+2*j,b+2*j+1,b+2*j+3,b+2*j+2) for j in range(4)]
        mesh('locks',v,f,paint(tone),True)
def someone(loc,turn=0,scale=1,hands=None,shirt=None,legs=None,skin=None,hair=None,style=None,step=0,bust=False,hat=None):
    """A standing person. turn 0 looks away from the camera (+y). hands: two points in their own space, or None at their sides."""
    pick=lambda x,opts: x or str(R.choice(opts)); shirt,legs,skin,hair=pick(shirt,SHIRTS),pick(legs,LEGS),pick(skin,SKINS),pick(hair,HAIRS); style=pick(style,('short','short','bob','long','bun','curly','tail'))
    S=paint(skin,.7); C=paint(shirt,vary=.05,scale=9); G=paint(legs); lean=R.uniform(-.015,.015)
    with group(loc,turn,scale*R.uniform(.95,1.04)):
        if not bust:
            for sx in (-1,1): dy=sx*step; tube([(sx*.085,0,.92),(sx*.095,dy*.45+.02,.5),(sx*.1,dy,.08)],.078,G,[1.12,.86,.66]); ball((sx*.105,dy+.05,.045),(.052,.12,.05),paint('#f1e4cb' if R.random()<.5 else '#4a3a3c'))
        loft([(lean*z,0,z,a,b) for z,a,b in ((.84,.165,.115),(.9,.175,.12),(1.05,.155,.108),(1.2,.18,.115),(1.32,.2,.108),(1.39,.17,.09),(1.43,.1,.07),(1.455,.062,.058))],C)
        hx,hz=lean*1.6,1.6; rod((hx,0,1.42),(hx,.012,hz-.05),.05,S,.047); c=(hx,.015,hz); ball(c,(.088,.103,.122),S)
        for sx in (-1,1): ball((hx+sx*.087,.015,hz-.012),(.013,.022,.03),S)
        r=(.092,.105,.115)
        if style=='curly': [ball((hx+.075*math.sin(t)*math.cos(a),.002+.085*math.sin(t)*math.sin(a),hz+.035+.095*math.cos(t)),R.uniform(.032,.048),paint(hair)) for t,a in zip(np.arccos(R.uniform(-.55,1,70)),R.uniform(math.pi*.92,math.pi*2.08,70))]; ball((hx,-.005,hz+.03),(.09,.1,.105),paint(hair))
        else:
            locks(c,r,hair,260,{'short':.05,'bob':.12,'long':.13,'bun':.06,'tail':.06}[style],.004)
            if style=='long': loft([(hx,-.05-.03*(i>1),hz+.05-.1*i,.1-.004*i*i*.6,.05) for i in range(5)],paint(hair,vary=.12,scale=22))
            if style=='bob': loft([(hx,-.035,hz+.06-.055*i,.1+.004*i,.075) for i in range(4)],paint(hair,vary=.12,scale=22))
            if style=='bun': ball((hx,-.05,hz+.15),(.055,.055,.05),paint(hair,vary=.12,scale=30))
            if style=='tail': tube([(hx,-.1,hz+.05),(hx+.01,-.16,hz-.02),(hx-.01,-.13,hz-.2)],.035,paint(hair),[1,1.15,.3])
        if hat: ball((hx,.0,hz+.055),(.105,.115,.085),paint(hat)); ball((hx,.09,hz+.05),(.075,.085,.012),paint(hat))
        for sx,h in zip((-1,1),hands or (None,None)):
            h=np.array(h if h is not None else (sx*(.235+R.uniform(0,.03)),R.uniform(.0,.09),.83)); sh=np.array([sx*.175,0,1.36]); d=h-sh; mid=sh+d*.5; ln=np.linalg.norm(d); bend=math.sqrt(max(0,.29**2-(ln/2)**2)) if ln<.58 else .0
            if ln>.6: h=sh+d/ln*.6; mid=sh+(h-sh)*.5
            el=mid+np.array([sx*bend*.55,-.1*bend,-bend*.8]); tube([tuple(sh),tuple(el),tuple(h)],.052,C if R.random()<.7 else C,[1.08,.86,.62]); e=(h-el)/max(1e-6,np.linalg.norm(h-el)); ball(tuple(h+e*.03),(.033,.036,.042),S)
def facing(x,y,z,turn=0,scale=1,shirt='#5f7d8c',skin='#e2a583',hair='#2d211e',style='short',arms='clap',legs='#3f4a5e',jacket=None):
    """Someone who looks at us, smiling: a few dabs for the face. arms: clap, up, one, down."""
    S=paint(skin,.7); C=paint(jacket or shirt); Hc=paint(hair); D=paint('#4a2a2c'); f=lambda dx,dz,dy=0: (dx,-.112+dy,1.6+dz)
    with group((x,y,z),turn,scale):
        for q in (-1,1): tube([(q*.085,0,.92),(q*.095,0,.5),(q*.1,0,.06)],.078,paint(legs),[1.12,.86,.66])
        loft([(0,0,q,a,b) for q,a,b in ((.84,.165,.115),(.9,.175,.12),(1.05,.158,.11),(1.2,.182,.118),(1.32,.2,.108),(1.39,.17,.09),(1.43,.1,.07),(1.455,.062,.058))],C)
        if jacket: mesh('v',[(-.055,-.128,1.4),(.055,-.128,1.4),(.035,-.142,.95),(-.035,-.142,.95)],[(0,1,2,3)],paint(shirt))
        rod((0,0,1.42),(0,-.01,1.55),.05,S,.047); ball((0,-.012,1.6),(.09,.102,.12),S)
        for q in (-1,1): ball((q*.089,0,1.59),(.013,.022,.03),S); ball(f(q*.034,.012),(.0095,.006,.0125),D); tube([f(q*.018,.04),f(q*.036,.048,.002),f(q*.054,.04,.008)],.0045,Hc); ball(f(q*.05,-.03,.012),(.017,.008,.013),paint('#e08a76' if skin[1] in 'ef' else skin))
        ball(f(0,-.012,-.004),(.011,.014,.016),S); m=[f(q,-.047+q*q*7,-.004+abs(q)*.25) for q in np.linspace(-.03,.03,9)]; mesh('smile',m+[f(q,-.066+q*q*28,-.002+abs(q)*.25) for q in np.linspace(.022,-.022,7)],[tuple(range(16))],paint('#fff0e2')); tube([f(q,-.067+q*q*24,-.004+abs(q)*.25) for q in np.linspace(-.026,.026,5)],.0022,paint('#a4524a'))
        if style=='curly': [ball((.08*math.sin(t)*math.cos(a),.02+.085*math.sin(t)*math.sin(a),1.65+.1*math.cos(t)),R.uniform(.03,.042),Hc) for t,a in zip(np.arccos(R.uniform(.05,1,70)),R.uniform(-math.pi,math.pi,70))]; ball((0,.03,1.63),(.1,.09,.105),Hc)
        else:
            ball((0,.022,1.64),(.1,.1,.105),Hc); ball((.02,-.045,1.698),(.082,.06,.035),Hc)
            if style=='long': [loft([(q*.088,.02,1.66-.09*i,.03,.05) for i in range(4)],Hc) for q in (-1,1)]
            if style=='bob': [loft([(q*.09,.015,1.66-.06*i,.028,.055) for i in range(3)],Hc) for q in (-1,1)]
            if style=='bun': ball((0,.02,1.76),.048,Hc)
        for q in (-1,1):
            up=arms=='up' or arms=='one' and q>0
            p=[(q*.175,0,1.36),(q*.33,-.02,1.52),(q*.27,-.04,1.86)] if up else [(q*.175,0,1.36),(q*.29,-.1,1.12),(q*.045,-.27,1.22)] if arms!='down' else [(q*.18,0,1.36),(q*.25,0,1.1),(q*.23,-.06,.86)]
            tube(p,.052,C,[1.08,.86,.66]); e=p[-1]; ball((e[0]*(.95 if not up else 1),e[1],e[2]+.035),(.034,.034,.046),S)
def tiny(x,y,z,turn=0,scale=1,up=0,shirt=None):
    """Someone far away: a few dabs. up: arms raised, 0 to 2."""
    c=paint(shirt or str(R.choice(SHIRTS))); sk=paint(str(R.choice(SKINS)),.7); h=paint(str(R.choice(HAIRS)))
    with group((x,y,z),turn,scale*R.uniform(.92,1.06)):
        rod((0,0,0),(0,0,.88),.1,paint(str(R.choice(LEGS))),.14); loft([(0,0,q,a,b) for q,a,b in ((.82,.16,.11),(1.05,.16,.11),(1.32,.2,.11),(1.43,.09,.07),(1.47,.055,.05))],c,16)
        ball((0,.01,1.6),(.09,.1,.12),sk); ball((0,-.012,1.635),(.1,.108,.105),h)
        for i,sx in enumerate((-1,1)):
            if i<up: tube([(sx*.17,0,1.35),(sx*.3,.03,1.5),(sx*(.26+R.uniform(-.06,.1)),.05,1.8+R.uniform(-.1,.1))],.045,c); ball((sx*.27,.05,1.84),.04,sk)
            else: tube([(sx*.18,0,1.35),(sx*.25,0,1.1),(sx*.23,.06,.86)],.045,c)
def arrow(loc,size,color,rot=(0,0,0),thick=.05,emit=0):
    """A paper cursor."""
    p=[(0,0),(1,-.42),(.52,-.6),(.36,-1.08)]; v=[(x*size,s*thick*size,y*size) for s in (-.5,.5) for x,y in p]; f=[(0,1,2,3),(7,6,5,4)]+[(i,i+4,(i+1)%4+4,(i+1)%4) for i in range(4)]
    o=mesh('arrow',v,f,paint(color,.8,emit)); o.location=loc; o.rotation_euler=rot; b=o.modifiers.new('b','BEVEL'); b.width=size*.03; b.segments=2; return o
def leaves(x,y,z,n,L,pot='#d9785a',size=.075):
    if pot: rod((x,y,z),(x,y,z+size*2.2),size,paint(pot),size*1.35)
    v=[[],[]];f=[[],[]]
    for i in range(n):
        a=R.uniform(0,6.28); l=L*R.uniform(.6,1.1); p=[np.array([x+math.cos(a)*q*l*.75,y+math.sin(a)*q*l*.5,z+size*2.2+l*(1.1*q-.95*q*q)]) for q in np.linspace(0,1,7)]; sd=np.array([-math.sin(a),math.cos(a),0]); g=i%2; b=len(v[g])
        for j,q in enumerate(p): w=.085*L*math.sin(math.pi*min(1,(j+.6)/6.6)); v[g]+=[q-sd*w,q+sd*w]
        f[g]+=[(b+2*j,b+2*j+1,b+2*j+3,b+2*j+2) for j in range(6)]
    for g,c in enumerate(('#5f8a5c','#89a765')): mesh('leaf',v[g],f[g],paint(c),True)
def crown(x,y,z,h,colors=('#4f6f52','#6f8a55','#a9ad62'),n=9000,haze=None,trunk=True):
    """A tree of leaf cards."""
    k={'haze':haze} if haze else {}
    if trunk: rod((x,y,z-.1),(x+.04*h,y,z+h*.55),.035*h,paint('#6b5144',**k),.016*h)
    bl=np.array([(x+R.normal(0,.17)*h,y+R.normal(0,.14)*h,z+h*R.uniform(.5,.95),h*R.uniform(.14,.25)) for _ in range(15)])
    for ci,c in enumerate(colors):
        m=n//len(colors); b=bl[R.integers(0,len(bl),m)]; d=R.normal(size=(m,3)); d/=np.linalg.norm(d,axis=1)[:,None]
        if ci: d[:,2]=np.abs(d[:,2])
        p=b[:,:3]+d*b[:,3:]*R.uniform(.72,1.05,(m,1)); u=R.normal(size=(m,3)); u/=np.linalg.norm(u,axis=1)[:,None]; w=np.cross(u,d); q=(.0125 if n>5000 else .022)*h
        mesh('leaf',np.stack([p-u*q,p+w*q*.7,p+u*q,p-w*q*.7],1).reshape(-1,3),np.arange(m*4).reshape(-1,4),paint(c,**k))
def glow(stops,z0,z1,strength=1,axis='Z'):
    """A painted sky: light that changes with height."""
    m=bpy.data.materials.new('glow'); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; n.clear(); g=n.new('ShaderNodeNewGeometry'); sp=n.new('ShaderNodeSeparateXYZ'); mr=n.new('ShaderNodeMapRange'); r=n.new('ShaderNodeValToRGB'); e=n.new('ShaderNodeEmission'); o=n.new('ShaderNodeOutputMaterial')
    mr.inputs['From Min'].default_value=z0; mr.inputs['From Max'].default_value=z1; q=r.color_ramp.elements; q[0].color=rgb(stops[0][1]); q[1].color=rgb(stops[-1][1])
    for p,c in stops[1:-1]: q.new(p).color=rgb(c)
    e.inputs[1].default_value=strength; l.new(g.outputs['Position'],sp.inputs[0]); l.new(sp.outputs[axis],mr.inputs[0]); l.new(mr.outputs[0],r.inputs[0]); l.new(r.outputs[0],e.inputs[0]); l.new(e.outputs[0],o.inputs[0]); return m
def poster(path,strength=0,rough=.9):
    """A picture as paint, or as light when strength is set."""
    m=bpy.data.materials.new('poster'); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath(path)); b=n['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=.1
    l.new(t.outputs[0],b.inputs['Base Color'])
    if strength: l.new(t.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=strength
    return m
def panel(p,m):
    """A flat picture: corners bottom left, bottom right, top right, top left."""
    o=mesh('panel',p,[(0,1,2,3)],m); u=o.data.uv_layers.new()
    for i,q in enumerate(((0,0),(1,0),(1,1),(0,1))): u.data[i].uv=q
    return o
def words(t,loc,size,m,rot=(math.pi/2,0,0),font=None,depth=.004):
    c=bpy.data.curves.new('w','FONT'); c.body=t; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=depth
    if font: c.font=bpy.data.fonts.load(font,check_existing=True)
    c.materials.append(m); o=bpy.data.objects.new('w',c); o.location=loc; o.rotation_euler=rot; bpy.context.scene.collection.objects.link(o); return o
def air(color,strength):
    b=bpy.context.scene.world.node_tree.nodes['Background']; b.inputs[0].default_value=rgb(color); b.inputs[1].default_value=strength
def setup():
    """argv: out wide|tall scale samples part [extra]"""
    out,shape,k,samples,part=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; W,H=(2240,1260) if shape=='wide' else (1260,2240)
    return out,shape,part,new(int(W*k),int(H*k),samples)
def things(): return set(bpy.context.scene.collection.objects)
def finish(out,part,back):
    """The page moves near and far apart, so each is a layer of its own, lit by the whole scene."""
    for o in things():
        if part=='back' and o not in back or part=='front' and o in back: o.visible_camera=False
    shoot(out,part=='front')
def corners(name,pts): q=[spot(p) for p in pts]; print(name,'[%.4f,%.4f,%.4f,%.4f]'%(max(a[0] for a in (q[0],q[3])),max(a[1] for a in (q[2],q[3])),min(a[0] for a in (q[1],q[2])),min(a[1] for a in (q[0],q[1]))),flush=True)

class Bricks:
    """Many boxes as one mesh."""
    U=np.array([(-.5,-.5,-.5),(.5,-.5,-.5),(.5,.5,-.5),(-.5,.5,-.5),(-.5,-.5,.5),(.5,-.5,.5),(.5,.5,.5),(-.5,.5,.5)]); F=np.array([(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def __init__(self,m): self.m=m; self.v=[]; self.n=0
    def add(self,frame,x,y,z,sx,sy,sz):
        """frame: origin and direction of a wall; x runs along it, y out of it."""
        (ox,oy),(dx,dy),(nx,ny)=frame; p=self.U*(sx,sy,sz)+(x,y,z); self.v.append(np.stack([ox+p[:,0]*dx+p[:,1]*nx,oy+p[:,0]*dy+p[:,1]*ny,p[:,2]],1)); self.n+=1
    def lay(self):
        if self.n: mesh('bricks',np.concatenate(self.v),(self.F[None]+np.arange(self.n)[:,None,None]*8).reshape(-1,4),self.m)
def frame(a,b,out_):
    a,b=np.array(a,float),np.array(b,float); d=(b-a)/np.linalg.norm(b-a); n=np.array([-d[1],d[0]]); n=n if n@np.array(out_)>0 else -n; return (tuple(a),tuple(d),tuple(n)),np.linalg.norm(b-a)
