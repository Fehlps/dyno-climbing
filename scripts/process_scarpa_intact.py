import bpy
import numpy as np
from mathutils import Vector

SRC_PATH = r"c:\Users\Felipe\Downloads\scarpa_climbing_shoe.glb"
OUT_PATH = r"c:\Users\Felipe\Desktop\Projetos Antigravity\Site de escalada\public\models\dyno-shoe.glb"


def make_factory_new_dyno_texture(img):
    """Cleans chalk dust/wear, boosts color saturation and contrast, maps chromatic accents
    to brand-new vibrant DYNO Amber (#FCC44B) and neutral regions to pristine matte graphite
    & deep satin black rubber (matching the factory-new studio reference)."""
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

    # Identify brand accent pixels vs dark rubber vs medium grey microsuede
    accent_mask = np.clip((sat - 0.14) / 0.20, 0.0, 1.0)

    # Pristine, high-saturation DYNO Amber (#FCC44B)
    amb_val = np.clip(lum * 1.15 + 0.18, 0.35, 1.0)
    amb_r = np.clip(amb_val * 1.00, 0.0, 1.0)
    amb_g = np.clip(amb_val * 0.74, 0.0, 1.0)
    amb_b = np.clip(amb_val * 0.15, 0.0, 1.0)

    # Clean factory-new neutral mapping (removes chalk haze: deep clean black rubber + crisp mid-grey microsuede)
    # Apply S-curve to eliminate washed-out grey chalk dust while keeping stitching crisp
    clean_lum = np.where(
        lum < 0.28,
        np.clip(lum * 0.38, 0.012, 0.12),   # Deep factory-new satin black rubber
        np.clip((lum - 0.28) * 0.72 + 0.16, 0.16, 0.52),  # Crisp clean grey microsuede
    )
    neu_r = clean_lum * 0.99
    neu_g = clean_lum * 0.99
    neu_b = clean_lum * 1.02

    rgba[:, 0] = neu_r * (1.0 - accent_mask) + amb_r * accent_mask
    rgba[:, 1] = neu_g * (1.0 - accent_mask) + amb_g * accent_mask
    rgba[:, 2] = neu_b * (1.0 - accent_mask) + amb_b * accent_mask

    img.pixels.foreach_set(rgba.ravel())
    img.pack()
    print(f"Cleaned & saturated 4K texture ({w}x{h}) to brand-new DYNO Black/Grey/Amber.")


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=SRC_PATH)

    for img in bpy.data.images:
        if img.size[0] >= 512:
            make_factory_new_dyno_texture(img)

    for mat in bpy.data.materials:
        if mat.use_nodes:
            bsdf = mat.node_tree.nodes.get("Principled BSDF")
            if bsdf:
                bsdf.inputs["Roughness"].default_value = 0.56
                bsdf.inputs["Metallic"].default_value = 0.04
                if "Coat Weight" in bsdf.inputs:
                    bsdf.inputs["Coat Weight"].default_value = 0.10

    # Keep the shoe 100% INTACT (single pristine mesh, ZERO slicing/breaking!)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    shoe = meshes[0]
    bpy.context.view_layer.objects.active = shoe
    shoe.select_set(True)
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    for o in list(bpy.data.objects):
        if o != shoe:
            bpy.data.objects.remove(o, do_unlink=True)

    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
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

    for p in shoe.data.polygons:
        p.use_smooth = True
    shoe.name = "dyno_apex_scarpa_intact"

    bpy.ops.export_scene.gltf(
        filepath=OUT_PATH,
        export_format="GLB",
        use_selection=False,
        export_apply=True,
        export_materials="EXPORT",
        export_image_format="WEBP",
        export_image_quality=94,
    )
    print("Exported intact brand-new 4K dyno-shoe.glb successfully!")


if __name__ == "__main__":
    main()
