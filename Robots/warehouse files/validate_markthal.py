"""Centrale Markthal -- reproducible Blender 5.2 architectural study.
Run with blender --background --factory-startup --python scripts/build_markthal.py
All geometry and all texture pixels are generated locally. Units are metres.
"""
import bpy, math, json, random, sys, time, os, tempfile, struct
from pathlib import Path
from mathutils import Vector
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
# Blender's image packing exporter uses Python TemporaryDirectory. Set both the
# environment and Python's cached path BEFORE any glTF export work is imported.
# This also makes builds independent of permissions in the Windows user TEMP.
PROJECT_TEMP = ROOT / '.build_temp'
PROJECT_TEMP.mkdir(parents=True, exist_ok=True)
os.environ['TEMP'] = os.environ['TMP'] = str(PROJECT_TEMP)
tempfile.tempdir = str(PROJECT_TEMP)
bpy.context.preferences.filepaths.temporary_directory = str(PROJECT_TEMP)
print('PROJECT_TEMP', tempfile.gettempdir(), flush=True)
for folder in ('previews', 'textures', 'reports'):
    (ROOT / folder).mkdir(parents=True, exist_ok=True)
random.seed(1934)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for block in list(bpy.data.collections):
    bpy.data.collections.remove(block)
SC = bpy.context.scene
SC.unit_settings.system = 'METRIC'
SC.unit_settings.scale_length = 1
SC['asset_title'] = 'Centrale Markthal | Amsterdam | 1932-1934'
SC['architect'] = 'Nicolaas Lansdorp / Dienst Publieke Werken Amsterdam'
SC['source'] = 'RCE monument 526739 and supplied reference photographs'
SC['dimensions_note'] = '70 x 100 m main rectangle; elevations inferred; see README'
SC['storeys'] = 4
SC['roof_trusses'] = 16
SC['short_wall_braces_each'] = 8
SC['short_wall_gallery_levels'] = 3
SC['eave_height_assumed_m'] = 19.2
SC['ridge_height_assumed_m'] = 27.4
EAVE, RIDGE = 19.2, 27.4
MAT, COL, BATCHES = {}, {}, []

def collection(name):
    c = bpy.data.collections.new(name)
    SC.collection.children.link(c)
    COL[name] = c
    return c

for n in ('01_Foundation_Floor', '02_Long_Walls_Offices', '03_End_Gables',
          '04_Roof_Steel_16_Frames', '05_Roof_Panels_Skylights',
          '06_Galleries_Braces', '07_Rear_Stair_Clocks',
          '08_Corner_Stair_Towers', '09_Doors_Windows',
          '10_Heaters_Services', '90_Presentation'):
    collection(n)

def principled(name, color, rough=.6, metal=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    p = m.node_tree.nodes.get('Principled BSDF')
    p.name = 'NATIVE_PROCEDURAL'
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    MAT[name] = m
    return m, p

def image_array(name, rgb, data=False):
    h, w = rgb.shape[:2]
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[:, :, :3] = np.clip(rgb, 0, 1)
    im = bpy.data.images.new(name, width=w, height=h, alpha=True)
    if data:
        im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(rgba.ravel())
    im.filepath_raw = str(ROOT / 'textures' / (name + '.png'))
    im.file_format = 'PNG'
    im.save()
    im.pack()
    return im

def brick_maps():
    # Tile is 2.4 x 1.28 metres. 16 courses, 10 stretchers per course.
    n = 1024
    yy, xx = np.mgrid[:n, :n].astype(np.float32)
    course = np.floor(yy / n * 16)
    u = xx / n * 10 + (course % 2) * .5
    v = yy / n * 16
    edge = np.minimum.reduce([u % 1 * .24, (1-u % 1)*.24,
                              v % 1*.08, (1-v % 1)*.08])
    bevel = np.clip((edge-.003)/.0035, 0, 1)
    cell = (np.sin(np.floor(u)*51.93 + course*117.8)*43758.5) % 1
    rng = np.random.default_rng(1934)
    noise = rng.random((n,n), dtype=np.float32)
    tone = .85 + cell*.24 + (noise-.5)*.10
    mortar = np.array([.32,.29,.225], dtype=np.float32)
    for name, rgb in [('Brick_Interior', (.61,.455,.235)),
                      ('Brick_Exterior', (.325,.246,.158))]:
        color = np.array(rgb)[None,None,:]*tone[:,:,None]
        color = color*bevel[:,:,None] + mortar[None,None,:]*(1-bevel[:,:,None])
        image_array(name+'_BaseColor', color)
    h = bevel*.004 + noise*.00016
    dy, dx = np.gradient(h)
    normal = np.dstack((-dx*n/2.4, -dy*n/1.28, np.ones_like(dx)))
    normal /= np.linalg.norm(normal, axis=2)[:,:,None]
    image_array('Brick_NormalGL', normal*.5+.5, True)
    rough = .55 + (1-bevel)*.2 + noise*.07
    image_array('Brick_Roughness', np.repeat(rough[:,:,None],3,2), True)
    image_array('Brick_ORM', np.dstack((np.ones_like(rough),rough,np.zeros_like(rough))), True)

brick_maps()

def brick_material(name, base1, base2, tile):
    m,p = principled(name, base1, .6)
    n,l = m.node_tree.nodes, m.node_tree.links
    uv=n.new('ShaderNodeTexCoord'); uv.location=(-850,100)
    mapping=n.new('ShaderNodeVectorMath'); mapping.operation='MULTIPLY'
    mapping.inputs[1].default_value=(2.4,1.28,1)
    l.new(uv.outputs['UV'],mapping.inputs[0])
    brick=n.new('ShaderNodeTexBrick'); brick.name='Live brick courses (metres)'
    brick.offset=.5; brick.offset_frequency=2
    brick.inputs['Color1'].default_value=(*base1,1)
    brick.inputs['Color2'].default_value=(*base2,1)
    brick.inputs['Mortar'].default_value=(.19,.17,.12,1)
    brick.inputs['Scale'].default_value=1
    brick.inputs['Mortar Size'].default_value=.0035
    brick.inputs['Mortar Smooth'].default_value=.002
    brick.inputs['Brick Width'].default_value=.24
    brick.inputs['Row Height'].default_value=.08
    l.new(mapping.outputs[0],brick.inputs['Vector'])
    noise=n.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=5
    noise.inputs['Detail'].default_value=3
    l.new(mapping.outputs[0],noise.inputs['Vector'])
    mix=n.new('ShaderNodeMixRGB'); mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=.19
    l.new(brick.outputs['Color'],mix.inputs[1]); l.new(noise.outputs['Color'],mix.inputs[2])
    l.new(mix.outputs[0],p.inputs['Base Color'])
    bump=n.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=.48
    bump.inputs['Distance'].default_value=.006; bump.invert=True
    l.new(brick.outputs['Fac'],bump.inputs['Height']); l.new(bump.outputs[0],p.inputs['Normal'])
    p.location=(400,150)
    export=n.new('ShaderNodeBsdfPrincipled'); export.name='PORTABLE_GLTF'; export.location=(400,-400)
    for suffix,socket in [('BaseColor','Base Color'),('Roughness','Roughness')]:
        tex=n.new('ShaderNodeTexImage')
        tex.image=bpy.data.images[tile+'_BaseColor' if suffix=='BaseColor' else 'Brick_Roughness']
        l.new(tex.outputs['Color'],export.inputs[socket])
    tex=n.new('ShaderNodeTexImage'); tex.image=bpy.data.images['Brick_NormalGL']
    normal=n.new('ShaderNodeNormalMap'); normal.inputs['Strength'].default_value=.75
    l.new(tex.outputs['Color'],normal.inputs['Color']); l.new(normal.outputs[0],export.inputs['Normal'])
    m['portable_material_note']='Locally generated repeating PBR texture approximation of live brick shader'
    return m

brick_material('Brick | yellow glazed interior', (.54,.365,.155), (.39,.254,.095), 'Brick_Interior')
brick_material('Brick | weathered ochre exterior', (.27,.18,.108), (.19,.123,.072), 'Brick_Exterior')
for name, color, rough,metal in [
    ('Steel | graphite riveted ribs',(.065,.079,.083),.48,.72),
    ('Steel | glazing bars',(.15,.18,.18),.4,.65),
    ('Metal | pale window frames',(.43,.48,.46),.4,.5),
    ('Concrete | gallery edges',(.37,.35,.30),.84,0),
    ('Concrete | worn hall floor',(.22,.23,.225),.83,0),
    ('Roof | dark opaque decking',(.12,.135,.13),.82,.1),
    ('Stone | dark plinth',(.12,.10,.077),.88,0),
    ('Tile | stair coping',(.25,.115,.052),.52,0),
    ('Door | mustard painted timber',(.39,.29,.115),.68,0),
    ('Heater | patinated olive metal',(.11,.135,.12),.59,.45),
    ('Clock | aged ivory hands',(.73,.70,.54),.38,.4),
    ('Recess | deep shadow',(.025,.032,.032),.95,0),
    ('Glass | office windows',(.29,.41,.42),.17,.15),
    ('Glass | translucent roof',(.62,.76,.81),.24,0),
    ('Presentation | ground',(.29,.31,.30),.9,0),
]:
    m,p=principled(name,color,rough,metal)
    if name.startswith('Concrete') or name.startswith('Roof') or name.startswith('Steel | graphite'):
        n,l=m.node_tree.nodes,m.node_tree.links
        noise=n.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=3.3
        noise.inputs['Detail'].default_value=4
        tex=n.new('ShaderNodeTexCoord'); l.new(tex.outputs['Object'],noise.inputs['Vector'])
        noise.inputs['Scale'].default_value=.65 if name.startswith('Concrete') else 3.3
        ramp=n.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].color=(*(c*.43 for c in color),1)
        ramp.color_ramp.elements[1].color=(*(c*1.24 for c in color),1)
        l.new(noise.outputs['Fac'],ramp.inputs[0]); l.new(ramp.outputs[0],p.inputs['Base Color'])
        bump=n.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=.2
        bump.inputs['Distance'].default_value=.025
        l.new(noise.outputs['Fac'],bump.inputs['Height']); l.new(bump.outputs[0],p.inputs['Normal'])
        export=n.new('ShaderNodeBsdfPrincipled'); export.name='PORTABLE_GLTF'
        export.inputs['Base Color'].default_value=(*color,1)
        export.inputs['Roughness'].default_value=rough
        export.inputs['Metallic'].default_value=metal
    if name=='Glass | office windows':
        p.inputs['Transmission Weight'].default_value=.72
        p.inputs['IOR'].default_value=1.45
    if name=='Glass | translucent roof':
        p.inputs['Transmission Weight'].default_value=.87
        p.inputs['IOR'].default_value=1.12
        p.inputs['Emission Color'].default_value=(.38,.53,.66,1)
        p.inputs['Emission Strength'].default_value=.16

BR='Brick | yellow glazed interior'; EXT='Brick | weathered ochre exterior'
ST='Steel | graphite riveted ribs'; BAR='Steel | glazing bars'
FR='Metal | pale window frames'; CON='Concrete | gallery edges'
FLOOR='Concrete | worn hall floor'; ROOF='Roof | dark opaque decking'
DOOR='Door | mustard painted timber'; DARK='Recess | deep shadow'
GL='Glass | office windows'; SKY='Glass | translucent roof'
PLINTH='Stone | dark plinth'; TILE='Tile | stair coping'; HEAT='Heater | patinated olive metal'

class Batch:
    def __init__(self,name,col,default=ST,**props):
        self.name,self.col,self.default,self.props=name,col,default,props
        self.v=[]; self.f=[]; self.mi=[]; self.mats=[]
        BATCHES.append(self)
    def add(self,verts,faces,mat=None):
        mat=mat or self.default
        if mat not in self.mats: self.mats.append(mat)
        idx=self.mats.index(mat); off=len(self.v)
        self.v.extend(verts); self.f.extend([tuple(i+off for i in face) for face in faces])
        self.mi.extend([idx]*len(faces))
    def box(self,c,s,mat=None):
        x,y,z=c; a,b,d=(v*.5 for v in s)
        self.add([(x-a,y-b,z-d),(x+a,y-b,z-d),(x+a,y+b,z-d),(x-a,y+b,z-d),
                  (x-a,y-b,z+d),(x+a,y-b,z+d),(x+a,y+b,z+d),(x-a,y+b,z+d)],
                 [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
    def beam(self,a,b,w=.1,d=None,mat=None):
        a,b=Vector(a),Vector(b); direction=b-a
        if direction.length<1e-7: return
        q=direction.to_track_quat('Z','Y'); d=d or w
        verts=[]
        for z in (0,direction.length):
            for x,y in ((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)):
                verts.append(tuple(a+q@Vector((x,y,z))))
        self.add(verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
    def cylinder(self,a,b,r=.04,mat=None,sides=10):
        a,b=Vector(a),Vector(b); q=(b-a).to_track_quat('Z','Y'); verts=[]
        for p in (a,b):
            for i in range(sides):
                v=Vector((r*math.cos(i*math.tau/sides),r*math.sin(i*math.tau/sides),0))
                verts.append(tuple(p+q@v))
        faces=[tuple(reversed(range(sides))),tuple(range(sides,2*sides))]
        faces.extend((i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides))
        self.add(verts,faces,mat)
    def profile(self,points,y0,y1,mat=None):
        # XZ polygon, extruded along Y.
        n=len(points); verts=[(x,y,z) for y in (y0,y1) for x,z in points]
        faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
        faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
        self.add(verts,faces,mat)
    def finish(self):
        if not self.v: return None
        mesh=bpy.data.meshes.new(self.name+' | Mesh')
        mesh.from_pydata(self.v,[],self.f); mesh.update()
        for mat in self.mats: mesh.materials.append(MAT[mat])
        for p,mi in zip(mesh.polygons,self.mi): p.material_index=mi
        # Recalculate consistently outward normals, including profile extrusions.
        import bmesh
        bm=bmesh.new(); bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); bm.to_mesh(mesh); bm.free()
        uv=mesh.uv_layers.new(name='MetricUV_2.4x1.28m')
        values=np.empty(len(mesh.loops)*2,dtype=np.float32)
        for p in mesh.polygons:
            axis=max(range(3),key=lambda j:abs(p.normal[j]))
            for li in p.loop_indices:
                co=mesh.vertices[mesh.loops[li].vertex_index].co
                u,v=(co.y,co.z) if axis==0 else ((co.x,co.z) if axis==1 else (co.x,co.y))
                values[li*2:li*2+2]=(u/2.4,v/1.28)
        uv.data.foreach_set('uv',values)
        obj=bpy.data.objects.new(self.name,mesh); COL[self.col].objects.link(obj)
        obj['asset_role']='presentation' if self.col=='90_Presentation' else 'architecture'
        for key,value in self.props.items(): obj[key]=value
        return obj

def roofz(x): return RIDGE-(RIDGE-EAVE)*abs(x)/35

def wall_with_holes(batch,axis,pos,start,end,low,high,holes,thick,mat):
    """Exact rectangular openings, assembled from touching rectangular wall pieces."""
    holes=[h for h in holes if h[0]>=start-1e-6 and h[1]<=end+1e-6 and h[2]>=low-1e-6 and h[3]<=high+1e-6]
    levels=sorted(set([low,high]+[v for h in holes for v in h[2:4]]))
    for z0,z1 in zip(levels,levels[1:]):
        active=sorted((h[0],h[1]) for h in holes if h[2]<(z0+z1)/2<h[3])
        spans=[]; last=start
        for a,b in active:
            if a>last: spans.append((last,a))
            last=max(last,b)
        if last<end: spans.append((last,end))
        for a,b in spans:
            if b-a<1e-6: continue
            c=(pos,(a+b)/2,(z0+z1)/2) if axis=='X' else ((a+b)/2,pos,(z0+z1)/2)
            s=(thick,b-a,z1-z0) if axis=='X' else (b-a,thick,z1-z0)
            batch.box(c,s,mat)

def window(batch,axis,pos,u,z,w,h,rows=4,cols=2,glass=GL):
    def box(uc,zc,wu,hz,depth,mat,offset=0):
        c=(pos+offset,uc,zc) if axis=='X' else (uc,pos+offset,zc)
        s=(depth,wu,hz) if axis=='X' else (wu,depth,hz)
        batch.box(c,s,mat)
    box(u,z,w-.08,h-.08,.042,glass)
    for t in (-1,1):
        box(u+t*(w/2-.035),z,.07,h,.12,FR)
        box(u,z+t*(h/2-.035),w,.07,.12,FR)
    for i in range(1,cols): box(u-w/2+w*i/cols,z,.035,h,.10,FR)
    for i in range(1,rows): box(u,z-h/2+h*i/rows,w,.033,.10,FR)

def rail(batch,a,b,z):
    a,b=Vector((a[0],a[1],z)),Vector((b[0],b[1],z))
    batch.cylinder(a,b,.035,ST,10)
    steps=max(1,math.ceil((b-a).length/1.75))
    for i in range(steps+1):
        p=a.lerp(b,i/steps); batch.cylinder(p-Vector((0,0,.42)),p,.026,ST,8)

# Foundation fixes the official nominal footprint independently of projections.
floor=Batch('Foundation | 70m x 100m','01_Foundation_Floor',FLOOR,nominal_width_m=70.,nominal_length_m=100.)
floor.box((0,0,-.25),(70,100,.5))
floor.box((0,0,.025),(65.0,99,.05))
curb=Batch('Floor | side loading aprons and drainage joints','01_Foundation_Floor',CON)
for s in (-1,1):
    curb.box((s*30.65,0,.105),(4.3,99,.19))
    curb.box((s*28.48,0,.06),(.075,99,.06),PLINTH)
for x in (-14,0,14): curb.box((x,0,.052),(.023,98,.004),PLINTH)
for y in range(-40,50,10): curb.box((0,y,.054),(56.8,.025,.004),PLINTH)

# Long walls: inner office fronts and weathered outer elevations.
ys=[-46.875+i*6.25 for i in range(16)]
for s,label in [(-1,'West'),(1,'East')]:
    inner=Batch(label+' | yellow brick office wall','02_Long_Walls_Offices',BR)
    outer=Batch(label+' | exterior masonry','02_Long_Walls_Offices',EXT)
    windows=Batch(label+' | 16 triple office groups x 2 levels','09_Doors_Windows',FR,groups_per_level=16,levels=2,windows_per_group=3)
    iw=[]; ow=[]
    for y in ys:
        iw.append((y-1.7,y+1.7,.2,3.25))
        for z in (6.45,10.55):
            for dy in (-1.17,0,1.17):
                iw.append((y+dy-.42,y+dy+.42,z-.95,z+.95))
                window(windows,'X',s*32.66,y+dy,z,.84,1.9)
        iw.append((y-.4,y+.4,13.75,14.45))
        window(windows,'X',s*32.66,y,14.1,.8,.7,rows=1,cols=1,glass=DARK)
        for k in range(5): iw.append((y-1.85+k*.78,y-1.38+k*.78,15.42,15.72))
    wall_with_holes(inner,'X',s*32.7,-50,50,0,19.2,iw,.46,BR)
    # Outer clerical windows have the documented differing west/east counts.
    count=46 if s==-1 else 43
    for i in range(count):
        y=-45.5+i*91/(count-1)
        for z in (10.55,14.65):
            ow.append((y-.40,y+.40,z-.87,z+.87))
            window(windows,'X',s*34.83,y,z,.8,1.74,rows=5)
    for y in ys:
        ow.append((y-1.7,y+1.7,.18,3.4))
        ow.append((y-.54,y+.54,5.05,7.35))
    wall_with_holes(outer,'X',s*34.76,-50,50,0,19.2,ow,.48,EXT)
    slab=Batch(label+' | office floors canopy plinths','02_Long_Walls_Offices',CON)
    for z in (4.12,8.23,12.34): slab.box((s*33.7,0,z),(2.65,100,.24))
    slab.box((s*32.24,0,4.0),(1.55,100,.24))
    slab.box((s*32.02,0,13.0),(1.8,99,.23))
    slab.box((s*34.73,0,8.35),(.62,100,.19))
    slab.box((s*34.81,0,.28),(.41,100,.55),PLINTH)
    rails=Batch(label+' | upper walkway rail and ties','06_Galleries_Braces',ST)
    rail(rails,(s*31.18,-49),(s*31.18,49),13.97)
    doors=Batch(label+' | loading doors lintels and hoists','09_Doors_Windows',DOOR)
    for i,y in enumerate(ys):
        # Closed doors occupy real openings; a few open bays have shallow storerooms.
        for x in (s*32.77,s*34.76):
            if i%5!=2:
                doors.box((x,y,1.725),(.12,3.32,3.03))
                for dy in (-.82,0,.82): doors.box((x-s*.07,y+dy,1.73),(.045,.045,2.96),CON)
                doors.box((x-s*.09,y+.2,1.45),(.065,.08,.30),ST)
            doors.box((x,y,3.32),(.75,3.68,.14),CON)
        if i%5==2:
            doors.box((s*33.65,y,3.36),(2.1,3.5,.12),DARK)
            for dy in (-1.70,1.70): doors.box((s*33.65,y+dy,1.7),(2.1,.14,3.4),BR)
        doors.box((s*34.81,y,6.2),(.12,1.02,2.24))
        doors.box((s*35.1,y,7.58),(1.1,.22,.22),CON)
        doors.box((s*32.50,y,15.58),(.09,4.7,.24),DARK)
    # The roof loads terminate against the upper masonry; no columns on the market floor.
    for y in ys: slab.box((s*33.7,y,17.0),(2.0,.68,4.4),BR)

# Short gables, punched window rows, symmetrical entrances.
for s,label in [(-1,'Front'),(1,'Rear')]:
    wall=Batch(label+' | gabled masonry shell','03_End_Gables',EXT)
    win=Batch(label+' | end facade windows and entrance glazing','09_Doors_Windows',FR,upper_windows_per_row=21)
    holes=[]
    for i in range(21):
        x=-27+i*2.7
        for z in (9.9,14.0):
            holes.append((x-.48,x+.48,z-.82,z+.82))
            window(win,'Y',s*49.73,x,z,.96,1.64,rows=5)
    holes.append((-27.7,27.7,5.0,6.95))
    for i in range(42): window(win,'Y',s*49.73,-27.04+i*1.32,5.975,1.32,1.95,rows=3,cols=1)
    for x in (-18,0,18):
        holes.append((x-3.1,x+3.1,0,3.35))
        window(win,'Y',s*49.75,x,1.65,6.14,3.3,rows=3,cols=6)
    wall_with_holes(wall,'Y',s*49.72,-35,35,0,EAVE,holes,.56,EXT)
    lining=Batch(label+' | yellow interior gable lining','03_End_Gables',BR)
    wall_with_holes(lining,'Y',s*49.40,-34.6,34.6,0,EAVE,holes,.14,BR)
    wall.profile([(-35,EAVE),(35,EAVE),(0,RIDGE)],s*49.44,s*50.0,EXT)
    lining.profile([(-34.6,EAVE),(34.6,EAVE),(0,RIDGE-.095)],s*49.24,s*49.43,BR)
    trim=Batch(label+' | gable coping entrance canopy','03_End_Gables',CON)
    for side in (-1,1):
        trim.beam((side*35.14,s*49.92,EAVE+.02),(0,s*49.92,RIDGE+.08),.24,.4)
    trim.box((0,s*50.15,4.03),(58,1.08,.28))
    trim.box((0,s*49.83,7.14),(56,.58,.16))
    trim.box((0,s*49.82,.30),(70,.42,.6),PLINTH)

# Three deep galleries at both short walls and eight independent end braces.
for s,label in [(-1,'Front'),(1,'Rear')]:
    for level,z in enumerate((4.2,8.3,12.4),1):
        gal=Batch(f'{label} | Gallery {level:02d}','06_Galleries_Braces',BR,gallery_level=level,end=label)
        gal.box((0,s*47.45,z-.15),(65.1,4.0,.3),CON)
        # The rear stair lands through a real opening in the first parapet.
        spans=[(-32.55,-1.5),(1.5,32.55)] if s==1 and level==1 else [(-32.55,32.55)]
        for a,b in spans:
            gal.box(((a+b)/2,s*45.46,z+.44),(b-a,.26,.88))
            gal.box(((a+b)/2,s*45.46,z+.91),(b-a,.32,.09),TILE)
            rail(gal,(a,s*45.46),(b,s*45.46),z+1.23)
        # Short returns join the side-office wall with no floating balcony ends.
        for side in (-1,1):
            gal.box((side*32.22,s*44.2,z-.15),(.9,2.8,.30),CON)
    for i,x in enumerate((-29.4,-21,-12.6,-4.2,4.2,12.6,21,29.4),1):
        h=roofz(x)-.35
        b=Batch(f'{label} | Vertical brace {i:02d}','06_Galleries_Braces',ST,brace_index=i,end=label)
        y=s*45.18
        # Paired vertical chords and visible lattice in the gallery depth.
        for yy in (y,y+s*.72):
            b.box((x,yy,h/2),(.20,.16,h))
            b.box((x,yy-.10,h/2),(.38,.05,h))
            b.box((x,yy+.10,h/2),(.38,.05,h))
        for k in range(math.ceil((h-4.2)/2.1)):
            z0=4.2+k*2.1; z1=min(h,z0+2.1)
            b.beam((x,y,z0),(x,y+s*.72,z1),.075,.08)
            b.beam((x,y+s*.72,z0),(x,y,z1),.065,.065)
        b.box((x,y,.12),(.75,1.18,.24))
        b.beam((x,y,h),(x,s*47,roofz(x)-.12),.23,.28)

# Sixteen tapered, solid-web riveted portal frames, each spans 70 metres.
for i,y in enumerate(ys,1):
    b=Batch(f'Roof Frame {i:02d} | 70m solid-web steel','04_Roof_Steel_16_Frames',ST,truss_index=i,span_m=70.)
    for s in (-1,1):
        points=[(s*35,EAVE),(0,RIDGE),(0,RIDGE-1.10),
                (s*29.4,roofz(29.4)-1.08),(s*31.5,roofz(31.5)-1.95),
                (s*33.25,15.9),(s*35,15.9)]
        b.profile(points,y-.11,y+.11)
        b.beam((s*35,y,EAVE),(0,y,RIDGE),.58,.09)
        b.beam((s*29.4,y,roofz(29.4)-1.08),(0,y,RIDGE-1.10),.56,.10)
        b.beam((s*33.25,y,15.9),(s*31.5,y,roofz(31.5)-1.95),.56,.1)
        b.beam((s*31.5,y,roofz(31.5)-1.95),(s*29.4,y,roofz(29.4)-1.08),.56,.1)
        b.box((s*33.8,y,15.95),(2.15,.95,.17))
        for x in (2,5,8,11,14,17,20,23,26,29):
            x*=s; z=roofz(x)
            b.box((x,y,z-.55),(.075,.38,1.05))
            for zz in (z-.16,z-.94):
                for dy in (-.16,.16): b.cylinder((x,y+dy,zz),(x,y+dy+.028,zz),.033,sides=8)
    b.box((0,y,RIDGE-.55),(.38,.35,1.04))

# Full-width skylight strips alternate with opaque roof decking.
panels=Batch('Roof | opaque folded decking','05_Roof_Panels_Skylights',ROOF)
glazing=Batch('Roof | 15 full-width translucent skylight strips','05_Roof_Panels_Skylights',SKY,strip_count=15,full_width_m=70.)
grid=Batch('Roof | skylight mullions and standing seams','05_Roof_Panels_Skylights',BAR)
purl=Batch('Roof | longitudinal I purlins and cross bracing','04_Roof_Steel_16_Frames',ST)
strip_centers=[-43.75+i*6.25 for i in range(15)]
intervals=[]; cursor=-50
for yc in strip_centers:
    intervals.append((cursor,yc-1.42,False)); intervals.append((yc-1.42,yc+1.42,True)); cursor=yc+1.42
intervals.append((cursor,50,False))
for ya,yb,is_glass in intervals:
    target=glazing if is_glass else panels
    for s in (-1,1):
        target.profile([(0,RIDGE+.06),(s*35.15,roofz(35.15)+.06),
                        (s*35.15,roofz(35.15)+(.095 if is_glass else .20)),
                        (0,RIDGE+(.095 if is_glass else .20))],ya,yb)
        if is_glass:
            for t in range(4):
                y=ya+(yb-ya)*t/3
                grid.beam((0,y,RIDGE+.115),(s*35.15,y,roofz(35.15)+.115),.055,.065)
            for k in range(24):
                x=s*k*35/23
                grid.box((x,(ya+yb)/2,roofz(x)+.13),(.065,yb-ya+.1,.095))
        else:
            # Fine ribs visible on the roof underside, kept in a single mesh.
            for k in range(1,35):
                x=s*k
                grid.box((x,(ya+yb)/2,roofz(x)+.01),(.037,yb-ya,.08),ROOF)
    if not is_glass and yb-ya>2:
        for y in (ya+.5,(ya+yb)/2,yb-.5):
            for s in (-1,1): grid.beam((0,y,RIDGE+.01),(s*35,y,EAVE+.01),.035,.07,ROOF)
for x in (-31.5,-28,-24.5,-21,-17.5,-14,-10.5,-7,-3.5,0,3.5,7,10.5,14,17.5,21,24.5,28,31.5):
    z=roofz(x)-.12
    purl.box((x,0,z),(.12,100,.24))
    purl.box((x,0,z+.12),(.28,100,.045))
    purl.box((x,0,z-.12),(.28,100,.045))
for y0 in (-46.875,-3.125,40.625):
    for xa,xb in [(-31.5,-24.5),(-17.5,-10.5),(10.5,17.5),(24.5,31.5)]:
        purl.beam((xa,y0,roofz(xa)-.20),(xb,y0+6.25,roofz(xb)-.20),.07,.07)
        purl.beam((xb,y0,roofz(xb)-.20),(xa,y0+6.25,roofz(xa)-.20),.07,.07)

# Rear split staircase with real treads, pitched solid parapets and tube rails.
stairs=Batch('Rear | ceremonial split stair and landing','07_Rear_Stair_Clocks',CON,steps_per_flight=26,landing_height_m=4.2)
stairs.box((0,44.3,4.03),(3.1,3.0,.34))
for s in (-1,1):
    for i in range(26):
        xa=1.5+(25-i)*.35; xb=xa+.35
        z=(i+1)*4.2/26
        stairs.box((s*(xa+xb)/2,43.75,z/2),(.35,2.6,z))
        stairs.box((s*(xa+xb)/2,43.75,z+.014),(.36,2.63,.028),TILE)
    for yy in (42.33,45.12):
        pts=[(s*10.6,0),(s*1.5,4.2),(s*1.5,5.12),(s*10.6,.92)]
        stairs.profile(pts,yy-.15,yy+.15,BR)
        stairs.beam((s*10.6,yy,.94),(s*1.5,yy,5.14),.31,.075,TILE)
        stairs.cylinder((s*10.6,yy,1.15),(s*1.5,yy,5.35),.041,ST,12)
        for k in range(9):
            t=k/8; x=s*(10.6-9.1*t); z=.95+4.2*t
            stairs.cylinder((x,yy,z),(x,yy,z+.24),.025,ST,8)
stairs.box((0,45.07,2.0),(2.65,.12,4.0),DARK)
stairs.box((0,44.96,1.62),(2.20,.13,3.24),DOOR)

def clock(name,y,z,r):
    b=Batch(name,'07_Rear_Stair_Clocks',ST)
    inward=-1 if y>0 else 1
    for i in range(12):
        a=i*math.tau/12
        b.beam((math.sin(a)*r*.84,y,z+math.cos(a)*r*.84),
               (math.sin(a)*r,y,z+math.cos(a)*r),.13,.075)
    for a,length,w in [(math.radians(42),r*.83,.16),(math.radians(90),r*.59,.22)]:
        b.beam((-math.sin(a)*r*.12,y+inward*.09,z-math.cos(a)*r*.12),
               (math.sin(a)*length,y+inward*.09,z+math.cos(a)*length),w,.09,'Clock | aged ivory hands')
    b.cylinder((0,y+inward*.15,z),(0,y+inward*.22,z),r*.09,'Clock | aged ivory hands',24)
clock('Front | exposed gable clock',-49.05,21.5,1.75)
clock('Rear | exposed gable clock',49.04,21.5,1.75)
clock('Rear | stair landing clock motif',42.15,4.54,.40)

# Corner stair enclosures. Front corner glazing is reference-led; rear masses simplified.
for s,label in [(-1,'Front'),(1,'Rear')]:
    for side,lr in [(-1,'West'),(1,'East')]:
        b=Batch(f'{label} {lr} | corner stair volume','08_Corner_Stair_Towers',EXT,inferred_internal_layout=True)
        # Solid core occupies side-office strip and joins both adjoining walls.
        b.box((side*34.3,s*46.7,9.1),(1.4,6.6,18.2))
        b.box((side*31.55,s*49.83,9.1),(3.0,.5,18.2))
        b.box((side*31.9,s*47.6,18.36),(6.4,5.4,.28),CON)
        if s==-1 or side==1:
            b.box((side*33.08,s*47.6,19.6),(3.84,4.05,2.6))
            b.box((side*33.08,s*47.6,20.98),(4.14,4.35,.2),CON)
        else:
            b.props['rear_northwest_note']='Simplified two-storey annex represented within corner envelope'
        # Projecting glazed corner bays are physically fitted to a stepped wall face.
        glass=Batch(f'{label} {lr} | stair bay glazing','09_Doors_Windows',FR)
        for z in (5.9,10.0,14.1):
            b.box((side*28.3,s*50.06,z-1.20),(3.3,.85,.35),EXT)
            window(glass,'Y',s*50.45,side*28.3,z,3.25,2.12,rows=4,cols=6)
            window(glass,'X',side*26.67,s*49.98,z,.90,2.12,rows=4,cols=2)
            b.box((side*28.3,s*50.0,z+1.13),(3.45,1.05,.14),CON)
        # Long narrow stair light on the outward side.
        window(glass,'X',side*35.025,s*46.95,10.15,1.18,13.8,rows=22,cols=3)
        b.box((side*34.6,s*47.0,3.03),(1.15,3.4,.18),CON)

# Eight characteristic wall heaters per side, louvres, scroll brackets and utilities.
for s,label in [(-1,'West'),(1,'East')]:
    b=Batch(label+' | 8 air heaters louvres and scrolls','10_Heaters_Services',HEAT,heater_count=8)
    pipes=Batch(label+' | service pipes and suspended luminaires','10_Heaters_Services',ST)
    for i in range(8):
        y=-43.75+i*12.5
        b.box((s*32.0,y,6.0),(1.1,1.60,2.10),DARK)
        b.box((s*31.9,y,7.13),(1.38,1.90,.14),HEAT)
        b.box((s*31.9,y,4.91),(1.38,1.85,.14),CON)
        for k in range(19): b.box((s*31.39,y,5.07+k*.103),(.10,1.58,.052),HEAT)
        for yy in (y-.84,y+.84):
            b.box((s*31.97,yy,6.0),(1.22,.095,2.13),HEAT)
            last=None
            for j in range(33):
                a=j/32*math.tau*1.12
                r=.03+.16*j/32
                point=(s*(32.3-r*math.cos(a)),yy,6.0+r*math.sin(a))
                if last: b.cylinder(last,point,.022,HEAT,8)
                last=point
        pipes.cylinder((s*32.28,y,1),(s*32.28,y,4.92),.038,ST,8)
    pipes.cylinder((s*32.40,-49,4.36),(s*32.40,49,4.36),.052,ST,10)
    for y in ys[::2]:
        z=roofz(s*26)-1.2
        pipes.cylinder((s*26,y,z),(s*26,y,13.8),.012,ST,6)
        pipes.cylinder((s*26,y,13.8),(s*26,y,13.65),.23,FR,20)

# Discrete roof-edge gutters and tower downpipes complete the exterior silhouette.
drain=Batch('Exterior | gutters and downpipes','10_Heaters_Services',ST)
for s in (-1,1):
    drain.box((s*35.14,0,EAVE),(.26,100,.24))
    for y in (-42,-18,18,42):
        drain.cylinder((s*35.08,y,.4),(s*35.08,y,EAVE),.085,ST,12)

print('Assembling',len(BATCHES),'architecture batches',flush=True)
for b in BATCHES: b.finish()

# Presentation ground is excluded from export and architectural bounds.
ground=Batch('Presentation | neutral site apron','90_Presentation','Presentation | ground')
ground.box((0,0,-.65),(3000,3000,.28)); ground.finish()

def camera(name,loc,target,lens):
    data=bpy.data.cameras.new(name); obj=bpy.data.objects.new(name,data)
    COL['90_Presentation'].objects.link(obj)
    obj.location=loc; obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
    data.lens=lens; data.clip_start=.08; data.clip_end=1000
    obj['asset_role']='presentation'
    return obj
hero=camera('Camera | Hero interior',(0,-40.8,3.0),(0,32,12.8),17)
camera('Camera | Exterior',(109,-145,35),(0,-1,10.5),48)
camera('Camera | Gallery detail',(-25.5,-32,13.65),(8,35,14.0),23)
SC.camera=hero
world=bpy.data.worlds.new('World | procedural daylight')
world.use_nodes=True; SC.world=world
nodes=world.node_tree.nodes; links=world.node_tree.links
sky=nodes.new('ShaderNodeTexSky'); sky.sky_type='HOSEK_WILKIE'
sun_direction=Vector((.65,-.8,1.0)).normalized()
sky.sun_direction=sun_direction
sky.turbidity=2.7; sky.ground_albedo=.25
# Keep an editable physical sky node as an option; the neutral daylight world
# gives predictable exposure across Blender versions and clear model previews.
nodes['Background'].inputs['Color'].default_value=(.45,.60,.78,1)
nodes['Background'].inputs['Strength'].default_value=.6
sun_data=bpy.data.lights.new('Light | afternoon sun','SUN')
sun_data.energy=3.0; sun_data.angle=math.radians(4.0)
sun=bpy.data.objects.new('Light | afternoon sun',sun_data)
COL['90_Presentation'].objects.link(sun)
sun.rotation_euler=(-sun_direction).to_track_quat('-Z','Y').to_euler()
sun['asset_role']='presentation'

def area(name,loc,target,energy,sx,sy,color):
    data=bpy.data.lights.new(name,'AREA'); data.energy=energy
    data.shape='RECTANGLE'; data.size=sx; data.size_y=sy; data.color=color
    obj=bpy.data.objects.new(name,data); COL['90_Presentation'].objects.link(obj)
    obj.location=loc; obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
    obj['asset_role']='presentation'
for i,y in enumerate(strip_centers):
    # Broad daylight fills just under the translucent panes compensate real glazing losses.
    area(f'Light | skylight fill {i+1:02d}',(0,y,26.0),(0,y,0),3200,48,2.5,(.80,.89,1.0))
area('Light | entrance bounce',(0,-46,8),(0,5,9),2200,35,6,(1,.87,.65))
SC.render.engine='CYCLES'
SC.cycles.samples=64
SC.cycles.use_denoising=True
SC.cycles.max_bounces=8; SC.cycles.transmission_bounces=6
SC.cycles.transparent_max_bounces=8
SC.render.resolution_x=1600; SC.render.resolution_y=1000; SC.render.resolution_percentage=100
SC.render.image_settings.file_format='PNG'
SC.view_settings.view_transform='AgX'
SC.view_settings.exposure=.6
SC.render.film_transparent=False
SC.render.image_settings.color_mode='RGB'
# Open in a useful camera/material view; collections remain fully editable.
for screen in bpy.data.screens:
    for ar in screen.areas:
        if ar.type=='VIEW_3D':
            ar.spaces.active.clip_end=1000
            ar.spaces.active.region_3d.view_perspective='CAMERA'
            ar.spaces.active.shading.type='MATERIAL'

architecture=[o for o in SC.objects if o.get('asset_role')=='architecture']
stats={'asset':'Centrale Markthal','nominal_footprint_m':[70,100],
       'roof_trusses':16,'short_wall_braces_per_end':8,'short_wall_galleries_per_end':3,
       'skylight_strips':15,'architecture_objects':len(architecture),
       'materials':sorted({m.name for o in architecture for m in o.data.materials}),
       'objects':{o.name:{'vertices':len(o.data.vertices),'polygons':len(o.data.polygons)} for o in architecture}}
(ROOT/'reports'/'build_manifest.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')
for im in bpy.data.images:
    if im.packed_file: im.filepath='//textures/'+Path(im.filepath).name
SC.render.filepath='//previews/Hero_Interior.png'
SC.render.use_file_extension=True
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Centrale_Markthal.blend'))
print('MARKTHAL_NATIVE_SAVED',len(architecture),'objects',flush=True)
# Export only architecture, swapping procedural brick branches for embedded PBR maps.
for m in MAT.values():
    if m.node_tree.nodes.get('PORTABLE_GLTF'):
        m.node_tree.links.new(m.node_tree.nodes['PORTABLE_GLTF'].outputs[0],m.node_tree.nodes.get('Material Output').inputs['Surface'])
        p=m.node_tree.nodes['PORTABLE_GLTF']
        for socket in ('Base Color','Roughness','Normal'):
            for link in list(p.inputs[socket].links): m.node_tree.links.remove(link)
        p.inputs['Base Color'].default_value=m.diffuse_color
        if m.name.startswith('Brick'): p.inputs['Roughness'].default_value=.62
bpy.ops.object.select_all(action='DESELECT')
for o in architecture: o.select_set(True)
bpy.context.view_layer.objects.active=architecture[0]
bpy.ops.export_scene.gltf(filepath=str(ROOT/'Centrale_Markthal.glb'),export_format='GLB',
    use_selection=True,export_apply=True,export_yup=True,export_texcoords=True,
    export_normals=True,export_materials='EXPORT',export_extras=True,export_cameras=False,
    export_lights=False,export_image_format='NONE')
# Embed our finished PNG bytes directly. Blender image conversion / temporary
# channel-packing is intentionally disabled above: it fails under restricted
# Windows temporary-directory ACLs, even with a project-local Python TEMP.
# glTF uses baseColor RGBA, normal RGB and metallic-roughness G/B channels.
path=ROOT/'Centrale_Markthal.glb'
raw=path.read_bytes()
json_length=struct.unpack_from('<I',raw,12)[0]
doc=json.loads(raw[20:20+json_length])
binary_header=20+json_length
binary_length=struct.unpack_from('<I',raw,binary_header)[0]
binary=bytearray(raw[binary_header+8:binary_header+8+binary_length])
doc.setdefault('bufferViews',[])
doc['samplers']=[{'magFilter':9729,'minFilter':9987,'wrapS':10497,'wrapT':10497}]
doc['images']=[]; doc['textures']=[]
texture_indices={}
for filename in ('Brick_Interior_BaseColor.png','Brick_Exterior_BaseColor.png','Brick_NormalGL.png','Brick_ORM.png'):
    while len(binary)%4: binary.append(0)
    data=(ROOT/'textures'/filename).read_bytes()
    index=len(doc['bufferViews'])
    doc['bufferViews'].append({'buffer':0,'byteOffset':len(binary),'byteLength':len(data)})
    binary.extend(data)
    image_index=len(doc['images'])
    doc['images'].append({'bufferView':index,'mimeType':'image/png','name':filename[:-4]})
    texture_indices[filename]=len(doc['textures'])
    doc['textures'].append({'sampler':0,'source':image_index})
for mat in doc['materials']:
    if mat['name'].startswith('Brick |'):
        filename='Brick_Interior_BaseColor.png' if 'interior' in mat['name'] else 'Brick_Exterior_BaseColor.png'
        pbr=mat.setdefault('pbrMetallicRoughness',{})
        pbr['baseColorFactor']=[1,1,1,1]
        pbr['baseColorTexture']={'index':texture_indices[filename],'texCoord':0}
        pbr['roughnessFactor']=1; pbr['metallicFactor']=0
        pbr['metallicRoughnessTexture']={'index':texture_indices['Brick_ORM.png'],'texCoord':0}
        mat['normalTexture']={'index':texture_indices['Brick_NormalGL.png'],'texCoord':0,'scale':.75}
for mesh in doc['meshes']:
    for primitive in mesh['primitives']:
        assert 'TEXCOORD_0' in primitive['attributes'],'Exporter omitted required metric UVs'
doc['buffers'][0]['byteLength']=len(binary)
while len(binary)%4: binary.append(0)
j=json.dumps(doc,separators=(',',':'),ensure_ascii=True).encode('utf-8')
j+=b' '*((-len(j))%4)
packed=struct.pack('<4sII',b'glTF',2,12+8+len(j)+8+len(binary))
packed+=struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(binary),b'BIN\x00')+binary
path.write_bytes(packed)
(ROOT/'reports'/'export_details.json').write_text(json.dumps({
    'image_workflow':'Blender image export NONE; existing procedural PNGs embedded directly in GLB buffer views',
    'embedded_images':list(texture_indices),'project_temp':'.build_temp',
    'glb_bytes':len(packed),'external_uris':False},indent=2),encoding='utf-8')
print('MARKTHAL_BUILD_EXPORT_OK',flush=True)
