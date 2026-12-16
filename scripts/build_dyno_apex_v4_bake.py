import bpy
import math
import os
from mathutils import Vector, Matrix

SRC_GLB = r'Site de escalada\assets_src\climbing_shoe.glb'
OUT_GLB = r'Site de escalada\public\models\dyno-shoe.glb'
OUT_DIR = r'C:\Users\Felipe\.gemini\antigravity\brain\61b51178-1407-4f35-bc41-73d9b5557f91\scratch\shoe_iter'
os.makedirs(OUT_DIR, exist_ok=True)


def build_pbr_shader():
    """Iteration 4: Studio-grade DYNO APEX PBR shader with clean inner lining, angled velcro pad, refined amber accents & AO crevices."""
    mat = bpy.data.materials.new('DYNO_APEX_PROC')
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sep.inputs['Vector'])
    X, Y, Z = sep.outputs['X'], sep.outputs['Y'], sep.outputs['Z']

    geom = nt.nodes.new('ShaderNodeNewGeometry')
    n_sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(geom.outputs['Normal'], n_sep.inputs['Vector'])
    NY = n_sep.outputs['Y']

    def math_op(op, a, b=None, clamp=False):
        n = nt.nodes.new('ShaderNodeMath')
        n.operation = op
        n.use_clamp = clamp
        if isinstance(a, (int, float)):
            n.inputs[0].default_value = a
        else:
            nt.links.new(a, n.inputs[0])
        if b is not None:
            if isinstance(b, (int, float)):
                n.inputs[1].default_value = b
            else:
                nt.links.new(b, n.inputs[1])
        return n.outputs['Value']

    def smoothstep(val, edge0, edge1):
        mr = nt.nodes.new('ShaderNodeMapRange')
        mr.interpolation_type = 'SMOOTHSTEP'
        mr.clamp = True
        mr.inputs['From Min'].default_value = edge0
        mr.inputs['From Max'].default_value = edge1
        mr.inputs['To Min'].default_value = 0.0
        mr.inputs['To Max'].default_value = 1.0
        nt.links.new(val, mr.inputs['Value'])
        return mr.outputs['Result']

    def band(val, lo, hi, feather=0.010):
        a = smoothstep(val, lo - feather, lo + feather)
        b = math_op('SUBTRACT', 1.0, smoothstep(val, hi - feather, hi + feather), clamp=True)
        return math_op('MULTIPLY', a, b, clamp=True)

    def mix_rgba(fac, col_a, col_b):
        m = nt.nodes.new('ShaderNodeMix')
        m.data_type = 'RGBA'
        m.clamp_factor = True
        nt.links.new(fac, m.inputs['Factor'])
        if isinstance(col_a, tuple):
            m.inputs['A'].default_value = col_a
        else:
            nt.links.new(col_a, m.inputs['A'])
        if isinstance(col_b, tuple):
            m.inputs['B'].default_value = col_b
        else:
            nt.links.new(col_b, m.inputs['B'])
        return m.outputs['Result']

    def mix_val(fac, va, vb):
        m = nt.nodes.new('ShaderNodeMix')
        m.data_type = 'FLOAT'
        m.clamp_factor = True
        nt.links.new(fac, m.inputs['Factor'])
        if isinstance(va, (int, float)):
            m.inputs['A'].default_value = va
        else:
            nt.links.new(va, m.inputs['A'])
        if isinstance(vb, (int, float)):
            m.inputs['B'].default_value = vb
        else:
            nt.links.new(vb, m.inputs['B'])
        return m.outputs['Result']

    absY = math_op('ABSOLUTE', Y)
    # Outward-facing surface detector: Y * NY > 0 means normal points AWAY from centerline (exterior of shoe!)
    outward_dot = math_op('MULTIPLY', Y, NY)
    is_exterior_side = smoothstep(outward_dot, -0.02, 0.04)

    # Ambient Occlusion node for realistic dark studio crevice shading!
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion')
    ao.samples = 16
    ao.inputs['Distance'].default_value = 0.22
    ao_fac = smoothstep(ao.outputs['AO'], 0.15, 0.95)

    # ------------------------------------------------------------------
    # HIGH-FREQUENCY TACTILE MICRO-TEXTURES
    # ------------------------------------------------------------------
    noise_suede_hi = nt.nodes.new('ShaderNodeTexNoise')
    noise_suede_hi.inputs['Scale'].default_value = 520.0
    noise_suede_hi.inputs['Detail'].default_value = 12.0
    noise_suede_hi.inputs['Roughness'].default_value = 0.78
    nt.links.new(tc.outputs['Object'], noise_suede_hi.inputs['Vector'])

    noise_suede_mid = nt.nodes.new('ShaderNodeTexNoise')
    noise_suede_mid.inputs['Scale'].default_value = 95.0
    noise_suede_mid.inputs['Detail'].default_value = 6.0
    nt.links.new(tc.outputs['Object'], noise_suede_mid.inputs['Vector'])

    noise_rubber = nt.nodes.new('ShaderNodeTexNoise')
    noise_rubber.inputs['Scale'].default_value = 420.0
    noise_rubber.inputs['Detail'].default_value = 8.0
    nt.links.new(tc.outputs['Object'], noise_rubber.inputs['Vector'])

    wave_nylon = nt.nodes.new('ShaderNodeTexWave')
    wave_nylon.wave_type = 'BANDS'
    wave_nylon.bands_direction = 'DIAGONAL'
    wave_nylon.inputs['Scale'].default_value = 120.0
    wave_nylon.inputs['Detail'].default_value = 2.0
    nt.links.new(tc.outputs['Object'], wave_nylon.inputs['Vector'])

    # Suede albedo: tactile cool-grey microsuede (#8F949C) with dual-frequency nap variation
    suede_col = mix_rgba(noise_suede_hi.outputs['Fac'], (0.19, 0.20, 0.225, 1.0), (0.33, 0.345, 0.375, 1.0))
    suede_col = mix_rgba(math_op('MULTIPLY', noise_suede_mid.outputs['Fac'], 0.32), suede_col, (0.24, 0.25, 0.28, 1.0))

    # Matte black vulcanized rubber (#16171A)
    rubber_col = mix_rgba(noise_rubber.outputs['Fac'], (0.010, 0.011, 0.013, 1.0), (0.022, 0.024, 0.028, 1.0))

    # Woven ballistic nylon velcro (#191A1E)
    velcro_col = mix_rgba(wave_nylon.outputs['Fac'], (0.013, 0.014, 0.017, 1.0), (0.028, 0.030, 0.036, 1.0))

    # Dark breathable mesh tongue (#22252B)
    mesh_col = mix_rgba(wave_nylon.outputs['Fac'], (0.022, 0.024, 0.030, 1.0), (0.048, 0.052, 0.062, 1.0))

    # Signature DYNO Amber (#FCC44B)
    amber_col = (0.97, 0.54, 0.06, 1.0)

    # Soft dark charcoal inner microfiber lining
    lining_col = (0.035, 0.038, 0.044, 1.0)

    # ------------------------------------------------------------------
    # EXACT ANTI-ALIASED ZONE MASKS
    # ------------------------------------------------------------------
    # 1. Inner shoe cavity (interior normals + inside ankle opening)
    in_cavity_box = math_op('MULTIPLY',
                            band(X, -0.82, 0.14, 0.025),
                            math_op('MULTIPLY',
                                    math_op('SUBTRACT', 1.0, smoothstep(absY, 0.24, 0.29)),
                                    band(Z, -0.10, 0.45, 0.025)), clamp=True)
    is_interior = math_op('SUBTRACT', 1.0, is_exterior_side, clamp=True)
    mask_inner = math_op('MULTIPLY', in_cavity_box, math_op('MAXIMUM', is_interior, math_op('SUBTRACT', 1.0, smoothstep(absY, 0.14, 0.18))), clamp=True)

    # 2. Outsole & Lower Rubber Rand
    toe_rise = math_op('MULTIPLY', smoothstep(X, 0.42, 1.05), 0.24)
    heel_rise = math_op('MULTIPLY', math_op('SUBTRACT', 1.0, smoothstep(X, -0.95, -0.35)), 0.22)
    rand_z = math_op('ADD', -0.11, math_op('ADD', toe_rise, heel_rise))
    mask_rand = math_op('SUBTRACT', 1.0, smoothstep(math_op('SUBTRACT', Z, rand_z), -0.014, 0.014), clamp=True)

    # 3. Extended Toe-Hook Rubber Patch
    mask_toe_cap = smoothstep(X, 0.74, 0.78)
    mask_toe_patch = math_op('MULTIPLY', smoothstep(X, 0.46, 0.50), math_op('SUBTRACT', 1.0, smoothstep(absY, 0.20, 0.24)), clamp=True)
    mask_rubber = math_op('MAXIMUM', mask_rand, math_op('MAXIMUM', mask_toe_cap, mask_toe_patch), clamp=True)

    # 4. Sculpted Heel Cup & Diagonal Heel Tension Band
    mask_heel_cup = math_op('MULTIPLY', math_op('SUBTRACT', 1.0, smoothstep(X, -0.86, -0.80)),
                            math_op('SUBTRACT', 1.0, smoothstep(Z, 0.08, 0.14)), clamp=True)
    z_heel_band = math_op('ADD', -0.20, math_op('MULTIPLY', math_op('SUBTRACT', -0.28, X), 0.34))
    mask_heel_band = math_op('MULTIPLY',
                             band(math_op('SUBTRACT', Z, z_heel_band), -0.095, 0.095, 0.012),
                             band(X, -1.12, -0.28, 0.02), clamp=True)
    mask_rubber = math_op('MAXIMUM', mask_rubber, math_op('MAXIMUM', mask_heel_cup, mask_heel_band), clamp=True)

    # 5. Dark Breathable Mesh Tongue (exterior center-top strip in front of strap)
    mask_tongue = math_op('MULTIPLY',
                          band(X, 0.04, 0.48, 0.015),
                          math_op('MULTIPLY',
                                  math_op('SUBTRACT', 1.0, smoothstep(absY, 0.14, 0.17)),
                                  smoothstep(Z, 0.12, 0.16)), clamp=True)

    # 6. Velcro Strap (41 deg rotated coordinates, STRICTLY exterior!)
    dx_s = math_op('SUBTRACT', X, -0.05)
    dz_s = math_op('SUBTRACT', Z, 0.39)
    u_strap = math_op('ADD', math_op('MULTIPLY', dx_s, 0.7547), math_op('MULTIPLY', dz_s, 0.6561))
    v_strap = math_op('ADD', math_op('MULTIPLY', dx_s, -0.6561), math_op('MULTIPLY', dz_s, 0.7547))

    strap_exterior = math_op('MAXIMUM', is_exterior_side, smoothstep(Z, 0.42, 0.47), clamp=True)
    mask_strap = math_op('MULTIPLY',
                         band(u_strap, -0.34, 0.36, 0.010),
                         math_op('MULTIPLY',
                                 band(v_strap, -0.105, 0.105, 0.008),
                                 math_op('MULTIPLY', smoothstep(Z, 0.17, 0.20), strap_exterior)), clamp=True)

    # Sleek Amber Racing Stripe (clean straight accent, separate from tip tab!)
    mask_strap_amber_stripe = math_op('MULTIPLY',
                                      band(u_strap, -0.18, 0.26, 0.006),
                                      math_op('MULTIPLY',
                                              band(v_strap, -0.016, 0.018, 0.004),
                                              math_op('MULTIPLY', smoothstep(Z, 0.24, 0.26), strap_exterior)), clamp=True)

    # Separate sleek Amber Rubber Pull-Tab Tip at lower edge of strap (matching apex-1.jpg & apex-2.jpg!)
    mask_strap_amber_tip = math_op('MULTIPLY',
                                   band(u_strap, -0.34, -0.23, 0.006),
                                   math_op('MULTIPLY',
                                           band(v_strap, -0.095, -0.032, 0.005),
                                           math_op('MULTIPLY', smoothstep(Z, 0.17, 0.19), strap_exterior)), clamp=True)

    # Angled Fuzzy Black Velcro Base Pad (aligned with strap direction u_strap/v_strap, exterior only!)
    mask_velcro_pad = math_op('MULTIPLY',
                              band(u_strap, -0.52, -0.16, 0.012),
                              math_op('MULTIPLY',
                                      band(v_strap, -0.10, 0.09, 0.010),
                                      math_op('MULTIPLY', smoothstep(absY, 0.22, 0.26), is_exterior_side)), clamp=True)

    # 7. Dual Heel Pull-Tabs & Front Tongue Pull-Tab
    mask_rear_tab = math_op('MULTIPLY', math_op('SUBTRACT', 1.0, smoothstep(X, -0.86, -0.80)),
                            smoothstep(Z, 0.13, 0.17), clamp=True)
    mask_front_tab = math_op('MULTIPLY', band(X, -0.26, 0.02, 0.015),
                             smoothstep(Z, 0.55, 0.58), clamp=True)
    mask_tabs_black = math_op('MAXIMUM', mask_rear_tab, mask_front_tab, clamp=True)
    mask_tab_amber = math_op('MULTIPLY', mask_tabs_black, band(absY, 0.00, 0.072, 0.007), clamp=True)

    # 8. Precision Amber Top-Stitching on Microsuede Side Panels (exterior only!)
    stitch_v1 = math_op('ADD', Z, math_op('MULTIPLY', X, -0.45))
    stitch_line1 = math_op('MULTIPLY',
                           band(stitch_v1, -0.052, -0.042, 0.003),
                           math_op('MULTIPLY', band(X, 0.04, 0.45, 0.01),
                                   math_op('MULTIPLY', smoothstep(absY, 0.22, 0.25), is_exterior_side)), clamp=True)
    dash_wave = nt.nodes.new('ShaderNodeTexWave')
    dash_wave.wave_type = 'BANDS'
    dash_wave.bands_direction = 'X'
    dash_wave.inputs['Scale'].default_value = 42.0
    nt.links.new(tc.outputs['Object'], dash_wave.inputs['Vector'])
    dash_mask = smoothstep(dash_wave.outputs['Fac'], 0.45, 0.55)
    mask_stitch_amber = math_op('MULTIPLY', stitch_line1, dash_mask, clamp=True)

    mask_amber = math_op('MAXIMUM', mask_strap_amber_stripe,
                         math_op('MAXIMUM', mask_strap_amber_tip,
                                 math_op('MAXIMUM', mask_tab_amber, mask_stitch_amber)), clamp=True)

    # ------------------------------------------------------------------
    # COMPOSITE BASE COLOR, ROUGHNESS & MICRO-BUMP
    # ------------------------------------------------------------------
    col = suede_col
    rough = mix_val(noise_suede_hi.outputs['Fac'], 0.85, 0.94)
    bump_h = math_op('MULTIPLY', noise_suede_hi.outputs['Fac'], 0.72)

    col = mix_rgba(mask_tongue, col, mesh_col)
    rough = mix_val(mask_tongue, rough, 0.82)
    bump_h = mix_val(mask_tongue, bump_h, math_op('MULTIPLY', wave_nylon.outputs['Fac'], 0.70))

    col = mix_rgba(mask_velcro_pad, col, (0.011, 0.012, 0.014, 1.0))
    rough = mix_val(mask_velcro_pad, rough, 0.95)
    bump_h = mix_val(mask_velcro_pad, bump_h, math_op('MULTIPLY', noise_suede_hi.outputs['Fac'], 0.85))

    col = mix_rgba(mask_rubber, col, rubber_col)
    rough = mix_val(mask_rubber, rough, mix_val(noise_rubber.outputs['Fac'], 0.46, 0.58))
    bump_h = mix_val(mask_rubber, bump_h, math_op('MULTIPLY', noise_rubber.outputs['Fac'], 0.28))

    mask_nylon = math_op('MAXIMUM', mask_strap, mask_tabs_black, clamp=True)
    col = mix_rgba(mask_nylon, col, velcro_col)
    rough = mix_val(mask_nylon, rough, 0.76)
    bump_h = mix_val(mask_nylon, bump_h, math_op('MULTIPLY', wave_nylon.outputs['Fac'], 0.62))

    col = mix_rgba(mask_amber, col, amber_col)
    rough = mix_val(mask_amber, rough, 0.34)
    bump_h = mix_val(mask_amber, bump_h, 0.06)

    # Apply inner lining LAST so nothing ever bleeds into the shoe interior!
    col = mix_rgba(mask_inner, col, lining_col)
    rough = mix_val(mask_inner, rough, 0.93)
    bump_h = mix_val(mask_inner, bump_h, 0.25)

    # Subtle Ambient Occlusion crevice darkening for instant studio-photo depth
    ao_dark = mix_rgba(ao_fac, (0.005, 0.005, 0.006, 1.0), col)
    col = mix_rgba(0.45 if False else math_op('ADD', 0.42, 0.0), col, ao_dark)

    nt.links.new(col, bsdf.inputs['Base Color'])
    nt.links.new(rough, bsdf.inputs['Roughness'])
    bsdf.inputs['Metallic'].default_value = 0.03

    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.34
    bump.inputs['Distance'].default_value = 0.0028
    nt.links.new(bump_h, bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])

    return mat


def bake_texture(obj, mat, img_name, size, bake_type, colorspace='sRGB'):
    img = bpy.data.images.new(img_name, width=size, height=size, alpha=False)
    img.colorspace_settings.name = colorspace
    nt = mat.node_tree
    tex_node = nt.nodes.new('ShaderNodeTexImage')
    tex_node.image = img
    nt.nodes.active = tex_node
    bpy.ops.object.bake(type=bake_type, pass_filter={'COLOR'} if bake_type == 'DIFFUSE' else set(), margin=8)
    nt.nodes.remove(tex_node)
    return img


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=SRC_GLB)
    obj = [o for o in bpy.data.objects if o.type == 'MESH'][0]

    # 1. Level & normalize
    world_mat = obj.matrix_world.copy()
    obj.parent = None
    obj.matrix_world = Matrix.Identity(4)
    rot_y = Matrix.Rotation(math.radians(-42.0), 4, 'Y')
    full_mat = rot_y @ world_mat
    for v in obj.data.vertices:
        v.co = full_mat @ v.co

    verts = [v.co for v in obj.data.vertices]
    min_x = min(v.x for v in verts); max_x = max(v.x for v in verts)
    min_y = min(v.y for v in verts); max_y = max(v.y for v in verts)
    min_z = min(v.z for v in verts); max_z = max(v.z for v in verts)
    cx, cy, cz = (min_x + max_x) / 2, (min_y + max_y) / 2, (min_z + max_z) / 2
    sf = 2.4 / (max_x - min_x)
    for v in obj.data.vertices:
        v.co.x = (v.co.x - cx) * sf
        v.co.y = (v.co.y - cy) * sf
        v.co.z = (v.co.z - cz) * sf
    obj.data.update()

    # 2. High-poly decimate: 1,000,000 -> ~160,000 polys (silky smooth + fast Smart UV + fast WebGL)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    dec = obj.modifiers.new('HighPoly', 'DECIMATE')
    dec.ratio = 0.16
    bpy.ops.object.modifier_apply(modifier=dec.name)
    print(f"HIGH-POLY MESH: verts={len(obj.data.vertices)}, polys={len(obj.data.polygons)}")

    # 3. Erase ALL embossed logos completely flat (strap + expanded diagonal heel bands)
    vg = obj.vertex_groups.new(name='EraseLogos')
    logo_verts = []
    for v in obj.data.vertices:
        x, y, z = v.co.x, v.co.y, v.co.z
        dx, dz = x - (-0.05), z - 0.39
        u = dx * 0.7547 + dz * 0.6561
        v_s = -dx * 0.6561 + dz * 0.7547
        in_strap_face = (-0.28 < u < 0.30) and (-0.078 < v_s < 0.078) and (z > 0.20) and (abs(y) > 0.16)
        z_hb = -0.20 + (-0.28 - x) * 0.34
        in_heel_logo = (-1.04 < x < -0.30) and (z_hb - 0.085 < z < z_hb + 0.085) and (abs(y) > 0.20)
        if in_strap_face or in_heel_logo:
            logo_verts.append(v.index)

    vg.add(logo_verts, 1.0, 'REPLACE')
    sm = obj.modifiers.new('SmoothLogos', 'SMOOTH')
    sm.vertex_group = 'EraseLogos'
    sm.factor = 0.68
    sm.iterations = 140
    bpy.ops.object.modifier_apply(modifier=sm.name)

    obj.data.polygons.foreach_set('use_smooth', [True] * len(obj.data.polygons))
    obj.data.update()

    # 4. Smart UV Project for 4K PBR texture baking
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.008)
    bpy.ops.object.mode_set(mode='OBJECT')
    print("SMART UV PROJECT DONE")

    # 5. Attach procedural shader & configure Cycles CPU fast PBR bake
    proc_mat = build_pbr_shader()
    obj.data.materials.clear()
    obj.data.materials.append(proc_mat)

    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 8
    scene.cycles.use_denoising = False

    print("BAKING 4K BASECOLOR...")
    img_col = bake_texture(obj, proc_mat, 'DYNO_APEX_BaseColor_4K', 4096, 'DIFFUSE', 'sRGB')
    img_col.pack()

    scene.cycles.samples = 1
    print("BAKING 2K ROUGHNESS...")
    img_rough = bake_texture(obj, proc_mat, 'DYNO_APEX_Roughness_2K', 2048, 'ROUGHNESS', 'Non-Color')
    img_rough.pack()

    print("BAKING 2K NORMAL...")
    img_norm = bake_texture(obj, proc_mat, 'DYNO_APEX_Normal_2K', 2048, 'NORMAL', 'Non-Color')
    img_norm.pack()

    # 6. Build final clean glTF-exportable PBR material using the baked 4K/2K textures!
    final_mat = bpy.data.materials.new('DYNO_APEX_BAKED_4K')
    final_mat.use_nodes = True
    fnt = final_mat.node_tree
    fnt.nodes.clear()
    fout = fnt.nodes.new('ShaderNodeOutputMaterial')
    fbsdf = fnt.nodes.new('ShaderNodeBsdfPrincipled')
    fnt.links.new(fbsdf.outputs['BSDF'], fout.inputs['Surface'])

    t_col = fnt.nodes.new('ShaderNodeTexImage'); t_col.image = img_col
    t_rough = fnt.nodes.new('ShaderNodeTexImage'); t_rough.image = img_rough
    t_norm = fnt.nodes.new('ShaderNodeTexImage'); t_norm.image = img_norm
    norm_map = fnt.nodes.new('ShaderNodeNormalMap'); norm_map.inputs['Strength'].default_value = 1.0

    fnt.links.new(t_col.outputs['Color'], fbsdf.inputs['Base Color'])
    fnt.links.new(t_rough.outputs['Color'], fbsdf.inputs['Roughness'])
    fnt.links.new(t_norm.outputs['Color'], norm_map.inputs['Color'])
    fnt.links.new(norm_map.outputs['Normal'], fbsdf.inputs['Normal'])
    fbsdf.inputs['Metallic'].default_value = 0.03

    obj.data.materials.clear()
    obj.data.materials.append(final_mat)

    # 7. Export Draco-compressed ultra-high-poly GLB with 4K WebP BaseColor + 2K Roughness + 2K Normal!
    bpy.ops.export_scene.gltf(
        filepath=OUT_GLB,
        export_format='GLB',
        export_image_format='WEBP',
        export_image_quality=92,
        export_draco_mesh_compression_enable=True,
        export_draco_mesh_compression_level=6,
        export_normals=True,
        export_tangents=True,
        export_materials='EXPORT',
    )
    print(f"EXPORTED DRACO 4K GLB: {OUT_GLB} ({os.path.getsize(OUT_GLB)} bytes)")

    # 8. Render 4 studio verification shots OF THE FINAL BAKED MATERIAL!
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = 1000
    scene.render.resolution_y = 750
    scene.world = bpy.data.worlds.new('StudioWorld')
    scene.world.use_nodes = True
    scene.world.node_tree.nodes['Background'].inputs[0].default_value = (0.018, 0.019, 0.022, 1.0)

    def add_area(name, loc, target, energy, size, color=(1, 1, 1)):
        ld = bpy.data.lights.new(name, 'AREA')
        ld.energy = energy; ld.size = size; ld.color = color
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        scene.collection.objects.link(lo)

    add_area('Key', (2.0, -3.5, 3.0), (0, 0, 0), 260, 3.2, (1.0, 0.99, 0.96))
    add_area('Fill', (-3.2, -2.5, 1.8), (0, 0, 0), 110, 3.8, (0.86, 0.92, 1.0))
    add_area('Rim', (-1.5, 3.6, 2.6), (0, 0, 0), 210, 2.5, (1.0, 0.86, 0.60))
    add_area('TopSoft', (0.2, 0.0, 4.2), (0, 0, 0), 130, 4.2, (1.0, 1.0, 1.0))

    cam_d = bpy.data.cameras.new('Cam'); cam_d.lens = 60
    cam = bpy.data.objects.new('Cam', cam_d)
    scene.collection.objects.link(cam); scene.camera = cam

    for name, loc in [
        ('iter4_outer', (0.05, -4.1, 0.25)),
        ('iter4_front3q', (3.1, -2.9, 1.0)),
        ('iter4_rear3q', (-2.9, -2.8, 0.95)),
    ]:
        cam.location = loc
        cam.rotation_euler = (Vector((0, 0, 0.0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.join(OUT_DIR, f'{name}.png')
        bpy.ops.render.render(write_still=True)

    print("ITERATION 4 BAKE + EXPORT + RENDERS COMPLETE!")


if __name__ == '__main__':
    main()
