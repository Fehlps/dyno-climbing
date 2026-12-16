import bpy
import bmesh
import math
import os
import random
from mathutils import Vector, Euler

SRC_GLB = r'Site de escalada\assets_src\climbing_shoe.glb'
OUT_GLB = r'Site de escalada\public\models\dyno-shoe.glb'
RENDER_DIR = r'C:\Users\Felipe\.gemini\antigravity\brain\61b51178-1407-4f35-bc41-73d9b5557f91\scratch\shoe_iter'
os.makedirs(RENDER_DIR, exist_ok=True)


def make_pbr_material(name, base_color, roughness=0.6, metallic=0.0, sheen=0.0, coat=0.0, bump_strength=0.15, bump_scale=45.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (*base_color, 1.0)
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Metallic'].default_value = metallic
    if 'Sheen Weight' in bsdf.inputs:
        bsdf.inputs['Sheen Weight'].default_value = sheen
    if 'Coat Weight' in bsdf.inputs:
        bsdf.inputs['Coat Weight'].default_value = coat

    # Procedural fine micro-bump for Blender preview renders (Three.js will also attach high-res tiled normal/roughness maps by material name)
    if bump_strength > 0:
        tex_coord = nt.nodes.new('ShaderNodeTexCoord')
        noise = nt.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = bump_scale
        noise.inputs['Detail'].default_value = 8.0
        noise.inputs['Roughness'].default_value = 0.65
        bump = nt.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = bump_strength
        bump.inputs['Distance'].default_value = 0.002
        nt.links.new(tex_coord.outputs['Object'], noise.inputs['Vector'])
        nt.links.new(noise.outputs['Fac'], bump.inputs['Height'])
        nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=SRC_GLB)

    obj = None
    for o in bpy.data.objects:
        if o.type == 'MESH':
            obj = o
            break
    assert obj is not None, "No mesh found"

    # 1. Orient shoe horizontally: toe toward +X, heel toward -X, sole toward -Z, top toward +Z
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    # In raw clay inspect: toe was at +X, -Z; heel at -X, +Z. Rotate around Y by -38 deg to level the sole!
    obj.rotation_euler = Euler((0.0, math.radians(-38.0), 0.0), 'XYZ')
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    # Center bounding box at origin and normalize length to ~2.4 units
    verts = [v.co for v in obj.data.vertices]
    min_x = min(v.x for v in verts); max_x = max(v.x for v in verts)
    min_y = min(v.y for v in verts); max_y = max(v.y for v in verts)
    min_z = min(v.z for v in verts); max_z = max(v.z for v in verts)
    cx = (min_x + max_x) * 0.5
    cy = (min_y + max_y) * 0.5
    cz = (min_z + max_z) * 0.5
    length = max_x - min_x
    scale_f = 2.4 / length

    for v in obj.data.vertices:
        v.co.x = (v.co.x - cx) * scale_f
        v.co.y = (v.co.y - cy) * scale_f
        v.co.z = (v.co.z - cz) * scale_f
    obj.data.update()

    # Check which side is toe vs heel by checking Z thickness / width
    verts = [v.co for v in obj.data.vertices]
    min_x = min(v.x for v in verts); max_x = max(v.x for v in verts)
    min_y = min(v.y for v in verts); max_y = max(v.y for v in verts)
    min_z = min(v.z for v in verts); max_z = max(v.z for v in verts)
    print(f"NORMALIZED BOUNDS X:[{min_x:.3f}, {max_x:.3f}] Y:[{min_y:.3f}, {max_y:.3f}] Z:[{min_z:.3f}, {max_z:.3f}]")

    # 2. Decimate gently from 1,000,000 polys -> ~200,000 polys (ultra-high-poly, silky smooth, fast WebGL load with Draco)
    dec = obj.modifiers.new(name='UltraHighPoly', type='DECIMATE')
    dec.ratio = 0.20
    bpy.ops.object.modifier_apply(modifier=dec.name)
    print(f"AFTER DECIMATE: verts={len(obj.data.vertices)}, polys={len(obj.data.polygons)}")

    # 3. Smooth out embossed third-party logos on velcro strap & diagonal heel bands using Vertex Group + Smooth modifier
    vg_logo = obj.vertex_groups.new(name='LogoSmooth')
    logo_indices = []
    for v in obj.data.vertices:
        x, y, z = v.co.x, v.co.y, v.co.z
        # Velcro strap outer faces (top-mid area)
        in_strap_logo = (-0.18 < x < 0.42) and (0.14 < z < 0.52) and (abs(y) > 0.24)
        # Diagonal heel tension band logo on both sides
        in_heel_logo = (-0.98 < x < -0.22) and (-0.25 < z < 0.42) and (abs(y) > 0.26)
        if in_strap_logo or in_heel_logo:
            logo_indices.append(v.index)
    vg_logo.add(logo_indices, 1.0, 'REPLACE')

    sm = obj.modifiers.new(name='EraseLogos', type='SMOOTH')
    sm.vertex_group = 'LogoSmooth'
    sm.factor = 0.5
    sm.iterations = 45
    bpy.ops.object.modifier_apply(modifier=sm.name)

    # Enable smooth shading everywhere
    obj.data.polygons.foreach_set('use_smooth', [True] * len(obj.data.polygons))
    obj.data.update()

    # 4. Create the 6 signature DYNO APEX studio PBR materials
    mat_rubber = make_pbr_material('DYNO_Rubber_Black', (0.018, 0.019, 0.022), roughness=0.52, sheen=0.0, coat=0.08, bump_strength=0.14, bump_scale=180.0)
    mat_suede = make_pbr_material('DYNO_Microsuede_Grey', (0.28, 0.295, 0.32), roughness=0.86, sheen=0.55, coat=0.0, bump_strength=0.22, bump_scale=320.0)
    mat_mesh = make_pbr_material('DYNO_Mesh_Dark', (0.045, 0.048, 0.055), roughness=0.80, sheen=0.2, coat=0.0, bump_strength=0.25, bump_scale=240.0)
    mat_velcro = make_pbr_material('DYNO_Velcro_Black', (0.022, 0.023, 0.026), roughness=0.76, sheen=0.15, coat=0.0, bump_strength=0.28, bump_scale=260.0)
    mat_amber = make_pbr_material('DYNO_Amber_Accent', (0.97, 0.54, 0.06), roughness=0.38, sheen=0.1, coat=0.15, bump_strength=0.06, bump_scale=160.0)
    mat_lining = make_pbr_material('DYNO_Inner_Lining', (0.07, 0.075, 0.085), roughness=0.90, sheen=0.3, coat=0.0, bump_strength=0.12, bump_scale=220.0)

    obj.data.materials.clear()
    for m in [mat_rubber, mat_suede, mat_mesh, mat_velcro, mat_amber, mat_lining]:
        obj.data.materials.append(m)

    # 5. Assign faces to the 6 materials matching apex-1..4.jpg
    # Material indices: 0=Rubber, 1=Suede, 2=Mesh, 3=Velcro, 4=Amber, 5=Lining
    for p in obj.data.polygons:
        c = p.center
        n = p.normal
        x, y, z = c.x, c.y, c.z

        # Default: cool-grey microsuede upper
        mat_idx = 1

        # Inside cavity of the shoe (normals pointing inward or deep inside ankle opening)
        if (-0.65 < x < 0.20) and (abs(y) < 0.26) and (z > 0.05) and (n.z < 0.35 or abs(y) < 0.16):
            mat_idx = 5

        # Dual heel pull-tabs at very top-rear (high Z, rear X)
        if x < -0.58 and z > 0.44:
            # Amber center stripe on pull-tabs!
            if abs(y) < 0.09 or (0.14 < abs(y) < 0.21):
                mat_idx = 4
            else:
                mat_idx = 3

        # Outsole + lower rubber rand (curved upward at toe and heel)
        rand_height = -0.14 + 0.18 * max(0.0, (x - 0.35) / 0.85) ** 1.4 + 0.24 * max(0.0, (-0.35 - x) / 0.85) ** 1.3
        if z < rand_height:
            mat_idx = 0

        # Extended matte-black rubber Toe-Hook Patch over the top of the toes
        if x > 0.56 and z < 0.14 - 0.18 * (x - 0.56):
            mat_idx = 0
        if x > 0.72:
            mat_idx = 0

        # Sculpted Heel Cup & Diagonal Tension Band wrapping from arch up to heel collar
        diag_line = -0.22 + (-0.30 - x) * 0.72
        if x < -0.68 and z < 0.42:
            mat_idx = 0
        if (-0.82 < x < -0.15) and (diag_line - 0.14 < z < diag_line + 0.14) and abs(y) > 0.22:
            mat_idx = 0

        # Velcro Strap across the instep (black woven nylon + crisp amber racing stripe & tip!)
        strap_band = (0.04 < x < 0.44) and (z > 0.14) and (z < 0.48)
        if strap_band and (abs(y) > 0.18 or z > 0.28):
            mat_idx = 3
            # Crisp Amber stripe running along the middle of the strap + amber tip!
            if (0.18 < x < 0.31) and (0.25 < z < 0.33) and (abs(y) > 0.26):
                mat_idx = 4
            if (0.05 < x < 0.15) and (0.18 < z < 0.27) and (y < -0.25):
                mat_idx = 4

        # Dark technical mesh tongue center strip
        if (0.12 < x < 0.62) and (abs(y) < 0.14) and (z > 0.08) and not strap_band:
            mat_idx = 2

        p.material_index = mat_idx

    # 6. Render 4 studio dark-background inspection shots (matching apex-1..4.jpg)
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = 900
    scene.render.resolution_y = 675
    scene.world = bpy.data.worlds.new('StudioWorld')
    scene.world.use_nodes = True
    scene.world.node_tree.nodes['Background'].inputs[0].default_value = (0.025, 0.026, 0.030, 1.0)

    # Studio 3-point lighting
    def add_area(name, loc, target, energy, size, color=(1, 1, 1)):
        ld = bpy.data.lights.new(name, 'AREA')
        ld.energy = energy
        ld.size = size
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        scene.collection.objects.link(lo)

    add_area('Key', (2.2, -3.0, 2.8), (0, 0, 0), 220, 3.0, (1.0, 0.99, 0.97))
    add_area('Fill', (-2.8, -2.2, 1.6), (0, 0, 0), 95, 3.5, (0.88, 0.93, 1.0))
    add_area('Rim', (-1.8, 3.2, 2.4), (0, 0, 0), 160, 2.2, (1.0, 0.88, 0.65))
    add_area('TopSoft', (0.2, 0.0, 3.8), (0, 0, 0), 110, 4.0, (1.0, 1.0, 1.0))

    cam_d = bpy.data.cameras.new('Cam')
    cam_d.lens = 65
    cam = bpy.data.objects.new('Cam', cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam

    views = [
        ('iter1_side_outer', (0.15, -3.5, 0.35)),
        ('iter1_side_inner', (0.15, 3.5, 0.35)),
        ('iter1_front_3q', (2.7, -2.5, 1.05)),
        ('iter1_rear_3q', (-2.6, -2.4, 1.0)),
    ]
    for name, loc in views:
        cam.location = loc
        cam.rotation_euler = (Vector((0, 0, 0.05)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.join(RENDER_DIR, f'{name}.png')
        bpy.ops.render.render(write_still=True)

    print("ITERATION 1 RENDERS COMPLETE")


if __name__ == '__main__':
    main()
