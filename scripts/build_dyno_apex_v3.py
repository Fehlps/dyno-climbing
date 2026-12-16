import bpy
import math
import os
from mathutils import Vector, Matrix

SRC_GLB = r'Site de escalada\assets_src\climbing_shoe.glb'
OUT_GLB = r'Site de escalada\public\models\dyno-shoe.glb'
OUT_DIR = r'C:\Users\Felipe\.gemini\antigravity\brain\61b51178-1407-4f35-bc41-73d9b5557f91\scratch\shoe_iter'
os.makedirs(OUT_DIR, exist_ok=True)


def build_pbr_shader():
    """Creates an ultra-realistic procedural PBR shader matching DYNO APEX studio photos (apex-1..4.jpg)."""
    mat = bpy.data.materials.new('DYNO_APEX_4K_PBR')
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sep.inputs['Vector'])
    X = sep.outputs['X']
    Y = sep.outputs['Y']
    Z = sep.outputs['Z']

    # Helper math builders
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

    def band(val, lo, hi, feather=0.012):
        # Smooth boxcar mask: 1 inside [lo, hi], 0 outside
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

    # ------------------------------------------------------------------
    # PROCEDURAL MICRO-TEXTURES (Suede nap, Rubber grain, Woven nylon)
    # ------------------------------------------------------------------
    noise_suede = nt.nodes.new('ShaderNodeTexNoise')
    noise_suede.inputs['Scale'].default_value = 260.0
    noise_suede.inputs['Detail'].default_value = 10.0
    noise_suede.inputs['Roughness'].default_value = 0.72
    nt.links.new(tc.outputs['Object'], noise_suede.inputs['Vector'])

    noise_macro_suede = nt.nodes.new('ShaderNodeTexNoise')
    noise_macro_suede.inputs['Scale'].default_value = 18.0
    noise_macro_suede.inputs['Detail'].default_value = 4.0
    nt.links.new(tc.outputs['Object'], noise_macro_suede.inputs['Vector'])

    noise_rubber = nt.nodes.new('ShaderNodeTexNoise')
    noise_rubber.inputs['Scale'].default_value = 380.0
    noise_rubber.inputs['Detail'].default_value = 8.0
    nt.links.new(tc.outputs['Object'], noise_rubber.inputs['Vector'])

    wave_nylon = nt.nodes.new('ShaderNodeTexWave')
    wave_nylon.wave_type = 'BANDS'
    wave_nylon.bands_direction = 'DIAGONAL'
    wave_nylon.inputs['Scale'].default_value = 95.0
    wave_nylon.inputs['Detail'].default_value = 2.0
    nt.links.new(tc.outputs['Object'], wave_nylon.inputs['Vector'])

    # Suede color: rich cool-grey microsuede (#8E929A in sRGB -> ~0.27 linear) with subtle nap variation
    suede_col = mix_rgba(noise_suede.outputs['Fac'], (0.21, 0.22, 0.245, 1.0), (0.31, 0.325, 0.355, 1.0))
    suede_col = mix_rgba(math_op('MULTIPLY', noise_macro_suede.outputs['Fac'], 0.35), suede_col, (0.25, 0.26, 0.29, 1.0))

    # Matte black vulcanized rubber (#16171A in sRGB -> ~0.014 linear)
    rubber_col = mix_rgba(noise_rubber.outputs['Fac'], (0.011, 0.012, 0.014, 1.0), (0.022, 0.023, 0.027, 1.0))

    # Woven ballistic nylon velcro (#1A1B1F)
    velcro_col = mix_rgba(wave_nylon.outputs['Fac'], (0.014, 0.015, 0.018, 1.0), (0.028, 0.030, 0.035, 1.0))

    # Dark breathable mesh tongue (#23262C)
    mesh_col = mix_rgba(wave_nylon.outputs['Fac'], (0.025, 0.028, 0.034, 1.0), (0.052, 0.056, 0.065, 1.0))

    # Signature DYNO Amber (#FCC44B in sRGB -> ~(0.97, 0.55, 0.07) linear)
    amber_col = (0.97, 0.54, 0.06, 1.0)

    # Inner dark charcoal microfiber lining
    lining_col = (0.045, 0.048, 0.054, 1.0)

    # ------------------------------------------------------------------
    # EXACT ANTI-ALIASED ZONE MASKS (from leveled_outer.png grid!)
    # ------------------------------------------------------------------

    # 1. Outsole & Lower Rubber Rand (smooth curve rising at toe & heel)
    # Heel wrap up to z = -0.02 at x < -0.55; arch dips to z = -0.15; toe rises to z = +0.06 at x > 0.72
    toe_rise = math_op('MULTIPLY', smoothstep(X, 0.42, 1.05), 0.24)
    heel_rise = math_op('MULTIPLY', math_op('SUBTRACT', 1.0, smoothstep(X, -0.95, -0.35)), 0.22)
    rand_z = math_op('ADD', -0.11, math_op('ADD', toe_rise, heel_rise))
    mask_rand = math_op('SUBTRACT', 1.0, smoothstep(math_op('SUBTRACT', Z, rand_z), -0.015, 0.015), clamp=True)

    # 2. Extended Toe-Hook Rubber Patch over the front upper (x > 0.72, plus dorsal toe-hook pad)
    mask_toe_cap = smoothstep(X, 0.74, 0.78)
    mask_toe_patch = math_op('MULTIPLY', smoothstep(X, 0.46, 0.50), math_op('SUBTRACT', 1.0, smoothstep(absY, 0.20, 0.24)), clamp=True)
    # Combine rubber zones (rand + toe cap + toe patch)
    mask_rubber = math_op('MAXIMUM', mask_rand, math_op('MAXIMUM', mask_toe_cap, mask_toe_patch), clamp=True)

    # 3. Sculpted Heel Cup & Diagonal Heel Tension Band
    # Heel cup at back (x < -0.82, z < 0.12)
    mask_heel_cup = math_op('MULTIPLY', math_op('SUBTRACT', 1.0, smoothstep(X, -0.86, -0.80)),
                            math_op('SUBTRACT', 1.0, smoothstep(Z, 0.08, 0.14)), clamp=True)
    # Diagonal tension band running from (-0.28, -0.20) up-back to (-1.12, +0.08)
    # Line equation: z_band = -0.20 + (-0.28 - x) * 0.34
    z_heel_band = math_op('ADD', -0.20, math_op('MULTIPLY', math_op('SUBTRACT', -0.28, X), 0.34))
    mask_heel_band = math_op('MULTIPLY',
                             band(math_op('SUBTRACT', Z, z_heel_band), -0.095, 0.095, 0.012),
                             band(X, -1.12, -0.28, 0.02), clamp=True)
    mask_rubber = math_op('MAXIMUM', mask_rubber, math_op('MAXIMUM', mask_heel_cup, mask_heel_band), clamp=True)

    # 4. Dark Breathable Mesh Tongue (center-top strip in front of strap: x in [0.05, 0.48], |y| < 0.16, z > 0.14)
    mask_tongue = math_op('MULTIPLY',
                          band(X, 0.04, 0.48, 0.015),
                          math_op('MULTIPLY',
                                  math_op('SUBTRACT', 1.0, smoothstep(absY, 0.14, 0.17)),
                                  smoothstep(Z, 0.12, 0.16)), clamp=True)

    # 5. Velcro Strap (angled +41 deg across instep! u = along strap, v = across strap)
    # Center of strap: x0 = -0.05, z0 = 0.39; cos(41°)=0.7547, sin(41°)=0.6561
    dx_s = math_op('SUBTRACT', X, -0.05)
    dz_s = math_op('SUBTRACT', Z, 0.39)
    u_strap = math_op('ADD', math_op('MULTIPLY', dx_s, 0.7547), math_op('MULTIPLY', dz_s, 0.6561))
    v_strap = math_op('ADD', math_op('MULTIPLY', dx_s, -0.6561), math_op('MULTIPLY', dz_s, 0.7547))

    mask_strap = math_op('MULTIPLY',
                         band(u_strap, -0.34, 0.36, 0.012),
                         math_op('MULTIPLY',
                                 band(v_strap, -0.105, 0.105, 0.010),
                                 smoothstep(Z, 0.17, 0.20)), clamp=True)

    # Crisp Amber Racing Stripe along center of velcro strap (matching apex-1.jpg & apex-2.jpg!)
    mask_strap_amber_stripe = math_op('MULTIPLY',
                                      band(u_strap, -0.22, 0.24, 0.008),
                                      math_op('MULTIPLY',
                                              band(v_strap, -0.022, 0.022, 0.006),
                                              smoothstep(Z, 0.22, 0.24)), clamp=True)
    # Amber rubber tip tab at lower-outer end of velcro strap
    mask_strap_amber_tip = math_op('MULTIPLY',
                                   band(u_strap, -0.33, -0.21, 0.008),
                                   math_op('MULTIPLY',
                                           band(v_strap, -0.095, 0.045, 0.008),
                                           smoothstep(Z, 0.18, 0.20)), clamp=True)

    # Fuzzy black velcro base pad underneath strap tip
    mask_velcro_pad = math_op('MULTIPLY',
                              band(X, -0.42, -0.08, 0.015),
                              math_op('MULTIPLY',
                                      band(Z, 0.06, 0.22, 0.015),
                                      smoothstep(absY, 0.20, 0.24)), clamp=True)

    # 6. Dual Heel Pull-Tabs (rear top: x < -0.82, z > 0.14) & Front Tongue Pull-Tab (z > 0.56)
    mask_rear_tab = math_op('MULTIPLY', math_op('SUBTRACT', 1.0, smoothstep(X, -0.86, -0.80)),
                            smoothstep(Z, 0.13, 0.17), clamp=True)
    mask_front_tab = math_op('MULTIPLY', band(X, -0.26, 0.02, 0.015),
                             smoothstep(Z, 0.55, 0.58), clamp=True)
    mask_tabs_black = math_op('MAXIMUM', mask_rear_tab, mask_front_tab, clamp=True)

    # Amber vertical center stripe on pull-tabs!
    mask_tab_amber = math_op('MULTIPLY', mask_tabs_black,
                             band(absY, 0.00, 0.075, 0.008), clamp=True)

    # 7. Precision Amber Top-Stitching lines on microsuede side panels (like apex-1.jpg!)
    # Two clean angled stitch lines on the grey microsuede vamp
    stitch_v1 = math_op('ADD', Z, math_op('MULTIPLY', X, -0.45))
    stitch_line1 = math_op('MULTIPLY',
                           band(stitch_v1, -0.055, -0.042, 0.004),
                           math_op('MULTIPLY', band(X, 0.02, 0.46, 0.01), smoothstep(absY, 0.18, 0.22)), clamp=True)
    # Dashed effect along X
    dash_wave = nt.nodes.new('ShaderNodeTexWave')
    dash_wave.wave_type = 'BANDS'
    dash_wave.bands_direction = 'X'
    dash_wave.inputs['Scale'].default_value = 38.0
    nt.links.new(tc.outputs['Object'], dash_wave.inputs['Vector'])
    dash_mask = smoothstep(dash_wave.outputs['Fac'], 0.45, 0.55)
    mask_stitch_amber = math_op('MULTIPLY', stitch_line1, dash_mask, clamp=True)

    # 8. Combine all amber accents
    mask_amber = math_op('MAXIMUM', mask_strap_amber_stripe,
                         math_op('MAXIMUM', mask_strap_amber_tip,
                                 math_op('MAXIMUM', mask_tab_amber, mask_stitch_amber)), clamp=True)

    # 9. Inner shoe cavity lining (|y| < 0.22, x in [-0.75, 0.10], z in [-0.08, 0.26])
    mask_inner = math_op('MULTIPLY',
                         band(X, -0.78, 0.10, 0.02),
                         math_op('MULTIPLY',
                                 math_op('SUBTRACT', 1.0, smoothstep(absY, 0.19, 0.23)),
                                 band(Z, -0.05, 0.28, 0.02)), clamp=True)

    # ------------------------------------------------------------------
    # LAYER COMPOSITING (BaseColor, Roughness, Bump Height)
    # ------------------------------------------------------------------
    col = suede_col
    rough = mix_val(noise_suede.outputs['Fac'], 0.84, 0.92)
    bump_h = math_op('MULTIPLY', noise_suede.outputs['Fac'], 0.45)

    # Layer: Inner lining
    col = mix_rgba(mask_inner, col, lining_col)
    rough = mix_val(mask_inner, rough, 0.92)

    # Layer: Dark mesh tongue
    col = mix_rgba(mask_tongue, col, mesh_col)
    rough = mix_val(mask_tongue, rough, 0.82)
    bump_h = mix_val(mask_tongue, bump_h, math_op('MULTIPLY', wave_nylon.outputs['Fac'], 0.65))

    # Layer: Fuzzy velcro pad
    col = mix_rgba(mask_velcro_pad, col, (0.012, 0.013, 0.015, 1.0))
    rough = mix_val(mask_velcro_pad, rough, 0.94)

    # Layer: Matte black vulcanized rubber (rand, sole, toe patch, heel cup, tension band)
    col = mix_rgba(mask_rubber, col, rubber_col)
    rough = mix_val(mask_rubber, rough, mix_val(noise_rubber.outputs['Fac'], 0.46, 0.58))
    bump_h = mix_val(mask_rubber, bump_h, math_op('MULTIPLY', noise_rubber.outputs['Fac'], 0.24))

    # Layer: Pull-tabs & Velcro strap woven ballistic nylon
    mask_nylon = math_op('MAXIMUM', mask_strap, mask_tabs_black, clamp=True)
    col = mix_rgba(mask_nylon, col, velcro_col)
    rough = mix_val(mask_nylon, rough, 0.76)
    bump_h = mix_val(mask_nylon, bump_h, math_op('MULTIPLY', wave_nylon.outputs['Fac'], 0.55))

    # Layer: Signature DYNO Amber (#FCC44B) accents (stripe, tip, pull-tab stripe, stitching)
    col = mix_rgba(mask_amber, col, amber_col)
    rough = mix_val(mask_amber, rough, 0.36)
    bump_h = mix_val(mask_amber, bump_h, 0.08)

    nt.links.new(col, bsdf.inputs['Base Color'])
    nt.links.new(rough, bsdf.inputs['Roughness'])
    bsdf.inputs['Metallic'].default_value = 0.03
    if 'Sheen Weight' in bsdf.inputs:
        # Velvety microsuede sheen on exposed grey areas
        suede_only = math_op('SUBTRACT', 1.0, math_op('MAXIMUM', mask_rubber, mask_nylon), clamp=True)
        nt.links.new(math_op('MULTIPLY', suede_only, 0.55), bsdf.inputs['Sheen Weight'])

    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.22
    bump.inputs['Distance'].default_value = 0.0025
    nt.links.new(bump_h, bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])

    return mat


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=SRC_GLB)
    obj = [o for o in bpy.data.objects if o.type == 'MESH'][0]

    # 1. Direct vertex leveling (-42 deg around Y) & normalization to 2.4 units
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

    # 2. Clean ultra-high-poly decimate: 1,000,000 -> ~200,000 polys (zero faceting, crisp details)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    dec = obj.modifiers.new('HighPoly', 'DECIMATE')
    dec.ratio = 0.20
    bpy.ops.object.modifier_apply(modifier=dec.name)
    print(f"HIGH-POLY MESH: verts={len(obj.data.vertices)}, polys={len(obj.data.polygons)}")

    # 3. ERASE ALL EMBOSSED LOGOS (strap letters + both diagonal heel band letters) via targeted Smooth!
    vg = obj.vertex_groups.new(name='EraseLogos')
    logo_verts = []
    for v in obj.data.vertices:
        x, y, z = v.co.x, v.co.y, v.co.z
        # Rotated strap coordinates (41 deg)
        dx, dz = x - (-0.05), z - 0.39
        u = dx * 0.7547 + dz * 0.6561
        v_s = -dx * 0.6561 + dz * 0.7547
        in_strap_face = (-0.28 < u < 0.30) and (-0.075 < v_s < 0.075) and (z > 0.20) and (abs(y) > 0.16)

        # Diagonal heel band logo on both sides
        z_hb = -0.20 + (-0.28 - x) * 0.34
        in_heel_logo = (-1.02 < x < -0.34) and (z_hb - 0.065 < z < z_hb + 0.065) and (abs(y) > 0.22)

        if in_strap_face or in_heel_logo:
            logo_verts.append(v.index)

    print(f"LOGO SMOOTH VERTICES: {len(logo_verts)}")
    vg.add(logo_verts, 1.0, 'REPLACE')
    sm = obj.modifiers.new('SmoothLogos', 'SMOOTH')
    sm.vertex_group = 'EraseLogos'
    sm.factor = 0.65
    sm.iterations = 110
    bpy.ops.object.modifier_apply(modifier=sm.name)

    obj.data.polygons.foreach_set('use_smooth', [True] * len(obj.data.polygons))
    obj.data.update()

    # 4. Apply procedural 4K-ready PBR shader
    pbr_mat = build_pbr_shader()
    obj.data.materials.clear()
    obj.data.materials.append(pbr_mat)

    # 5. Render 4 dark-studio preview shots BEFORE baking so we inspect every millimeter first!
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = 1000
    scene.render.resolution_y = 750
    scene.world = bpy.data.worlds.new('StudioWorld')
    scene.world.use_nodes = True
    scene.world.node_tree.nodes['Background'].inputs[0].default_value = (0.018, 0.019, 0.022, 1.0)

    def add_area(name, loc, target, energy, size, color=(1, 1, 1)):
        ld = bpy.data.lights.new(name, 'AREA')
        ld.energy = energy
        ld.size = size
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        scene.collection.objects.link(lo)

    add_area('Key', (2.0, -3.5, 3.0), (0, 0, 0), 260, 3.2, (1.0, 0.99, 0.96))
    add_area('Fill', (-3.2, -2.5, 1.8), (0, 0, 0), 110, 3.8, (0.86, 0.92, 1.0))
    add_area('Rim', (-1.5, 3.6, 2.6), (0, 0, 0), 210, 2.5, (1.0, 0.86, 0.60))
    add_area('TopSoft', (0.2, 0.0, 4.2), (0, 0, 0), 130, 4.2, (1.0, 1.0, 1.0))

    cam_d = bpy.data.cameras.new('Cam')
    cam_d.lens = 60
    cam = bpy.data.objects.new('Cam', cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam

    views = [
        ('iter3_outer', (0.05, -4.1, 0.25)),
        ('iter3_inner', (0.05, 4.1, 0.25)),
        ('iter3_front3q', (3.1, -2.9, 1.0)),
        ('iter3_rear3q', (-2.9, -2.8, 0.95)),
    ]
    for name, loc in views:
        cam.location = loc
        cam.rotation_euler = (Vector((0, 0, 0.0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.join(OUT_DIR, f'{name}.png')
        bpy.ops.render.render(write_still=True)

    print("ITERATION 3 STUDIO PREVIEWS DONE")


if __name__ == '__main__':
    main()
