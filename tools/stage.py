"""Shared helpers for the 3D stages behind the paintings (Blender as a Python module)."""
import math, os, sys
import bpy, numpy as np
from mathutils import Vector

def rgb(h):
    """Hex to linear colour."""
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)

def new(w,h,samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'
    p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices()
    for d in p.devices: d.use=d.type=='METAL'
    s.cycles.device='GPU'; s.cycles.samples=samples; s.cycles.use_denoising=True; s.cycles.use_adaptive_sampling=True
    s.cycles.max_bounces=6; s.cycles.caustics_reflective=s.cycles.caustics_refractive=False
    s.render.resolution_x,s.render.resolution_y=w,h; s.view_settings.view_transform='Standard'
    s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.render.image_settings.color_depth='16'
    s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True
    return s

def mat(name,color,rough=.9,emit=0,haze=None,vary=0,scale=3.,both=False):
    """Matte paint. `haze`=(colour,start,end) blends towards the air with distance; `vary` mottles the colour."""
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear()
    out=n.new('ShaderNodeOutputMaterial'); b=n.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value=rough
    b.inputs['Specular IOR Level'].default_value=.15; col=rgb(color); b.inputs['Base Color'].default_value=col
    if vary:
        g=n.new('ShaderNodeTexCoord'); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=4
        r=n.new('ShaderNodeHueSaturation'); r.inputs['Color'].default_value=col; mr=n.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value=.3; mr.inputs['From Max'].default_value=.7; mr.inputs['To Min'].default_value=1-vary; mr.inputs['To Max'].default_value=1+vary
        l.new(g.outputs['Object'],t.inputs['Vector']); l.new(t.outputs['Fac'],mr.inputs['Value']); l.new(mr.outputs['Result'],r.inputs['Value']); l.new(r.outputs['Color'],b.inputs['Base Color'])
    if emit: b.inputs['Emission Color'].default_value=col; b.inputs['Emission Strength'].default_value=emit
    end=b
    if haze:
        c,a,z=haze; cam=n.new('ShaderNodeCameraData'); mr=n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=a; mr.inputs['From Max'].default_value=z; mr.inputs['To Max'].default_value=.93
        e=n.new('ShaderNodeEmission'); e.inputs['Color'].default_value=rgb(c); mx=n.new('ShaderNodeMixShader')
        l.new(cam.outputs['View Distance'],mr.inputs['Value']); l.new(mr.outputs['Result'],mx.inputs['Fac']); l.new(b.outputs[0],mx.inputs[1]); l.new(e.outputs[0],mx.inputs[2]); end=mx
    l.new(end.outputs[0],out.inputs['Surface']); return m

def mesh(name,v,f,m,smooth=False,col=None):
    d=bpy.data.meshes.new(name); d.from_pydata(np.asarray(v).tolist(),[],[tuple(map(int,q)) for q in f]); d.update()
    o=bpy.data.objects.new(name,d); (col or bpy.context.scene.collection).objects.link(o)
    if m: d.materials.append(m)
    if smooth: d.shade_smooth()
    return o

def take(m,smooth=False,bevel=0,sub=0):
    o=bpy.context.object
    if m: o.data.materials.append(m)
    if bevel: b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=3
    if sub: b=o.modifiers.new('s','SUBSURF'); b.levels=b.render_levels=sub
    if smooth: o.data.shade_smooth()
    return o

def box(loc,size,m,rot=(0,0,0),bevel=.01):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.scale=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); return take(m,bevel=bevel)

def ball(loc,size,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=1,location=loc,rotation=rot); o=bpy.context.object; o.scale=size if hasattr(size,'__len__') else (size,)*3
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); return take(m,True)

def rod(a,b,r,m,r2=None):
    a,b=Vector(a),Vector(b); d=b-a
    bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=r,radius2=r if r2 is None else r2,depth=d.length,location=(a+b)/2,rotation=d.to_track_quat('Z','Y').to_euler()); return take(m,True)

def tube(points,r,m,radii=None):
    c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=6; c.use_fill_caps=True; s=c.splines.new('BEZIER'); s.bezier_points.add(len(points)-1)
    for i,p in enumerate(points):
        q=s.bezier_points[i]; q.co=p; q.handle_left_type=q.handle_right_type='AUTO'; q.radius=radii[i] if radii else 1
    o=bpy.data.objects.new('t',c); bpy.context.scene.collection.objects.link(o); c.materials.append(m); return o

def light(kind,loc,to,energy,color,size=1.,**k):
    d=bpy.data.lights.new('l',kind); d.energy=energy; d.color=rgb(color)[:3]
    if kind=='SUN': d.angle=size
    elif kind=='AREA': d.size=size
    else: d.shadow_soft_size=size
    for a,v in k.items(): setattr(d,a,v)
    o=bpy.data.objects.new('l',d); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o

def camera(loc,to,lens,shift=(0,0)):
    d=bpy.data.cameras.new('c'); d.lens=lens; d.shift_x,d.shift_y=shift; d.clip_end=2000; d.sensor_fit='HORIZONTAL'
    o=bpy.data.objects.new('c',d); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); s=bpy.context.scene; s.collection.objects.link(o); s.camera=o; return o

def spot(p):
    """Where a point lands in the picture, 0..1 from the top left."""
    from bpy_extras.object_utils import world_to_camera_view as w
    bpy.context.view_layer.update(); s=bpy.context.scene; v=w(s,s.camera,Vector(p)); return round(v.x,4),round(1-v.y,4)

def shoot(path,clear=False):
    s=bpy.context.scene; s.render.film_transparent=clear; s.render.filepath=path; bpy.ops.render.render(write_still=True)
