"""Картинка первого экрана: ноутбук с документом Word, клавиатура, мышь на коврике, кружка, ёлка.
Весь текст (экран, клавиши, коврик) — текстовые объекты Блендера, готовых изображений нет.
Запуск: python scene.py <out.png> <desk|mob> <samples> [scale%]"""
import bpy, bmesh, math, random, sys, os, json
from mathutils import Vector

OUT = sys.argv[1]
VIEW = sys.argv[2] if len(sys.argv) > 2 else 'desk'
SAMPLES = int(sys.argv[3]) if len(sys.argv) > 3 else 64
PCT = int(sys.argv[4]) if len(sys.argv) > 4 else 100
random.seed(11)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = SAMPLES
sc.cycles.use_adaptive_sampling = True
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6
sc.render.resolution_x, sc.render.resolution_y = (1920, 1080) if VIEW == 'desk' else (1080, 1620)
sc.render.resolution_percentage = PCT
sc.render.filepath = OUT
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
sc.view_settings.exposure = 0.0

world = bpy.data.worlds.new('W'); sc.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.004, 0.005, 0.01, 1)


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


def rbox(name, loc, size, m, bev=0.002, seg=3, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    if bev:
        md = o.modifiers.new('b', 'BEVEL'); md.width = bev; md.segments = seg; md.limit_method = 'NONE'
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


def plane(name, loc, sx, sy, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = (sx, sy, 1); o.data.materials.append(m); return o


# ---------- материалы ----------
wood = bpy.data.materials.new('wood'); wood.use_nodes = True
nt = wood.node_tree; b = P(wood)
tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.5, 22, 1)
ns = nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 4; ns.inputs['Detail'].default_value = 10; ns.inputs['Distortion'].default_value = 0.4
cr = nt.nodes.new('ShaderNodeValToRGB')
cr.color_ramp.elements[0].color = (0.03, 0.014, 0.007, 1); cr.color_ramp.elements[1].color = (0.1, 0.048, 0.022, 1)
nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], ns.inputs[0])
nt.links.new(ns.outputs['Fac'], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs['Base Color'])
b.inputs['Roughness'].default_value = 0.5; b.inputs['Coat Weight'].default_value = 0.12; b.inputs['Coat Roughness'].default_value = 0.12

wall = mat('wall', (0.025, 0.024, 0.026), 0.92)
alu = mat('alu', (0.23, 0.235, 0.25), 0.32, 1.0)          # «космический серый»
alu_dark = mat('alu_dark', (0.07, 0.072, 0.078), 0.4, 1.0)
keycap = mat('keycap', (0.012, 0.012, 0.014), 0.45)
bezel = mat('bezel', (0.006, 0.006, 0.007), 0.15, coat=0.6)
glass = mat('trackpad', (0.16, 0.165, 0.175), 0.18, 0.9)
plastic = mat('mouse', (0.05, 0.051, 0.056), 0.45)
rubber = mat('rubber', (0.03, 0.03, 0.03), 0.7)
red = mat('red', (0.45, 0.015, 0.02), 0.32, coat=0.4)
paper = mat('paper', (0.82, 0.81, 0.78), 0.75)
ribbon = mat('ribbon', (0.85, 0.82, 0.75), 0.3, 0.2)
needle = mat('needle', (0.004, 0.02, 0.01), 0.8)
gold = mat('gold', (1.0, 0.72, 0.3), 0.25, 1.0, emit=(1.0, 0.72, 0.32), estr=5)

def emat(name, col, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = P(m)
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = 1.0
    b.inputs['Specular IOR Level'].default_value = 0.0
    b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = strength
    return m

FS = '/usr/share/fonts/truetype/liberation/'
FONT = {k: bpy.data.fonts.load(FS + f) for k, f in [('serif', 'LiberationSerif-Regular.ttf'), ('serifb', 'LiberationSerif-Bold.ttf'),
        ('sans', 'LiberationSans-Regular.ttf'), ('sansb', 'LiberationSans-Bold.ttf')]}
FONT['sym'] = bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')


def txt(body, loc, size, m, font, parent, align='LEFT', width=None, spacing=1.0, rot=(0, 0, 0)):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = body; cu.font = FONT[font]; cu.size = size
    cu.align_x = align; cu.space_line = spacing
    if width:
        cu.text_boxes[0].width = width
    ob = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(ob)
    ob.data.materials.append(m); ob.parent = parent; ob.location = loc; ob.rotation_euler = rot
    return ob

ink = mat('ink', (0.0, 0.0, 0.0), 1.0); P(ink).inputs['Specular IOR Level'].default_value = 0.0
keyink = emat('keyink', (0.85, 0.86, 0.9), 0.55)
padm = bpy.data.materials.new('pad'); padm.use_nodes = True; nt = padm.node_tree; b = P(padm)
nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 900; nz.inputs['Detail'].default_value = 4
cr2 = nt.nodes.new('ShaderNodeValToRGB'); cr2.color_ramp.elements[0].color = (0.006, 0.006, 0.007, 1); cr2.color_ramp.elements[1].color = (0.016, 0.016, 0.018, 1)
nt.links.new(nz.outputs['Fac'], cr2.inputs[0]); nt.links.new(cr2.outputs[0], b.inputs['Base Color'])
bm_ = nt.nodes.new('ShaderNodeBump'); bm_.inputs['Strength'].default_value = 0.25; nt.links.new(nz.outputs['Fac'], bm_.inputs['Height']); nt.links.new(bm_.outputs[0], b.inputs['Normal'])
b.inputs['Roughness'].default_value = 0.95; b.inputs['Sheen Weight'].default_value = 0.15
scr_ui = emat('ui', (0.80, 0.81, 0.83), 1.9)
scr_page = emat('page', (1, 1, 1), 2.6)
scr_blue = emat('blue', (0.02, 0.09, 0.32), 1.5)
scr_rib = emat('rib', (0.95, 0.95, 0.96), 2.0)
scr_nav = emat('nav', (0.93, 0.94, 0.95), 2.0)
scr_sel = emat('sel', (0.62, 0.76, 0.95), 2.0)
scr_toast = emat('toast', (0.03, 0.035, 0.045), 0.6)
scr_red = emat('reddot', (0.9, 0.08, 0.08), 3)
scr_white = emat('white', (1, 1, 1), 2.4)
scr_grey = emat('greytxt', (0.7, 0.72, 0.76), 2.0)
scr_btn = emat('btn', (0.78, 0.8, 0.84), 2.0)
coffee = mat('coffee', (0.025, 0.01, 0.004), 0.05)

# ---------- стол и стена ----------
DZ = 0.75
rbox('desk', (0, 0.15, DZ - 0.02), (3.4, 1.3, 0.04), wood, bev=0.004)
rbox('wall', (0, 0.85, 1.5), (6, 0.1, 3), wall, bev=0)
rbox('floor', (0, 0, -0.01), (8, 8, 0.02), wall, bev=0)

# ---------- ноутбук ----------
LW, LD, LT = 0.312, 0.218, 0.011      # ширина, глубина, толщина корпуса
lap = bpy.data.objects.new('laptop', None); bpy.context.collection.objects.link(lap)
base = rbox('base', (0, 0, LT / 2), (LW, LD, LT), alu, bev=0.004, seg=4); base.parent = lap
# углубление под клавиатуру
KW, KD = 0.272, 0.112
kx0, ky0 = -KW / 2, LD / 2 - 0.012 - KD
rbox('kbwell', (0, ky0 + KD / 2, LT - 0.0004), (KW + 0.004, KD + 0.004, 0.0012), alu_dark, bev=0.001).parent = lap
# клавиши по раскладке из keys.json
ROWS = [
 [('esc', '', 1)] + [(f'F{i}', '', 1) for i in range(1, 13)] + [('⏻', '', 1)],
 [('`', 'Ё', 1)] + [(c, '', 1) for c in '1234567890'] + [('-', '', 1), ('=', '', 1), ('delete', '', 1.5)],
 [('tab', '', 1.5)] + [(a, b, 1) for a, b in zip('QWERTYUIOP[]', 'ЙЦУКЕНГШЩЗХЪ')] + [('\\', '', 1)],
 [('caps', '', 1.8)] + [(a, b, 1) for a, b in zip("ASDFGHJKL;'", 'ФЫВАПРОЛДЖЭ')] + [('return', '', 1.7)],
 [('shift', '', 2.3)] + [(a, b, 1) for a, b in zip('ZXCVBNM,./', 'ЯЧСМИТЬБЮ.')] + [('shift', '', 2.2)],
 [('fn', '', 1), ('ctrl', '', 1), ('alt', '', 1), ('cmd', '', 1.25), ('', '', 5.5), ('cmd', '', 1.25), ('alt', '', 1), ('◀', '', 1), ('▲▼', '', 1), ('▶', '', 1)],
]
total = max(sum(k[2] for k in r) for r in ROWS)
K = {'total': total, 'rows': len(ROWS), 'keys': []}
for ri, row in enumerate(ROWS):
    sc_ = total / sum(k[2] for k in row); xx = 0
    for a, b_, w in row:
        K['keys'].append([ri, xx, w * sc_, a, b_]); xx += w * sc_
unit = KW / K['total']; rowh = KD / K['rows']; gap = 0.0016
bpy.ops.mesh.primitive_cube_add(); proto = bpy.context.object; proto.name = 'keyproto'
proto.scale = (0.5, 0.5, 0.5); bpy.ops.object.transform_apply(scale=True)
md = proto.modifiers.new('b', 'BEVEL'); md.width = 0.0007; md.segments = 3; md.limit_method = 'NONE'
proto.data.materials.append(keycap); bpy.ops.object.shade_smooth()
keys_coll = []
for ri, x, w, la, lb in K['keys']:
    kw, kh = w * unit - gap, rowh - gap
    if ri == 0: kh = rowh * 0.62 - gap
    cx = kx0 + (x + w / 2) * unit
    cy = LD / 2 - 0.012 - (ri + 0.5) * rowh + (rowh * 0.19 if ri == 0 else 0)
    o = proto.copy(); o.data = proto.data; bpy.context.collection.objects.link(o)
    o.scale = (kw, kh, 0.0012); o.location = (cx, cy, LT + 0.0003); o.parent = lap
    top = LT + 0.0003 + 0.0006 + 0.00004
    x0, y0 = cx - kw / 2, cy + kh / 2
    if lb:
        txt(la, (x0 + 0.0018, y0 - 0.0018 - 0.0042, top), 0.0042, keyink, 'sans', lap)
        txt(lb, (x0 + kw - 0.0016, cy - kh / 2 + 0.0016, top), 0.0034, keyink, 'sans', lap, align='RIGHT')
    elif la:
        sym = any(ord(c) > 0x2000 for c in la)
        if len(la) > 2 and not sym:
            txt(la, (x0 + 0.0016, cy - kh / 2 + 0.0015, top), 0.0028, keyink, 'sans', lap)
        else:
            txt(la, (cx, cy - 0.0015, top), 0.0036 if ri else 0.0028, keyink, 'sym' if sym else 'sans', lap, align='CENTER')
proto.hide_render = True; proto.hide_viewport = True
# надписи на клавишах: прозрачная плоскость чуть выше колпачков
# тачпад
rbox('trackpad', (0, -LD / 2 + 0.012 + 0.04, LT + 0.00005), (0.125, 0.08, 0.0002), glass, bev=0.0006).parent = lap
# крышка
hinge = bpy.data.objects.new('hinge', None); bpy.context.collection.objects.link(hinge)
hinge.parent = lap; hinge.location = (0, LD / 2 - 0.002, LT); hinge.rotation_euler = (math.radians(-18), 0, 0)
LH = 0.205
lid = rbox('lid', (0, 0.0028, LH / 2), (LW, 0.0055, LH), alu, bev=0.003, seg=4); lid.parent = hinge
bz = rbox('bezel', (0, -0.0004, LH / 2 + 0.001), (LW - 0.008, 0.0014, LH - 0.008), bezel, bev=0.002); bz.parent = hinge
SW, SH = LW - 0.026, (LW - 0.026) / 1.6
scr = bpy.data.objects.new('screen', None); bpy.context.collection.objects.link(scr)
scr.parent = hinge; scr.location = (0, -0.0013, 0.012 + SH / 2); scr.rotation_euler = (math.pi / 2, 0, 0)
HW, HH = SW / 2, SH / 2


def rect(u0, v0, u1, v1, m, z=0.0):
    p = plane('r', ((u0 + u1) / 2, (v0 + v1) / 2, z), u1 - u0, v1 - v0, m); p.parent = scr; return p


Z1, Z2, Z3 = 0.00012, 0.00024, 0.00036
rect(-HW, -HH, HW, HH, scr_ui)
rect(-HW, HH - 0.0094, HW, HH, scr_blue, Z1)
txt('Курсовая_Мотивация_персонала.docx  —  Word', (0, HH - 0.0064, Z2), 0.0034, scr_white, 'sans', scr, align='CENTER')
rect(-HW, HH - 0.0225, HW, HH - 0.0094, scr_rib, Z1)
u = -HW + 0.006
for tab in ['Файл', 'Главная', 'Вставка', 'Конструктор', 'Макет', 'Ссылки', 'Рецензирование', 'Вид']:
    t = txt(tab, (u, HH - 0.0136, Z2), 0.0029, ink if tab != 'Главная' else scr_blue, 'sansb' if tab == 'Главная' else 'sans', scr)
    u += 0.0029 * 0.56 * len(tab) + 0.006
rect(-HW + 0.006, HH - 0.0212, -HW + 0.046, HH - 0.0166, scr_page, Z2)
txt('Times New Roman', (-HW + 0.0075, HH - 0.0201, Z3), 0.0026, ink, 'sans', scr)
rect(-HW + 0.048, HH - 0.0212, -HW + 0.056, HH - 0.0166, scr_page, Z2)
txt('14', (-HW + 0.0495, HH - 0.0201, Z3), 0.0026, ink, 'sans', scr)
for i, lab in enumerate(['Ж', 'К', 'Ч']):
    txt(lab, (-HW + 0.062 + i * 0.0065, HH - 0.0203, Z2), 0.0031, ink, 'serifb', scr)
for i in range(4):
    rect(-HW + 0.085 + i * 0.0075, HH - 0.0208, -HW + 0.0905 + i * 0.0075, HH - 0.017, scr_btn, Z2)
for i, sty in enumerate(['Обычный', 'Заголовок 1', 'Заголовок 2']):
    rect(-HW + 0.125 + i * 0.03, HH - 0.0214, -HW + 0.153 + i * 0.03, HH - 0.0164, scr_page, Z2)
    txt(sty, (-HW + 0.127 + i * 0.03, HH - 0.0201, Z3), 0.0024, ink, 'sans', scr)
# строка состояния
rect(-HW, -HH, HW, -HH + 0.0068, scr_blue, Z1)
txt('Страница 3 из 34     Число слов: 7 412     русский', (-HW + 0.005, -HH + 0.0024, Z2), 0.0027, scr_white, 'sans', scr)
txt('03:53', (HW - 0.005, -HH + 0.0024, Z2), 0.0027, scr_white, 'sans', scr, align='RIGHT')
# навигация
NAV = -HW + 0.06
rect(-HW, -HH + 0.0068, NAV, HH - 0.0225, scr_nav, Z1)
txt('Навигация', (-HW + 0.004, HH - 0.032, Z2), 0.0034, ink, 'sansb', scr)
heads = [('ВВЕДЕНИЕ', 0), ('1. Теоретические основы', 0), ('1.1 Понятие мотивации', 1), ('1.2 Методы стимулирования', 1),
         ('2. Анализ ООО «Вектор»', 0), ('2.1 Характеристика', 1), ('2.2 Оценка мотивации', 1), ('3. Рекомендации', 0),
         ('ЗАКЛЮЧЕНИЕ', 0), ('СПИСОК ЛИТЕРАТУРЫ', 0), ('ПРИЛОЖЕНИЯ', 0)]
v = HH - 0.043
for i, (h, lvl) in enumerate(heads):
    if i == 0:
        rect(-HW + 0.002, v - 0.0018, NAV - 0.002, v + 0.0042, scr_sel, Z2)
    txt(h, (-HW + 0.005 + lvl * 0.004, v, Z3), 0.0027, ink, 'sans', scr)
    v -= 0.0072
# страница
PL, PR = NAV + 0.008, HW - 0.066
rect(PL, -HH + 0.0068, PR, HH - 0.03, scr_page, Z1)
PW = PR - PL; M = 0.009
txt('ВВЕДЕНИЕ', ((PL + PR) / 2, HH - 0.047, Z2), 0.0088, ink, 'serifb', scr, align='CENTER')
body = ('Актуальность темы связана с тем, что в условиях высокой текучести кадров '
        'предприятиям всё сложнее удерживать квалифицированных сотрудников.\n'
        'Цель работы — разработать мероприятия по совершенствованию системы '
        'мотивации персонала ООО «Вектор».\n'
        'Задачи исследования:\n'
        '1) рассмотреть виды мотивации персонала;\n'
        '2) изучить методы стимулирования труда;\n'
        '3) проанализировать мотивацию в ООО «Вектор»;\n'
        '4) предложить мероприятия и оценить эффект.')
bt = txt(body, (PL + M, HH - 0.061, Z2), 0.0071, ink, 'serif', scr, align='JUSTIFY', width=PW - 2 * M, spacing=1.12)
# уведомление
TL, TR, TT = PR + 0.004, HW - 0.003, HH - 0.034
rect(TL, TT - 0.03, TR, TT, scr_toast, Z2)
bpy.ops.mesh.primitive_circle_add(vertices=32, radius=0.0035, fill_type='NGON', location=(TL + 0.0065, TT - 0.0065, Z3))
dot = bpy.context.object; dot.parent = scr; dot.data.materials.append(scr_red)
txt('F', (TL + 0.0065, TT - 0.0079, Z3 + 0.0001), 0.0036, scr_white, 'sansb', scr, align='CENTER')
txt('Fast Kursach', (TL + 0.0125, TT - 0.0076, Z3), 0.0032, scr_white, 'sansb', scr)
txt('Курсовая готова,\nоформили по методичке.\nФайл отправили,\nпроверьте 👍'.replace(' 👍', ''), (TL + 0.004, TT - 0.0145, Z3), 0.0026, scr_grey, 'sans', scr, spacing=1.15)
# свет от экрана на клавиатуру
bpy.ops.object.light_add(type='AREA', location=(0, -0.01, 0.1)); sl = bpy.context.object
sl.data.shape = 'RECTANGLE'; sl.data.size = SW; sl.data.size_y = SH; sl.data.energy = 0.5; sl.data.color = (0.8, 0.86, 1.0)
sl.rotation_euler = (math.radians(90), 0, math.radians(180)); sl.parent = hinge
sl.visible_camera = False; sl.visible_glossy = False

lap.location = (0.12, 0.08, DZ); lap.rotation_euler = (0, 0, math.radians(-12))

# ---------- коврик и мышь ----------
PX, PY = 0.40, -0.03
PR_ = math.radians(-14)
padp = bpy.data.objects.new('padp', None); bpy.context.collection.objects.link(padp)
padp.location = (PX, PY, DZ); padp.rotation_euler = (0, 0, PR_)
pad = rbox('pad', (0, 0, 0.0016), (0.21, 0.18, 0.003), padm, bev=0.0015, seg=3); pad.parent = padp
stitch = mat('stitch', (0.5, 0.02, 0.02), 0.6)
for (x, y, w, h) in [(0, 0.0885, 0.208, 0.003), (0, -0.0885, 0.208, 0.003), (0.1035, 0, 0.003, 0.18), (-0.1035, 0, 0.003, 0.18)]:
    rbox('st', (x, y, 0.0024), (w, h, 0.0017), stitch, bev=0.0007).parent = padp
lg1 = txt('FAST KURSACH', (-0.092, -0.079, 0.0031), 0.0085, mat('padlogo', (0.32, 0.02, 0.02), 0.7), 'sansb', padp)
lg1.data.space_character = 1.15
txt('курсовая-быстро.рф', (-0.092, -0.067, 0.0031), 0.0062, mat('padtxt', (0.12, 0.12, 0.13), 0.7), 'sans', padp)

MX, MY = PX + 0.02, PY + 0.02
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, location=(0, 0, 0))
mouse = bpy.context.object; mouse.name = 'mouse'
bm = bmesh.new(); bm.from_mesh(mouse.data)
for v in bm.verts:
    x, y, z = v.co
    t = (1 - y) / 2                       # 0 — перед (кнопки), 1 — зад (под ладонь)
    sx = 0.031 * (0.82 + 0.22 * t)
    sz = 0.0165 * (0.5 + 0.62 * t)
    v.co = Vector((x * sx, y * 0.058, max(z * sz, -0.003)))
bm.to_mesh(mouse.data); bm.free()
mouse.data.materials.append(plastic); bpy.ops.object.shade_smooth()
sub = mouse.modifiers.new('s', 'SUBSURF'); sub.levels = 1; sub.render_levels = 2
mouse.location = (MX, MY, DZ + 0.0031 + 0.003); mouse.rotation_euler = (0, 0, math.radians(-12))
cut1 = rbox('cut1', (0, 0.034, 0.03), (0.0013, 0.06, 0.04), plastic, bev=0)
cut2 = rbox('cut2', (0, 0.028, 0.03), (0.0075, 0.017, 0.044), plastic, bev=0.001)
for c in (cut1, cut2):
    c.parent = mouse; c.hide_render = True; c.display_type = 'WIRE'
    bo = mouse.modifiers.new('cut', 'BOOLEAN'); bo.object = c; bo.operation = 'DIFFERENCE'; bo.solver = 'EXACT'
wheelm = mat('wheel', (0.5, 0.02, 0.025), 0.55)
bpy.ops.mesh.primitive_cylinder_add(radius=0.0052, depth=0.0055, vertices=48, location=(0, 0.028, 0.0058), rotation=(0, math.pi / 2, 0))
wheel = bpy.context.object; wheel.data.materials.append(wheelm); wheel.parent = mouse
bw = wheel.modifiers.new('b', 'BEVEL'); bw.width = 0.001; bw.segments = 3
bpy.ops.object.shade_smooth()
# тёмная «прорезь»: внутренняя капсула, чтобы щели не просвечивали
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, 0.01, 0.002))
inn = bpy.context.object; inn.scale = (0.022, 0.05, 0.006); inn.data.materials.append(mat('gap', (0, 0, 0), 0.9)); inn.parent = mouse

# ---------- кружка, тетрадь, ручка ----------
MUGX, MUGY = 0.36, 0.2
bpy.ops.mesh.primitive_cylinder_add(radius=0.042, depth=0.098, vertices=96, end_fill_type='NOTHING', location=(MUGX, MUGY, DZ + 0.049))
mug = bpy.context.object; mug.data.materials.append(red); bpy.ops.object.shade_smooth()
so = mug.modifiers.new('s', 'SOLIDIFY'); so.thickness = 0.005; so.offset = -1
b2 = mug.modifiers.new('b', 'BEVEL'); b2.width = 0.0018; b2.segments = 4; b2.limit_method = 'ANGLE'
bpy.ops.mesh.primitive_cylinder_add(radius=0.042, depth=0.008, vertices=96, location=(MUGX, MUGY, DZ + 0.004))
bpy.context.object.data.materials.append(red)
inner = mat('mug_in', (0.85, 0.84, 0.8), 0.3, coat=0.5)
bpy.ops.mesh.primitive_cylinder_add(radius=0.0368, depth=0.09, vertices=96, end_fill_type='NOTHING', location=(MUGX, MUGY, DZ + 0.053))
bpy.context.object.data.materials.append(inner); bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_torus_add(major_radius=0.025, minor_radius=0.0065, location=(MUGX - 0.045, MUGY, DZ + 0.052), rotation=(math.pi / 2, 0, 0))
bpy.context.object.data.materials.append(red); bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cylinder_add(radius=0.0368, depth=0.002, vertices=96, location=(MUGX, MUGY, DZ + 0.078))
bpy.context.object.data.materials.append(coffee)
for i in range(5):
    rbox(f'sheet{i}', (-0.42 + random.uniform(-.004, .004), 0.12, DZ + 0.001 + i * 0.0022), (0.21, 0.297, 0.002), paper, bev=0, rot=(0, 0, math.radians(18 + random.uniform(-3, 3))))
bpy.ops.mesh.primitive_cylinder_add(radius=0.0045, depth=0.145, vertices=24, location=(-0.16, -0.17, DZ + 0.0045), rotation=(0, math.pi / 2, math.radians(25)))
bpy.context.object.data.materials.append(mat('pen', (0.02, 0.02, 0.025), 0.3, 0.6)); bpy.ops.object.shade_smooth()

# ---------- ёлка на заднем плане и гирлянда ----------
TX, TY = 0.66, 0.55
for r, h, z in [(0.26, 0.2, 0.12), (0.22, 0.19, 0.22), (0.18, 0.17, 0.32), (0.14, 0.15, 0.41), (0.1, 0.13, 0.5), (0.06, 0.11, 0.58)]:
    bpy.ops.mesh.primitive_cone_add(radius1=r, depth=h, location=(TX, TY, DZ + z + h / 2), vertices=48)
    c = bpy.context.object; c.data.materials.append(needle)
    d = c.modifiers.new('d', 'DISPLACE'); tx = bpy.data.textures.new('n', 'CLOUDS'); tx.noise_scale = 0.015; d.texture = tx; d.strength = 0.03
    s2 = c.modifiers.new('s', 'SUBSURF'); s2.levels = 2; s2.render_levels = 2; c.modifiers.move(1, 0)
    for k in range(16):
        a = k / 16 * 6.283 + z * 9; tt = random.uniform(.15, .85); rr = r * (1 - tt) + 0.012
        col = random.choice([(1, .55, .2), (1, .15, .1), (1, .85, .55)])
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0065, location=(TX + rr * math.cos(a), TY + rr * math.sin(a), DZ + z + tt * h), segments=10, ring_count=6)
        bpy.context.object.data.materials.append(mat('b', col, 0.2, emit=col, estr=14))
bpy.ops.mesh.primitive_ico_sphere_add(radius=0.02, subdivisions=1, location=(TX, TY, DZ + 0.71)); bpy.context.object.data.materials.append(gold)
bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=0.1, location=(TX, TY, DZ + 0.05)); bpy.context.object.data.materials.append(red)
gm = [mat('g', c, 0.2, emit=c, estr=16) for c in [(1, .6, .22), (1, .15, .1), (1, .85, .55)]]
for i in range(46):
    t = i / 45; x = -0.9 + 1.9 * t; z = DZ + 0.19 - 0.05 * math.sin(math.pi * ((t * 4) % 1))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.011, location=(x, 0.79, z), segments=10, ring_count=6)
    bpy.context.object.data.materials.append(gm[i % 3])

# подарок
g = rbox('gift', (0.50, 0.36, DZ + 0.06), (0.12, 0.12, 0.12), red, bev=0.002, rot=(0, 0, 0.3))
rbox('r1', (0.50, 0.36, DZ + 0.06), (0.122, 0.018, 0.122), ribbon, bev=0, rot=(0, 0, 0.3))
rbox('r2', (0.50, 0.36, DZ + 0.06), (0.018, 0.122, 0.122), ribbon, bev=0, rot=(0, 0, 0.3))

# ---------- свет ----------
bpy.ops.object.light_add(type='AREA', location=(-0.9, -0.5, DZ + 0.75))
k = bpy.context.object; k.data.energy = 26; k.data.color = (1, 0.72, 0.46); k.data.size = 0.6
k.rotation_euler = (math.radians(45), math.radians(-38), 0)
bpy.ops.object.light_add(type='AREA', location=(0.6, -0.9, DZ + 0.9))
k = bpy.context.object; k.data.energy = 7; k.data.color = (0.6, 0.7, 1.0); k.data.size = 1.2
k.rotation_euler = (math.radians(50), math.radians(25), 0)
bpy.ops.object.light_add(type='POINT', location=(TX - 0.2, TY - 0.25, DZ + 0.4))
bpy.context.object.data.energy = 4; bpy.context.object.data.color = (1, .6, .3)

# ---------- камера ----------
cam_d = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cam_d)
bpy.context.collection.objects.link(cam); sc.camera = cam
tgt = bpy.data.objects.new('tgt', None); bpy.context.collection.objects.link(tgt)
tr = cam.constraints.new('TRACK_TO'); tr.target = tgt; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
cam_d.dof.use_dof = True; cam_d.dof.focus_object = scr; cam_d.dof.aperture_fstop = 5.6
if VIEW == 'desk':
    cam_d.lens = 45
    cam.location = (0.0, -0.86, DZ + 0.42)
    tgt.location = (0.2, 0.05, DZ + 0.08)
    cam_d.shift_x = -0.16; cam_d.shift_y = -0.03
else:
    cam_d.lens = 38
    cam.location = (0.0, -0.78, DZ + 0.36)
    tgt.location = (0.2, 0.0, DZ + 0.08)
    cam_d.shift_y = 0.03
if os.environ.get('BORDER'):
    x0, x1, y0, y1 = map(float, os.environ['BORDER'].split(','))
    sc.render.use_border = True; sc.render.use_crop_to_border = True
    sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = x0, x1, y0, y1
bpy.ops.render.render(write_still=True)
