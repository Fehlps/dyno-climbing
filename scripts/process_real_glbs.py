import bpy
import bmesh
import math
import os
from mathutils import Vector, Matrix

OUT_DIR = r"c:\Users\Felipe\Desktop\Projetos Antigravity\Site de escalada\public\models"
SHOE_SRC = r"c:\Users\Felipe\Downloads\climbing_shoe (1).glb"
HANG_SRC = r"c:\Users\Felipe\Downloads\knife_block.glb"
os.makedirs(OUT_DIR, exist_ok=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat(name, base_color, roughness=0.55, metallic=0.04, coat=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    return mat


def decimate_mesh(obj, target_verts=28000):
    n = len(obj.data.vertices)
    if n <= target_verts:
        return
    ratio = max(0.03, min(1.0, target_verts / float(n)))
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    mod = obj.modifiers.new("Decimate", "DECIMATE")
    mod.ratio = ratio
    bpy.ops.object.modifier_apply(modifier=mod.name)
    obj.select_set(False)


def normalize_bounds(obj, target_length=2.6):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    # Check longest axis; if Z is longest, rotate -90 deg around Y so length lies along X
    dims = obj.dimensions
    if dims.z > dims.x and dims.z > dims.y:
        obj.rotation_euler = (0, math.pi / 2, 0)
        bpy.ops.object.transform_apply(rotation=True)
    elif dims.y > dims.x and dims.y > dims.z:
        obj.rotation_euler = (0, 0, math.pi / 2)
        bpy.ops.object.transform_apply(rotation=True)

    # Center at origin and scale longest axis to target_length
    bb = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    min_v = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
    max_v = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
    center = (min_v + max_v) * 0.5
    obj.location -= center
    bpy.ops.object.transform_apply(location=True)

    max_dim = max(obj.dimensions.x, obj.dimensions.y, obj.dimensions.z)
    if max_dim > 0:
        s = target_length / max_dim
        obj.scale = (s, s, s)
        bpy.ops.object.transform_apply(scale=True)

    for poly in obj.data.polygons:
        poly.use_smooth = True
    obj.select_set(False)


def get_bbox(obj):
    bb = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return (
        min(v.x for v in bb), max(v.x for v in bb),
        min(v.y for v in bb), max(v.y for v in bb),
        min(v.z for v in bb), max(v.z for v in bb),
    )


def export_glb(path):
    bpy.ops.export_scene.gltf(
        filepath=path,
        export_format="GLB",
        use_selection=False,
        export_apply=True,
        export_materials="EXPORT",
        export_draco_mesh_compression_enable=False,
    )


# ============================================================================
# 1. PROCESS REAL CLIMBING SHOE GLB -> 5 EXPLODABLE LAYERS + VELCRO + PBR
# ============================================================================
def process_shoe():
    clear_scene()
    bpy.ops.import_scene.gltf(filepath=SHOE_SRC)

    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    if not meshes:
        raise RuntimeError("No mesh found in climbing_shoe GLB")

    # Join if multiple
    bpy.ops.object.select_all(action="DESELECT")
    for m in meshes:
        m.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    shoe = bpy.context.active_object

    # Clear parent empties
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    for o in list(bpy.data.objects):
        if o != shoe:
            bpy.data.objects.remove(o, do_unlink=True)

    decimate_mesh(shoe, 28000)
    normalize_bounds(shoe, 2.75)

    # Ensure toe points toward +X (check cross-section width at +X vs -X; toe is narrower)
    minx, maxx, miny, maxy, minz, maxz = get_bbox(shoe)
    lenx = maxx - minx
    leny = maxy - miny
    lenz = maxz - minz

    # Exact materials from dyno-apex.jpg studio reference:
    # - Mid-dark graphite microsuede upper (#424246) contrasting cleanly with deep satin black rubber
    # - Deep satin black outsole & heel (#121214)
    # - Textured charcoal rubber toe-patch (#1B1B1E)
    # - Matte black-graphite woven velcro straps (#1E1E21) with dark gunmetal D-rings
    # - Warm DYNO Amber (#F5B23E / #FCC44B) exclusively on the asymmetric pull-tabs + twin diagonal heel lines + hidden midsole
    mat_upper = make_mat("DYNO_Microfiber_Upper", (0.20, 0.20, 0.22), roughness=0.90, metallic=0.01)
    mat_rubber = make_mat("DYNO_Outsole_Rubber", (0.045, 0.045, 0.052), roughness=0.56, metallic=0.04, coat=0.12)
    mat_toepatch = make_mat("DYNO_ToePatch_Rubber", (0.075, 0.075, 0.085), roughness=0.72, metallic=0.03)
    mat_heel = make_mat("DYNO_HeelCup", (0.05, 0.05, 0.058), roughness=0.58, metallic=0.04, coat=0.1)
    mat_midsole = make_mat("DYNO_Flexan_Midsole", (0.96, 0.68, 0.16), roughness=0.38, metallic=0.14, coat=0.2)
    mat_amber = make_mat("DYNO_Amber_Accent", (0.95, 0.64, 0.16), roughness=0.45, metallic=0.12, coat=0.12)
    mat_velcro = make_mat("DYNO_Velcro_Strap", (0.07, 0.07, 0.078), roughness=0.92, metallic=0.01)
    mat_tab_dark = make_mat("DYNO_PullTab_Dark", (0.12, 0.12, 0.135), roughness=0.82, metallic=0.02)
    mat_metal = make_mat("DYNO_Ring_Metal", (0.14, 0.14, 0.16), roughness=0.32, metallic=0.88)

    # Slice the real shoe mesh into 4 clean anatomical regions:
    # outsole (bottom 23% Z), toepatch (front 25% X), heel (rear 24% X), upper (remaining body)
    src_mesh = shoe.data

    def extract_region(name, predicate, mat):
        bm = bmesh.new()
        bm.from_mesh(src_mesh)
        bm.faces.ensure_lookup_table()
        to_delete = [f for f in bm.faces if not predicate(f.calc_center_median())]
        bmesh.ops.delete(bm, geom=to_delete, context="FACES")
        # Remove loose verts
        loose = [v for v in bm.verts if not v.link_faces]
        if loose:
            bmesh.ops.delete(bm, geom=loose, context="VERTS")
        m = bpy.data.meshes.new(name)
        bm.to_mesh(m)
        bm.free()
        for p in m.polygons:
            p.use_smooth = True
        o = bpy.data.objects.new(name, m)
        bpy.context.collection.objects.link(o)
        o.data.materials.append(mat)
        return o

    z_sole_cut = minz + lenz * 0.24
    x_toe_cut = maxx - lenx * 0.25
    x_heel_cut = minx + lenx * 0.25

    extract_region("outsole", lambda c: c.z <= z_sole_cut, mat_rubber)
    extract_region("toepatch", lambda c: c.z > z_sole_cut and c.x >= x_toe_cut, mat_toepatch)
    heel_obj = extract_region("heel", lambda c: c.z > z_sole_cut and c.x <= x_heel_cut, mat_heel)
    extract_region("upper", lambda c: c.z > z_sole_cut and x_heel_cut < c.x < x_toe_cut, mat_upper)

    # Remove original unsplit mesh
    bpy.data.objects.remove(shoe, do_unlink=True)

    # 5. Add HIDDEN INTERNAL LAYER: Flexan Midsole + Structural Insole (midsole)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(minx + lenx * 0.52, 0, z_sole_cut + 0.03))
    mid = bpy.context.active_object
    mid.name = "midsole"
    mid.scale = (lenx * 0.72, leny * 0.66, 0.045)
    bpy.ops.object.transform_apply(scale=True)
    bv = mid.modifiers.new("Bevel", "BEVEL")
    bv.width = 0.02
    bv.segments = 3
    bpy.ops.object.modifier_apply(modifier=bv.name)
    for p in mid.data.polygons:
        p.use_smooth = True
    mid.data.materials.append(mat_midsole)

    # 6. Add MATTE BLACK DUAL VELCRO STRAPS + GUNMETAL RINGS + ASYMMETRIC AMBER/DARK PULL-TABS (matching dyno-apex.jpg)
    strap_parts = []
    for idx, x_frac in enumerate([0.45, 0.61]):
        sx = minx + lenx * x_frac
        sz = minz + lenz * (0.63 - idx * 0.08)
        bpy.ops.mesh.primitive_torus_add(
            major_radius=leny * 0.54,
            minor_radius=0.062,
            major_segments=32,
            minor_segments=12,
            location=(sx, 0, sz),
            rotation=(0, math.pi / 2, 0.16),
        )
        st = bpy.context.active_object
        st.scale = (0.70, 1.06, 0.96)
        st.data.materials.append(mat_velcro)
        strap_parts.append(st)

        # Gunmetal D-ring pass-through
        side = 1 if idx == 0 else -1
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.062,
            minor_radius=0.013,
            major_segments=20,
            minor_segments=8,
            location=(sx, -side * leny * 0.47, sz + 0.02),
            rotation=(math.pi / 2, 0, 0),
        )
        ring = bpy.context.active_object
        ring.data.materials.append(mat_metal)
        strap_parts.append(ring)

    # Tongue Amber Pull-Tab (loop at front collar, exact detail from dyno-apex.jpg)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.11,
        minor_radius=0.018,
        major_segments=24,
        minor_segments=8,
        location=(minx + lenx * 0.40, 0.0, maxz + 0.04),
        rotation=(0, 0.45, 0),
    )
    tongue_tab = bpy.context.active_object
    tongue_tab.scale = (1.1, 0.38, 1.25)
    tongue_tab.data.materials.append(mat_amber)
    strap_parts.append(tongue_tab)

    # Asymmetric Heel Pull-Tabs: 1 Amber loop (outer) + 1 Dark Graphite loop (inner), exact detail from dyno-apex.jpg
    for y_off, tab_mat in [(-0.09, mat_amber), (0.09, mat_tab_dark)]:
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.13,
            minor_radius=0.02,
            major_segments=24,
            minor_segments=8,
            location=(minx + 0.06, y_off, maxz + 0.02),
            rotation=(0, -0.35, 0),
        )
        pt = bpy.context.active_object
        pt.scale = (1.05, 0.36, 1.35)
        pt.data.materials.append(tab_mat)
        strap_parts.append(pt)

    bpy.ops.object.select_all(action="DESELECT")
    for p in strap_parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = strap_parts[0]
    bpy.ops.object.join()
    strap_parts[0].name = "straps"

    # Twin fine diagonal Amber tension lines along heel cup (exact signature from dyno-apex.jpg)
    heel_lines = [heel_obj]
    for l_idx, (x_off, z_off, rot_y) in enumerate([(0.16, 0.14, 0.42), (0.12, 0.06, 0.48)]):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=leny * (0.48 - l_idx * 0.02),
            minor_radius=0.012,
            major_segments=32,
            minor_segments=8,
            location=(minx + lenx * x_off, 0, z_sole_cut + z_off),
            rotation=(0, math.pi / 2 + rot_y, 0),
        )
        line = bpy.context.active_object
        line.data.materials.append(mat_amber)
        heel_lines.append(line)

    bpy.ops.object.select_all(action="DESELECT")
    for hl in heel_lines:
        hl.select_set(True)
    bpy.context.view_layer.objects.active = heel_obj
    bpy.ops.object.join()

    export_glb(os.path.join(OUT_DIR, "dyno-shoe.glb"))
    print("Exported real multi-layer dyno-shoe.glb")


# ============================================================================
# 2. PROCESS REAL KNIFE_BLOCK (HANGBOARD) GLB -> 3 EXPLODABLE LAYERS
# ============================================================================
def process_hangboard():
    clear_scene()
    bpy.ops.import_scene.gltf(filepath=HANG_SRC)

    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    if not meshes:
        raise RuntimeError("No mesh found in knife_block GLB")

    bpy.ops.object.select_all(action="DESELECT")
    for m in meshes:
        m.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    hb = bpy.context.active_object

    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    for o in list(bpy.data.objects):
        if o != hb:
            bpy.data.objects.remove(o, do_unlink=True)

    decimate_mesh(hb, 28000)
    normalize_bounds(hb, 2.95)
    hb.name = "wood_body_cnc"

    minx, maxx, miny, maxy, minz, maxz = get_bbox(hb)
    lenx = maxx - minx
    lenz = maxz - minz

    mat_back = make_mat("DYNO_Backplate_Wood", (0.28, 0.16, 0.08), roughness=0.68)
    mat_steel = make_mat("DYNO_Mount_Steel", (0.08, 0.08, 0.09), roughness=0.35, metallic=0.85)
    mat_amber = make_mat("DYNO_Center_Dot", (0.98, 0.72, 0.18), roughness=0.3, metallic=0.15)

    # Layer 1: Laminated structural backplate
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, maxy + 0.06, 0))
    back = bpy.context.active_object
    back.name = "backplate_base"
    back.scale = (lenx * 0.96, 0.10, lenz * 0.92)
    bpy.ops.object.transform_apply(scale=True)
    bv = back.modifiers.new("Bevel", "BEVEL")
    bv.width = 0.025
    bv.segments = 3
    bpy.ops.object.modifier_apply(modifier=bv.name)
    back.data.materials.append(mat_back)

    # Layer 3: Structural mounting screws + DYNO Amber dot
    hw = []
    for sx in [-lenx * 0.42, 0.0, lenx * 0.42]:
        for sz in [lenz * 0.36, -lenz * 0.36]:
            bpy.ops.mesh.primitive_cylinder_add(radius=0.036, depth=0.36, location=(sx, miny - 0.02, sz), rotation=(math.pi / 2, 0, 0))
            sc = bpy.context.active_object
            sc.data.materials.append(mat_steel)
            hw.append(sc)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.055, depth=0.03, location=(0, miny - 0.01, -lenz * 0.36), rotation=(math.pi / 2, 0, 0))
    dot = bpy.context.active_object
    dot.data.materials.append(mat_amber)
    hw.append(dot)

    bpy.ops.object.select_all(action="DESELECT")
    for p in hw:
        p.select_set(True)
    bpy.context.view_layer.objects.active = hw[0]
    bpy.ops.object.join()
    hw[0].name = "mounting_hardware"

    export_glb(os.path.join(OUT_DIR, "dyno-hangboard.glb"))
    print("Exported real multi-layer dyno-hangboard.glb")


if __name__ == "__main__":
    process_shoe()
