import bpy, math, random, os, json, struct
import numpy as np
from mathutils import Vector

ROOT=os.environ.get("MODELO_DIR",os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(ROOT,"textures"),exist_ok=True); os.makedirs(os.path.join(ROOT,"previews"),exist_ok=True)
random.seed(19)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for d in bpy.data.materials: bpy.data.materials.remove(d)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=1
asset=bpy.data.collections.new(os.environ.get("MODELO_NOMBRE","MODELO")); scene.collection.children.link(asset)
studio=bpy.data.collections.new('ESTUDIO | no exportar'); scene.collection.children.link(studio)

def move(o,col=asset):
    for c in list(o.users_collection): c.objects.unlink(o)
    col.objects.link(o)
    return o

def texture(name,color,rough=.8,scale=1,kind='stone'):
    n=512; rng=np.random.default_rng(sum(map(ord,name)))
    a=np.zeros((n,n),dtype=np.float32)
    for size,weight in [(8,.45),(32,.25),(128,.15),(512,.15)]:
        grid=rng.random((size,size)).astype(np.float32)
        # periodic bilinear fractal noise
        pos=np.arange(n)*size/n; ix=pos.astype(int); t=pos-ix
        row=grid[ix[:,None]%size,ix[None,:]%size]*(1-t[:,None])*(1-t[None,:])
        row+=grid[(ix[:,None]+1)%size,ix[None,:]%size]*t[:,None]*(1-t[None,:])
        row+=grid[ix[:,None]%size,(ix[None,:]+1)%size]*(1-t[:,None])*t[None,:]
        row+=grid[(ix[:,None]+1)%size,(ix[None,:]+1)%size]*t[:,None]*t[None,:]
        a+=row*weight
    mult=.90+.20*a
    if kind=='facade':
        yy,xx=np.mgrid[:n,:n]
        seam=(xx%256<3)|(yy%256<3)
        mult=(.70+.52*a)*np.where(seam,.66,1.0)
        mult*=1-.055*np.sin(xx*.028+np.sin(yy*.014))
    if kind=='grass': mult=.55+.85*a
    if kind=='roof':
        yy,xx=np.mgrid[:n,:n]; seam=((xx%256<2)|(yy%256<2)); mult[seam]*=.7
    if kind=='masonry':
        yy,xx=np.mgrid[:n,:n]; seams=(yy%128<3)|((xx+(yy//128%2)*128)%256<3); mult[seams]*=.62
    if 'Madera' in name:
        mult=mult*np.where(np.arange(n)[:,None]%64<2,.66,1)
    if 'Cortina' in name:
        mult=mult*np.where(np.arange(n)[:,None]%24<2,.78,1)
    pixels=np.ones((n,n,4),np.float32)
    pixels[:,:,:3]=np.clip(np.array(color)[None,None,:]*mult[:,:,None],0,1)
    im=bpy.data.images.new(name+'_BaseColor',n,n)
    im.pixels.foreach_set(pixels.ravel()); im.filepath_raw=os.path.join(ROOT,'textures',name+'_BaseColor.png'); im.file_format='PNG'; im.save()
    mat=bpy.data.materials.new(name); mat.use_nodes=True
    bs=mat.node_tree.nodes.get('Principled BSDF'); bs.inputs['Roughness'].default_value=rough
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage'); tex.image=im
    mat.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    # Physical micro relief for Blender; portable normal map for Unity/glTF.
    gy,gx=np.gradient(mult)
    norm=np.stack((-gx*5,-gy*5,np.ones_like(a)),axis=-1); norm/=np.linalg.norm(norm,axis=-1)[:,:,None]
    pixels[:,:,:3]=norm*.5+.5
    ni=bpy.data.images.new(name+'_Normal',n,n); ni.colorspace_settings.name='Non-Color'; ni.pixels.foreach_set(pixels.ravel())
    ni.filepath_raw=os.path.join(ROOT,'textures',name+'_Normal.png'); ni.file_format='PNG'; ni.save()
    nt=mat.node_tree.nodes.new('ShaderNodeTexImage'); nt.image=ni
    nm=mat.node_tree.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=.20
    mat.node_tree.links.new(nt.outputs['Color'],nm.inputs['Color']); mat.node_tree.links.new(nm.outputs['Normal'],bs.inputs['Normal'])
    return mat

def plain(name,color,rough=.5,metal=0,emission=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value=(*color,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emission: b.inputs['Emission Color'].default_value=(*color,1); b.inputs['Emission Strength'].default_value=emission
    return m

stucco=texture('01_Estuco_marfil',(.68,.65,.57))
red=texture('02_Estuco_terracota',(.56,.105,.063))
concrete=texture('03_Concreto',(.46,.45,.40))
roof=texture('04_Impermeabilizante',(.40,.39,.39),kind='roof')
grass=texture('05_Cesped',(.22,.29,.065),kind='grass')
soil=texture('06_Tierra',(.16,.105,.055))
stone=[texture('07_Cantera_'+str(i),c) for i,c in enumerate([(.56,.47,.34),(.64,.55,.42),(.50,.43,.33)])]
dark=plain('08_Aluminio_antracita',(.055,.064,.062),.33,.65)
glass=plain('09_Vidrio_ahumado',(.12,.19,.21),.19,.48)
door=texture('10_Puerta_madera',(.15,.115,.075),.55)
curtain=texture('11_Cortina_lino',(.52,.44,.30),.95)
black=plain('12_Tinaco_polietileno',(.065,.072,.075),.5)
pipe=plain('13_Tuberia_PVC',(.47,.47,.42),.68)
leafm=[plain('14_Hojas_'+str(i),c,.78) for i,c in enumerate([(.16,.25,.045),(.28,.38,.07),(.075,.18,.028)])]
flower=plain('15_Flores_naranja',(.85,.27,.025),.7)
warm=plain('16_Lampara_calida',(1,.62,.22),.4,0,3)
inside=plain('17_Interior',(.30,.25,.18),.95)

def uv_world(o):
    me=o.data
    if not me.uv_layers: me.uv_layers.new()
    uv=me.uv_layers.active.data
    for p in me.polygons:
        axis=max(range(3),key=lambda i:abs(p.normal[i])); axes=[i for i in range(3) if i!=axis]
        for li in p.loop_indices:
            v=o.matrix_world @ me.vertices[me.loops[li].vertex_index].co
            uv[li].uv=(v[axes[0]],v[axes[1]])

def cube(name,loc,dim,mat,bev=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=move(bpy.context.object); o.name=name
    o.dimensions=dim; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(mat); uv_world(o)
    if bev:
        mod=o.modifiers.new('Cantos suavizados','BEVEL'); mod.width=bev; mod.segments=1
        bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier=mod.name)
        mod=o.modifiers.new('Normales ponderadas','WEIGHTED_NORMAL'); mod.keep_sharp=True
        bpy.ops.object.modifier_apply(modifier=mod.name)
    uv_world(o)
    return o

def cyl(name,loc,r,depth,mat,n=20):
    bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=depth,location=loc); o=move(bpy.context.object); o.name=name; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth=len(p.vertices)==4
    return o

def rod(name,a,b,r,mat,n=8):
    a,b=Vector(a),Vector(b); o=cyl(name,(a+b)/2,r,(b-a).length,mat,n); o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler(); return o

def wall(name,axis,fixed,start,end,z0,z1,holes,mat):
    cuts=sorted(set([start,end]+[v for h in holes for v in h[:2]]))
    for a,b in zip(cuts,cuts[1:]):
        mid=(a+b)/2; hole=next((h for h in holes if h[0]<=mid<=h[1]),None)
        spans=[(z0,z1)] if hole is None else [(z0,hole[2]),(hole[3],z1)]
        for lo,hi in spans:
            if hi<=lo: continue
            loc=(mid,fixed,(lo+hi)/2) if axis=='X' else (fixed,mid,(lo+hi)/2)
            dim=(b-a,.22,hi-lo) if axis=='X' else (.22,b-a,hi-lo)
            cube(name,loc,dim,mat)
def window(name,axis,fixed,a,b,lo,hi):
    def box(n,u,z,w,h,depth,offset,mat):
        loc=(u,fixed+offset,z) if axis=='X' else (fixed+offset,u,z)
        dim=(w,depth,h) if axis=='X' else (depth,w,h)
        return cube(name+'_'+n,loc,dim,mat)
    outward=-1 if fixed<0 else 1
    box('vidrio',(a+b)/2,(lo+hi)/2,b-a,hi-lo,.025,0,glass)
    box('cortina',(a+b)/2,(lo+hi)/2,b-a-.08,hi-lo-.08,.015,-outward*.055,curtain)
    for u in [a,b]: box('marco',u,(lo+hi)/2,.055,hi-lo+.07,.11,outward*.05,dark)
    for z in [lo,hi]: box('marco',(a+b)/2,z,b-a+.09,.06,.11,outward*.05,dark)
    for u in [a+(b-a)/3,a+2*(b-a)/3]: box('parteluz',u,(lo+hi)/2,.035,hi-lo,.075,outward*.06,dark)
    box('travesano',(a+b)/2,lo+(hi-lo)*.48,b-a,.025,.065,outward*.055,dark)
    box('alféizar',(a+b)/2,lo-.055,b-a+.16,.07,.26,outward*.02,concrete)








