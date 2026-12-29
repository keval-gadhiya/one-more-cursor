"""The picture on the founders' screen: a ball in a small tiled pool, a nod to Evan Wallace's WebGL Water. usage: pool.py out samples"""
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage import *
s=new(2240,1362,int(sys.argv[2]))
def tiles(name,a,b,line,scale,glow):
    m=mat(name,a,.6); n,l=m.node_tree.nodes,m.node_tree.links; b0=n['Principled BSDF']; t=n.new('ShaderNodeTexBrick'); g=n.new('ShaderNodeTexCoord'); t.offset=0
    t.inputs['Color1'].default_value=rgb(a); t.inputs['Color2'].default_value=rgb(b); t.inputs['Mortar'].default_value=rgb(line); t.inputs['Scale'].default_value=scale; t.inputs['Mortar Size'].default_value=.012; t.inputs['Brick Width'].default_value=.5; t.inputs['Row Height'].default_value=.5
    l.new(g.outputs['UV'],t.inputs['Vector']); l.new(t.outputs['Color'],b0.inputs['Base Color']); l.new(t.outputs['Color'],b0.inputs['Emission Color']); b0.inputs['Emission Strength'].default_value=glow; return m
T=tiles('t','#6fcdc4','#93ddd1','#e4f8f1',9,.3); D=tiles('d','#f0dcbd','#ead1ae','#d9bb93',9,.05)
def wall(v,m=T,k=1):
    o=mesh('w',v,[(0,1,2,3)],m); u=o.data.uv_layers.new()
    for i,q in enumerate(((0,0),(1,0),(1,1),(0,1))): u.data[i].uv=(q[0]*k,q[1]*k)
X0,Y0,B,R0=1.5,1.05,-.8,.16
wall([(-X0,-Y0,B),(X0,-Y0,B),(X0,Y0,B),(-X0,Y0,B)],k=1.4); wall([(-X0,Y0,B),(X0,Y0,B),(X0,Y0,R0),(-X0,Y0,R0)]); wall([(-X0,-Y0,B),(-X0,Y0,B),(-X0,Y0,R0),(-X0,-Y0,R0)]); wall([(X0,Y0,B),(X0,-Y0,B),(X0,-Y0,R0),(X0,Y0,R0)]); wall([(X0,-Y0,B),(-X0,-Y0,B),(-X0,-Y0,R0),(X0,-Y0,R0)])
for x,y,w,h in ((0,Y0+1,12,2),(0,-Y0-1,12,2),(-X0-2,0,4,2*Y0),(X0+2,0,4,2*Y0)): wall([(x-w/2,y-h/2,R0),(x+w/2,y-h/2,R0),(x+w/2,y+h/2,R0),(x-w/2,y+h/2,R0)],D,1.6 if w>5 else .9)
rim=mat('rim','#fff3df',.5)
for x,y,w,h in ((0,Y0+.05,2*X0+.2,.1),(0,-Y0-.05,2*X0+.2,.1),(-X0-.05,0,.1,2*Y0),(X0+.05,0,.1,2*Y0)): box((x,y,R0),(w,h,.05),rim,bevel=.015)
N=320; X,Y=np.meshgrid(np.linspace(-X0,X0,N),np.linspace(-Y0,Y0,N)); r=np.hypot(X-.1,Y-.05); Zw=.03*np.sin(r*19)*np.exp(-r*1.7)+.008*np.sin(X*9+Y*5)+.006*np.sin(Y*13-X*4)
v=np.stack([X,Y,Zw],-1).reshape(-1,3); i=np.arange(N*(N-1)).reshape(N-1,N)[:,:-1].ravel()
w=mat('water','#d2fff3',.03); b=w.node_tree.nodes['Principled BSDF']; b.inputs['Transmission Weight'].default_value=1; b.inputs['IOR'].default_value=1.2; b.inputs['Specular IOR Level'].default_value=.6
mesh('water',v,np.stack([i,i+1,i+N+1,i+N],1),w,True); ball((.1,.05,.07),.25,mat('ball','#f4744f',.5))
light('SUN',(2.4,-.6,3.6),(0,0,0),3.3,'#fff1d6',.03); s.world.node_tree.nodes['Background'].inputs[0].default_value=rgb('#f3e7d2'); s.world.node_tree.nodes['Background'].inputs[1].default_value=.75
camera((-.55,-2.5,2.6),(.04,.02,-.12),38); shoot(sys.argv[1])
