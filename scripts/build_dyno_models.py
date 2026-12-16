import bpy
import bmesh
import math
import os
from mathutils import Vector, Matrix

OUT_DIR = r"c:\Users\Felipe\Desktop\Projetos Antigravity\Site de escalada\public\models"
os.makedirs(OUT_DIR, exist_ok=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_pbr_mat(name, base_color, roughness=0.5, metallic=0.0, coat=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    return mat


def make_wood_mat(name, color_a=(0.48, 0.28, 0.14), color_b=(0.30, 0.16, 0.07)):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.56
    bsdf.inputs["Metallic"].default_value = 0.0

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (1.8, 12.0, 2.0)

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 4.5
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Distortion"].default_value = 1.6

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (*color_b, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (*color_a, 1.0)

    nt.links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def smooth_and_subsurf(obj, levels=2):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    mod = obj.modifiers.new("Subsurf", "SUBSURF")
    mod.levels = levels
    mod.render_levels = levels
    bpy.ops.object.modifier_apply(modifier=mod.name)
    obj.select_set(False)


def export_glb(filepath):
    bpy.ops.export_scene.gltf(
        filepath=filepath,
        export_format="GLB",
        use_selection=False,
        export_apply=True,
        export_materials="EXPORT",
    )


# ============================================================================
# 1. CLIMBING SHOE (6 SEPARATE NAMED PARTS FOR EXPLODED VIEW)
# Parts: sole, midsole, upper, toepatch, heel, straps
# ============================================================================
def build_shoe():
    clear_scene()

    mat_rubber = make_pbr_mat("StickyRubber", (0.045, 0.045, 0.052), roughness=0.82, metallic=0.02)
    mat_midsole = make_pbr_mat("TensionMidsole", (0.85, 0.56, 0.12), roughness=0.42, metallic=0.1)
    mat_upper = make_pbr_mat("MicrofiberGraphite", (0.11, 0.11, 0.125), roughness=0.68, metallic=0.04)
    mat_toe = make_pbr_mat("ToeHookRubber", (0.03, 0.03, 0.035), roughness=0.72, metallic=0.05)
    mat_amber = make_pbr_mat("DynoAmber", (0.98, 0.68, 0.16), roughness=0.35, metallic=0.12, coat=0.2)
    mat_heel = make_pbr_mat("HeelCup", (0.08, 0.08, 0.09), roughness=0.6, metallic=0.06)

    # Helper to create sculpted anatomical shoe loft from cross-sections
    # X: heel (-1.35) to toe (+1.40)
    def build_loft(name, sections, mat, closed_ends=True):
        bm = bmesh.new()
        rings = []
        n_pts = 24
        for sec in sections:
            x, y_bot, y_top, z_half, asym = sec
            ring = []
            for i in range(n_pts):
                ang = (i / n_pts) * 2.0 * math.pi
                # Slightly flattened sole bottom, rounded upper
                cy = math.sin(ang)
                cz = math.cos(ang)
                if cy < 0:
                    y = y_bot + (1.0 + cy) * (y_top - y_bot) * 0.22
                else:
                    y = y_bot + (y_top - y_bot) * (0.22 + 0.78 * cy)
                z = cz * z_half + asym
                ring.append(bm.verts.new((x, z, y)))
            rings.append(ring)

        for r_idx in range(len(rings) - 1):
            r1, r2 = rings[r_idx], rings[r_idx + 1]
            for i in range(n_pts):
                ni = (i + 1) % n_pts
                bm.faces.new((r1[i], r1[ni], r2[ni], r2[i]))

        if closed_ends:
            # Cap heel & toe
            c_start = bm.verts.new((sections[0][0] - 0.06, sections[0][4], (sections[0][1] + sections[0][2]) * 0.5))
            for i in range(n_pts):
                ni = (i + 1) % n_pts
                bm.faces.new((rings[0][ni], rings[0][i], c_start))
            c_end = bm.verts.new((sections[-1][0] + 0.08, sections[-1][4], (sections[-1][1] + sections[-1][2]) * 0.45))
            for i in range(n_pts):
                ni = (i + 1) % n_pts
                bm.faces.new((rings[-1][i], rings[-1][ni], c_end))

        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        obj.data.materials.append(mat)
        smooth_and_subsurf(obj, 2)
        return obj

    # 1. SOLE (curved downturn profile)
    sole_secs = [
        (-1.26, -0.34, -0.22, 0.30, 0.00),
        (-0.85, -0.34, -0.22, 0.32, 0.01),
        (-0.35, -0.30, -0.18, 0.34, 0.03),
        (0.20,  -0.25, -0.13, 0.44, 0.05),
        (0.75,  -0.31, -0.19, 0.43, 0.08),
        (1.18,  -0.44, -0.33, 0.31, 0.12),
        (1.38,  -0.50, -0.41, 0.16, 0.14),
    ]
    build_loft("sole", sole_secs, mat_rubber)

    # 2. MIDSOLE (dynamic tension plate nestled above sole)
    mid_secs = [
        (-0.75, -0.23, -0.16, 0.27, 0.01),
        (-0.25, -0.19, -0.11, 0.30, 0.03),
        (0.25,  -0.14, -0.06, 0.38, 0.05),
        (0.78,  -0.20, -0.12, 0.37, 0.08),
        (1.18,  -0.34, -0.27, 0.25, 0.12),
    ]
    build_loft("midsole", mid_secs, mat_midsole)

    # 3. UPPER (ergonomic microfiber shell with sculpted instep)
    upper_secs = [
        (-1.12, -0.20, 0.56, 0.33, 0.00),
        (-0.72, -0.20, 0.52, 0.35, 0.01),
        (-0.28, -0.16, 0.48, 0.37, 0.03),
        (0.22,  -0.11, 0.38, 0.44, 0.05),
        (0.74,  -0.18, 0.22, 0.42, 0.08),
        (1.16,  -0.32, -0.02, 0.30, 0.12),
        (1.36,  -0.40, -0.18, 0.15, 0.14),
    ]
    build_loft("upper", upper_secs, mat_upper)

    # 4. TOEPATCH (sticky rubber wrap over toe box for toe-hooks)
    toe_secs = [
        (0.55,  -0.02, 0.28, 0.43, 0.07),
        (0.92,  -0.14, 0.14, 0.38, 0.10),
        (1.24,  -0.32, -0.06, 0.26, 0.13),
        (1.40,  -0.42, -0.22, 0.14, 0.14),
    ]
    build_loft("toepatch", toe_secs, mat_toe)

    # 5. HEEL (molded 3D heel cup + amber tension rand + pull tabs)
    heel_secs = [
        (-1.38, -0.26, 0.42, 0.28, 0.00),
        (-1.18, -0.26, 0.58, 0.34, 0.00),
        (-0.88, -0.24, 0.54, 0.36, 0.01),
    ]
    heel_obj = build_loft("heel", heel_secs, mat_heel)

    # Add amber pull-tabs joined into heel
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-1.28, -0.10, 0.62))
    tab1 = bpy.context.active_object
    tab1.scale = (0.16, 0.04, 0.16)
    tab1.rotation_euler = (0, 0.35, 0)
    tab1.data.materials.append(mat_amber)

    bpy.ops.mesh.primitive_cube_add(size=1, location=(-1.28, 0.10, 0.62))
    tab2 = bpy.context.active_object
    tab2.scale = (0.16, 0.04, 0.16)
    tab2.rotation_euler = (0, 0.35, 0)
    tab2.data.materials.append(mat_amber)

    bpy.ops.object.select_all(action="DESELECT")
    heel_obj.select_set(True)
    tab1.select_set(True)
    tab2.select_set(True)
    bpy.context.view_layer.objects.active = heel_obj
    bpy.ops.object.join()

    # 6. STRAPS (dual opposing velcro straps with DYNO Amber tips)
    strap_objs = []
    for idx, x_pos in enumerate([0.10, 0.48]):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.41 - idx * 0.03,
            minor_radius=0.055,
            major_segments=32,
            minor_segments=12,
            location=(x_pos, 0.05 + idx * 0.02, 0.14 - idx * 0.06),
            rotation=(0, math.pi / 2, 0.18),
        )
        st = bpy.context.active_object
        st.scale = (0.78, 1.06, 1.0)
        st.data.materials.append(mat_amber if idx == 0 else mat_rubber)
        strap_objs.append(st)

    bpy.ops.object.select_all(action="DESELECT")
    for s in strap_objs:
        s.select_set(True)
    bpy.context.view_layer.objects.active = strap_objs[0]
    bpy.ops.object.join()
    strap_objs[0].name = "straps"

    export_glb(os.path.join(OUT_DIR, "dyno-shoe.glb"))


# ============================================================================
# 2. HANGBOARD (3 SEPARATE NAMED PARTS FOR LAYER DECONSTRUCTION)
# Parts: backplate_base, wood_body_cnc, mounting_hardware
# ============================================================================
def build_hangboard():
    clear_scene()
    mat_wood = make_wood_mat("FreijoCNC")
    mat_back = make_wood_mat("LaminatedCore", (0.36, 0.21, 0.10), (0.22, 0.12, 0.05))
    mat_steel = make_pbr_mat("BlackSteel", (0.08, 0.08, 0.09), roughness=0.35, metallic=0.85)
    mat_amber = make_pbr_mat("DynoDot", (0.98, 0.68, 0.16), roughness=0.3, metallic=0.15)

    # Layer 1: Structural laminated backplate
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.14, 0))
    back = bpy.context.active_object
    back.name = "backplate_base"
    back.scale = (3.30, 0.14, 1.02)
    bpy.ops.object.transform_apply(scale=True)
    bev = back.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.03
    bev.segments = 3
    bpy.ops.object.modifier_apply(modifier=bev.name)
    back.data.materials.append(mat_back)

    # Layer 2: CNC carved freijo front body with boolean edge pockets
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.06, 0))
    body = bpy.context.active_object
    body.name = "wood_body_cnc"
    body.scale = (3.34, 0.28, 1.06)
    bpy.ops.object.transform_apply(scale=True)
    bev2 = body.modifiers.new("Bevel", "BEVEL")
    bev2.width = 0.05
    bev2.segments = 4
    bpy.ops.object.modifier_apply(modifier=bev2.name)
    body.data.materials.append(mat_wood)

    # Carve pockets (35mm, 20mm, 14mm) via boolean difference
    pockets = [
        (-1.02, -0.16,  0.26, 0.72, 0.22, 0.19),
        ( 0.00, -0.16,  0.26, 0.80, 0.22, 0.19),
        ( 1.02, -0.16,  0.26, 0.72, 0.22, 0.19),
        (-1.02, -0.17, -0.04, 0.68, 0.18, 0.14),
        ( 0.00, -0.17, -0.04, 0.46, 0.18, 0.14),
        ( 1.02, -0.17, -0.04, 0.68, 0.18, 0.14),
        (-0.68, -0.18, -0.32, 0.58, 0.14, 0.11),
        ( 0.68, -0.18, -0.32, 0.58, 0.14, 0.11),
    ]
    for i, (px, py, pz, sx, sy, sz) in enumerate(pockets):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(px, py, pz))
        cut = bpy.context.active_object
        cut.scale = (sx, sy, sz)
        bpy.ops.object.transform_apply(scale=True)
        cb = cut.modifiers.new("Bevel", "BEVEL")
        cb.width = 0.025
        cb.segments = 3
        bpy.ops.object.modifier_apply(modifier=cb.name)
        mod = body.modifiers.new(f"Cut_{i}", "BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.object = cut
        bpy.context.view_layer.objects.active = body
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cut, do_unlink=True)

    # Layer 3: Mounting screws + DYNO Amber center dot
    hw_parts = []
    for sx in [-1.42, 0.0, 1.42]:
        for sz in [0.38, -0.38]:
            bpy.ops.mesh.primitive_cylinder_add(radius=0.045, depth=0.38, location=(sx, -0.12, sz), rotation=(math.pi / 2, 0, 0))
            sc = bpy.context.active_object
            sc.data.materials.append(mat_steel)
            hw_parts.append(sc)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.065, depth=0.04, location=(0, -0.205, -0.32), rotation=(math.pi / 2, 0, 0))
    dot = bpy.context.active_object
    dot.data.materials.append(mat_amber)
    hw_parts.append(dot)

    bpy.ops.object.select_all(action="DESELECT")
    for p in hw_parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = hw_parts[0]
    bpy.ops.object.join()
    hw_parts[0].name = "mounting_hardware"

    export_glb(os.path.join(OUT_DIR, "dyno-hangboard.glb"))


# ============================================================================
# 3. FINGERBOARD PORTABLE (3 SEPARATE NAMED PARTS)
# Parts: wood_block, grip_insert, suspension_rope
# ============================================================================
def build_fingerboard():
    clear_scene()
    mat_wood = make_wood_mat("FreijoPocket")
    mat_rope = make_pbr_mat("DynamicRope", (0.07, 0.07, 0.08), roughness=0.88)
    mat_amber = make_pbr_mat("DynoDot", (0.98, 0.68, 0.16), roughness=0.3)

    # Block
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    blk = bpy.context.active_object
    blk.name = "wood_block"
    blk.scale = (1.35, 0.34, 0.88)
    bpy.ops.object.transform_apply(scale=True)
    bv = blk.modifiers.new("Bevel", "BEVEL")
    bv.width = 0.06
    bv.segments = 4
    bpy.ops.object.modifier_apply(modifier=bv.name)
    blk.data.materials.append(mat_wood)

    # Boolean finger slots
    for idx, (pz, sz) in enumerate([(0.16, 0.16), (-0.16, 0.12)]):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.14, pz))
        cut = bpy.context.active_object
        cut.scale = (1.06, 0.18, sz)
        bpy.ops.object.transform_apply(scale=True)
        mod = blk.modifiers.new(f"Slot_{idx}", "BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.object = cut
        bpy.context.view_layer.objects.active = blk
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cut, do_unlink=True)

    # Amber signature dot inlay
    bpy.ops.mesh.primitive_cylinder_add(radius=0.055, depth=0.05, location=(0.45, -0.165, -0.28), rotation=(math.pi / 2, 0, 0))
    inlay = bpy.context.active_object
    inlay.name = "grip_insert"
    inlay.data.materials.append(mat_amber)

    # Suspension rope loop
    bpy.ops.mesh.primitive_torus_add(major_radius=0.52, minor_radius=0.036, major_segments=36, minor_segments=12, location=(0, 0, 0.44), rotation=(math.pi / 2, 0, 0))
    rope = bpy.context.active_object
    rope.name = "suspension_rope"
    rope.data.materials.append(mat_rope)

    export_glb(os.path.join(OUT_DIR, "dyno-fingerboard.glb"))


if __name__ == "__main__":
    build_shoe()
    build_hangboard()
    build_fingerboard()
    print("DYNO 3D GLB models exported successfully to:", OUT_DIR)
