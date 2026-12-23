# TCG Anadolu - renkli OBJ/GLB, renderlar ve .blend sahnesi
# Once:  python anadolu.py <klasor>      (renksiz_STL ve _katman olusur)
# Sonra: blender --background --factory-startup --python anadolu_blender.py -- <klasor>
# 1 Blender birimi = 1 mm. Pruva +X'e, iskele +Y'ye bakar.
import bpy, math, sys, os, json, glob, shutil
from mathutils import Matrix, Vector

AD = "anadolu"
OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.dirname(__file__))
LAY = os.path.join(OUT, "_katman")
OBJ_DIR = os.path.join(OUT, "renkli_OBJ"); GLB_DIR = os.path.join(OUT, "renkli_GLB")
for _d in (OBJ_DIR, GLB_DIR):
    os.makedirs(_d, exist_ok=True)
    for _f in os.listdir(_d):
        if _f.lower().endswith((".obj", ".mtl", ".glb")): os.remove(os.path.join(_d, _f))
PLACE = json.load(open(os.path.join(LAY, "yerlesim.json")))
NAMES, STAND = PLACE["names"], PLACE["stand"]
KAYDET = "--hizli" not in sys.argv

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001
sc.unit_settings.length_unit = 'MILLIMETERS'

def mat(name, rgb, metal=0.0, rough=0.6):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1); m.metallic = metal; m.roughness = rough
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    return m

COLS = {
    "gri": mat("Gri", (0.27, 0.30, 0.33)), "guverte": mat("Guverte", (0.17, 0.155, 0.14), rough=0.9),
    "asansor": mat("Koyu_dikdortgen", (0.07, 0.065, 0.062), rough=0.9),
    "beyaz": mat("Beyaz", (0.82, 0.82, 0.80)), "sari": mat("Sari", (0.80, 0.50, 0.01)),
    "turuncu": mat("Turuncu", (0.70, 0.16, 0.01)), "kahve": mat("Panjur_bej", (0.55, 0.43, 0.26)),
    "bronz": mat("Baca_bronz", (0.42, 0.22, 0.07), 0.6, 0.4),
    "koyu": mat("Koyu", (0.018, 0.020, 0.024)), "derz": mat("Kapak_derzi", (0.13, 0.145, 0.16)), "cam": mat("Cam", (0.010, 0.016, 0.028), 0.3, 0.15),
    "kubbe": mat("Kubbe_acik_gri", (0.55, 0.57, 0.58)),
    "stand": mat("Stand_antrasit", (0.028, 0.030, 0.034)), "yazi": mat("Stand_yazi", (0.82, 0.82, 0.80)),
}

def load(path, name, m):
    bpy.ops.wm.stl_import(filepath=path)
    o = bpy.context.selected_objects[0]
    o.name = name; o.data.name = name
    o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = False
    return o

PARTS = {}
for pn in NAMES + [STAND]:
    PARTS[pn] = []
    for f in sorted(glob.glob(os.path.join(LAY, pn + "__*.stl"))):
        c = os.path.basename(f)[len(pn) + 2:-4]
        o = load(f, f"{pn}_{c}", COLS[c.rstrip("0123456789")])
        if c.rstrip("0123456789") in ("beyaz", "sari", "turuncu") and pn.endswith(("govde_bas", "govde_kic")):
            o.data.transform(Matrix.Translation((0, 0, 0.2)))     # guverte boyasi yiv icinde golgede kalmasin
        if pn.endswith(("govde_bas", "govde_kic")) and c.startswith("gri"):
            # loft seritleri renderda bant bant gorunmesin
            bpy.context.view_layer.objects.active = o; o.select_set(True)
            bpy.ops.object.shade_smooth_by_angle(angle=math.radians(12))
            o.select_set(False)
        PARTS[pn].append(o)
SHIP = [o for n in NAMES for o in PARTS[n]]

def export(fname, objs):
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.wm.obj_export(filepath=os.path.join(OBJ_DIR, fname + ".obj"), export_selected_objects=True, export_materials=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(GLB_DIR, fname + ".glb"), export_format='GLB', use_selection=True)

if KAYDET:
    export(f"0_{AD}_tamami", SHIP)
    for pn, objs in PARTS.items(): export(pn, objs)
    print("OBJ_GLB_OK")

# ---------------- render ----------------
world = bpy.data.worlds.new("W"); sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (0.62, 0.68, 0.74, 1); bg.inputs["Strength"].default_value = 0.8
sc.render.engine = 'BLENDER_EEVEE'
sc.view_settings.view_transform = 'Standard'
for nm, rot, en in (("Gunes", (math.radians(42), math.radians(15), math.radians(-30)), 2.5),
                    ("Dolgu", (math.radians(65), 0, math.radians(150)), 0.9)):
    L = bpy.data.objects.new(nm, bpy.data.lights.new(nm, 'SUN')); L.data.energy = en
    L.rotation_euler = rot; sc.collection.objects.link(L)
cam = bpy.data.objects.new("Kamera", bpy.data.cameras.new("Kamera")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.clip_start, cam.data.clip_end = 1, 20000

def shot(fname, loc, target, lens=85, ortho=None, res=(1800, 1100)):
    sc.render.resolution_x, sc.render.resolution_y = res
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if ortho: cam.data.type = 'ORTHO'; cam.data.ortho_scale = ortho
    else: cam.data.type = 'PERSP'; cam.data.lens = lens
    sc.render.filepath = os.path.join(OUT, fname); bpy.ops.render.render(write_still=True)

def show(names, stand=False):
    for n, objs in PARTS.items():
        for o in objs: o.hide_render = not (n in names or (stand and n == STAND))

# X = 107.5 - u ; gemi X -124.5..107.5, orta -8.5
M = -8.5
show(NAMES)
shot("render_yan.png", (M, -900, 24), (M, 0, 24), ortho=245, res=(2400, 700))          # sancak
shot("render_iskele.png", (M, 900, 24), (M, 0, 24), ortho=245, res=(2400, 700))
shot("render_on.png", (900, 0, 24), (0, 0, 24), ortho=70, res=(1200, 1000))
shot("render_arka.png", (-900, 0, 24), (0, 0, 24), ortho=70, res=(1200, 1000))
shot("render_ust.png", (M, 0, 900), (M, 0, 0), ortho=245, res=(2400, 500))
# fotograflarla ayni acilar
shot("render_on_capraz.png", (330, 260, 130), (8, 0, 12), lens=80)                      # iskele pruva
shot("render_sancak_capraz.png", (270, -330, 190), (0, 0, 8), lens=80)
shot("render_arka_capraz.png", (-360, -200, 120), (-30, 0, 14), lens=85)
shot("render_yakin_ada.png", (100, 190, 110), (-22, -8, 28), lens=105)
shot("render_yakin_pruva.png", (240, -130, 100), (72, -4, 20), lens=110)
shot("render_yakin_kic.png", (-300, 90, 80), (-105, 0, 12), lens=120)
shot("render_yakin_borda.png", (30, 260, 45), (-12, 8, 14), lens=130)
show(NAMES, True)
shot("render_stand.png", (270, -300, 150), (-4, 0, 6), lens=75)
# parcalar ayrik
for n, objs in PARTS.items():
    d = Vector(PLACE["explode"].get(n, (0, 0, -30)))
    for o in objs: o.matrix_world = Matrix.Translation(d)
shot("render_parcalar.png", (260, 340, 230), (-6, 0, 22), lens=55, res=(1800, 1300))
for objs in PARTS.values():
    for o in objs: o.matrix_world = Matrix()

# montaj: boyuna kesit, her parca ayri renk
show([])
RENKLER = [(0.55, 0.08, 0.05), (0.05, 0.25, 0.55), (0.55, 0.38, 0.02), (0.06, 0.35, 0.10),
           (0.35, 0.08, 0.40), (0.80, 0.80, 0.78), (0.03, 0.03, 0.035)]
for on_ek, ad in (("kesit", "render_montaj"), ("kesitstand", "render_montaj_stand")):
    cut = [load(os.path.join(LAY, f"{on_ek}__{n}.stl"), f"{on_ek}_{n}", mat(f"{on_ek}_{n}", c, rough=0.9))
           for n, c in zip(NAMES + [STAND], RENKLER) if os.path.exists(os.path.join(LAY, f"{on_ek}__{n}.stl"))]
    shot(ad + ".png", (M, 900, 22), (M, 0, 22), ortho=245, res=(2400, 800))
    for o in cut: bpy.data.objects.remove(o)
show(NAMES, True)
print("RENDER_OK")

if KAYDET:
    for scr in bpy.data.screens:
        for area in scr.areas:
            for sp in area.spaces:
                if sp.type == 'VIEW_3D':
                    sp.clip_start, sp.clip_end = 1, 20000
                    sp.shading.type = 'SOLID'; sp.shading.color_type = 'MATERIAL'
                    sp.region_3d.view_distance = 450
    for objs in PARTS.values():
        for o in objs: o.hide_render = False
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, AD + ".blend"), compress=True)
    if os.path.exists(os.path.join(OUT, AD + ".blend1")): os.remove(os.path.join(OUT, AD + ".blend1"))
    shutil.rmtree(LAY, ignore_errors=True)
print("BITTI")
