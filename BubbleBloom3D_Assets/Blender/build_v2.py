# Набор v2: PBR-текстуры, окружение Центральной Европы, пруд, кинематографичный рендер
import os, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(HERE+'/build_assets.py').read().split('# --- export')[0]
__file__ = HERE+'/build_assets.py'
src=src.replace("thick=.012):","thick=.012, seg=8):").replace("n = 8; rows","n = seg; rows")
exec(src)
rng = np.random.default_rng(3); random.seed(11)
TEX = ROOT+'/Textures'

# ---------- tileable PBR textures ----------
def noise2(n, beta, sx=1, sy=1):
    fx = np.fft.fftfreq(n)[None,:]*n*sx; fy = np.fft.fftfreq(n)[:,None]*n*sy
    f = np.sqrt(fx*fx+fy*fy); f[0,0] = 1
    a = np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((n,n)))/f**beta))
    return (a-a.min())/(a.max()-a.min())
def save(name, arr): Image.fromarray((np.clip(arr,0,1)*255+.5).astype(np.uint8)).save(f'{TEX}/{name}.png')
def texset(name, shade, height, strength, smooth, tint=(1,1,1)):
    save(name+'_BaseColor', shade[...,None]*np.array(tint))
    dx = (np.roll(height,-1,1)-np.roll(height,1,1))*strength
    dy = (np.roll(height,1,0)-np.roll(height,-1,0))*strength   # OpenGL (+Y), как в Unity
    nv = np.dstack([-dx,-dy,np.ones_like(dx)]); nv /= np.linalg.norm(nv,axis=2,keepdims=True)
    save(name+'_Normal', nv*.5+.5)
    ms = np.zeros(height.shape+(4,)); ms[...,3] = smooth; save(name+'_MetallicSmoothness', ms)

a=noise2(1024,1.6); b=noise2(1024,.7,1,.35); h=.5*a+.5*b
texset('Grass', .72+.45*(h-.3), h, 6, .12+.1*b)
a=noise2(1024,1.4); b=noise2(1024,.5); h=.7*a+.3*b
texset('Soil', .65+.55*(h-.25), h, 7, .05+.08*a)
a=noise2(512,1.7); b=noise2(512,.6); texset('Stone', .7+.4*(a-.3)+.2*(b-.5), a+.3*b, 6, .1+.15*a)
a=noise2(512,1.3,1,.08); b=noise2(512,.8,1,.15); h=.6*a+.4*b
texset('Wood', .68+.5*(h-.3), h, 6, .25+.15*a)
a=noise2(512,1.3,.12,1); texset('Bark', .55+.6*(a-.2), a, 10, .08+0*a)
a=noise2(512,1.6); d=noise2(512,1.2,.12,1.6); dash=np.clip((d-.66)*9,0,1)
texset('Birch', (.93+.1*(a-.5))*(1-.82*dash), a*.4-dash*.3, 4, .3-.2*dash)
a=noise2(512,1.5); b=noise2(512,.9); texset('Foliage', .8+.3*(a-.4), a+.25*b, 4, .35+.15*a)
a=noise2(512,1.8); texset('Gloss', .97+.03*a, noise2(512,.9), .5, .9+.05*a)

# ---------- materials ----------
SPEC.update({'Wood_Brown':(176,126,76,.7),'Bark_Brown':(112,82,60,.95),'Birch_White':(244,240,232,.75),
 'Needle_Green':(44,112,72,.75),'Birch_Leaf':(150,196,62,.6),'Water_Blue':(70,140,165,.03)})
TEXOF = {'Grass_Green':('Grass',1.2),'Grass_Dark':('Foliage',2),'Soil_Brown':('Soil',.9),'Stone_Grey':('Stone',1.5),
 'Wood_Brown':('Wood',1.4),'Bark_Brown':('Bark',1.5),'Birch_White':('Birch',1.3),'Needle_Green':('Foliage',1.5),
 'Birch_Leaf':('Foliage',2),'Leaf_Green':('Foliage',2),'Stem_Green':('Foliage',3)}
for c in ['Red','Blue','Green','Yellow','Purple']: TEXOF['Ball_'+c]=('Gloss',1)
EMIT = {'Flower_Yellow':.35}

# ---------- environment ----------
def cone(name, z, r, h, material, seg=18, jag=.14):
    bm = bmesh.new(); top = bm.verts.new((0,0,z+h))
    ring=[bm.verts.new((r*(1+(jag if k%2 else -jag))*math.cos(6.2832*k/seg), r*(1+(jag if k%2 else -jag))*math.sin(6.2832*k/seg), z-(.07 if k%2 else 0))) for k in range(seg)]
    c = bm.verts.new((0,0,z+h*.18))
    for k in range(seg):
        bm.faces.new((ring[k],ring[(k+1)%seg],top)); bm.faces.new((ring[(k+1)%seg],ring[k],c))
    return obj(name,bm,material,False)
def clump(loc, scale, material, sub=3):
    o = ico('c',loc,scale,material,sub)
    for v in o.data.vertices:
        d = noise.noise(v.co*6.0); v.co += (v.co-Vector(loc)).normalized()*d*.09
    return o
def box(name, c, s, material):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bm.transform(Matrix.LocRotScale(Vector(c),None,Vector(s)))
    o=obj(name,bm,material,False); apply(o,'BEVEL',width=.012,segments=1); return o
env = {}
p=[tube('t',[(0,0,0),(0,0,.45),(0,0,.9)],.13,.09,'Bark_Brown')]
for i,(z,r) in enumerate([(.55,.85),(.98,.72),(1.4,.58),(1.8,.45),(2.17,.31)]):
    c=cone('n',z,r,.72,'Needle_Green'); c.rotation_euler.z=i*.4; p.append(c)
env['Tree_Spruce']=join(p,'Tree_Spruce')
p=[tube('t',[(0,0,0),(.04,0,.7),(-.02,0,1.4),(.03,0,2.2)],.11,.045,'Birch_White',10)]
for z,dx,dy in [(1.35,.42,.05),(1.65,-.4,0),(1.95,.3,-.1)]:
    p.append(tube('br',[(0,0,z-.3),(dx*.55,dy*.5,z-.08),(dx,dy,z+.1)],.035,.012,'Birch_White',6))
for l,s in [((.45,.05,1.55),.36),((-.45,0,1.9),.4),((.3,-.1,2.15),.38),((0,.05,2.5),.45),((-.15,-.25,2.15),.3)]:
    p.append(clump(l,(s,s,s*.85),'Birch_Leaf'))
env['Tree_Birch']=join(p,'Tree_Birch')
p=[clump(l,(s,s,s*.82),'Leaf_Green') for l,s in [((0,0,.27),.34),((.3,.03,.19),.24),((-.29,-.02,.2),.26)]]
for k in range(14):
    a=random.uniform(3.4,6.0); p.append(ico('berry',(.3*math.cos(a),.33*math.sin(a),random.uniform(.2,.45)),(.032,)*3,'Ball_Red',1))
env['Bush_Berry']=join(p,'Bush_Berry')
p=[]
for i,(x,y,h) in enumerate([(0,0,.34),(.17,.06,.26),(-.15,.09,.22),(.05,-.14,.2),(-.1,-.1,.28)]):
    p.append(tube('s',[(x,y,0),(x,y,h)],.012,.009,'Stem_Green',5))
    for k in range(10): p.append(leaf('pt',(x,y,h),k*.6283,.15,.085,.034,'Petal_White',.1,.006,4))
    p.append(ico('e',(x,y,h+.012),(.032,.032,.022),'Flower_Yellow',2))
env['Flowers_Daisy']=join(p,'Flowers_Daisy')
p=[]
for i in range(12):
    x,y,h=random.uniform(-.25,.25),random.uniform(-.2,.2),random.uniform(.07,.14)
    p.append(tube('s',[(x,y,0),(x,y,h)],.008,.006,'Stem_Green',4))
    for k in range(3): p.append(ico('cl',(x+.035*math.cos(k*2.094),y+.035*math.sin(k*2.094),h),(.038,.038,.008),'Leaf_Green',1))
env['Clover_Patch']=join(p,'Clover_Patch')
p=[]
for x in (-.6,0,.6): p.append(box('post',(x,0,.3),(.1,.1,.6),'Wood_Brown'))
for z in (.22,.45): p.append(box('rail',(0,-.065,z),(1.36,.04,.09),'Wood_Brown'))
env['Fence_Wood']=join(p,'Fence_Wood')
rim=[]
for k in range(20):
    a=6.2832*k/20; s=random.uniform(.08,.12)
    rim.append(ico('s',(.66*math.cos(a),.66*math.sin(a)*.8,.02),(s,s*.85,s*.55),'Stone_Grey',1,False))
env['Pond_Rim']=join(rim,'Pond_Rim')
w=disc('Pond_Water',[(.66,-.02),(.65,.0)],'Water_Blue',48); w.scale.y=.8
bpy.ops.object.select_all(action='DESELECT'); w.select_set(True); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
env['Pond_Water']=w
for n,o in env.items(): assets[n]=('Environment',o)

# ---------- UV (box projection) + export ----------
for n,(folder,o) in assets.items():
    me=o.data; uv=me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        nx,ny,nz=(abs(c) for c in poly.normal)
        k=TEXOF.get(me.materials[poly.material_index].name,('',1))[1]
        for li in poly.loop_indices:
            co=me.vertices[me.loops[li].vertex_index].co
            u,v=(co.x,co.y) if nz>=max(nx,ny) else (co.x,co.z) if ny>=nx else (co.y,co.z)
            uv.data[li].uv=(u*k,v*k)
tris={}
for n,(folder,o) in assets.items():
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=f'{ROOT}/{folder}/{n}.fbx', use_selection=True, apply_scale_options='FBX_SCALE_ALL',
        axis_forward='-Z', axis_up='Y', bake_space_transform=True, object_types={'MESH'}, mesh_smooth_type='FACE')
    o.data.calc_loop_triangles(); tris[n]=len(o.data.loop_triangles)
print('TRIS',tris)

# material table (читается Unity-скриптом)
with open(ROOT+'/Materials/Materials.csv','w') as f:
    f.write('name,hex,smoothness,texture,emission\n')
    for n,(r,g,b,ro) in SPEC.items(): f.write(f'{n},{r:02X}{g:02X}{b:02X},{1-ro:.2f},{TEXOF.get(n,("",1))[0]},{EMIT.get(n,0)}\n')
os.remove(ROOT+'/Materials/Materials.md') if os.path.exists(ROOT+'/Materials/Materials.md') else None

# Blender shaders with textures
for n,m in MATS.items():
    nt=m.node_tree; P=nt.nodes['Principled BSDF']; r,g,b,ro=SPEC[n]
    if n in EMIT:
        P.inputs['Emission Color'].default_value=(*lin((r,g,b)),1); P.inputs['Emission Strength'].default_value=EMIT[n]
    if n=='Water_Blue':
        P.inputs['Base Color'].default_value=(*lin((28,70,80)),1); P.inputs['IOR'].default_value=1.33
        P.inputs['Metallic'].default_value=.6
        P.inputs['Base Color'].default_value=(*lin((120,165,175)),1); continue
    if n not in TEXOF: continue
    s=TEXOF[n][0]
    def img(kind,data):
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{TEX}/{s}_{kind}.png',check_existing=True)
        if data: t.image.colorspace_settings.name='Non-Color'
        return t
    mix=nt.nodes.new('ShaderNodeMix'); mix.data_type='RGBA'; mix.blend_type='MULTIPLY'; mix.inputs['Factor'].default_value=1
    mix.inputs[6].default_value=(*lin((r,g,b)),1); nt.links.new(img('BaseColor',False).outputs['Color'],mix.inputs[7])
    nt.links.new(mix.outputs[2],P.inputs['Base Color'])
    nm=nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=.15 if s=='Gloss' else .8
    nt.links.new(img('Normal',True).outputs['Color'],nm.inputs['Color']); nt.links.new(nm.outputs['Normal'],P.inputs['Normal'])

# ---------- diorama ----------
sc=bpy.context.scene
def place(n,loc,rz=0,s=1,copy=False):
    o=assets[n][1]
    if copy: o=o.copy(); sc.collection.objects.link(o)
    o.location=loc; o.rotation_euler=(0,0,rz); o.scale=(s,)*3
place('Ground_Grass',(0,0,0))
for i,(n,x,y) in enumerate([('Plant_01_Seedling',-1.25,-.35),('Plant_02_Leaves',-.62,.22),('Plant_03_Bud',.3,.35),('Plant_04_Flower',1.02,-.12)]):
    place(n,(x,y,.03))
place('Tree_Spruce',(-1.45,.75,0)); place('Tree_Spruce',(-.85,1.4,0),1,.75,True)
place('Tree_Birch',(1.4,.85,0),0,.95); place('Bush_Berry',(1.65,-.05,.01)); place('Bush_Berry',(-1.75,.05,.01),.3,.7,True)
place('Fence_Wood',(-.1,1.75,0)); place('Fence_Wood',(1.05,1.5,0),-.38,.85,True)
place('Flowers_Daisy',(-.9,-1.05,.02)); place('Flowers_Daisy',(1.35,-.8,.02),2,1,True); place('Flowers_Daisy',(.0,1.0,.02),1,.9,True)
place('Clover_Patch',(.95,-1.3,.02)); place('Clover_Patch',(-1.45,-.8,.02),1,1,True)
place('Pond_Water',(.05,-1.0,.055)); place('Pond_Rim',(.05,-1.0,.05))
place('Cloud',(.55,2.6,3.15),0,.72); place('Cloud',(-2.3,3.5,2.8),0,.55,True)
for i,c in enumerate(['Red','Blue','Green','Yellow','Purple']):
    place('Ball_'+c,((i-2)*.66,-2.75-.18*(i%2),-.32+.12*(i%2)),0,.54)

wd=sc.world=bpy.data.worlds.new('sky'); wd.use_nodes=True; nt=wd.node_tree
tc=nt.nodes.new('ShaderNodeTexCoord'); sep=nt.nodes.new('ShaderNodeSeparateXYZ'); ramp=nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tc.outputs['Window'],sep.inputs[0]); nt.links.new(sep.outputs['Y'],ramp.inputs['Fac'])
e=ramp.color_ramp.elements; e[0].position=.15; e[0].color=(*lin((255,214,170)),1); e[1].position=.95; e[1].color=(*lin((88,152,225)),1)
mid=e.new(.48); mid.color=(*lin((196,222,240)),1)
bg=nt.nodes['Background']; nt.links.new(ramp.outputs[0],bg.inputs['Color']); bg.inputs['Strength'].default_value=.75
def sun(e,col,rx,rz,ang):
    l=bpy.data.lights.new('s','SUN'); l.energy=e; l.color=col; l.angle=ang
    o=bpy.data.objects.new('s',l); sc.collection.objects.link(o); o.rotation_euler=(math.radians(rx),0,math.radians(rz))
sun(3.6,(1,.82,.6),56,-52,.08); sun(1.6,(.6,.75,1),62,140,.3)
cam=bpy.data.cameras.new('cam'); cam.lens=60; co=bpy.data.objects.new('cam',cam); sc.collection.objects.link(co); sc.camera=co
target=Vector((0,-.45,.95)); co.location=Vector((1.1,-11.2,4.1)); co.rotation_euler=(target-co.location).to_track_quat('-Z','Y').to_euler()
cam.dof.use_dof=True; cam.dof.focus_distance=(Vector((0,-.6,.5))-co.location).length; cam.dof.aperture_fstop=.45
sc.render.engine='CYCLES'; sc.cycles.samples=96; sc.cycles.use_denoising=True
sc.render.resolution_x=1080; sc.render.resolution_y=1440
for i in bpy.data.images:
    if i.source=='FILE': i.filepath=bpy.path.relpath(i.filepath, start=HERE)
bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/Blender/BubbleBloom3D_DemoSet.blend', relative_remap=False)
sc.render.image_settings.file_format='OPEN_EXR'; sc.render.filepath='/tmp/bb.exr'; bpy.ops.render.render(write_still=True)

# grade: bloom + filmic curve + vignette
im=bpy.data.images.load('/tmp/bb.exr'); W,H=im.size
a=np.array(im.pixels[:],dtype=np.float32).reshape(H,W,4)[::-1,:,:3].copy()
def blur(x,s):
    fy=np.fft.fftfreq(x.shape[0])[:,None]; fx=np.fft.fftfreq(x.shape[1])[None,:]
    g=np.exp(-2*(np.pi*s)**2*(fx*fx+fy*fy))
    pad=np.pad(x,((0,0),(0,0),(0,0)))
    return np.stack([np.real(np.fft.ifft2(np.fft.fft2(pad[...,c])*g)) for c in range(3)],-1)
br=np.clip(a-.95,0,6)
a=a+.35*blur(br,6)+.3*blur(br,22)+.2*blur(br,60)
# мягкое сжатие пересветов
a=np.where(a>.75,.75+.25*(1-np.exp(-(a-.75)/.25)),a)
a=np.clip(a,0,1); a=np.where(a<=.0031308,a*12.92,1.055*a**(1/2.4)-.055)
a=np.clip((a-.5)*1.06+.5,0,1)
yy,xx=np.mgrid[0:H,0:W]; d=((xx/W-.5)**2+(yy/H-.5)**2)
a*=(1-.45*np.clip(d-.08,0,1))[...,None]
save_path=ROOT+'/Export/cinematic.png'
Image.fromarray((a*255+.5).astype(np.uint8)).save(save_path); print('DONE')
