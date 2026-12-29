import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix, noise
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)

def lin(c):
    return tuple(((x/255)/12.92 if x/255 <= .04045 else (((x/255)+.055)/1.055)**2.4) for x in c)

MATS = {}
SPEC = {
 'Ball_Red':(232,52,62,.12), 'Ball_Blue':(38,118,240,.12), 'Ball_Green':(52,190,82,.12),
 'Ball_Yellow':(255,204,30,.12), 'Ball_Purple':(150,76,214,.12),
 'Cloud_White':(247,250,255,.9), 'Soil_Brown':(128,82,50,.95), 'Grass_Green':(108,184,58,.8),
 'Grass_Dark':(70,148,48,.8), 'Stone_Grey':(160,160,156,.85), 'Stem_Green':(82,150,52,.65),
 'Leaf_Green':(92,178,60,.55), 'Petal_White':(255,250,242,.5), 'Petal_Pink':(242,120,164,.5),
 'Flower_Yellow':(255,194,32,.6),
}
def mat(name):
    if name not in MATS:
        r,g,b,rough = SPEC[name]
        m = bpy.data.materials.new(name); m.use_nodes = True
        p = m.node_tree.nodes['Principled BSDF']
        p.inputs['Base Color'].default_value = (*lin((r,g,b)),1)
        p.inputs['Roughness'].default_value = rough
        m.diffuse_color = (*lin((r,g,b)),1); m.roughness = rough
        MATS[name] = m
    return MATS[name]

def obj(name, bm, material, smooth=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(mat(material))
    for p in me.polygons: p.use_smooth = smooth
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    return o

def apply(o, kind, **kw):
    m = o.modifiers.new(kind, kind)
    for k,v in kw.items(): setattr(m,k,v)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=m.name)

def join(parts, name):
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1: bpy.ops.object.join()
    o = parts[0]; o.name = name; o.data.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o

def ico(name, loc, scale, material, sub=2, smooth=True):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    bm.transform(Matrix.LocRotScale(Vector(loc), None, Vector(scale)))
    return obj(name, bm, material, smooth)

def tube(name, pts, r0, r1, material, seg=8):
    bm = bmesh.new(); rings = []
    for i,p in enumerate(pts):
        p = Vector(p)
        d = (Vector(pts[min(i+1,len(pts)-1)]) - Vector(pts[max(i-1,0)])).normalized()
        u = d.orthogonal().normalized() if i == 0 else (u - d*u.dot(d)).normalized()
        v = d.cross(u); r = r0 + (r1-r0)*i/(len(pts)-1)
        rings.append([bm.verts.new(p + (u*math.cos(a)+v*math.sin(a))*r) for a in (2*math.pi*k/seg for k in range(seg))])
    for a,b in zip(rings, rings[1:]):
        for k in range(seg): bm.faces.new((a[k],a[(k+1)%seg],b[(k+1)%seg],b[k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    return obj(name, bm, material)

def leaf(name, base, yaw, pitch, length, width, material, cup=.18, thick=.012):
    bm = bmesh.new(); n = 8; rows = []
    rot = Matrix.Rotation(yaw,4,'Z') @ Matrix.Rotation(-pitch,4,'Y')
    for i in range(n+1):
        t = i/n; w = width/2*math.sin(math.pi*min(.97,max(.03,t)))**.75
        z = length*(.22*math.sin(math.pi*t) - .1*t*t)
        rows.append([bm.verts.new(Vector(base) + rot @ Vector((t*length, s*w, z + abs(s)*w*cup*2))) for s in (-1,-.5,0,.5,1)])
    for a,b in zip(rows, rows[1:]):
        for k in range(4): bm.faces.new((a[k],b[k],b[k+1],a[k+1]))
    o = obj(name, bm, material)
    apply(o, 'SOLIDIFY', thickness=thick, offset=0)
    return o

assets = {}  # name -> (folder, object)

# --- balls: 1 m diameter, pivot in centre
for c in ['Red','Blue','Green','Yellow','Purple']:
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=18, radius=.5)
    assets['Ball_'+c] = ('Models', obj('Ball_'+c, bm, 'Ball_'+c))

# --- cloud
blobs = [((0,0,.62),(.72,.6,.62)),((-.72,0,.42),(.55,.48,.45)),((.74,0,.45),(.58,.5,.48)),
         ((-1.18,0,.3),(.34,.32,.3)),((1.22,0,.3),(.36,.34,.3)),((-.36,.05,.86),(.45,.42,.42)),
         ((.42,.05,.8),(.42,.4,.4)),((-.3,-.26,.42),(.48,.4,.38)),((.36,-.26,.4),(.46,.38,.36))]
cl = join([ico('b',l,s,'Cloud_White',3) for l,s in blobs], 'Cloud')
apply(cl,'REMESH', mode='VOXEL', voxel_size=.055, use_smooth_shade=True)
apply(cl,'SMOOTH', factor=.6, iterations=6)
apply(cl,'DECIMATE', ratio=2400/sum(len(p.vertices)-2 for p in cl.data.polygons))
for p in cl.data.polygons: p.use_smooth = True
assets['Cloud'] = ('Environment', cl)

# --- ground island: top surface at z=0, pivot there
def disc(name, profile, material, seg=48, wob=0.0):
    bm = bmesh.new(); rings = []
    for r,z in profile:
        ring = []
        for k in range(seg):
            a = 2*math.pi*k/seg; f = 1 + wob*math.sin(a*7)+ wob*.6*math.sin(a*13+1)
            ring.append(bm.verts.new((r*f*math.cos(a), r*f*math.sin(a), z)))
        rings.append(ring)
    for a,b in zip(rings, rings[1:]):
        for k in range(seg): bm.faces.new((a[k],a[(k+1)%seg],b[(k+1)%seg],b[k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    return obj(name, bm, material)
parts = [disc('soil', [(1.15,-.85),(1.55,-.72),(1.82,-.45),(1.93,-.12)], 'Soil_Brown', wob=.012),
         disc('grass', [(1.9,-.2),(2.06,-.13),(2.07,-.05),(1.98,0),(1.2,.035)], 'Grass_Green', wob=.022)]
for i in range(46):
    a = random.uniform(0,6.283); r = random.uniform(1.05,1.85); x,y = r*math.cos(a), r*math.sin(a)
    for j in range(4):
        b = random.uniform(0,6.283); h = random.uniform(.1,.2)
        parts.append(tube('t', [(x,y,0),(x+.02*math.cos(b),y+.02*math.sin(b),h*.6),(x+.07*math.cos(b),y+.07*math.sin(b),h)], .018,.002,'Grass_Dark',4))
for a,r,s in [(.5,1.6,.16),(.75,1.75,.09),(2.6,1.7,.13),(4.3,1.55,.11),(5.4,1.75,.14)]:
    parts.append(ico('s',(r*math.cos(a),r*math.sin(a),s*.3),(s,s*.85,s*.6),'Stone_Grey',1,False))
assets['Ground_Grass'] = ('Environment', join(parts,'Ground_Grass'))

# --- growth stages: pivot at ground contact
def mound():
    return [ico('m',(0,0,0),(.28,.28,.07),'Soil_Brown',2)]
def stem(h, r):
    pts = [(.03*math.sin(math.pi*i/6), 0, h*i/6) for i in range(7)]
    return tube('stem', pts, r, r*.65, 'Stem_Green'), pts

p = mound(); s,pts = stem(.3,.025); p.append(s)
for yaw in (0, math.pi): p.append(leaf('l', pts[-1], yaw, .45, .2, .14, 'Leaf_Green'))
assets['Plant_01_Seedling'] = ('Plants', join(p,'Plant_01_Seedling'))

def foliage(p, levels):
    for z,yaw,ln in levels:
        for d in (0, math.pi):
            p.append(leaf('l',(.03*math.sin(math.pi*z[1]),0,z[0]), yaw+d, .35, ln, ln*.55, 'Leaf_Green'))

p = mound(); s,pts = stem(.62,.032); p.append(s)
foliage(p, [((.14,.23),0,.38), ((.34,.55),1.57,.32), ((.52,.84),.5,.24)])
p.append(leaf('l', pts[-1], 2.2, 1.0, .16, .08, 'Leaf_Green'))
assets['Plant_02_Leaves'] = ('Plants', join(p,'Plant_02_Leaves'))

p = mound(); s,pts = stem(.92,.034); p.append(s)
foliage(p, [((.14,.15),0,.4), ((.36,.39),1.57,.34), ((.58,.63),.5,.24)])
top = Vector(pts[-1])
p.append(ico('bud', top+Vector((0,0,.13)), (.105,.105,.155), 'Petal_Pink', 3))
p.append(ico('cup', top+Vector((0,0,.025)), (.085,.085,.07), 'Stem_Green', 2))
for k in range(5): p.append(leaf('sp', top+Vector((0,0,.02)), k*1.2566, .75, .2, .085, 'Stem_Green', .3))
assets['Plant_03_Bud'] = ('Plants', join(p,'Plant_03_Bud'))

p = mound(); s,pts = stem(1.1,.036); p.append(s)
foliage(p, [((.14,.13),0,.42), ((.4,.36),1.57,.36), ((.66,.6),.5,.25)])
top = Vector(pts[-1])
tilt = Matrix.Translation(top) @ Matrix.Rotation(math.radians(42),4,'X')
head = []
for k in range(14):
    head.append(leaf('pt',(0,0,.015),k*6.2832/14,.12,.34,.135,'Petal_White',.1))
for k in range(10):
    head.append(leaf('pt2',(0,0,.04),k*6.2832/10+.2,.35,.24,.11,'Petal_Pink',.1))
head.append(ico('eye',(0,0,.07),(.13,.13,.07),'Flower_Yellow',3))
h = join(head,'head'); h.data.transform(tilt)
p.append(h)
assets['Plant_04_Flower'] = ('Plants', join(p,'Plant_04_Flower'))

# --- export
report = []
for name,(folder,o) in assets.items():
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=f'{ROOT}/{folder}/{name}.fbx', use_selection=True,
        apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y',
        bake_space_transform=True, object_types={'MESH'}, mesh_smooth_type='FACE', add_leaf_bones=False)
    o.data.calc_loop_triangles()
    report.append((folder,name,len(o.data.loop_triangles),tuple(o.dimensions),[m.name for m in o.data.materials]))

with open(f'{ROOT}/Materials/Materials.md','w') as f:
    f.write('# Материалы\n\nSmoothness = значение для Unity (1 - roughness). Цвет в sRGB.\n\n| Материал | HEX | Smoothness |\n|---|---|---|\n')
    for n,(r,g,b,ro) in SPEC.items(): f.write(f'| {n} | #{r:02X}{g:02X}{b:02X} | {1-ro:.2f} |\n')

# layout for demo scene
pos = {'Ball_Red':(-2.3,-3.2,.5),'Ball_Blue':(-1.15,-3.2,.5),'Ball_Green':(0,-3.2,.5),'Ball_Yellow':(1.15,-3.2,.5),'Ball_Purple':(2.3,-3.2,.5),
 'Cloud':(0,1.6,2.15),'Ground_Grass':(0,0,0),'Plant_01_Seedling':(-1.3,-.3,.03),'Plant_02_Leaves':(-.5,.25,.03),
 'Plant_03_Bud':(.45,.25,.03),'Plant_04_Flower':(1.3,-.3,.03)}
for n,(f,o) in assets.items(): o.location = pos[n]
for n,(f,o) in assets.items():
    if n.startswith('Ball'): o.location.z = -.35
sc = bpy.context.scene
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value=(*lin((165,210,245)),1); bg.inputs['Strength'].default_value=.75
sun = bpy.data.lights.new('sun','SUN'); sun.energy=2.6; sun.angle=.3; sun.color=(1,.95,.88)
so = bpy.data.objects.new('sun',sun); sc.collection.objects.link(so); so.rotation_euler=(math.radians(45),0,math.radians(-32))
cam = bpy.data.cameras.new('cam'); cam.type='ORTHO'; cam.ortho_scale=6.6
co = bpy.data.objects.new('cam',cam); sc.collection.objects.link(co); sc.camera=co
target = Vector((0,-.4,.7)); d = Vector((0,-1,.48)).normalized()
co.location = target + d*14; co.rotation_euler = (-d).to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES'; sc.cycles.samples=64; sc.cycles.use_denoising=True
sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=-.15
sc.render.resolution_x=1200; sc.render.resolution_y=1300
bpy.ops.wm.save_as_mainfile(filepath=f'{ROOT}/Blender/BubbleBloom3D_DemoSet.blend')
sc.render.filepath = f'{ROOT}/Export/preview.png'
bpy.ops.render.render(write_still=True)
for r in report: print('REPORT', r)
