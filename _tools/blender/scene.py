"""Новогодняя сцена для первого экрана: ночной стол, ноутбук с курсовой, ёлка с гирляндой, окно.
Запуск: python scene.py <out_dir> [preview|final] [frame_start frame_end]"""
import bpy, math, random, sys, os
from mathutils import Vector

OUT = sys.argv[1]
MODE = sys.argv[2] if len(sys.argv) > 2 else 'preview'
FS = int(sys.argv[3]) if len(sys.argv) > 3 else 1
FE = int(sys.argv[4]) if len(sys.argv) > 4 else 144
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex') + '/'
LOOP = 144  # 6 с при 24 fps
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 24 if MODE == 'preview' else 40
sc.frame_step = 2
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 2
sc.render.resolution_x = 1280
sc.render.resolution_y = 720
sc.render.resolution_percentage = 50 if MODE == 'preview' else 100
sc.render.fps = 24
sc.frame_start, sc.frame_end = FS, FE
sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = os.path.join(OUT, 'f_')
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
sc.view_settings.exposure = -0.2

world = bpy.data.worlds.new('W'); sc.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.006, 0.008, 0.016, 1)
world.node_tree.nodes['Background'].inputs[1].default_value = 1.0


def mat(name, color, rough=0.5, metal=0.0, emit=None, estr=0.0, img=None, emit_img=False):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if img:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(TEX + img)
        nt.links.new(t.outputs[0], b.inputs['Base Color'])
        if emit_img:
            nt.links.new(t.outputs[0], b.inputs['Emission Color'])
            b.inputs['Emission Strength'].default_value = estr
    elif emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = estr
    return m


def box(name, loc, size, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(m); return o


def bevel(o, w=0.004, seg=2):
    md = o.modifiers.new('b', 'BEVEL'); md.width = w; md.segments = seg


# ---------- материалы ----------
wood = bpy.data.materials.new('wood'); wood.use_nodes = True
nt = wood.node_tree; b = nt.nodes['Principled BSDF']
tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 14, 1)
ns = nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 3; ns.inputs['Detail'].default_value = 8
cr = nt.nodes.new('ShaderNodeValToRGB')
cr.color_ramp.elements[0].color = (0.035, 0.016, 0.008, 1); cr.color_ramp.elements[1].color = (0.11, 0.05, 0.022, 1)
nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], ns.inputs[0])
nt.links.new(ns.outputs['Fac'], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs['Base Color'])
b.inputs['Roughness'].default_value = 0.38

wall = mat('wall', (0.03, 0.028, 0.03), 0.9)
paper = mat('paper', (0.85, 0.84, 0.8), 0.7)
alu = mat('alu', (0.5, 0.5, 0.52), 0.3, 0.9)
dark = mat('dark', (0.02, 0.02, 0.022), 0.4)
red = mat('red', (0.5, 0.02, 0.025), 0.35)
white_rib = mat('ribbon', (0.8, 0.78, 0.72), 0.3, 0.2)
green = mat('needle', (0.004, 0.022, 0.011), 0.8)
gold = mat('gold', (1.0, 0.7, 0.25), 0.3, 1.0, emit=(1.0, 0.72, 0.3), estr=6)
trunk = mat('trunk', (0.08, 0.04, 0.02), 0.8)
screen = mat('screen', (0, 0, 0), 0.2, img='screen.png', emit_img=True, estr=1.6)
title = mat('title', (1, 1, 1), 0.75, img='title.png')
window = mat('window', (0, 0, 0), 1, img='window.png', emit_img=True, estr=0.9)
frame_m = mat('frame', (0.12, 0.12, 0.12), 0.6)
coffee = mat('coffee', (0.03, 0.012, 0.004), 0.05)

# ---------- комната ----------
box('floor', (0, 0, -0.01), (12, 12, 0.02), wall)
# стена с проёмом окна: x от -1.1 до 0.2, z от 1.05 до 2.25
WX0, WX1, WZ0, WZ1, WY = 0.3, 1.75, 1.0, 2.4, 1.0
box('wall_l', ((WX0 - 4) / 2, WY + 0.05, 2), (WX0 + 4, 0.1, 4), wall)
box('wall_r', (WX1 + (4 - WX1) / 2, WY + 0.05, 2), (4 - WX1, 0.1, 4), wall)
box('wall_b', ((WX0 + WX1) / 2, WY + 0.05, WZ0 / 2), (WX1 - WX0, 0.1, WZ0), wall)
box('wall_t', ((WX0 + WX1) / 2, WY + 0.05, (WZ1 + 4) / 2), (WX1 - WX0, 0.1, 4 - WZ1), wall)
# вид за окном
bpy.ops.mesh.primitive_plane_add(size=1, location=((WX0 + WX1) / 2, WY + 1.2, (WZ0 + WZ1) / 2 + 0.05), rotation=(math.pi / 2, 0, 0))
o = bpy.context.object; o.scale = (2.8, 2.1, 1); o.data.materials.append(window)
# рама
fw = 0.045
for nm, loc, sz in [('fr_b', ((WX0 + WX1) / 2, WY, WZ0), (WX1 - WX0 + fw, 0.08, fw)),
                    ('fr_t', ((WX0 + WX1) / 2, WY, WZ1), (WX1 - WX0 + fw, 0.08, fw)),
                    ('fr_l', (WX0, WY, (WZ0 + WZ1) / 2), (fw, 0.08, WZ1 - WZ0)),
                    ('fr_r', (WX1, WY, (WZ0 + WZ1) / 2), (fw, 0.08, WZ1 - WZ0)),
                    ('fr_m', ((WX0 + WX1) / 2, WY, (WZ0 + WZ1) / 2), (0.03, 0.06, WZ1 - WZ0)),
                    ('fr_h', ((WX0 + WX1) / 2, WY, WZ0 + (WZ1 - WZ0) * 0.68), (WX1 - WX0, 0.06, 0.03))]:
    box(nm, loc, sz, frame_m)
box('sill', ((WX0 + WX1) / 2, WY - 0.1, WZ0 - 0.03), (WX1 - WX0 + 0.25, 0.28, 0.04), frame_m)

# ---------- стол ----------
DZ = 0.76
desk = box('desk', (0, 0.1, DZ - 0.02), (3.2, 1.1, 0.04), wood); bevel(desk, 0.006)

# ---------- ноутбук ----------
LX, LY = 0.22, 0.05
lap = bpy.data.objects.new('laptop', None); bpy.context.collection.objects.link(lap)
base = box('lap_base', (0, 0, 0.008), (0.36, 0.25, 0.016), alu); bevel(base, 0.004)
kb = box('lap_kb', (0, 0.015, 0.0165), (0.31, 0.11, 0.001), dark)
lid = bpy.data.objects.new('lid', None); bpy.context.collection.objects.link(lid)
lid.location = (0, 0.125, 0.016); lid.rotation_euler = (math.radians(-12), 0, 0)
shell = box('lid_shell', (0, 0.004, 0.12), (0.36, 0.008, 0.24), alu); bevel(shell, 0.004)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -0.0005, 0.122), rotation=(math.pi / 2, 0, 0))
scr = bpy.context.object; scr.scale = (0.335, 0.209, 1); scr.data.materials.append(screen)
for o in (shell, scr): o.parent = lid
for o in (base, kb, lid): o.parent = lap
lap.location = (LX, LY, DZ); lap.rotation_euler = (0, 0, math.radians(-14))
# свет от экрана
bpy.ops.object.light_add(type='AREA', location=(LX, LY + 0.02, DZ + 0.14))
l = bpy.context.object; l.data.energy = 9; l.data.color = (0.75, 0.82, 1.0); l.data.size = 0.3
l.rotation_euler = (math.radians(80), 0, math.radians(172))

# ---------- стопка листов и титульник ----------
for i in range(7):
    p = box(f'sheet{i}', (-0.3 + random.uniform(-0.01, 0.01), 0.02 + random.uniform(-0.01, 0.01), DZ + 0.001 + i * 0.0025),
            (0.21, 0.297, 0.0022), paper, rot=(0, 0, math.radians(14 + random.uniform(-3, 3))))
bpy.ops.mesh.primitive_plane_add(size=1, location=(-0.3, 0.02, DZ + 0.0195), rotation=(0, 0, math.radians(15)))
t = bpy.context.object; t.scale = (0.21, 0.297, 1); t.data.materials.append(title)
# скрепка-биндер: красная полоса
box('binder', (-0.3 - 0.1 * math.cos(math.radians(15)) + 0.0, 0.02 - 0.1 * math.sin(math.radians(15)), DZ + 0.012),
    (0.012, 0.3, 0.024), red, rot=(0, 0, math.radians(15)))
# ручка
bpy.ops.mesh.primitive_cylinder_add(radius=0.005, depth=0.15, location=(-0.05, -0.2, DZ + 0.005), rotation=(0, math.pi / 2, math.radians(30)))
bpy.context.object.data.materials.append(dark)

# ---------- кружка ----------
MX, MY = 0.58, -0.2
bpy.ops.mesh.primitive_cylinder_add(radius=0.042, depth=0.1, location=(MX, MY, DZ + 0.05), vertices=48)
mug = bpy.context.object; mug.data.materials.append(red); bevel(mug, 0.003)
sol = mug.modifiers.new('s', 'SOLIDIFY'); sol.thickness = 0.004
bpy.ops.mesh.primitive_torus_add(major_radius=0.026, minor_radius=0.007, location=(MX + 0.045, MY, DZ + 0.052), rotation=(math.pi / 2, 0, 0))
bpy.context.object.data.materials.append(red)
bpy.ops.mesh.primitive_cylinder_add(radius=0.038, depth=0.002, location=(MX, MY, DZ + 0.085), vertices=48)
bpy.context.object.data.materials.append(coffee)

# ---------- ёлка ----------
TX, TY = 0.95, 0.45
bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=0.09, location=(TX, TY, DZ + 0.045), vertices=32)
bpy.context.object.data.materials.append(red)  # горшок
bpy.ops.mesh.primitive_cylinder_add(radius=0.018, depth=0.08, location=(TX, TY, DZ + 0.12))
bpy.context.object.data.materials.append(trunk)
tiers = [(0.27, 0.2, 0.15), (0.235, 0.19, 0.25), (0.2, 0.18, 0.35), (0.165, 0.17, 0.45), (0.13, 0.15, 0.54), (0.09, 0.13, 0.63), (0.055, 0.12, 0.71)]
cones = []
for r, h, z in tiers:
    bpy.ops.mesh.primitive_cone_add(radius1=r, depth=h, location=(TX, TY, DZ + z + h / 2), vertices=40)
    c = bpy.context.object; c.data.materials.append(green)
    d = c.modifiers.new('d', 'DISPLACE'); tx = bpy.data.textures.new('n' + str(z), 'CLOUDS'); tx.noise_scale = 0.018; d.texture = tx; d.strength = 0.035
    sub = c.modifiers.new('s', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
    c.modifiers.move(1, 0)
    cones.append((r, h, z))
# звезда
bpy.ops.mesh.primitive_ico_sphere_add(radius=0.022, subdivisions=1, location=(TX, TY, DZ + 0.71 + 0.12 + 0.02))
bpy.context.object.data.materials.append(gold)

# огоньки: три группы с разной фазой мигания
bulb_mats = []
cols = [(1.0, 0.55, 0.18), (1.0, 0.12, 0.08), (1.0, 0.82, 0.5)]
for gi, col in enumerate(cols):
    m = mat(f'bulb{gi}', col, 0.2, emit=col, estr=8)
    bulb_mats.append(m)


def key_blink(m, phase, base=2.0, amp=10.0, period=48):
    b = m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for f in range(1, LOOP + 2, 4):
        v = base + amp * (0.5 + 0.5 * math.sin(2 * math.pi * (f / period) + phase)) ** 2
        b.default_value = v; b.keyframe_insert('default_value', frame=f)


for gi, m in enumerate(bulb_mats):
    key_blink(m, gi * 2 * math.pi / 3)

n = 0
for (r, h, z) in cones:
    for k in range(14):
        a = k / 14 * 2 * math.pi + z * 7
        tt = random.uniform(0.15, 0.85)
        rr = r * (1 - tt) + 0.01
        x, y = TX + rr * math.cos(a), TY + rr * math.sin(a)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0065, location=(x, y, DZ + z + tt * h), segments=12, ring_count=8)
        bpy.context.object.data.materials.append(bulb_mats[n % 3]); n += 1
# шарики-игрушки
for k in range(12):
    (r, h, z) = cones[k % 5]
    a = random.uniform(0, 2 * math.pi); tt = 0.15
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.016, location=(TX + r * 0.85 * math.cos(a), TY + r * 0.85 * math.sin(a), DZ + z + tt * h - 0.015))
    bpy.context.object.data.materials.append(random.choice([red, red, gold]))
bpy.ops.object.light_add(type='POINT', location=(TX - 0.15, TY - 0.2, DZ + 0.4))
tl = bpy.context.object; tl.data.energy = 6; tl.data.color = (1, 0.6, 0.3); tl.data.shadow_soft_size = 0.2
tl.data.keyframe_insert('energy', frame=1)

# ---------- подарки ----------
def gift(x, y, s, rot, body, rib):
    g = box('gift', (x, y, DZ + s / 2), (s, s, s), body, rot=(0, 0, rot)); bevel(g, 0.003)
    box('r1', (x, y, DZ + s / 2), (s + 0.002, s * 0.14, s + 0.002), rib, rot=(0, 0, rot))
    box('r2', (x, y, DZ + s / 2), (s * 0.14, s + 0.002, s + 0.002), rib, rot=(0, 0, rot))


gift(0.72, 0.2, 0.12, 0.3, red, white_rib)
gift(1.22, 0.3, 0.09, -0.4, white_rib, red)

# ---------- гирлянда по окну ----------
gm = []
for gi, col in enumerate([(1, 0.6, 0.22), (1, 0.15, 0.1), (1, 0.85, 0.55)]):
    m = mat(f'gar{gi}', col, 0.2, emit=col, estr=10); key_blink(m, gi * 2.1 + 1, base=3, amp=14, period=72); gm.append(m)
N = 40
wire_pts = []
GX0, GX1, GZ = -1.35, 0.22, 1.42
for i in range(N):
    t = i / (N - 1)
    x = GX0 + (GX1 - GX0) * t
    sag = 0.13 * math.sin(math.pi * ((t * 3) % 1))
    z = GZ - sag
    wire_pts.append((x, WY - 0.01, z))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.011, location=(x, WY - 0.02, z - 0.018), segments=12, ring_count=8)
    bpy.context.object.data.materials.append(gm[i % 3])
cu = bpy.data.curves.new('wire', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.002
sp = cu.splines.new('POLY'); sp.points.add(len(wire_pts) - 1)
for p, (x, y, z) in zip(sp.points, wire_pts): p.co = (x, y, z, 1)
wo = bpy.data.objects.new('wire', cu); bpy.context.collection.objects.link(wo); cu.materials.append(dark)

# ---------- лампа (тёплый свет слева) ----------
bpy.ops.object.light_add(type='AREA', location=(-1.3, -0.3, DZ + 0.9))
k = bpy.context.object; k.data.energy = 22; k.data.color = (1, 0.72, 0.45); k.data.size = 0.5
k.rotation_euler = (math.radians(35), math.radians(-40), 0)
# холодный контровой от окна
bpy.ops.object.light_add(type='AREA', location=((WX0+WX1)/2, WY - 0.05, 1.6))
k = bpy.context.object; k.data.energy = 25; k.data.color = (0.5, 0.62, 1.0); k.data.size = 1.2
k.rotation_euler = (math.radians(-80), 0, 0)

# ---------- камера: медленное зацикленное покачивание ----------
cam_d = bpy.data.cameras.new('cam'); cam_d.lens = 34
cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = 1.6
cam = bpy.data.objects.new('cam', cam_d); bpy.context.collection.objects.link(cam); sc.camera = cam
tgt = bpy.data.objects.new('tgt', None); bpy.context.collection.objects.link(tgt); tgt.location = (0.38, 0.2, DZ + 0.24)
cam_d.dof.focus_object = tgt
tr = cam.constraints.new('TRACK_TO'); tr.target = tgt; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
for f in range(1, LOOP + 2, 2):
    ph = 2 * math.pi * (f - 1) / LOOP
    cam.location = (-0.25 + 0.1 * math.sin(ph), -1.45 + 0.04 * math.cos(ph), DZ + 0.42 + 0.025 * math.sin(2 * ph))
    cam.keyframe_insert('location', frame=f)
# линейная интерполяция для гладкого цикла не нужна: ключи частые
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'scene.blend'))
bpy.ops.render.render(animation=True)
