"""Картинка первого экрана «Готово к утру»: стол у окна на рассвете, будильник на 7:00, готовая курсовая.
Геометрия построена в Sculta (_tools/sculta/morning.sculta -> morning.glb), здесь только материалы,
небо за окном, огни в домах, свет, камера и русская надпись на обложке.
Запуск: python morning.py <out.png> <desk|mob> <samples> [scale%]"""
import bpy, math, random, sys, os
from mathutils import Vector

# параметры идут после «--», если скрипт запущен приложением Blender: blender --background --python morning.py -- out.png desk 64
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = os.path.abspath(ARGS[0])
VIEW = ARGS[1] if len(ARGS) > 1 else 'desk'
SAMPLES = int(ARGS[2]) if len(ARGS) > 2 else 64
PCT = int(ARGS[3]) if len(ARGS) > 3 else 100
HERE = os.path.dirname(os.path.abspath(__file__))
GLB = os.path.join(HERE, '..', 'sculta', 'morning.glb')
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
# видеокарта, если есть: на домашнем компьютере рендер в разы быстрее
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'):
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue
        prefs.get_devices()
        if any(d.type == kind for d in prefs.devices):
            for d in prefs.devices:
                d.use = d.type == kind
            sc.cycles.device = 'GPU'
            print('рендер на видеокарте:', kind)
            break
except Exception as e:
    print('видеокарта не найдена, рендер на процессоре', e)
sc.cycles.samples = SAMPLES
sc.cycles.use_adaptive_sampling = True
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6
sc.render.resolution_x, sc.render.resolution_y = (1920, 1080) if VIEW == 'desk' else (1080, 2160)
sc.render.resolution_percentage = PCT
sc.render.filepath = OUT
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'

world = bpy.data.worlds.new('W'); sc.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.004, 0.005, 0.012, 1)

bpy.ops.import_scene.gltf(filepath=GLB)
OBJ = {o.name: o for o in bpy.context.scene.objects}


def P(m):
    return m.node_tree.nodes['Principled BSDF']


def mat(name, color, rough=0.5, metal=0.0, emit=None, estr=0.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = P(m)
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if coat: b.inputs['Coat Weight'].default_value = coat
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = estr
    return m


def setmat(names, m, smooth=True):
    for n in names:
        o = OBJ.get(n)
        if not o: continue
        o.data.materials.clear(); o.data.materials.append(m)
        for p in o.data.polygons: p.use_smooth = smooth


# ---------- материалы поверх геометрии Sculta ----------
wood = bpy.data.materials.new('wood'); wood.use_nodes = True
nt = wood.node_tree; b = P(wood)
tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.5, 22, 1)
ns = nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 4; ns.inputs['Detail'].default_value = 10; ns.inputs['Distortion'].default_value = 0.4
cr = nt.nodes.new('ShaderNodeValToRGB')
cr.color_ramp.elements[0].color = (0.035, 0.016, 0.008, 1); cr.color_ramp.elements[1].color = (0.11, 0.052, 0.024, 1)
nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], ns.inputs[0])
nt.links.new(ns.outputs['Fac'], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs['Base Color'])
b.inputs['Coat Weight'].default_value = 0.2
rn = nt.nodes.new('ShaderNodeTexNoise'); rn.inputs['Scale'].default_value = 30; rn.inputs['Detail'].default_value = 6
rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = 0.32; rr.inputs['To Max'].default_value = 0.6
nt.links.new(rn.outputs['Fac'], rr.inputs['Value']); nt.links.new(rr.outputs['Result'], b.inputs['Roughness'])
cr_ = nt.nodes.new('ShaderNodeMapRange'); cr_.inputs['To Min'].default_value = 0.04; cr_.inputs['To Max'].default_value = 0.16
nt.links.new(rn.outputs['Fac'], cr_.inputs['Value']); nt.links.new(cr_.outputs['Result'], b.inputs['Coat Roughness'])
setmat(['desk'], wood, smooth=False)

leather = bpy.data.materials.new('cover'); leather.use_nodes = True
nt = leather.node_tree; b = P(leather)
b.inputs['Base Color'].default_value = (0.09, 0.008, 0.014, 1); b.inputs['Roughness'].default_value = 0.55
b.inputs['Coat Weight'].default_value = 0.25; b.inputs['Coat Roughness'].default_value = 0.35
nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1400; nz.inputs['Detail'].default_value = 3
bm_ = nt.nodes.new('ShaderNodeBump'); bm_.inputs['Strength'].default_value = 0.12
nt.links.new(nz.outputs['Fac'], bm_.inputs['Height']); nt.links.new(bm_.outputs[0], b.inputs['Normal'])
setmat(['cover_top', 'spine', 'book_bottom'], leather, smooth=False)

paper = mat('paper', (0.84, 0.83, 0.8), 0.75)
pn = paper.node_tree
ln = pn.nodes.new('ShaderNodeTexWave'); ln.wave_type = 'BANDS'; ln.bands_direction = 'Z'; ln.inputs['Scale'].default_value = 900
lb = pn.nodes.new('ShaderNodeBump'); lb.inputs['Strength'].default_value = 0.35
pn.links.new(ln.outputs['Fac'], lb.inputs['Height']); pn.links.new(lb.outputs[0], P(paper).inputs['Normal'])
setmat(['paper_block'], paper, smooth=False)

setmat(['mug'], mat('mug', (0.42, 0.012, 0.018), 0.25, coat=0.6))
setmat(['tea'], mat('tea', (0.12, 0.035, 0.008), 0.03, coat=1.0))
setmat(['clock_body', 'hub'], mat('clock_red', (0.45, 0.015, 0.02), 0.3, coat=0.5))
chrome = mat('chrome', (0.9, 0.9, 0.92), 0.12, 1.0)
setmat(['bell_l', 'bell_r', 'clock_ring', 'clock_handle', 'leg_l', 'leg_r'], chrome)
setmat(['clock_face'], mat('face', (0.9, 0.88, 0.82), 0.35), smooth=False)
setmat(['clock_ticks', 'hand_h', 'hand_m'], mat('ink', (0.01, 0.01, 0.01), 0.5), smooth=False)
setmat(['pen'], mat('pen', (0.02, 0.02, 0.025), 0.25, 0.7))
setmat(['bookmark'], mat('gold_ribbon', (0.75, 0.52, 0.18), 0.35, 0.6))
mand = mat('mandarin', (0.9, 0.28, 0.02), 0.5)
mn = mand.node_tree
dz = mn.nodes.new('ShaderNodeTexVoronoi'); dz.inputs['Scale'].default_value = 900
mb = mn.nodes.new('ShaderNodeBump'); mb.inputs['Strength'].default_value = 0.25; mb.invert = True
mn.links.new(dz.outputs['Distance'], mb.inputs['Height']); mn.links.new(mb.outputs[0], P(mand).inputs['Normal'])
P(mand).inputs['Subsurface Weight'].default_value = 0.2
setmat(['mand1', 'mand2'], mand)
setmat(['stem'], mat('leaf', (0.04, 0.12, 0.03), 0.6))
wallm = mat('wall', (0.03, 0.028, 0.032), 0.9); wn = wallm.node_tree
wz = wn.nodes.new('ShaderNodeTexNoise'); wz.inputs['Scale'].default_value = 260; wz.inputs['Detail'].default_value = 8
wb = wn.nodes.new('ShaderNodeBump'); wb.inputs['Strength'].default_value = 0.18
wn.links.new(wz.outputs['Fac'], wb.inputs['Height']); wn.links.new(wb.outputs[0], P(wallm).inputs['Normal'])
setmat(['wall'], wallm, smooth=False)
setmat(['frame', 'sill'], mat('frame', (0.62, 0.61, 0.58), 0.4), smooth=False)
setmat(['garland_wire'], mat('wire', (0.01, 0.02, 0.01), 0.6))
for n, c in [('garland_a', (1, .55, .2)), ('garland_b', (1, .14, .09)), ('garland_c', (1, .82, .5))]:
    setmat([n], mat(n, c, 0.2, emit=c, estr=18))
setmat(['houses'], mat('houses', (0.01, 0.012, 0.025), 0.9), smooth=False)

# ---------- огни в окнах домов ----------
win_on = mat('win_on', (1, .7, .35), 1, emit=(1, .66, .32), estr=6)
h = OBJ['houses']
for poly in h.data.polygons:
    nrm = h.matrix_world.to_3x3() @ poly.normal
    if nrm.y > -0.9 or poly.area < 0.1: continue           # только фасады, смотрящие на нас
    c = h.matrix_world @ poly.center
    xs = [(h.matrix_world @ h.data.vertices[i].co).x for i in poly.vertices]
    zs = [(h.matrix_world @ h.data.vertices[i].co).z for i in poly.vertices]
    x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
    for row in range(int((z1 - z0 - 1.2) / 0.3)):
        for col in range(int((x1 - x0 - 0.2) / 0.24)):
            if random.random() > 0.3: continue
            bpy.ops.mesh.primitive_plane_add(size=1, location=(x0 + 0.2 + col * 0.24, c.y - 0.01, z0 + 1.2 + row * 0.3), rotation=(math.pi / 2, 0, 0))
            o = bpy.context.object; o.scale = (0.1, 0.14, 1); o.data.materials.append(win_on)

# ---------- стекло в раме ----------
glassm = bpy.data.materials.new('glass'); glassm.use_nodes = True; gb = P(glassm)
gb.inputs['Base Color'].default_value = (0.9, 0.95, 1, 1); gb.inputs['Roughness'].default_value = 0.02
gb.inputs['Transmission Weight'].default_value = 1.0; gb.inputs['IOR'].default_value = 1.45
for gx in (0.37, 0.87):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(gx, 0.905, 0.66), rotation=(math.pi / 2, 0, 0))
    gp = bpy.context.object; gp.scale = (0.485, 0.79, 1); gp.data.materials.append(glassm)
    gp.visible_shadow = False

# ---------- небо на рассвете: градиент за домами ----------
sky = bpy.data.materials.new('sky'); sky.use_nodes = True
nt = sky.node_tree; nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 2.2
tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ')
ramp = nt.nodes.new('ShaderNodeValToRGB'); r = ramp.color_ramp
r.elements[0].position = 0.0; r.elements[0].color = (1.0, 0.45, 0.16, 1)
r.elements.new(0.18).color = (0.95, 0.32, 0.25, 1)
r.elements.new(0.42).color = (0.28, 0.16, 0.38, 1)
r.elements[-1].position = 1.0; r.elements[-1].color = (0.02, 0.04, 0.13, 1)
nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs['Y'], ramp.inputs[0])
nt.links.new(ramp.outputs[0], em.inputs['Color']); nt.links.new(em.outputs[0], out.inputs['Surface'])
bpy.ops.mesh.primitive_plane_add(size=1, location=(0.6, 30, 3.0), rotation=(math.pi / 2, 0, 0))
skyo = bpy.context.object; skyo.scale = (60, 14, 1); skyo.data.materials.append(sky)
skyo.visible_shadow = False

# ---------- надпись на обложке (Sculta пишет только латиницей, поэтому здесь) ----------
FS = os.path.join(HERE, 'fonts', '')   # Liberation Serif лежит рядом со скриптом, чтобы рендер шёл на любом компьютере
serifb = bpy.data.fonts.load(FS + 'LiberationSerif-Bold.ttf')
serif = bpy.data.fonts.load(FS + 'LiberationSerif-Regular.ttf')
goldfoil = mat('goldfoil', (0.95, 0.68, 0.28), 0.22, 1.0)
cover = OBJ['cover_top']
top_z = max((cover.matrix_world @ v.co).z for v in cover.data.vertices)
pivot = bpy.data.objects.new('cover_text', None); bpy.context.collection.objects.link(pivot)
pivot.location = (0.34, 0.08, top_z + 0.0002); pivot.rotation_euler = (0, 0, math.radians(-18))


def ctext(body, y, size, font, spacing=1.0):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = body; cu.font = font; cu.size = size
    cu.align_x = 'CENTER'; cu.space_character = spacing; cu.extrude = 0.00015
    ob = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(ob)
    ob.data.materials.append(goldfoil); ob.parent = pivot; ob.location = (0.006, y, 0)


ctext('КУРСОВАЯ РАБОТА', 0.07, 0.0165, serifb, 1.08)
ctext('по дисциплине «Менеджмент»', 0.045, 0.0085, serif)
ctext('2026', -0.115, 0.009, serif)
for y in (0.1, 0.03):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0.006, y, 0.0001))
    ln_ = bpy.context.object; ln_.scale = (0.15, 0.0008, 1); ln_.parent = pivot; ln_.data.materials.append(goldfoil)

# ---------- свет ----------
# рассветный свет из окна: тёплый, низкий, бьёт в предметы сзади
bpy.ops.object.light_add(type='AREA', location=(0.62, 1.05, 0.66))
k = bpy.context.object; k.data.shape = 'RECTANGLE'; k.data.size = 1.0; k.data.size_y = 0.8
k.data.energy = 40; k.data.color = (1.0, 0.62, 0.42); k.rotation_euler = (math.radians(-78), 0, 0)
k.visible_camera = False; k.visible_glossy = False; k.visible_transmission = False
bpy.ops.object.light_add(type='SUN', location=(0, 0, 3))
k = bpy.context.object; k.data.energy = 1.6; k.data.color = (1.0, 0.55, 0.3); k.data.angle = math.radians(3)
k.rotation_euler = (math.radians(-80), math.radians(-12), math.radians(10))
# мягкий холодный заполняющий спереди слева, чтобы читались детали
bpy.ops.object.light_add(type='AREA', location=(-0.6, -0.7, 0.7))
k = bpy.context.object; k.data.energy = 9; k.data.color = (0.62, 0.72, 1.0); k.data.size = 1.0
k.rotation_euler = (math.radians(50), math.radians(-35), 0)
# тёплое пятно на столе от гирлянды
bpy.ops.object.light_add(type='POINT', location=(0.62, 0.78, 1.0))
bpy.context.object.data.energy = 3; bpy.context.object.data.color = (1, .6, .3)

# ---------- камера ----------
cam_d = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cam_d)
bpy.context.collection.objects.link(cam); sc.camera = cam
tgt = bpy.data.objects.new('tgt', None); bpy.context.collection.objects.link(tgt)
tr = cam.constraints.new('TRACK_TO'); tr.target = tgt; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = 2.8; cam_d.dof.aperture_blades = 7
FOCUS = Vector((0.47, 0.30, 0.08))   # циферблат будильника (у деталей из GLB нет своих центров)
if VIEW == 'desk':
    cam_d.lens = 50
    cam.location = (0.22, -0.86, 0.26)
    tgt.location = (0.6, 0.25, 0.11)
    cam_d.shift_x = -0.2; cam_d.shift_y = 0.03
else:
    # на телефоне текст сайта лежит на нижних 60% картинки: предметы держим в верхней трети
    cam_d.lens = 24
    cam.location = (0.5, -0.42, 0.17)
    tgt.location = (0.52, 0.3, 0.17)
    cam_d.shift_y = -0.3
cam_d.dof.focus_distance = (Vector(cam.location) - FOCUS).length
if os.environ.get('BORDER'):
    x0, x1, y0, y1 = map(float, os.environ['BORDER'].split(','))
    sc.render.use_border = True; sc.render.use_crop_to_border = True
    sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = x0, x1, y0, y1
bpy.ops.render.render(write_still=True)
