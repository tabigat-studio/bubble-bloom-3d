# Узнаваемые объекты для локаций уровней (low-poly): FBX + GLB для веб-прототипа
import os, sys, math
HERE=os.path.dirname(os.path.abspath(__file__))
src=open(HERE+'/build_assets.py').read().split('# --- export')[0].split('assets = {}')[0]
__file__=HERE+'/build_assets.py'; exec(src)
NEW={'Brick_Red':(176,86,62,.85),'Dome_Green':(96,160,140,.5),'Wall_Cream':(236,220,182,.85),'Wall_White':(244,242,236,.8),
 'Roof_Dark':(66,70,92,.6),'Roof_Orange':(200,96,52,.7),'Wood_Light':(196,148,92,.75),'Gold':(232,184,60,.35),
 'Steel_Red':(186,54,50,.45),'Granite':(150,148,146,.9),'River_Blue':(60,130,190,.15),'Needle_Dark':(44,112,72,.75)}
SPEC.update(NEW)
def box(c,s,m):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bm.transform(Matrix.LocRotScale(Vector(c),None,Vector(s))); return obj('b',bm,m,False)
def cyl(c,r1,r2,h,m,seg=16,rot=None,smooth=False):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r1,radius2=r2,depth=h)
    bm.transform(Matrix.LocRotScale(Vector(c),rot,Vector((1,1,1)))); return obj('c',bm,m,smooth)
def onion(x,y,z,r):
    return [ico('d',(x,y,z+r*.75),(r,r,r*.9),'Dome_Green',3), cyl((x,y,z+r*1.85),r*.25,0,r*.8,'Dome_Green'), ico('g',(x,y,z+r*2.35),(r*.14,)*3,'Gold',1)]
def windows(x,y,z0,n,step,w=.09):
    return [box((x,y,z0+i*step),(w,.03,w*1.6),'Roof_Dark') for i in range(n)]
out={}
# Мюнхен: Фрауэнкирхе
p=[box((0,.25,.6),(1.0,.6,1.2),'Brick_Red'), cyl((0,.25,1.4),.56,0,.55,'Roof_Orange',4,Matrix.Rotation(math.pi/4,3,'Z').to_quaternion())]
for x in (-.4,.4):
    p+=[box((x,-.1,1.05),(.42,.42,2.1),'Brick_Red'), cyl((x,-.1,2.16),.24,.24,.14,'Wall_Cream',8)]+onion(x,-.1,2.2,.24)+windows(x,-.32,.7,4,.38)
out['City_Munich']=p
# Варшава: Дворец культуры и науки
p=[box((0,0,.3),(1.5,.6,.6),'Wall_Cream')]
for w,z,h in [(.7,1.0,.8),(.5,1.65,.5),(.34,2.1,.4)]: p+=[box((0,0,z),(w,w,h),'Wall_Cream')]+windows(0,-w/2-.012,z-h/4,2,h/2,.07)
for x in (-.65,.65): p+=[box((x,0,.72),(.22,.3,.28),'Wall_Cream'), cyl((x,0,.98),.14,0,.26,'Roof_Orange',8)]
p+=[cyl((0,0,2.5),.15,.08,.4,'Wall_Cream',8), cyl((0,0,2.95),.05,.0,.55,'Gold',8)]
out['City_Warsaw']=p
# Прага: мостовая башня и арки
p=[box((0,0,1.1),(.7,.5,1.6),'Wall_Cream'), box((-.26,0,.15),(.18,.5,.3),'Wall_Cream'), box((.26,0,.15),(.18,.5,.3),'Wall_Cream'),
   cyl((0,0,2.35),.55,0,.95,'Roof_Dark',4,Matrix.Rotation(math.pi/4,3,'Z').to_quaternion())]
for x in (-.34,.34):
    for y in (-.24,.24): p+=[cyl((x,y,2.02),.07,.07,.3,'Wall_Cream',8), cyl((x,y,2.35),.11,0,.4,'Roof_Dark',8)]
for x in (-.8,.8): p+=[box((x,0,.38),(.9,.35,.16),'Granite'), box((x+.3*(1 if x>0 else -1),0,.16),(.16,.35,.32),'Granite')]
p+=windows(0,-.265,1.0,3,.34,.11)
out['City_Prague']=p
# Вена: колесо обозрения
R,Z=1.15,1.45; face=Matrix.Rotation(math.pi/2,3,'X').to_quaternion(); p=[]
ring=[(R*math.cos(a),0,Z+R*math.sin(a)) for a in (2*math.pi*k/32 for k in range(33))]
p.append(tube('rim',ring,.04,.04,'Steel_Red',6))
for k in range(12):
    a=2*math.pi*k/12; e=(R*math.cos(a),0,Z+R*math.sin(a))
    p+=[tube('spoke',[(0,0,Z),e],.015,.015,'Steel_Red',5), box((e[0],0,e[2]-.12),(.17,.2,.15),'Wall_White'), box((e[0],0,e[2]-.03),(.2,.23,.04),'Roof_Orange')]
for x in (-.7,.7): p.append(tube('leg',[(x,.12,0),(0,.08,Z)],.055,.045,'Steel_Red',6))
p.append(cyl((0,0,Z),.13,.13,.16,'Gold',12,face))
out['City_Vienna']=p
# Пассау: собор Св. Стефана и три реки
p=[box((0,.2,.55),(1.1,.5,1.1),'Wall_White'), box((0,.2,1.18),(1.14,.54,.16),'Roof_Orange')]
for x in (-.5,.5): p+=[box((x,-.05,.85),(.36,.36,1.7),'Wall_White')]+onion(x,-.05,1.7,.22)+windows(x,-.245,.55,3,.38)
p+=[cyl((0,.2,1.5),.3,.3,.5,'Wall_White',8)]+onion(0,.2,1.75,.34)
for y,m in [(-.5,'River_Blue'),(-.64,'Dome_Green'),(-.78,'Roof_Dark')]: p.append(box((0,y,.05),(1.9,.13,.04),m))  # Дунай, Инн, Ильц
out['City_Passau']=p
# Фрайунг-Графенау: башня тропы по кронам (Нойшёнау), гранит и ели
p=[]
prof=[(0,.55),(.5,.72),(1.0,.8),(1.5,.72),(2.0,.55),(2.5,.34)]
for k in range(10):
    a=2*math.pi*k/10; p.append(tube('rib',[(r*math.cos(a+z*.35),r*math.sin(a+z*.35)*.7,z) for z,r in prof],.04,.03,'Wood_Light',5))
for z,r in prof[1:]:
    p.append(tube('walk',[(r*math.cos(2*math.pi*k/24),r*.7*math.sin(2*math.pi*k/24),z) for k in range(25)],.045,.045,'Wood_Light',6))
p.append(cyl((0,0,1.3),.07,.07,2.6,'Wood_Light',8))
for x,y,s in [(-.95,-.1,.26),(.9,-.2,.2),(.7,-.45,.14)]: p.append(ico('rock',(x,y,s*.5),(s,s*.8,s*.7),'Granite',1,False))
for x in (-1.05,1.08):
    for z,r in [(.35,.32),(.65,.25),(.92,.17)]: p.append(cyl((x,.25,z),r,0,.45,'Needle_Dark',10))
out['City_FreyungGrafenau']=p
os.makedirs(ROOT+'/Environment/Landmarks',exist_ok=True)
for n,parts in out.items():
    o=join(parts,n); out[n]=o
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=f'{ROOT}/Environment/Landmarks/{n}.fbx',use_selection=True,apply_scale_options='FBX_SCALE_ALL',
        axis_forward='-Z',axis_up='Y',bake_space_transform=True,object_types={'MESH'})
    o.data.calc_loop_triangles(); print('TRIS',n,len(o.data.loop_triangles))
csv=ROOT+'/Materials/Materials.csv'; have={l.split(',')[0] for l in open(csv)}
with open(csv,'a') as f:
    for n,(r,g,b,ro) in NEW.items():
        if n not in have: f.write(f'{n},{r:02X}{g:02X}{b:02X},{1-ro:.2f},,0\n')
if len(sys.argv)>1: bpy.ops.export_scene.gltf(filepath=sys.argv[1],export_format='GLB',export_cameras=False,export_lights=False)
