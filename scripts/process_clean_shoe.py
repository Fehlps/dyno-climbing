import bpy
import bmesh
import math
import os
from mathutils import Vector

OUT_PATH = r"c:\Users\Felipe\Desktop\Projetos Antigravity\Site de escalada\public\models\dyno-shoe.glb"
SRC_PATH = r"c:\Users\Felipe\Downloads\climbing_shoe.glb"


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


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=SRC_PATH)

    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for m in meshes:
        m.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    shoe = bpy.context.active_object

    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    for o in list(bpy.data.objects):
        if o != shoe:
            bpy.data.objects.remove(o, do_unlink=True)

    # Decimate smoothly to ~30k verts so web loads fast while keeping crisp geometry
    n = len(shoe.data.vertices)
    if n > 30000:
        mod = shoe.modifiers.new("Decimate", "DECIMATE")
        mod.ratio = 30000.0 / float(n)
        bpy.ops.object.modifier_apply(modifier=mod.name)

    # Normalize orientation & center (longest axis along X, sole down)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    dims = shoe.dimensions
    if dims.z > dims.x and dims.z > dims.y:
        shoe.rotation_euler = (0, math.pi / 2, 0)
        bpy.ops.object.transform_apply(rotation=True)
    elif dims.y > dims.x and dims.y > dims.z:
        shoe.rotation_euler = (0, 0, math.pi / 2)
        bpy.ops.object.transform_apply(rotation=True)

    bb = [shoe.matrix_world @ Vector(c) for c in shoe.bound_box]
    min_v = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
    max_v = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
    shoe.location -= (min_v + max_v) * 0.5
    bpy.ops.object.transform_apply(location=True)

    max_dim = max(shoe.dimensions.x, shoe.dimensions.y, shoe.dimensions.z)
    if max_dim > 0:
        s = 2.75 / max_dim
        shoe.scale = (s, s, s)
        bpy.ops.object.transform_apply(scale=True)

    # Recalculate bounds
    bb = [shoe.matrix_world @ Vector(c) for c in shoe.bound_box]
    minx, maxx = min(v.x for v in bb), max(v.x for v in bb)
    minz, maxz = min(v.z for v in bb), max(v.z for v in bb)
    lenx = maxx - minx
    lenz = maxz - minz

    # Exact dyno-apex.jpg studio materials (NO floating rings, NO extra plates!)
    mat_upper = make_mat("DYNO_Microfiber_Upper", (0.20, 0.20, 0.22), roughness=0.90, metallic=0.01)
    mat_rubber = make_mat("DYNO_Outsole_Rubber", (0.045, 0.045, 0.052), roughness=0.56, metallic=0.04, coat=0.12)
    mat_toepatch = make_mat("DYNO_ToePatch_Rubber", (0.075, 0.075, 0.085), roughness=0.72, metallic=0.03)
    mat_heel = make_mat("DYNO_HeelCup", (0.05, 0.05, 0.058), roughness=0.58, metallic=0.04, coat=0.10)

    src_mesh = shoe.data

    def extract_layer(name, predicate, mat):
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
        o.data.materials.append(mat)

        # Generate clean UV coordinates so PBR bump/roughness maps render crisply!
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.02)
        bpy.ops.object.mode_set(mode="OBJECT")
        return o

    z_sole = minz + lenz * 0.24
    x_toe = maxx - lenx * 0.26
    x_heel = minx + lenx * 0.24

    extract_layer("outsole", lambda c: c.z <= z_sole, mat_rubber)
    extract_layer("toepatch", lambda c: c.z > z_sole and c.x >= x_toe, mat_toepatch)
    extract_layer("heel", lambda c: c.z > z_sole and c.x <= x_heel, mat_heel)
    extract_layer("upper", lambda c: c.z > z_sole and x_heel < c.x < x_toe, mat_upper)

    bpy.data.objects.remove(shoe, do_unlink=True)

    bpy.ops.export_scene.gltf(
        filepath=OUT_PATH,
        export_format="GLB",
        use_selection=False,
        export_apply=True,
        export_materials="EXPORT",
        export_draco_mesh_compression_enable=False,
    )
    print("Clean dyno-shoe.glb (ZERO extra rings/plates, Smart UVs) exported!")


if __name__ == "__main__":
    main()
