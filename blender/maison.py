# Maison connectée en 3D (style A : façade claire, toit anthracite) : construit la scène et calcule les images.
# blender --background --python maison.py -- CLIP LARGEUR ECHANTILLONS DOSSIER_ABSOLU IMAGES
#   CLIP : in (J'arrive) ou out (Je pars), 150 images chacun, 24 i/s
#          etat : images fixes, le numéro d'image additionne les boutons allumés :
#          1 éclairage, 2 volets, 4 garage, 8 caméras, 16 chauffage, 32 porte, 64 ventilation, 128 « z z z »,
#          256 voiture partie, 512 caméra masquée (elle est posée par-dessus dans la page)
#          calque : un seul élément sur fond transparent, voir CALQUES
#          jour : accueil du site, 0 avant travaux, 1 rénovée, 2 avec caméra, 3 connectée, 4 et 5 téléphone seul
#   IMAGES : 0,48,149  ou  0:150:1 (début:fin:pas)
# En --background, le script vide la scène. Dans un Blender ouvert (add-on MCP), il crée une scène
# « Maison » à part et ne supprime rien : définir ARGS=[...] avant exec(), puis lire la ligne de temps.
import bpy, math, sys, time
from mathutils import Vector
A=globals().get('ARGS') or sys.argv[sys.argv.index('--')+1:]
style='jouet'; clip=A[0]; W=int(A[1]); SPP=int(A[2]); out=A[3]
fr=A[4]
FR=list(range(*map(int,fr.split(':')))) if ':' in fr else [int(x) for x in fr.split(',')]
if bpy.app.background:
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
else:
    sc=bpy.data.scenes.new('Maison'); bpy.context.window.scene=sc
def lin(h):
    h=h.lstrip('#'); f=lambda c:c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
    return tuple(f(int(h[i:i+2],16)/255) for i in (0,2,4))+(1,)
PAL={
 'jouet':dict(brick='#E4DDD0',roof='#2E3A3C',trim='#F6F2EA',door='#1E5B4A',shut='#2E3A3C',gar='#3A4648',grass='#48705C',road='#30363C',path='#CDBFA8',tree='#2F6B52',tree2='#3F7F64',trunk='#6B4C3A',car='#F0735A',cab='#F6EFE3',tyre='#22272C',metal='#DfE5E2',soil='#3A3330',cat='#E9964A',puff='#F3EBDD',slat='#56635F'),
 'bd':dict(brick='#D9805F',roof='#27564A',trim='#FFF6E6',door='#1E5B4A',shut='#2C8268',gar='#FFF0D6',grass='#5FA377',road='#626C78',path='#E2D3B8',tree='#3F9A70',tree2='#66BD8E',trunk='#8A6047',car='#FF7F63',cab='#FFF6E6',tyre='#20262B',metal='#EEF3F0',soil='#7C5945'),
 'mono':dict(brick='#2A7560',roof='#17493B',trim='#7FC3A8',door='#123A30',shut='#17493B',gar='#3E9179',grass='#1E5B4A',road='#1A3F36',path='#3A8570',tree='#2F806A',tree2='#3E9A80',trunk='#17493B',car='#F2EFE6',cab='#CFE6DB',tyre='#0F211C',metal='#A9DCC6',soil='#143A30')}[style]
mats={}
def mat(n):
    if n in mats: return mats[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=lin(PAL[n]); b.inputs['Roughness'].default_value=.35 if n in('car','cab') else .75
    if style=='bd':
        t=nt.nodes.new('ShaderNodeBsdfToon'); t.inputs['Color'].default_value=lin(PAL[n]); t.inputs['Size'].default_value=.9; t.inputs['Smooth'].default_value=.05
        nt.links.new(t.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
    mats[n]=m; return m
def emi(n,h,s):
    if n in mats: return mats[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(0,0,0,1); b.inputs['Emission Color'].default_value=lin(h); b.inputs['Emission Strength'].default_value=s
    mats[n]=m; return m
def outline_mat():
    if 'ol' in mats: return mats['ol']
    m=bpy.data.materials.new('ol'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes
    N.remove(N['Principled BSDF']); g=N.new('ShaderNodeNewGeometry'); lp=N.new('ShaderNodeLightPath'); t=N.new('ShaderNodeBsdfTransparent'); e=N.new('ShaderNodeEmission'); e.inputs[0].default_value=lin('#0C1412')
    mx=N.new('ShaderNodeMixShader'); mx2=N.new('ShaderNodeMixShader'); L=nt.links.new
    # visible seulement par la caméra, faces arrière seulement
    L(g.outputs['Backfacing'],mx.inputs[0]); L(e.outputs[0],mx.inputs[1]); L(t.outputs[0],mx.inputs[2])
    L(lp.outputs['Is Camera Ray'],mx2.inputs[0]); L(t.outputs[0],mx2.inputs[1]); L(mx.outputs[0],mx2.inputs[2])
    L(mx2.outputs[0],N['Material Output'].inputs['Surface']); mats['ol']=m; return m
def fin(o,m,bev=.06,ol=True,parent=None):
    o.data.materials.append(m)
    if bev:
        k=o.modifiers.new('b','BEVEL'); k.width=bev; k.segments=4; k.limit_method='ANGLE'
    for p in o.data.polygons: p.use_smooth=True
    if bev:
        w=o.modifiers.new('w','WEIGHTED_NORMAL')
    if style=='bd' and ol:
        o.data.materials.append(outline_mat()); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.05; s.offset=1; s.use_flip_normals=True; s.material_offset=1; s.use_rim=False
    if parent: o.parent=parent
    return o
def mesh(n,v,f):
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); me.update(); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); return o
def box(c,s,m,bev=.06,rot=(0,0,0),parent=None,ol=True):
    x,y,z=[a/2 for a in s]
    o=mesh('box',[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    o.location=c; o.rotation_euler=rot
    return fin(o,m if not isinstance(m,str) else mat(m),min(bev,min(s)*.45),ol,parent)
def cyl(c,r,h,m,rot=(0,0,0),bev=.05,parent=None,ol=True,seg=48):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,vertices=seg,location=c,rotation=rot); o=bpy.context.object
    return fin(o,m if not isinstance(m,str) else mat(m),bev,ol,parent)
def ball(c,r,m,sq=(1,1,1),parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=48,ring_count=24,location=c); o=bpy.context.object; o.scale=sq
    return fin(o,mat(m),0,True,parent)
def light(kind,loc,e,h,size=1,tgt=None,ang=None):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=lin(h)[:3]
    if kind=='AREA': l.size=size
    elif kind=='SPOT': l.spot_size=math.radians(ang); l.spot_blend=.5; l.shadow_soft_size=size
    elif kind=='SUN': l.angle=size
    else: l.shadow_soft_size=size
    o=bpy.data.objects.new('l',l); sc.collection.objects.link(o); o.location=loc
    if tgt: o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o

R=math.radians
def ge(n,h): 
    m=emi(n,h,0); return m
def empty(loc,parent=None):
    o=bpy.data.objects.new('e',None); sc.collection.objects.link(o); o.location=loc
    if parent: o.parent=parent
    return o
# --- socle + circuit
box((1.2,-2.5,-.35),(14.4,13.6,.7),'grass',.34)
box((1.2,-2.5,-.95),(13.9,13.1,.7),'soil',.34)
box((1.2,-7.3,-.02),(14.4,3.5,.2),'road',.06)
for y in(-8.98,-5.62): box((1.2,y,.07),(14.4,.14,.08),'trim',.03)
for i in range(-2,4): box((.2+i*2.2,-7.3,.09),(1.0,.12,.02),'trim',.005)
box((4.5,-3.7,.03),(2.9,3.6,.08),'path',.03)
for i in range(4): box((0,-2.95-i*.72,.05),(1.05,.52,.09),'path',.04)
# --- maison
H=3.0
box((0,0,H/2),(5,4,H),'brick',.08)
o=mesh('gable',[(-2.5,-2,H-.05),(2.5,-2,H-.05),(0,-2,H+2.15),(-2.5,2,H-.05),(2.5,2,H-.05),(0,2,H+2.15)],[(0,1,2),(3,5,4),(0,2,5,3),(1,4,5,2),(0,3,4,1)]); fin(o,mat('brick'),.03)
ang=math.atan2(2.2,2.5); L=3.75
for q in(-1,1): box((q*(L/2-.02)*math.cos(ang),0,H+2.35-(L/2)*math.sin(ang)),(L,4.9,.28),'roof',.12,(0,q*ang,0))
cyl((0,0,H+2.36),.17,4.95,'roof',(R(90),0,0),.05)
box((1.45,.7,H+1.95),(.62,.62,1.5),'brick',.06); box((1.45,.7,H+2.75),(.82,.82,.2),'trim',.06)
for x,z in((-2.0,.55),(-1.3,.32),(2.0,.42),(1.05,2.72),(-1.2,2.75),(-2.1,2.65),(2.1,2.6),(-.95,3.5),(1.0,3.45)): box((x,-2.0,z),(.42,.07,.16),'brick',.03)
WIN={}; SLATS=[]
def window(k,x,z,w,h):
    WIN[k]=[ge('w'+k,'#FF9A1C'),None]
    box((x,-2.03,z),(w+.24,.14,h+.24),'trim',.05); box((x,-2.09,z),(w,.08,h),WIN[k][0],.02)
    box((x,-2.14,z),(.08,.06,h),'trim',.02); box((x,-2.14,z),(w,.06,.08),'trim',.02)
    box((x,-2.2,z-h/2-.16),(w+.45,.4,.12),'trim',.05); box((x,-2.2,z+h/2+.14),(w+.3,.38,.3),'shut',.08)
    n=6; sh=h/n
    for i in range(n): SLATS.append((box((x,-2.22,z),(w+.08,.07,sh*.88),'slat',.02),z+h/2-sh*(i+.5),z+h/2+.14,k))
    WIN[k][1]=light('AREA',(x,-2.5,z),0,'#FFB04A',.9,(x,-5,z-1.4))
window('L',-1.55,1.6,1.0,1.14); window('R',1.55,1.6,1.0,1.14)
WIN['O']=[ge('wO','#FF9A1C'),light('POINT',(0,-2.6,3.95),0,'#FFB04A',.3)]
cyl((0,-2.02,3.95),.5,.16,'trim',(R(90),0,0)); cyl((0,-2.1,3.95),.38,.08,WIN['O'][0],(R(90),0,0),.01)
box((0,-2.15,3.95),(.07,.05,.76),'trim',.01); box((0,-2.15,3.95),(.76,.05,.07),'trim',.01)
box((0,-2.03,1.05),(1.2,.16,2.1),'trim',.06); box((0,-2.1,1.02),(.92,.12,1.9),'door',.05)
WIN['D']=[ge('wD','#FF9A1C'),light('POINT',(0,-2.75,2.1),0,'#FFC469',.12)]
box((0,-2.17,1.5),(.5,.04,.42),WIN['D'][0],.02); ball((.32,-2.2,.95),.07,'metal')
box((0,-2.45,.1),(1.5,.8,.2),'path',.06); box((0,-2.4,2.3),(1.6,.8,.14),'roof',.06)
lampm=ge('lamp','#FFD27A'); cyl((0,-2.55,2.2),.13,.08,lampm,(0,0,0),.02)
LOCK=box((.74,-2.13,1.2),(.16,.08,.26),ge('lock','#6BE0AE'),.03)
# --- garage
gx0,gx1=2.5,6.5; gh=2.65
box((gx1-.1,.1,gh/2),(.22,3.8,gh),'brick',.06); box((4.5,1.9,gh/2),(4,.2,gh),'brick',.05)
box((2.73,-1.9,1.1),(.5,.24,2.2),'brick',.05); box((6.27,-1.9,1.1),(.48,.24,2.2),'brick',.05)
box((4.505,-1.9,2.42),(4.03,.26,.5),'brick',.05); box((4.5,0,.04),(3.8,3.9,.06),'path',.01)
box((4.55,0,gh+.1),(4.4,4.5,.28),'roof',.12)
box((3.2,1.6,.75),(.7,.4,1.5),'shut',.05)
GP=[]; n=5; ph=2.16/n
for i in range(n): GP.append((box((4.5,-1.72,0),(3.1,.09,ph*.95),'gar',.04),2.18-ph*(i+.5),2.44))
box((4.5,.1,2.62),(3.9,3.7,.1),'trim',.01); box((4.5,-1.75,2.6),(3.9,.12,.2),'brick',.01)
GL=light('AREA',(4.5,-.1,2.35),0,'#FFC469',1.6,(4.5,-.1,0))
gm=ge('gamb','#FFD9A0'); box((4.5,.4,2.46),(1.4,.3,.06),gm,.02)
# --- caméra
FIXC=[box((6.35,-2.12,2.5),(.2,.3,.2),'metal',.04),ball((6.35,-2.3,2.46),.13,'metal')]; RIG=empty((6.35,-2.4,2.42))
box((0,-.3,0),(.32,.74,.3),'trim',.12,parent=RIG); cyl((0,-.69,0),.115,.06,'tyre',(R(90),0,0),.02,parent=RIG)
ledm=ge('led','#FF4A4F'); cyl((0,-.72,0),.055,.04,ledm,(R(90),0,0),.01,parent=RIG)
def ghost(n,h,s): # lueur transparente, vue seulement par la caméra de rendu
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; N.remove(N['Principled BSDF'])
    e=N.new('ShaderNodeEmission'); e.name='E'; e.inputs[0].default_value=lin(h); e.inputs[1].default_value=s
    t=N.new('ShaderNodeBsdfTransparent'); x=N.new('ShaderNodeMixShader'); x.name='X'; x.inputs[0].default_value=0
    nt.links.new(t.outputs[0],x.inputs[1]); nt.links.new(e.outputs[0],x.inputs[2]); nt.links.new(x.outputs[0],N['Material Output'].inputs['Surface']); return m
def only_cam(o): o.visible_diffuse=o.visible_glossy=o.visible_shadow=o.visible_transmission=False
conem=ghost('cone','#5FC99E',.9)
bpy.ops.mesh.primitive_cone_add(radius1=.95,radius2=.05,depth=3.4,vertices=64,end_fill_type='NOTHING',location=(0,-2.45,0),rotation=(R(-90),0,0)); CONE=bpy.context.object; CONE.parent=RIG; CONE.data.materials.append(conem); only_cam(CONE)
# le cône s'efface vers son extrémité
_n=conem.node_tree; _c=_n.nodes.new('ShaderNodeTexCoord'); _s=_n.nodes.new('ShaderNodeSeparateXYZ'); _m=_n.nodes.new('ShaderNodeMapRange'); _k=_n.nodes.new('ShaderNodeMath'); _k.operation='MULTIPLY'; _k.name='K'; _k.inputs[1].default_value=0; _m.inputs['From Min'].default_value=-1.7; _m.inputs['From Max'].default_value=1.7; _n.links.new(_c.outputs['Object'],_s.inputs[0]); _n.links.new(_s.outputs['Z'],_m.inputs['Value']); _n.links.new(_m.outputs[0],_k.inputs[0]); _n.links.new(_k.outputs[0],_n.nodes['X'].inputs[0])
box((1.32,-2.03,3.14),(.62,.1,.36),'trim',.04)
for i in range(3): box((1.32,-2.09,3.04+i*.1),(.5,.05,.045),'shut',.01)
airm=ghost('air','#CFEFE2',1.3); AIR=[]
for k in range(3):
    c=bpy.data.curves.new('air','CURVE'); c.dimensions='3D'; c.bevel_depth=.028; c.use_fill_caps=True; sp=c.splines.new('POLY'); n=30; sp.points.add(n)
    for q in range(n+1): sp.points[q].co=(0,-1.5*q/n,.075*math.sin(q*.42),1)
    o=bpy.data.objects.new('air',c); sc.collection.objects.link(o); o.location=(1.32,-2.15,2.98+.17*k); c.materials.append(airm); only_cam(o); AIR.append(o)
ZZZ=[]
for k,(x,z,q) in enumerate(((-1.25,H+2.6,.55),(-1.8,H+3.15,.75),(-2.5,H+3.8,1.0))):
    c=bpy.data.curves.new('z','FONT'); c.body='z'; c.size=q*1.2; c.extrude=.05; c.bevel_depth=.02; c.align_x='CENTER'
    o=bpy.data.objects.new('z',c); sc.collection.objects.link(o); o.location=(x,-1.2,z); o.rotation_euler=(R(78),R(-10),R(22)); c.materials.append(emi('zzz','#F3EBDD',1.0)); ZZZ.append(o)
# --- wifi
WIFI=empty((0,-1.2,H+2.75)); WIFI.rotation_euler=(0,0,R(25))
for r in(.42,.74,1.06):
    c=bpy.data.curves.new('w','CURVE'); c.dimensions='3D'; c.bevel_depth=.06; c.use_fill_caps=True; sp=c.splines.new('POLY'); n=24; sp.points.add(n)
    for k in range(n+1): a=R(48+84*k/n); sp.points[k].co=(r*math.cos(a),0,r*math.sin(a),1)
    o=bpy.data.objects.new('w',c); sc.collection.objects.link(o); o.parent=WIFI; c.materials.append(emi('wifi','#5FC99E',1.1))
bpy.ops.mesh.primitive_uv_sphere_add(radius=.11,location=(0,0,.05)); o=bpy.context.object; o.parent=WIFI; o.data.materials.append(emi('wifi','#5FC99E',1.1))
# --- jardin
def tree(x,y,q):
    cyl((x,y,.5*q),.14*q,1.1*q,'trunk'); ball((x,y,1.65*q),.85*q,'tree',(1,1,1.1)); ball((x+.35*q,y-.4*q,1.25*q),.5*q,'tree2')
tree(-4.4,-.4,1.25); tree(-4.8,-3.4,.85); tree(7.6,1.4,1.1)
for x,y,r in((-2.2,-2.75,.42),(-1.5,-2.85,.32),(1.75,-2.75,.38),(7.4,-3.6,.45)): ball((x,y,r*.6),r,'tree2')
box((-2.6,-4.75,.3),(2.9,.42,.6),'brick',.08); box((-2.6,-4.75,.63),(3.05,.56,.12),'trim',.05)
box((1.55,-5.1,.5),(.12,.12,1),'trunk',.03); box((1.55,-5.1,1.08),(.36,.55,.34),'car',.12)
# --- chat
CX,CY,CZ=-2.5,-4.75,.69
ball((CX,CY,CZ+.2),.3,'cat',(1.35,.8,.75)); CH=empty((CX+.36,CY-.06,CZ+.2))
ball((0,0,.04),.2,'cat',(1,.95,.9),parent=CH)
for y in(-.1,.1):
    bpy.ops.mesh.primitive_cone_add(radius1=.075,depth=.15,vertices=16,location=(-.02,y,.22)); fin(bpy.context.object,mat('cat'),0,parent=CH)
EY=[ball((.165,y,.07),.032,'tyre',parent=CH) for y in(-.075,.075)]; ball((.19,0,.0),.024,'car',parent=CH)
TAIL=empty((CX-.36,CY,CZ+.1))
for i in range(5): ball((-.09*i,-.16*math.sin(i*.55),.0),.075-.006*i,'cat',parent=TAIL)
# --- fumée
PUFF=[ball((1.45,.7,H+3),.42,'puff') for _ in range(4)]
# --- voiture
car=empty((0,0,0)); shell=empty((0,0,0),car)
box((0,0,.62),(1.62,2.75,.62),'car',.27,parent=shell); box((0,.12,1.12),(1.36,1.65,.72),'cab',.27,parent=shell)
glass=emi('glass','#24414A',.35)
box((0,.12,1.14),(1.4,1.05,.36),glass,.12,parent=shell); box((0,.12,1.14),(1.0,1.7,.36),glass,.12,parent=shell); box((0,.12,1.14),(1.41,.1,.5),'cab',.03,parent=shell)
WH=[]
for x in(-.76,.76):
    for y in(-.85,.85):
        e=empty((x,y,.34),car); WH.append(e); cyl((0,0,0),.34,.28,'tyre',(0,R(90),0),.09,parent=e)
        cyl((.17*x,0,0),.17,.06,'metal',(0,R(90),0),.02,parent=e); box((.21*x,0,0),(.05,.3,.07),'car',.02,parent=e)
hl=ge('hl','#FFF0C2'); tail=ge('tail','#FF3B3F'); HL=[]
for x in(-.5,.5):
    cyl((x,-1.36,.68),.17,.08,hl,(R(90),0,0),.02,parent=shell); box((x,1.36,.7),(.3,.07,.15),tail,.03,parent=shell)
    l=light('SPOT',(x,-1.5,.7),0,'#FFE2A0',.05,(x*1.2,-6,-.4),52); l.parent=shell; HL.append(l)
box((0,-1.36,.42),(1.3,.12,.16),'metal',.05,parent=shell); box((0,1.36,.42),(1.3,.12,.16),'metal',.05,parent=shell)
for x in(-.86,.86): box((x,-.55,1.0),(.2,.14,.16),'car',.06,parent=shell)
car.scale=(1.08,)*3
def edge_fade(m,x0=-5.9,x1=-4.3): # la voiture se fond au bord gauche du socle
    nt=m.node_tree; N=nt.nodes; L=nt.links.new; O=N['Material Output'].inputs['Surface']; src=O.links[0].from_socket
    g=N.new('ShaderNodeNewGeometry'); sp=N.new('ShaderNodeSeparateXYZ'); mr=N.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'
    mr.inputs['From Min'].default_value=x0; mr.inputs['From Max'].default_value=x1
    t=N.new('ShaderNodeBsdfTransparent'); x=N.new('ShaderNodeMixShader')
    L(g.outputs['Position'],sp.inputs[0]); L(sp.outputs['X'],mr.inputs['Value']); L(mr.outputs[0],x.inputs[0]); L(t.outputs[0],x.inputs[1]); L(src,x.inputs[2]); L(x.outputs[0],O)
for m in(mat('car'),mat('cab'),mat('tyre'),mat('metal'),glass,hl,tail): edge_fade(m)
# ================= ANIMATION (tout est fonction de l'image f)
cl=lambda x:max(0,min(1,x)); ss=lambda f,a,b:(lambda t:t*t*(3-2*t))(cl((f-a)/(b-a)))
def back(f,a,b):
    t=cl((f-a)/(b-a)); c=1.9; return 1+(c+1)*(t-1)**3+c*(t-1)**2 if t>0 else 0
def poly(pts):
    d=[0]
    for p,q in zip(pts,pts[1:]): d.append(d[-1]+math.dist(p,q))
    return pts,d
def bez(a,b,c,d,n=40): return [tuple((1-t)**3*a[i]+3*(1-t)**2*t*b[i]+3*(1-t)*t*t*c[i]+t**3*d[i] for i in(0,1)) for t in [k/n for k in range(n+1)]]
def at(P,u):
    pts,d=P; u=max(0,min(d[-1],u)); 
    i=next((k for k in range(1,len(d)) if d[k]>=u),len(d)-1); t=(u-d[i-1])/(d[i]-d[i-1]); p,q=pts[i-1],pts[i]
    return p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t
def head(P,u,L=.9):
    a=at(P,u-L/2); b=at(P,u+L/2); return math.atan2(b[1]-a[1],b[0]-a[0])
IN=poly([(-9.5,-8.2),(.9,-8.2)]+bez((.9,-8.2),(3.4,-8.2),(4.5,-7.2),(4.5,-4.6))[1:]+[(4.5,.6)])
OUT1=poly([(4.5,.6),(4.5,-3.2)]+bez((4.5,-3.2),(4.5,-5.4),(4.9,-6.4),(6.6,-6.4))[1:]+[(7.0,-6.4)])
OUT2=poly([(7.0,-6.4),(-17,-6.4)])
def pchip(keys,f): # interpolation monotone de distance
    if f<=keys[0][0]: return keys[0][1]
    for (a,x,va),(b,y,vb) in zip(keys,keys[1:]):
        if f<=b:
            h=b-a; t=(f-a)/h; return (2*t**3-3*t*t+1)*x+(t**3-2*t*t+t)*h*va+(-2*t**3+3*t*t)*y+(t**3-t*t)*h*vb
    return keys[-1][1]
def drive(f):
    """x,y,cap,distance"""
    if clip in('etat','calque','jour'): return 4.5,.15,R(90),0
    if clip=='in':
        T=IN[1][-1]-.45; K=[(0,0,.27),(44,10.7,.28),(66,17.7,.22),(88,T,0)]
        u=pchip(K,f); x,y=at(IN,u); return x,y,head(IN,u),u
    T1=OUT1[1][-1]-.5; 
    if f<66:
        u=pchip([(18,.45,0),(40,5.4,.25),(62,T1,0)],f); x,y=at(OUT1,u); return x,y,head(OUT1,u)+math.pi,-u
    u=pchip([(68,.5,0),(92,6.5,.40),(122,21,.5)],f); x,y=at(OUT2,u); return x,y,math.pi,u
def state(f):
    d={'lock':1,'cam':1,'cone':0,'air':0,'zzz':0}
    if clip=='jour':
        n=int(f); L=float(n>=3); d.update(gar=0,gl=0,head=0,porch=L,w=dict.fromkeys('LROD',L),sh={'L':0,'R':.45 if n==0 else 0},trk=0,cat=1,puff=None,brake=0,lockp=0,cam=1,lock=L)
    elif clip=='calque':
        n=int(f); d.update(gar=0,gl=0,head=0,porch=0,w=dict.fromkeys('LROD',0),sh={'L':0,'R':0},trk=0,cat=0,puff=None,brake=0,lockp=0,cam=n==1,cone=n==2,air=n==3,zzz=n in(4,5,6),lock=n==8)
    elif clip=='etat':
        b=lambda n:float(f>>n&1); f=int(f); L=b(0); V=b(1)
        d.update(gar=b(2),gl=b(2),head=0,porch=L,w=dict.fromkeys('LROD',L),sh={'L':V,'R':V},trk=0,cat=0,puff=None,brake=0,lockp=0,cam=b(3),cone=b(3),lock=b(5),air=b(6),zzz=b(7))
        if b(4): d['puff']=f-22
    elif clip=='in':
        d['gar']=ss(f,34,56)*(1-ss(f,94,114)); d['gl']=ss(f,38,46)*(1-ss(f,108,118))
        d['head']=ss(f,0,10)*(1-ss(f,90,95)); d['porch']=back(f,28,38)
        d['sh']={'L':1-ss(f,98,114),'R':1-ss(f,105,121)}
        d['w']={'L':back(f,108,120),'R':back(f,115,127),'O':back(f,122,134),'D':back(f,102,112)}
        d['trk']=ss(f,10,24)*(1-ss(f,98,116)); d['cat']=ss(f,26,38)*(1-ss(f,124,140)); d['puff']=106; d['brake']=ss(f,50,60)*(1-ss(f,92,96)); d['lockp']=ss(f,96,102)*(1-ss(f,104,112)); d['lock']=1-ss(f,98,106); d['cone']=d['trk']
    else:
        d['gar']=ss(f,2,22)*(1-ss(f,64,84)); d['gl']=ss(f,3,10)*(1-ss(f,78,88)); d['head']=ss(f,10,14); d['porch']=1-ss(f,124,132)
        d['w']={'O':1-ss(f,84,90),'R':1-ss(f,92,98),'L':1-ss(f,100,106),'D':1-ss(f,108,114)}
        d['sh']={'R':ss(f,94,112),'L':ss(f,102,120)}
        d['trk']=ss(f,16,28)*(1-ss(f,122,138)); d['cat']=ss(f,14,26)*(1-ss(f,120,138)); d['puff']=None; d['brake']=1-ss(f,66,70); d['lockp']=ss(f,86,92)*(1-ss(f,96,106)); d['lock']=ss(f,86,92); d['cone']=d['trk']
    return d
def emit(m,v): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=max(0,v)
for k in WIN: # vitre visible même éteinte
    WIN[k][0].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=lin('#33505A'); WIN[k][0].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.25
def apply(f):
    d=state(f); x,y,h,u=drive(f)
    car.location=(x,y,.07); car.rotation_euler=(0,0,h+math.pi/2)
    for w in WH: w.rotation_euler=(u/.37,0,0)
    # tangage : accélération longitudinale
    v=lambda g:drive(g)[3]
    dt=1.5; acc=(v(f+dt)-2*v(f)+v(f-dt))/dt**2 if not(clip=='out' and 62<f<72) else 0
    stop=88 if clip=='in' else 62; b=f-stop; bounce=math.exp(-b/5)*math.sin(b*.9)*.06 if b>0 else 0
    shell.rotation_euler=(max(-.07,min(.07,-acc*2.2))+bounce*(1 if clip=='in' else -1),0,0); shell.location=(0,0,.018*math.sin(u*2.6)*(1 if abs(v(f+1)-v(f))>.05 else 0))
    hid=clip=='out' and f>=121 or clip=='etat' and int(f)&256>0
    for o in [car,shell]+WH:
        for c in o.children: c.hide_render=hid
    # clin de phares avant d'entrer
    hf=d['head']*(0 if hid else 1)*ss(x,-7.2,-4.6)
    if clip=='in' and (30<=f<33 or 36<=f<39): hf*=.12
    emit(hl,7*hf); emit(tail,(1.2+4*d['brake'])*(1 if hf>.05 else 0))
    for l in HL: l.data.energy=170*hf
    for o,zc,zt in GP: o.location.z=min(zt,zc+d['gar']*2.3)
    GL.data.energy=75*d['gl']; emit(gm,3*d['gl'])
    for o,zc,zt,k in SLATS: o.location.z=min(zt,zc+(1-d['sh'][k])*1.35)
    for k,(m,l) in WIN.items():
        a=d['w'][k]; op=1-d['sh'].get(k,0); emit(m,1.75*a)
        l.data.energy=max(0,a)*{'L':1.5+32*op,'R':1.5+32*op,'O':9,'D':0}[k]
    WIN['D'][1].data.energy=max(0,d['porch'])*26; emit(lampm,5*d['porch'])
    a=math.atan2(y+2.4,x-6.35)+math.pi/2; a=(a+math.pi)%(2*math.pi)-math.pi
    a=max(R(-80),min(R(80),a)); rest=R(-22); RIG.rotation_euler=(R(-0),0,rest+(a-rest)*d['trk']); RIG.rotation_euler.x=R(16)
    emit(ledm,d['cam']*(2+5*d['trk']*(.6+.4*math.sin(f*.8)))); conem.node_tree.nodes['K'].inputs[1].default_value=.2*d['cone']; CONE.hide_render=d['cone']<.01
    emit(mats['lock'],2.6*d['lock']); airm.node_tree.nodes['X'].inputs[0].default_value=.6*d['air']
    for o in AIR: o.hide_render=d['air']<.01
    for o in ZZZ: o.hide_render=d['zzz']<.01
    cz=d['cat']; ca=math.atan2(y-CY,x-CX); ca=max(R(-100),min(R(35),(ca+math.pi)%(2*math.pi)-math.pi)); CH.location.z=CZ+.2+.2*cz; CH.rotation_euler=(0,.28*(1-cz),R(-55)+(ca-R(-55))*cz)
    for e in EY: e.scale=(1,1,.18+.82*cz)
    TAIL.rotation_euler=(0,0,.45*math.sin(f*.25)*cz)
    LOCK.scale=(1+.7*d['lockp'],1,1+.7*d['lockp'])
    for i,p in enumerate(PUFF):
        p.hide_render=True
        if d['puff'] is not None:
            t=(f-d['puff']-i*7)/20
            if 0<t<1: p.hide_render=False; q=math.sin(math.pi*min(1,t*1.02))**.6*(.55+.6*t); p.scale=(q,)*3; p.location=(1.45+.35*math.sin(t*4+i),.7,H+2.95+1.9*t)
    k=1 if clip in('etat','calque','jour') else 1+.07*math.sin(f/149*2*math.pi*3); WIFI.scale=(k,k,k)
    calques(int(f) if clip=='calque' else None,clip=='etat' and int(f)&512>0)
    jour(int(f) if clip=='jour' else None)
RIGP=[o for o in RIG.children if o is not CONE]
CALQUES={0:RIGP,1:RIGP,2:[CONE],3:AIR,4:[ZZZ[0]],5:[ZZZ[1]],6:[ZZZ[2]],7:[PUFF[0]],8:[LOCK]} # 0 caméra éteinte, 1 allumée, 2 faisceau, 3 air, 4-6 z, 7 fumée, 8 serrure
def calques(n,sans_cam):
    for o in RIGP: o.hide_render=sans_cam or n is not None and n not in(0,1)
    if n is None:
        for o in sc.objects: o.is_holdout=False
        return
    garde=CALQUES[n]
    for o in sc.objects: o.is_holdout=o.type!='LIGHT' and o not in garde
    for g in CALQUES.values():
        if g is not garde and g is not RIGP and g!=[LOCK]:
            for o in g: o.hide_render=True
    for o in garde: o.hide_render=False
    if n==7: PUFF[0].scale=(1,1,1); PUFF[0].location=(1.45,.7,H+4.3)
# --- lumière, caméra de rendu
SUN=light('SUN',(0,0,10),.62,'#A9C6FF',R(14),None); SUN.rotation_euler=(R(48),R(-6),R(-38))
FILL=light('AREA',(14,-12,9),250,'#BFD6FF',7,(2,-2,1)); RIM=light('AREA',(-8,12,10),1300,'#9DB9FF',6,(1,0,3))
# --- accueil : téléphone, sol qui reçoit l'ombre, maison avant travaux
TEL=empty((7.75,-3.2,6.75)); TEL.rotation_euler=(R(-14),R(5),R(12)); TELP=[]
TEL.scale=(1.42,)*3
def tel(c,t,m,b): # plaque aux coins arrondis de rayon b
    x,z=t[0]/2-b,t[2]/2-b; P2=[(sx*x+b*math.cos(a+k*math.pi/20),sz*z+b*math.sin(a+k*math.pi/20)) for sx,sz,a in((1,1,0),(-1,1,math.pi/2),(-1,-1,math.pi),(1,-1,1.5*math.pi)) for k in range(11)]
    n=len(P2); v=[(px,-t[1]/2,pz) for px,pz in P2]+[(px,t[1]/2,pz) for px,pz in P2]
    o=mesh('tel',v,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)])
    o.location=c; fin(o,mat(m),.025,parent=TEL); TELP.append(o); return o
tel((0,0,0),(1.75,.22,3.1),'tyre',.22); tel((0,-.1,0),(1.58,.08,2.93),'trim',.17); tel((0,-.16,1.27),(.5,.04,.08),'tyre',.039)
tel((0,-.16,.72),(1.2,.05,.2),'shut',.099); tel((-.2,-.16,.36),(.8,.05,.16),'slat',.079)
TON=[tel((0,-.2,-.45),(1.2,.14,.62),'door',.309),tel((.29,-.3,-.45),(.46,.14,.46),'trim',.229)]
TOFF=[tel((0,-.2,-.45),(1.2,.14,.62),'slat',.309),tel((-.29,-.3,-.45),(.46,.14,.46),'trim',.229)]
SOL=box((1.2,-2.5,-1.35),(60,60,.05),'path',0); SOL.is_shadow_catcher=True
AVANT=dict(brick='#A89B86',roof='#7B6355',trim='#B9AE98',door='#7A6A58',shut='#83786A',slat='#9A8F7E',gar='#958877',grass='#7F7F55',tree2='#6F7D55')
def usure(m): # taches de saleté, dosées par le noeud « U »
    nt=m.node_tree; N=nt.nodes; b=N['Principled BSDF']
    n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1.6; n.inputs['Detail'].default_value=6; n.inputs['Roughness'].default_value=.65
    g=N.new('ShaderNodeTexCoord'); r=N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value=.46; r.inputs['From Max'].default_value=.62
    k=N.new('ShaderNodeMath'); k.operation='MULTIPLY'; k.name='U'; k.inputs[1].default_value=0
    x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.name='C'; x.inputs[6].default_value=b.inputs['Base Color'].default_value; x.inputs[7].default_value=lin('#5B4F42')
    L=nt.links.new; L(g.outputs['Object'],n.inputs['Vector']); L(n.outputs[0],r.inputs['Value']); L(r.outputs[0],k.inputs[0]); L(k.outputs[0],x.inputs[0]); L(x.outputs[2],b.inputs['Base Color'])
for q in('brick','roof','gar'): usure(mat(q))
def jour(n):
    j=n is not None; tel_seul=n in(4,5)
    for o in TELP: o.hide_render=not tel_seul
    for o in TON: o.hide_render=n!=5
    for o in TOFF: o.hide_render=n!=4
    SOL.hide_render=not j or tel_seul
    for q in AVANT:
        c=lin(AVANT[q] if n==0 else PAL[q]); m=mat(q)
        (m.node_tree.nodes['C'].inputs[6] if 'C' in m.node_tree.nodes else m.node_tree.nodes['Principled BSDF'].inputs['Base Color']).default_value=c
        if 'U' in m.node_tree.nodes: m.node_tree.nodes['U'].inputs[1].default_value=.75 if n==0 else 0
    for o in WIFI.children: o.hide_render=j and n!=3
    for o in FIXC: o.hide_render=j and n<2
    for o,zc,zt,k in SLATS: o.rotation_euler.y=.07 if n==0 and k=='R' else 0
    SUN.data.energy,SUN.data.color,SUN.data.angle=(4.2,lin('#FFF1DC')[:3],R(22)) if j else (.62,lin('#A9C6FF')[:3],R(14))
    SUN.rotation_euler=(R(34),R(4),R(-20)) if j else (R(48),R(-6),R(-38))
    FILL.data.energy=300 if j else 250; RIM.data.energy=500 if j else 1300
    N=sc.world.node_tree.nodes['Background'].inputs; N[0].default_value=lin('#DCE8F2' if j else '#6C8FB8'); N[1].default_value=.95 if j else .17
    sc.view_settings.exposure=-.1 if j else .55; sc.view_settings.look='AgX - Medium High Contrast'
    if j:
        for o in RIGP: o.hide_render=n<2
        for o in sc.objects: o.is_holdout=False
        if tel_seul:
            for o in sc.objects: o.hide_render=o.type!='LIGHT' and o not in TELP or o in (TOFF if n==5 else TON)
    elif JOUR[0]: # retour à la nuit : ne rien laisser caché
        for o in sc.objects:
            if o not in TELP and o is not SOL and o not in PUFF and o not in AIR and o not in ZZZ and o is not CONE: o.hide_render=False
    JOUR[0]=j
JOUR=[False]
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=lin('#6C8FB8'); w.node_tree.nodes['Background'].inputs[1].default_value=.17
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
cam.lens=69; t=Vector((.7,-2.3,2.15)); co.location=t+Vector((15,-34,13)); co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler()
def gpu():
    """Carte graphique si Cycles en trouve une (OptiX, CUDA, HIP, Metal, oneAPI), sinon processeur."""
    p=bpy.context.preferences.addons['cycles'].preferences
    for t in('OPTIX','CUDA','HIP','METAL','ONEAPI'):
        try: p.compute_device_type=t
        except TypeError: continue
        p.get_devices(); on=[d for d in p.devices if d.type==t]
        if on:
            for d in p.devices: d.use=d.type==t
            sc.cycles.device='GPU'; sc.cycles.denoising_use_gpu=True; print('GPU',t,[d.name for d in on],flush=True); return
    print('Processeur',flush=True)
r=sc.render; r.engine='CYCLES'; gpu(); r.film_transparent=True; r.resolution_x=W; r.resolution_y=int(W*.8); sc.cycles.samples=SPP; sc.cycles.use_denoising=True; sc.cycles.max_bounces=4; sc.cycles.transparent_max_bounces=24; r.use_persistent_data=True
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.55
r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'
if not bpy.app.background: # Blender ouvert : la ligne de temps joue le film
    sc.frame_start=0; sc.frame_end=149; r.fps=24; apply(FR[0])
    def suivre(scene,*_):
        if scene.name==sc.name: apply(scene.frame_current)
    bpy.app.handlers.frame_change_pre.append(suivre)
elif __name__=='__main__':
    for f in FR:
        t0=time.time(); apply(f); r.filepath=f'{out}/{clip}_{f:03d}.png'; bpy.ops.render.render(write_still=True,scene=sc.name); print('RENDER',f,round(time.time()-t0,1),flush=True)
