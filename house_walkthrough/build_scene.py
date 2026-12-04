"""Procedural modern glass house + first-person walkthrough camera.

Run:  xvfb-run -a blender -b -P build_scene.py -- <out_dir> [preview]
Writes frames to <out_dir>/frames/ and footstep timings to <out_dir>/steps.json
"""
import bpy, math, json, sys, os, random
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/house_out"
MODE = argv[1] if len(argv) > 1 else "full"   # full | still | preview
os.makedirs(OUT, exist_ok=True)
random.seed(7)

FPS = 24
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---------------------------------------------------------------- materials
def mat(name, color, rough=0.5, metal=0.0, emit=None, emit_str=0.0, alpha=1.0, trans=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_str
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
        m.blend_method = "BLEND"
        m.shadow_method = "NONE"
        m.use_backface_culling = False
    return m

def wood_mat(name, c1, c2, scale=6.0, planks=True):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.35
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale * 0.15, scale, scale)
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.inputs["Scale"].default_value = 2.0
    wave.inputs["Distortion"].default_value = 2.5
    wave.inputs["Detail"].default_value = 3.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*c1, 1)
    ramp.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    if planks:
        brick = nt.nodes.new("ShaderNodeTexBrick")
        brick.inputs["Scale"].default_value = 1.0
        brick.inputs["Mortar Size"].default_value = 0.004
        brick.inputs["Brick Width"].default_value = 1.6
        brick.inputs["Row Height"].default_value = 0.2
        brick.inputs["Color1"].default_value = (1, 1, 1, 1)
        brick.inputs["Color2"].default_value = (0.85, 0.85, 0.85, 1)
        brick.inputs["Mortar"].default_value = (0.3, 0.3, 0.3, 1)
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])
        nt.links.new(ramp.outputs["Color"], mix.inputs[6])
        nt.links.new(brick.outputs["Color"], mix.inputs[7])
        nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    else:
        nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return m

M = {
    "floor": wood_mat("Floor", (0.32, 0.19, 0.10), (0.55, 0.36, 0.20), 5.0),
    "wall": mat("Wall", (0.88, 0.86, 0.82), 0.8),
    "ceiling": mat("Ceiling", (0.93, 0.93, 0.92), 0.9),
    "concrete": mat("Concrete", (0.45, 0.44, 0.42), 0.9),
    "slat": wood_mat("Slat", (0.25, 0.14, 0.07), (0.42, 0.26, 0.13), 3.0, planks=False),
    "oak": wood_mat("Oak", (0.45, 0.30, 0.17), (0.65, 0.48, 0.30), 4.0, planks=False),
    "fabric": mat("Fabric", (0.42, 0.42, 0.40), 0.95),
    "cushion": mat("Cushion", (0.70, 0.55, 0.38), 0.95),
    "rug": mat("Rug", (0.78, 0.74, 0.66), 1.0),
    "black": mat("BlackMetal", (0.02, 0.02, 0.02), 0.3, 0.8),
    "brass": mat("Brass", (0.80, 0.60, 0.30), 0.25, 1.0),
    "marble": mat("Marble", (0.92, 0.92, 0.90), 0.15),
    "cabinet": mat("Cabinet", (0.12, 0.16, 0.14), 0.5),
    "screen": mat("Screen", (0.01, 0.01, 0.01), 0.05),
    "glass": mat("Glass", (0.8, 0.9, 0.95), 0.0, alpha=0.08),
    "leaf": mat("Leaf", (0.08, 0.28, 0.06), 0.6),
    "leaf2": mat("Leaf2", (0.12, 0.35, 0.08), 0.7),
    "pot": mat("Pot", (0.75, 0.70, 0.62), 0.8),
    "bark": mat("Bark", (0.18, 0.11, 0.06), 0.9),
    "grass": mat("Grass", (0.10, 0.30, 0.06), 0.9),
    "water": mat("Water", (0.05, 0.25, 0.35), 0.02, 0.2),
    "stone": mat("Stone", (0.55, 0.53, 0.50), 0.85),
    "lamp": mat("LampShade", (1, 0.95, 0.85), 0.5, emit=(1.0, 0.80, 0.55), emit_str=6.0),
    "bulb": mat("Bulb", (1, 0.9, 0.7), 0.5, emit=(1.0, 0.78, 0.5), emit_str=25.0),
    "art1": mat("Art1", (0.75, 0.35, 0.18), 0.8),
    "art2": mat("Art2", (0.15, 0.25, 0.40), 0.8),
    "book": [mat(f"Book{i}", c, 0.8) for i, c in enumerate(
        [(0.5, 0.1, 0.1), (0.1, 0.2, 0.4), (0.8, 0.7, 0.5), (0.2, 0.3, 0.2), (0.6, 0.4, 0.2)])],
}

# ---------------------------------------------------------------- helpers
def box(name, center, size, material, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(material)
    if bevel > 0:
        md = o.modifiers.new("bev", "BEVEL")
        md.width = bevel
        md.segments = 3
        bpy.ops.object.shade_smooth()
    return o

def cyl(name, center, r, h, material, verts=24, r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=center)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=h, location=center)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    return o

def sphere(name, center, r, material, sub=2, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=center)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    return o

def plant(x, y, h=1.2):
    cyl("pot", (x, y, 0.22), 0.22, 0.44, M["pot"], r2=0.17)
    for i in range(9):
        a = random.uniform(0, 6.28)
        rr = random.uniform(0.05, 0.22)
        sphere("leaf", (x + rr * math.cos(a), y + rr * math.sin(a), 0.5 + random.uniform(0.2, h - 0.3)),
               random.uniform(0.16, 0.26), random.choice([M["leaf"], M["leaf2"]]), 1,
               (1, 1, random.uniform(1.2, 1.8)))

def tree(x, y, s=1.0):
    cyl("trunk", (x, y, 1.5 * s), 0.18 * s, 3 * s, M["bark"], 10)
    for i in range(5):
        sphere("crown", (x + random.uniform(-0.8, 0.8) * s, y + random.uniform(-0.8, 0.8) * s,
                         (3.2 + random.uniform(0, 1.6)) * s),
               random.uniform(1.0, 1.6) * s, random.choice([M["leaf"], M["leaf2"]]), 3)

# ---------------------------------------------------------------- house shell
W, D, H = 12.0, 12.0, 3.2          # x in [-6,6], y in [0,12]
T = 0.2                            # wall thickness
box("floor", (0, D / 2, -0.05), (W, D, 0.1), M["floor"])
box("ceiling", (0, D / 2, H + 0.1), (W + 0.6, D + 0.6, 0.2), M["ceiling"])
box("roof_edge", (0, D / 2, H + 0.3), (W + 1.2, D + 1.2, 0.2), M["concrete"])
# front wall with door opening (x -0.6..0.6, h 2.4)
box("wall_front_L", (-3.3, 0, H / 2), (5.4, T, H), M["wall"])
box("wall_front_R", (3.3, 0, H / 2), (5.4, T, H), M["wall"])
box("wall_front_top", (0, 0, 2.4 + (H - 2.4) / 2), (1.2, T, H - 2.4), M["wall"])
box("wall_left", (-W / 2, D / 2, H / 2), (T, D, H), M["wall"])
box("wall_right", (W / 2, D / 2, H / 2), (T, D, H), M["wall"])
# back wall: floor-to-ceiling glass with black mullions
box("glass_back", (0, D, H / 2), (W, 0.03, H), M["glass"])
for i in range(7):
    x = -W / 2 + i * W / 6
    box("mullion", (x, D, H / 2), (0.06, 0.12, H), M["black"])
box("sill", (0, D, 0.03), (W, 0.14, 0.06), M["black"])
box("head", (0, D, H - 0.03), (W, 0.14, 0.06), M["black"])
# front facade details: wood cladding, dark window strip, wall sconces
for i in range(30):
    box("clad", (-4.9 + i * 0.13, -0.13, H / 2), (0.08, 0.05, H), M["slat"])
box("front_window", (3.4, -0.11, 1.65), (3.6, 0.03, 1.3), M["screen"])
box("front_window_frame", (3.4, -0.1, 1.65), (3.7, 0.02, 1.4), M["black"])
for x in (-0.95, 0.95):
    box("sconce", (x, -0.14, 2.0), (0.1, 0.08, 0.3), M["lamp"])
box("step", (0, -0.5, -0.03), (2.0, 0.8, 0.1), M["concrete"])
# entry hallway partition
box("hall_wall", (-1.4, 1.6, H / 2), (T, 3.2, H), M["wall"])
# door (hinged at x=-0.6)
bpy.ops.object.empty_add(location=(-0.6, 0, 0))
hinge = bpy.context.object
door = box("door", (0, 0, 1.2), (1.18, 0.06, 2.38), M["oak"])
door.parent = hinge
door.location = (0.59, 0, 1.2)
cyl("handle", (0.48, -0.06, 1.05), 0.015, 0.25, M["black"]).parent = hinge
bpy.data.objects["handle"].location = (1.05, -0.06, 1.05)

# ---------------------------------------------------------------- living room (x<0)
# wood slat feature wall + TV on left wall
for i in range(28):
    box("slat", (-W / 2 + 0.14, 3.2 + i * 0.16, H / 2), (0.05, 0.08, H), M["slat"])
box("tv", (-W / 2 + 0.2, 5.4, 1.5), (0.04, 1.9, 1.07), M["screen"])
box("tv_unit", (-W / 2 + 0.4, 5.4, 0.25), (0.45, 3.0, 0.4), M["cabinet"], 0.01)
# sofa facing the TV
sx, sy = -2.0, 5.4
box("sofa_base", (sx, sy, 0.22), (0.95, 2.8, 0.36), M["fabric"], 0.03)
box("sofa_back", (sx + 0.4, sy, 0.62), (0.22, 2.8, 0.55), M["fabric"], 0.05)
for k in (-1, 1):
    box("sofa_arm", (sx, sy + k * 1.35, 0.5), (0.95, 0.2, 0.3), M["fabric"], 0.05)
for k in (-0.62, 0.62):
    box("seat_cushion", (sx - 0.05, sy + k, 0.47), (0.8, 1.2, 0.16), M["fabric"], 0.05)
for k in (-0.9, 0.9):
    box("throw_pillow", (sx + 0.22, sy + k, 0.72), (0.14, 0.42, 0.42), M["cushion"], 0.06)
box("rug", (-3.4, 5.4, 0.006), (3.2, 4.0, 0.012), M["rug"])
box("coffee_top", (-3.3, 5.4, 0.38), (0.8, 1.5, 0.05), M["oak"], 0.01)
for dx in (-0.3, 0.3):
    for dy in (-0.65, 0.65):
        box("coffee_leg", (-3.3 + dx, 5.4 + dy, 0.18), (0.04, 0.04, 0.36), M["black"])
cyl("vase", (-3.2, 5.0, 0.5), 0.07, 0.2, M["pot"])
for i, c in enumerate(M["book"][:3]):
    box("cbook", (-3.35, 5.8, 0.42 + i * 0.03), (0.3, 0.22, 0.03), c)
# floor lamp
cyl("lamp_pole", (-2.0, 7.2, 0.8), 0.015, 1.6, M["black"])
cyl("lamp_base", (-2.0, 7.2, 0.02), 0.16, 0.04, M["black"])
cyl("lamp_shade", (-2.0, 7.2, 1.62), 0.25, 0.32, M["lamp"], r2=0.17)
# armchair
box("arm_seat", (-3.4, 8.2, 0.3), (0.8, 0.8, 0.4), M["cushion"], 0.05)
box("arm_back", (-3.4, 8.58, 0.65), (0.8, 0.14, 0.5), M["cushion"], 0.05)
# art on hallway wall + bookshelf
box("art1", (-1.52, 1.6, 1.6), (0.03, 1.0, 1.3), M["art1"])
box("art1_frame", (-1.53, 1.6, 1.6), (0.02, 1.08, 1.38), M["black"])
box("shelf_side", (-5.7, 9.4, 1.1), (0.35, 0.04, 2.2), M["oak"])
box("shelf_side2", (-5.7, 11.0, 1.1), (0.35, 0.04, 2.2), M["oak"])
for z in (0.4, 0.9, 1.4, 1.9):
    box("shelf", (-5.7, 10.2, z), (0.35, 1.6, 0.03), M["oak"])
    yy = 9.5
    while yy < 10.8:
        w = random.uniform(0.03, 0.06)
        hh = random.uniform(0.22, 0.33)
        box("book", (-5.7, yy, z + hh / 2 + 0.015), (0.22, w, hh), random.choice(M["book"]))
        yy += w + 0.005
plant(-5.3, 3.4, 1.4)
plant(-4.6, 11.4, 1.6)

# ---------------------------------------------------------------- kitchen + dining (x>0)
box("counter", (W / 2 - 0.4, 6.0, 0.45), (0.65, 5.0, 0.9), M["cabinet"], 0.005)
box("counter_top", (W / 2 - 0.4, 6.0, 0.92), (0.68, 5.0, 0.04), M["marble"])
box("upper_cab", (W / 2 - 0.25, 6.0, 2.3), (0.38, 5.0, 0.8), M["cabinet"], 0.005)
box("island", (3.2, 6.0, 0.45), (1.0, 2.6, 0.9), M["oak"], 0.005)
box("island_top", (3.2, 6.0, 0.93), (1.1, 2.8, 0.05), M["marble"])
for dy in (-0.8, 0, 0.8):
    cyl("stool_seat", (2.35, 6.0 + dy, 0.68), 0.18, 0.05, M["cushion"])
    cyl("stool_leg", (2.35, 6.0 + dy, 0.33), 0.02, 0.66, M["black"])
    cyl("pendant_wire", (3.2, 6.0 + dy, 2.75), 0.004, 0.9, M["black"])
    sphere("pendant", (3.2, 6.0 + dy, 2.22), 0.14, M["bulb"], 3)
cyl("fruit_bowl", (3.2, 5.6, 0.99), 0.18, 0.08, M["concrete"], r2=0.12)
for i in range(4):
    sphere("fruit", (3.2 + random.uniform(-0.08, 0.08), 5.6 + random.uniform(-0.08, 0.08), 1.07),
           0.05, M["art1"], 2)
# dining
box("dining_top", (2.6, 9.6, 0.75), (1.0, 2.2, 0.05), M["oak"], 0.01)
for dx in (-0.4, 0.4):
    for dy in (-0.95, 0.95):
        box("dining_leg", (2.6 + dx, 9.6 + dy, 0.37), (0.05, 0.05, 0.74), M["black"])
for dx in (-0.75, 0.75):
    for dy in (-0.5, 0.5):
        box("chair_seat", (2.6 + dx, 9.6 + dy, 0.45), (0.45, 0.45, 0.05), M["oak"], 0.01)
        box("chair_back", (2.6 + dx + (0.22 if dx > 0 else -0.22), 9.6 + dy, 0.75), (0.04, 0.45, 0.55), M["oak"], 0.01)
        for lx in (-0.18, 0.18):
            for ly in (-0.18, 0.18):
                box("chair_leg", (2.6 + dx + lx, 9.6 + dy + ly, 0.22), (0.03, 0.03, 0.44), M["black"])
cyl("dining_wire", (2.6, 9.6, 2.65), 0.004, 1.1, M["black"])
cyl("dining_lamp", (2.6, 9.6, 2.05), 0.35, 0.12, M["brass"], r2=0.05)
box("art2", (W / 2 - 0.12, 9.6, 1.6), (0.03, 1.6, 1.0), M["art2"])
plant(5.3, 11.3, 1.5)

# ---------------------------------------------------------------- outside
box("ground", (0, 6, -0.12), (120, 120, 0.1), M["grass"])
box("path", (0, -4, -0.06), (1.6, 8, 0.04), M["stone"])
box("deck", (0, 13.5, -0.05), (W, 3.0, 0.1), M["oak"])
box("pool", (0, 18.5, -0.06), (8, 5, 0.06), M["water"])
box("pool_edge", (0, 18.5, -0.08), (8.6, 5.6, 0.06), M["stone"])
for (x, y, s) in [(-9, 3, 1.1), (9, 2, 1.0), (-10, 14, 1.3), (10, 15, 1.2), (-4, 25, 1.5),
                  (6, 27, 1.4), (-14, 22, 1.6), (15, 24, 1.3), (0, 32, 1.8), (-7, -6, 1.0), (7, -7, 1.2)]:
    tree(x, y, s)
for (x, y) in [(-2, -2), (2, -2), (-2, -5), (2, -5)]:
    sphere("bush", (x, y, 0.3), 0.45, M["leaf2"], 2, (1, 1, 0.7))

# ---------------------------------------------------------------- lighting & world
world = bpy.data.worlds.new("World")
scene.world = world
world.use_nodes = True
wn = world.node_tree.nodes
sky = wn.new("ShaderNodeTexSky")
sky.sky_type = "HOSEK_WILKIE"
sky.sun_direction = (-0.35, -0.75, 0.55)
sky.turbidity = 2.5
world.node_tree.links.new(sky.outputs["Color"], wn["Background"].inputs["Color"])
wn["Background"].inputs["Strength"].default_value = 1.0

bpy.ops.object.light_add(type="SUN", location=(0, 0, 20))
sun = bpy.context.object
sun.data.energy = 4.0
sun.data.angle = math.radians(2)
sun.data.color = (1.0, 0.93, 0.82)
sun.rotation_euler = (math.radians(55), 0, math.radians(25))

def area(loc, size, energy, color=(1, 0.9, 0.78)):
    bpy.ops.object.light_add(type="AREA", location=loc)
    l = bpy.context.object
    l.data.size = size
    l.data.energy = energy
    l.data.color = color
    return l

for x in (-3.5, 3.0):
    for y in (2.5, 6.0, 9.5):
        area((x, y, H - 0.05), 1.6, 180)
area((W / 2 - 0.5, 6.0, 1.85), 0.3, 60).data.shape = "RECTANGLE"   # under-cabinet
for p in [(-2.0, 7.2, 1.55), (2.6, 9.6, 1.9)]:
    bpy.ops.object.light_add(type="POINT", location=p)
    pl = bpy.context.object
    pl.data.energy = 60
    pl.data.color = (1, 0.75, 0.45)
    pl.data.shadow_soft_size = 0.2
# fill light from the glass wall, simulating sky bounce
fill = area((0, D - 1.0, H - 0.05), 6, 250, (0.85, 0.92, 1.0))

# ---------------------------------------------------------------- render settings
scene.render.engine = "BLENDER_EEVEE"
ee = scene.eevee
ee.taa_render_samples = 16
ee.use_gtao = True
ee.gtao_distance = 1.2
ee.use_bloom = True
ee.bloom_intensity = 0.03
ee.use_ssr = True
ee.use_soft_shadows = True
ee.shadow_cube_size = "1024"
ee.shadow_cascade_size = "2048"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.render.resolution_x = 1280 if MODE == "full" else 960
scene.render.resolution_y = 720 if MODE == "full" else 540
scene.render.fps = FPS
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 92

# ---------------------------------------------------------------- camera path
bpy.ops.object.camera_add()
cam = bpy.context.object
scene.camera = cam
cam.data.lens = 20
cam.data.sensor_width = 36

# (time_s, x, y, yaw_deg) ; yaw 0 = looking +y (into the house), +90 = looking -x (left)
WP = [
    (0.0, 0.0, -5.5, 0),
    (2.5, 0.0, -5.5, 0),     # stand outside, door opens
    (7.0, 0.0, 0.6, 0),      # walk through the door
    (10.0, -0.3, 3.3, 35),   # turn toward living room
    (12.5, -0.6, 4.6, 75),   # look at sofa/TV
    (15.0, -0.6, 4.6, 20),   # slow pan, standing
    (17.5, -0.6, 4.6, -55),  # pan to kitchen
    (21.0, 1.3, 7.6, -20),   # walk past the island
    (24.5, 0.4, 9.6, 5),     # toward the glass wall
    (27.0, 0.6, 10.3, 0),    # arrive at the view
    (31.0, 0.6, 10.3, 10),    # hold, gentle drift
]
DOOR_OPEN = (0.6, 2.4)
DURATION = WP[-1][0]
N = int(DURATION * FPS)

def smooth(t):
    return t * t * (3 - 2 * t)

def sample(t):
    for a, b in zip(WP, WP[1:]):
        if a[0] <= t <= b[0]:
            u = smooth((t - a[0]) / (b[0] - a[0]))
            return [a[i] + (b[i] - a[i]) * u for i in (1, 2, 3)]
    return list(WP[-1][1:])

# travel distance drives footsteps + head bob
STRIDE = 0.72
dist, prev, steps, last_step = 0.0, None, [], 0.0
frames = []
for f in range(N + 1):
    t = f / FPS
    x, y, yaw = sample(t)
    if prev:
        dist += math.hypot(x - prev[0], y - prev[1])
    prev = (x, y)
    if dist - last_step >= STRIDE:
        last_step += STRIDE
        steps.append({"t": round(t, 3), "surface": "stone" if y < -0.2 else "wood"})
    phase = dist / STRIDE * math.pi
    frames.append((f, x, y, yaw, phase))

# ease bob amplitude with speed
for i, (f, x, y, yaw, phase) in enumerate(frames):
    if 0 < i < len(frames) - 1:
        sp = math.hypot(frames[i + 1][1] - frames[i - 1][1], frames[i + 1][2] - frames[i - 1][2]) * FPS / 2
    else:
        sp = 0
    amp = min(sp / 1.3, 1.0)
    z = 1.65 + 0.022 * amp * abs(math.sin(phase)) - 0.011 * amp
    roll = 0.25 * amp * math.sin(phase)
    breathe = 0.3 * math.sin(f / FPS * 1.3)
    cam.location = (x + 0.012 * amp * math.sin(phase), y, z)
    cam.rotation_euler = (math.radians(88 + breathe * 0.3), math.radians(roll), math.radians(yaw))
    cam.keyframe_insert("location", frame=f + 1)
    cam.keyframe_insert("rotation_euler", frame=f + 1)

# door animation
hinge.rotation_euler = (0, 0, 0)
hinge.keyframe_insert("rotation_euler", frame=int(DOOR_OPEN[0] * FPS) + 1)
hinge.rotation_euler = (0, 0, math.radians(100))
hinge.keyframe_insert("rotation_euler", frame=int(DOOR_OPEN[1] * FPS) + 1)
for fc in hinge.animation_data.action.fcurves:
    for kp in fc.keyframe_points:
        kp.interpolation = "BEZIER"

scene.frame_start = 1
scene.frame_end = N + 1

with open(os.path.join(OUT, "steps.json"), "w") as fh:
    json.dump({"fps": FPS, "duration": (N + 1) / FPS, "door_open": DOOR_OPEN,
               "inside_from": 6.0, "steps": steps}, fh, indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "house.blend"))

if MODE == "still":
    for fr in (1, 150, 300, 420, 560, 700):
        scene.frame_set(fr)
        scene.render.filepath = os.path.join(OUT, f"still_{fr:04d}.jpg")
        bpy.ops.render.render(write_still=True)
else:
    if MODE == "preview":
        scene.eevee.taa_render_samples = 12
    if len(argv) > 3:
        scene.frame_start, scene.frame_end = int(argv[2]), int(argv[3])
    scene.render.filepath = os.path.join(OUT, "frames", "f_")
    bpy.ops.render.render(animation=True)
