import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from utilidades import *
from mathutils import Matrix
random.seed(306)

def mesh(name,verts,faces,mat,smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    ob=bpy.data.objects.new(name,me); asset.objects.link(ob); me.materials.append(mat)
    if smooth:
        for p in me.polygons: p.use_smooth=True
    uv_world(ob); return ob

def cube(name,loc,dim,mat,bev=0,angle=0):
    x,y,z=(v/2 for v in dim)
    vs=[(-x,-y,-z),(-x,-y,z),(-x,y,-z),(-x,y,z),(x,-y,-z),(x,-y,z),(x,y,-z),(x,y,z)]
    fs=[(0,2,6,4),(1,5,7,3),(0,4,5,1),(2,3,7,6),(0,1,3,2),(4,6,7,5)]
    ob=mesh(name,vs,fs,mat); ob.matrix_world=Matrix.Translation(loc)@Matrix.Rotation(angle,4,'Z')
    if bev:
        bpy.context.view_layer.objects.active=ob; ob.select_set(True)
        mod=ob.modifiers.new('Cantos','BEVEL'); mod.width=bev; mod.segments=1
        bpy.ops.object.modifier_apply(modifier=mod.name)
    uv_world(ob); return ob

def cyl(name,loc,r,depth,mat,n=16):
    vs=[(r*math.cos(i*math.tau/n),r*math.sin(i*math.tau/n),z) for z in [-depth/2,depth/2] for i in range(n)]
    fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    ob=mesh(name,vs,fs,mat); ob.matrix_world=Matrix.Translation(loc)
    for p in ob.data.polygons: p.use_smooth=len(p.vertices)==4
    uv_world(ob); return ob

def rod(name,a,b,r,mat,n=8):
    a,b=Vector(a),Vector(b); ob=cyl(name,(a+b)/2,r,(b-a).length,mat,n)
    ob.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler(); return ob


