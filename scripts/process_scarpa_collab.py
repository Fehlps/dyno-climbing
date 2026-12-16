import bpy
import bmesh
import math
import numpy as np
from mathutils import Vector

SRC_PATH = r"c:\Users\Felipe\Downloads\scarpa_climbing_shoe.glb"
OUT_PATH = r"c:\Users\Felipe\Desktop\Projetos Antigravity\Site de escalada\public\models\dyno-shoe.glb"


def recolor_4k_texture_to_dyno_amber_black(img):
    """Preserves 100% of photographic stitching, mesh, rubber grain, and SCARPA detail
    while shifting chromatic accents to saturated DYNO Amber (#FCC44B) and deepening
    neutral areas to rich charcoal/black."""
    w, h = img.size[0], img.size[1]
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    rgba = px.reshape((-1, 4))

    r, g, b = rgba[:, 0], rgba[:, 1], rgba[:, 2]
    cmax = np.maximum(np.maximum(r, g), b)
    cmin = np.minimum(np.minimum(r, g), b)
    delta = cmax - cmin
    sat = np.where(cmax > 1e-5, delta / (cmax + 1e-5), 0.0)
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b

    # Accent mask: pixels with noticeable color saturation (the original colored accents/logos)
    accent_mask = np.clip((sat - 0.16) / 0.22, 0.0, 1.0)

    # Target DYNO Amber (#FCC44B -> linear-ish rich vibrant amber, extra saturation boost)
    # Preserve luminance variation so stitching & folds stay crisp!
    amber_l = np.clip(lum * 1.25 + 0.10, 0.15, 1.0)
    amb_r = np.clip(amber_l * 1.00, 0.0, 1.0)
    amb_g = np.clip(amber_l * 0.72, 0.0, 1.0)
    amb_b = np.clip(amber_l * 0.14, 0.0, 1.0)

    # Rich charcoal/black for non-accent areas (boost contrast so microsuede vs black rubber pops)
    dark_l = np.clip(np.power(np.clip(lum, 0.0, 1.0), 1.38) * 0.62, 0.015, 0.42)
    dk_r = dark_l * 0.98
    dk_g = dark_l * 0.98
    dk_b = dark_l * 1.02

    rgba[:, 0] = dk_r * (1.0 - accent_mask) + amb_r * accent_mask
    rgba[:, 1] = dk_g * (1.0 - accent_mask) + amb_g * accent_mask
    rgba[:, 2] = dk_b * (1.0 - accent_mask) + amb_b * accent_mask

    img.pixels.foreach_set(rgba.ravel())
    img.pack()
    print(f"Recolored 4K texture ({w}x{h}) to DYNO Black & Amber (#FCC44B). Accent pixels: {int(np.sum(accent_mask > 0.5))}")


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=SRC_PATH)

    # Recolor the embedded 4K texture directly while preserving all micro-details
    for img in bpy.data.images:
        if img.size[0] >= 512:
            recolor_4k_texture_to_dyno_amber_black(img)

    # Enhance PBR material response (crisp studio sheen & contrast)
    for mat in bpy.data.materials:
        if mat.use_nodes:
            bsdf = mat.node_tree.nodes.get("Principled BSDF")
            if bsdf:
                bsdf.inputs["Roughness"].default_value = 0.62
                bsdf.inputs["Metallic"].default_value = 0.04
                if "Coat Weight" in bsdf.inputs:
                    bsdf.inputs["Coat Weight"].default_value = 0.08

    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    shoe = meshes[0]
    bpy.context.view_layer.objects.active = shoe
    shoe.select_set(True)
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    for o in list(bpy.data.objects):
        if o != shoe:
            bpy.data.objects.remove(o, do_unlink=True)

    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    # Center and scale cleanly to 2.85 units
    bb = [shoe.matrix_world @ Vector(c) for c in shoe.bound_box]
    min_v = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
    max_v = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
    shoe.location -= (min_v + max_v) * 0.5
    bpy.ops.object.transform_apply(location=True)

    max_dim = max(shoe.dimensions.x, shoe.dimensions.y, shoe.dimensions.z)
    if max_dim > 0:
        s = 2.85 / max_dim
        shoe.scale = (s, s, s)
        bpy.ops.object.transform_apply(scale=True)

    bb = [shoe.matrix_world @ Vector(c) for c in shoe.bound_box]
    minx, maxx = min(v.x for v in bb), max(v.x for v in bb)
    minz, maxz = min(v.z for v in bb), max(v.z for v in bb)
    lenx = maxx - minx
    lenz = maxz - minz

    # Split into 4 clean anatomical layers PRESERVING original 4K UV coordinates & material!
    src_mesh = shoe.data
    orig_mats = list(shoe.data.materials)

    # Internal material for solidified inner walls & structural Flexan midsole
    mat_inner = bpy.data.materials.new("DYNO_Inner_Lining")
    mat_inner.use_nodes = True
    bsdf_in = mat_inner.node_tree.nodes.get("Principled BSDF")
    bsdf_in.inputs["Base Color"].default_value = (0.04, 0.04, 0.045, 1.0)
    bsdf_in.inputs["Roughness"].default_value = 0.85

    mat_midsole = bpy.data.materials.new("DYNO_Flexan_Midsole")
    mat_midsole.use_nodes = True
    bsdf_ms = mat_midsole.node_tree.nodes.get("Principled BSDF")
    bsdf_ms.inputs["Base Color"].default_value = (0.95, 0.64, 0.16, 1.0)
    bsdf_ms.inputs["Roughness"].default_value = 0.38
    bsdf_ms.inputs["Metallic"].default_value = 0.14

    def extract_layer(name, predicate, thickness=0.055):
        bm = bmesh.new()
        bm.from_mesh(src_mesh)
        bm.faces.ensure_lookup_table()
        to_del = [f for f in bm.faces if not predicate(f.calc_center_median())]
        bmesh.ops.delete(bm, geom=to_del, context="FACES")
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
        for mat in orig_mats:
            o.data.materials.append(mat)
        o.data.materials.append(mat_inner)

        # Give every piece real solid wall thickness & closed rim (NO hollow rock-shell look!)
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        sol = o.modifiers.new("Solidify", "SOLIDIFY")
        sol.thickness = thickness
        sol.offset = -1.0
        sol.use_rim = True
        sol.material_offset = 1
        sol.material_offset_rim = 1
        bpy.ops.object.modifier_apply(modifier=sol.name)
        o.select_set(False)
        return o

    z_sole = minz + lenz * 0.25
    x_toe = maxx - lenx * 0.27
    x_heel = minx + lenx * 0.25

    extract_layer("outsole", lambda c: c.z <= z_sole, 0.065)
    extract_layer("toepatch", lambda c: c.z > z_sole and c.x >= x_toe, 0.05)
    extract_layer("heel", lambda c: c.z > z_sole and c.x <= x_heel, 0.055)
    extract_layer("upper", lambda c: c.z > z_sole and x_heel < c.x < x_toe, 0.05)

    # Add sculpted solid internal core (Flexan midsole + structural insole) so deconstruction reveals real interior!
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.0, location=(minx + lenx * 0.50, 0, z_sole + 0.06))
    mid = bpy.context.active_object
    mid.name = "midsole"
    mid.scale = (lenx * 0.38, (max(v.y for v in bb) - min(v.y for v in bb)) * 0.34, 0.055)
    bpy.ops.object.transform_apply(scale=True)
    for p in mid.data.polygons:
        p.use_smooth = True
    mid.data.materials.append(mat_midsole)

    bpy.data.objects.remove(shoe, do_unlink=True)

    bpy.ops.export_scene.gltf(
        filepath=OUT_PATH,
        export_format="GLB",
        use_selection=False,
        export_apply=True,
        export_materials="EXPORT",
        export_image_format="WEBP",
        export_image_quality=92,
    )
    print("Exported DYNO APEX PRO FIT x SCARPA 4K GLB successfully!")


if __name__ == "__main__":
    main()
