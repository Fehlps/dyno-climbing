import bpy
import bmesh
import math
import os
from mathutils import Vector, Matrix, Euler

OUT_GLB = r'Site de escalada\public\models\dyno-shoe.glb'
OUT_DIR = r'C:\Users\Felipe\.gemini\antigravity\brain\61b51178-1407-4f35-bc41-73d9b5557f91\scratch\shoe_v5'
os.makedirs(OUT_DIR, exist_ok=True)


# ============================================================================
# PARAMETRIC CLIMBING SHOE LAST SURFACE (EXACT SILHOUETTE OF APEX-1..4.JPG)
# t in [0, 1] from heel (-1.18) to toe (+1.18)
# theta in [0, 2*pi]: 0 = top center, pi/2 = outer(-Y), pi = sole bottom, 3pi/2 = inner(+Y)
# ============================================================================
def shoe_last_point(t: float, theta: float) -> Vector:
    # Longitudinal X from heel (-1.16) to toe (+1.18)
    x = -1.16 + 2.34 * t

    # Asymmetric centerline Y shift (big toe curves slightly toward +Y, heel centered)
    center_y = 0.055 * math.sin(math.pi * (t ** 1.35)) + 0.045 * (t ** 3)

    # Half-width profile along shoe length (narrower heel, fuller forefoot, tapered climbing toe)
    if t < 0.08:
        w = 0.25 * math.sqrt(max(0.001, t / 0.08))
    elif t < 0.42:
        u = (t - 0.08) / 0.34
        w = 0.25 + 0.05 * math.sin(u * math.pi * 0.5)
    elif t < 0.78:
        u = (t - 0.42) / 0.36
        w = 0.30 + 0.115 * math.sin(u * math.pi)
    else:
        u = (t - 0.78) / 0.22
        w = 0.30 * math.sqrt(max(0.001, 1.0 - (u ** 1.55)))

    # Sole bottom Z profile (aggressive downturned climbing arch: heel -0.30, arch -0.17, forefoot -0.34, toe -0.29)
    z_bot = (
        -0.31
        + 0.135 * math.exp(-((t - 0.37) / 0.17) ** 2)
        - 0.045 * math.exp(-((t - 0.76) / 0.16) ** 2)
        + 0.16 * (max(0.0, 0.09 - t) / 0.09) ** 1.8
        + 0.11 * (max(0.0, t - 0.91) / 0.09) ** 1.8
    )

    # Top profile Z (heel collar +0.34, dip at ankle +0.16, instep peak +0.46 at t=0.49, slope down to toe -0.05)
    z_top = (
        0.34 * math.exp(-((t - 0.06) / 0.14) ** 2)
        + 0.12 * math.exp(-((t - 0.24) / 0.14) ** 2)
        + 0.465 * math.exp(-((t - 0.49) / 0.21) ** 2)
        + 0.04 * math.exp(-((t - 0.76) / 0.18) ** 2)
        - 0.18 * (t ** 2.4)
    )
    # Clamp toe & heel caps cleanly
    if t < 0.04:
        z_top = z_bot + (z_top - z_bot) * math.sqrt(max(0.02, t / 0.04))
    if t > 0.94:
        z_top = z_bot + (z_top - z_bot) * math.sqrt(max(0.02, (1.0 - t) / 0.06))

    cz = 0.5 * (z_top + z_bot)
    rz = max(0.015, 0.5 * (z_top - z_bot))

    # Cross-section shaping: flat sole on bottom (cos(theta) < 0), rounded athletic dome on top
    ct = math.cos(theta)
    st = math.sin(theta)

    # Superellipse power for flat sole edge & crisp climbing rand wall
    if ct < 0:
        # Bottom half: flatter sole with crisp edge
        z_norm = -((-ct) ** 0.62)
        y_norm = math.copysign(abs(st) ** 0.82, st)
    else:
        # Top half: narrower sleek ridge over instep/vamp
        taper = 0.78 + 0.22 * (1.0 - ct)
        z_norm = ct ** 0.90
        y_norm = st * taper

    # Asymmetric big-toe medial fullness (+Y) vs lateral taper (-Y)
    asym_w = w * (1.08 if y_norm > 0 else 0.94)
    y = center_y - y_norm * asym_w  # outer side = -Y, medial side = +Y
    z = cz + z_norm * rz

    return Vector((x, y, z))


def collar_cutout_z(x: float, y: float) -> float:
    """Returns Z height of the curved ankle opening rim (t in [0.06, 0.46])."""
    # Ankle opening sits from x = -0.98 (Achilles) to x = -0.02 (instep tongue base)
    # Lowest point at x = -0.58 (ankle bone dip z ~ 0.14), higher at Achilles (+0.32) and instep (+0.38)
    u = (x - (-0.58)) / 0.48  # roughly -1 at heel, 0 at dip, +1 at instep
    return 0.145 + 0.19 * (u * u) + 0.04 * u


def is_in_ankle_opening(p: Vector) -> bool:
    """True if point is inside the open foot entry hole at the top-rear of the shoe."""
    x, y, z = p.x, p.y, p.z
    if x < -0.97 or x > -0.04:
        return False
    rim_z = collar_cutout_z(x, y)
    # Elliptical opening width
    u = (x - (-0.52)) / 0.46
    half_w = 0.23 * math.sqrt(max(0.0, 1.0 - min(1.0, u * u)))
    return (z > rim_z) and (abs(y - 0.02) < half_w + 0.08)


def create_mesh_object(name: str, bm: bmesh.types.BMesh, mat=None):
    mesh = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    mesh.polygons.foreach_set('use_smooth', [True] * len(mesh.polygons))
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    if mat:
        obj.data.materials.append(mat)
    return obj


def build_upper_shell(mat_suede, mat_lining):
    """Builds the main cool-grey microsuede upper with real hollow ankle opening and wall thickness."""
    bm = bmesh.new()
    nt_steps = 72
    n_theta = 48

    grid = []
    for i in range(nt_steps + 1):
        t = 0.008 + 0.984 * (i / nt_steps)
        row = []
        for j in range(n_theta):
            theta = (j / n_theta) * 2.0 * math.pi
            p = shoe_last_point(t, theta)
            row.append(bm.verts.new(p))
        grid.append(row)

    # Cap heel & toe tips
    heel_v = bm.verts.new(shoe_last_point(0.0, math.pi * 0.5))
    toe_v = bm.verts.new(shoe_last_point(1.0, math.pi * 0.5))

    for j in range(n_theta):
        jn = (j + 1) % n_theta
        bm.faces.new((heel_v, grid[0][jn], grid[0][j]))
        bm.faces.new((toe_v, grid[-1][j], grid[-1][jn]))

    for i in range(nt_steps):
        for j in range(n_theta):
            jn = (j + 1) % n_theta
            v1, v2, v3, v4 = grid[i][j], grid[i + 1][j], grid[i + 1][jn], grid[i][jn]
            center = (v1.co + v2.co + v3.co + v4.co) * 0.25
            # Cut open the ankle entry cavity cleanly!
            if is_in_ankle_opening(center):
                continue
            bm.faces.new((v1, v2, v3, v4))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = create_mesh_object('DYNO_Upper_Microsuede', bm, mat_suede)
    obj.data.materials.append(mat_lining)

    # Real physical wall thickness (inward) with inner lining material!
    sol = obj.modifiers.new('WallThickness', 'SOLIDIFY')
    sol.thickness = 0.026
    sol.offset = -1.0
    sol.use_rim = True
    sol.material_offset = 1  # Inner faces get dark lining!
    sol.material_offset_rim = 1

    sub = obj.modifiers.new('SmoothSubD', 'SUBSURF')
    sub.levels = 2
    sub.render_levels = 2
    return obj


def build_rubber_rand_and_sole(mat_rubber, target_upper):
    """Builds the real 3D matte-black rubber outsole, lateral rand, sculpted toe-hook patch, heel cup & diagonal tension sling!"""
    bm = bmesh.new()
    nt_steps = 84
    n_theta = 56

    grid = []
    for i in range(nt_steps + 1):
        t = 0.006 + 0.988 * (i / nt_steps)
        row = []
        for j in range(n_theta):
            theta = (j / n_theta) * 2.0 * math.pi
            p = shoe_last_point(t, theta)
            row.append(bm.verts.new(p))
        grid.append(row)

    heel_v = bm.verts.new(shoe_last_point(0.0, math.pi * 0.5))
    toe_v = bm.verts.new(shoe_last_point(1.0, math.pi * 0.5))

    def is_rubber_zone(p: Vector) -> bool:
        x, y, z = p.x, p.y, p.z
        # 1. Sole & curved lateral rand (exact sweeping S-curve from apex-1.jpg & apex-2.jpg!)
        # Arch stabilizer wave peaks slightly at x = -0.18, dips at x = +0.25, sweeps up at toe x > +0.62
        arch_wave = 0.095 * math.exp(-((x - (-0.18)) / 0.24) ** 2)
        toe_sweep = 0.28 * max(0.0, (x - 0.56) / 0.62) ** 1.45
        heel_sweep = 0.26 * max(0.0, (-0.52 - x) / 0.64) ** 1.25
        rand_z = -0.155 + arch_wave + toe_sweep + heel_sweep
        if z < rand_z:
            return True

        # 2. Full Toe-Hook Rubber Patch wrapping over the toes (x > 0.72, plus dorsal toe cap x > 0.54)
        if x > 0.78:
            return True
        if x > 0.54 and z > -0.10 and abs(y - 0.04) < 0.22 * (1.0 - (0.78 - x) * 1.4):
            return True

        # 3. Sculpted Heel Cup wrapping back of heel (leaving cool-grey side window like apex-1.jpg!)
        if x < -0.94 and z < 0.22:
            return True

        # 4. Iconic Diagonal Tension Sling band sweeping from arch (-0.30, -0.24) up-back to heel collar (-1.04, +0.22)!
        # Line: z_sling = -0.20 + (-0.32 - x) * 0.56
        if -1.08 < x < -0.22:
            z_sling = -0.20 + (-0.32 - x) * 0.56
            if abs(z - z_sling) < 0.088 and abs(y) > 0.14:
                return True

        return False

    for j in range(n_theta):
        jn = (j + 1) % n_theta
        if is_rubber_zone((heel_v.co + grid[0][jn].co + grid[0][j].co) / 3):
            bm.faces.new((heel_v, grid[0][jn], grid[0][j]))
        if is_rubber_zone((toe_v.co + grid[-1][j].co + grid[-1][jn].co) / 3):
            bm.faces.new((toe_v, grid[-1][j], grid[-1][jn]))

    for i in range(nt_steps):
        for j in range(n_theta):
            jn = (j + 1) % n_theta
            v1, v2, v3, v4 = grid[i][j], grid[i + 1][j], grid[i + 1][jn], grid[i][jn]
            c = (v1.co + v2.co + v3.co + v4.co) * 0.25
            if is_rubber_zone(c) and not is_in_ankle_opening(c):
                bm.faces.new((v1, v2, v3, v4))

    # Remove loose verts
    for v in list(bm.verts):
        if not v.link_faces:
            bm.verts.remove(v)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = create_mesh_object('DYNO_Rubber_Rand_Sole', bm, mat_rubber)

    # Smooth boundary contour so rubber edges are silky-smooth curves, NEVER jagged!
    sm = obj.modifiers.new('SmoothBoundary', 'SMOOTH')
    sm.factor = 0.55
    sm.iterations = 8

    # Hug tightly onto the upper shell
    sw = obj.modifiers.new('ShrinkToLast', 'SHRINKWRAP')
    sw.target = target_upper
    sw.wrap_method = 'NEAREST_SURFACEPOINT'
    sw.offset = 0.004

    # Real 3D vulcanized rubber thickness with crisp beveled lip!
    sol = obj.modifiers.new('RubberThickness', 'SOLIDIFY')
    sol.thickness = 0.022
    sol.offset = 1.0
    sol.use_rim = True

    sub = obj.modifiers.new('SmoothSubD', 'SUBSURF')
    sub.levels = 2
    sub.render_levels = 2
    return obj


def build_tongue_mesh(mat_mesh, target_upper):
    """Builds the dark breathable ribbed mesh tongue tucked cleanly over the instep."""
    bm = bmesh.new()
    nu, nv = 24, 16
    grid = []
    for i in range(nu + 1):
        t = 0.44 + 0.34 * (i / nu)  # from instep peak forward toward toe
        row = []
        for j in range(nv + 1):
            ang = -0.46 + 0.92 * (j / nv)  # centered on top ridge (theta=0)
            p = shoe_last_point(t, ang)
            # Slight pillow lift on tongue
            p.z += 0.012 * math.sin(math.pi * (j / nv))
            row.append(bm.verts.new(p))
        grid.append(row)

    for i in range(nu):
        for j in range(nv):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = create_mesh_object('DYNO_Tongue_Mesh', bm, mat_mesh)

    sol = obj.modifiers.new('TongueThick', 'SOLIDIFY')
    sol.thickness = 0.016
    sol.offset = 0.5
    sub = obj.modifiers.new('SubD', 'SUBSURF')
    sub.levels = 2
    sub.render_levels = 2
    return obj


def build_velcro_strap_assembly(mat_velcro, mat_amber, mat_velcro_pad, target_upper):
    """Builds the real 3D single Velcro strap wrapping across the instep + raised Amber rubber tip + Amber racing stripe + fuzzy base pad!"""
    objs = []

    # 1. Main Woven Black Velcro Strap (angled cleanly across the instep from medial +Y to outer -Y)
    bm = bmesh.new()
    nu, nv = 36, 12
    grid = []
    for i in range(nu + 1):
        s = i / nu  # 0 = medial (+Y) anchor, 0.5 = top instep, 1.0 = outer (-Y) tip
        # Theta sweeps from -1.35 rad (medial +Y) over top (0) to +1.42 rad (outer -Y)
        theta = -1.28 + 2.68 * s
        # Angled forward slightly as it crosses top to outer side (exact angle of apex-1.jpg!)
        t_center = 0.50 - 0.14 * (s - 0.5)
        row = []
        for j in range(nv + 1):
            w_off = -0.055 + 0.110 * (j / nv)  # strap width
            p = shoe_last_point(t_center + w_off, theta)
            # Slight lift off upper so it wraps cleanly like a physical strap
            n_out = Vector((0.0, p.y, p.z + 0.15)).normalized()
            p += n_out * 0.022
            row.append(bm.verts.new(p))
        grid.append(row)

    for i in range(nu):
        for j in range(nv):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    strap = create_mesh_object('DYNO_Velcro_Strap', bm, mat_velcro)
    sol = strap.modifiers.new('StrapThick', 'SOLIDIFY')
    sol.thickness = 0.022
    sol.offset = 1.0
    bev = strap.modifiers.new('StrapBevel', 'BEVEL')
    bev.width = 0.005
    bev.segments = 2
    sub = strap.modifiers.new('SubD', 'SUBSURF')
    sub.levels = 2
    sub.render_levels = 2
    objs.append(strap)

    # 2. Crisp Raised Amber Racing Stripe along the top/outer face of the Velcro Strap!
    bm_st = bmesh.new()
    grid_st = []
    for i in range(28 + 1):
        s = 0.14 + 0.72 * (i / 28)
        theta = -1.28 + 2.68 * s
        t_center = 0.50 - 0.14 * (s - 0.5)
        row = []
        for j in range(5):
            w_off = -0.011 + 0.022 * (j / 4)
            p = shoe_last_point(t_center + w_off, theta)
            n_out = Vector((0.0, p.y, p.z + 0.15)).normalized()
            p += n_out * 0.044
            row.append(bm_st.verts.new(p))
        grid_st.append(row)
    for i in range(28):
        for j in range(4):
            bm_st.faces.new((grid_st[i][j], grid_st[i + 1][j], grid_st[i + 1][j + 1], grid_st[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm_st, faces=bm_st.faces)
    stripe = create_mesh_object('DYNO_Strap_Amber_Stripe', bm_st, mat_amber)
    sol_s = stripe.modifiers.new('Thick', 'SOLIDIFY')
    sol_s.thickness = 0.006
    sol_s.offset = 1.0
    sub_s = stripe.modifiers.new('SubD', 'SUBSURF')
    sub_s.levels = 2; sub_s.render_levels = 2
    objs.append(stripe)

    # 3. Signature Molded Amber Rubber Pull-Tab Tip at the outer end of the Velcro Strap (exact match to apex-1.jpg!)
    bm_tip = bmesh.new()
    grid_tip = []
    for i in range(10 + 1):
        s = 0.87 + 0.15 * (i / 10)
        theta = -1.28 + 2.68 * s
        t_center = 0.50 - 0.14 * (s - 0.5)
        row = []
        for j in range(7):
            w_off = -0.056 + 0.112 * (j / 6)
            p = shoe_last_point(t_center + w_off, theta)
            n_out = Vector((0.0, p.y, p.z + 0.15)).normalized()
            p += n_out * 0.026
            row.append(bm_tip.verts.new(p))
        grid_tip.append(row)
    for i in range(10):
        for j in range(6):
            bm_tip.faces.new((grid_tip[i][j], grid_tip[i + 1][j], grid_tip[i + 1][j + 1], grid_tip[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm_tip, faces=bm_tip.faces)
    tip = create_mesh_object('DYNO_Strap_Amber_Tip', bm_tip, mat_amber)
    sol_t = tip.modifiers.new('Thick', 'SOLIDIFY')
    sol_t.thickness = 0.025
    sol_t.offset = 1.0
    sub_t = tip.modifiers.new('SubD', 'SUBSURF')
    sub_t.levels = 2; sub_t.render_levels = 2
    objs.append(tip)

    # 4. Fuzzy Black Velcro Hook-and-Loop Base Pad underneath the outer strap end
    bm_pad = bmesh.new()
    grid_pad = []
    for i in range(14 + 1):
        s = 0.72 + 0.42 * (i / 14)
        theta = -1.28 + 2.68 * min(1.06, s)
        t_center = 0.50 - 0.14 * (s - 0.5)
        row = []
        for j in range(7):
            w_off = -0.062 + 0.124 * (j / 6)
            p = shoe_last_point(t_center + w_off, theta)
            n_out = Vector((0.0, p.y, p.z + 0.15)).normalized()
            p += n_out * 0.008
            row.append(bm_pad.verts.new(p))
        grid_pad.append(row)
    for i in range(14):
        for j in range(6):
            bm_pad.faces.new((grid_pad[i][j], grid_pad[i + 1][j], grid_pad[i + 1][j + 1], grid_pad[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm_pad, faces=bm_pad.faces)
    pad = create_mesh_object('DYNO_Velcro_Loop_Pad', bm_pad, mat_velcro_pad)
    sol_p = pad.modifiers.new('Thick', 'SOLIDIFY')
    sol_p.thickness = 0.010
    sol_p.offset = 1.0
    sub_p = pad.modifiers.new('SubD', 'SUBSURF')
    sub_p.levels = 1; sub_p.render_levels = 1
    objs.append(pad)

    return objs


def build_pull_tab_loop(name, base_pos: Vector, loop_dir: Vector, width_vec: Vector, height: float, mat_black, mat_amber):
    """Builds a real hollow 3D woven fabric pull-tab loop with a crisp center Amber stripe!"""
    bm = bmesh.new()
    n_arc = 28
    n_w = 6
    grid = []
    up = loop_dir.normalized()
    wdir = width_vec.normalized()
    fwd = up.cross(wdir).normalized()

    for i in range(n_arc + 1):
        u = i / n_arc  # 0 -> 1 around the U-shaped fabric loop
        ang = u * math.pi
        # Classic teardrop climbing pull-tab loop profile
        h = math.sin(ang) * height
        spread = math.cos(ang) * (height * 0.28) * (0.4 + 0.6 * math.sin(ang))
        center = base_pos + up * h + fwd * spread
        row = []
        for j in range(n_w + 1):
            v = -0.5 + (j / n_w)
            p = center + wdir * (v * 0.088)
            row.append(bm.verts.new(p))
        grid.append(row)

    for i in range(n_arc):
        for j in range(n_w):
            f = bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
            # Center 2 strips = signature bright Amber #FCC44B! Outer strips = Matte Black webbing!
            f.material_index = 1 if (2 <= j <= 3) else 0

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = create_mesh_object(name, bm, mat_black)
    obj.data.materials.append(mat_amber)

    sol = obj.modifiers.new('RibbonThick', 'SOLIDIFY')
    sol.thickness = 0.011
    sol.offset = 0.0
    sub = obj.modifiers.new('SubD', 'SUBSURF')
    sub.levels = 2
    sub.render_levels = 2
    return obj


def build_collar_piping(mat_binding, mat_amber):
    """Builds clean dark piping + amber zigzag stitch accent tracing the ankle opening rim."""
    pts = []
    n_pts = 48
    for i in range(n_pts):
        ang = (i / n_pts) * 2.0 * math.pi
        x = -0.51 + 0.45 * math.cos(ang)
        u = (x - (-0.52)) / 0.46
        half_w = 0.24 * math.sqrt(max(0.02, 1.0 - min(0.98, u * u)))
        y = 0.02 + half_w * math.sin(ang)
        z = collar_cutout_z(x, y)
        pts.append(Vector((x, y, z)))

    curve_data = bpy.data.curves.new('CollarPipingCurve', type='CURVE')
    curve_data.dimensions = '3D'
    curve_data.bevel_depth = 0.014
    curve_data.bevel_resolution = 4
    spline = curve_data.splines.new('POLY')
    spline.points.add(len(pts) - 1)
    for idx, p in enumerate(pts):
        spline.points[idx].co = (p.x, p.y, p.z, 1.0)
    spline.use_cyclic_u = True

    obj = bpy.data.objects.new('DYNO_Collar_Piping', curve_data)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat_binding)

    # Convert to mesh so it exports cleanly with smooth shading
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.convert(target='MESH')
    obj.data.polygons.foreach_set('use_smooth', [True] * len(obj.data.polygons))
    obj.select_set(False)
    return obj


def make_pbr_mat(name, base_col, roughness=0.6, sheen=0.0, coat=0.0, bump_scale=200.0, bump_strength=0.18, wave=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (*base_col, 1.0)
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Metallic'].default_value = 0.02
    if 'Sheen Weight' in bsdf.inputs:
        bsdf.inputs['Sheen Weight'].default_value = sheen
    if 'Coat Weight' in bsdf.inputs:
        bsdf.inputs['Coat Weight'].default_value = coat

    tc = nt.nodes.new('ShaderNodeTexCoord')
    if wave:
        tex = nt.nodes.new('ShaderNodeTexWave')
        tex.wave_type = 'BANDS'
        tex.bands_direction = 'DIAGONAL'
        tex.inputs['Scale'].default_value = bump_scale
        tex.inputs['Detail'].default_value = 2.0
    else:
        tex = nt.nodes.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = bump_scale
        tex.inputs['Detail'].default_value = 10.0
        tex.inputs['Roughness'].default_value = 0.72
    nt.links.new(tc.outputs['Object'], tex.inputs['Vector'])

    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = bump_strength
    bump.inputs['Distance'].default_value = 0.0025
    nt.links.new(tex.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)

    # Rich, studio-calibrated PBR materials matching apex-1..4.jpg!
    mat_suede = make_pbr_mat('DYNO_Microsuede_Grey', (0.20, 0.215, 0.235), roughness=0.88, sheen=0.65, bump_scale=460.0, bump_strength=0.28)
    mat_rubber = make_pbr_mat('DYNO_Rubber_Black', (0.012, 0.013, 0.015), roughness=0.48, coat=0.08, bump_scale=340.0, bump_strength=0.14)
    mat_mesh = make_pbr_mat('DYNO_Mesh_Dark', (0.026, 0.028, 0.034), roughness=0.82, sheen=0.25, bump_scale=150.0, bump_strength=0.32, wave=True)
    mat_velcro = make_pbr_mat('DYNO_Velcro_Black', (0.016, 0.017, 0.020), roughness=0.76, sheen=0.18, bump_scale=130.0, bump_strength=0.28, wave=True)
    mat_velcro_pad = make_pbr_mat('DYNO_Velcro_Pad', (0.010, 0.011, 0.013), roughness=0.95, sheen=0.10, bump_scale=520.0, bump_strength=0.35)
    mat_amber = make_pbr_mat('DYNO_Amber_Accent', (0.97, 0.54, 0.06), roughness=0.34, coat=0.18, bump_scale=220.0, bump_strength=0.06)
    mat_lining = make_pbr_mat('DYNO_Inner_Lining', (0.042, 0.045, 0.052), roughness=0.92, sheen=0.30, bump_scale=320.0, bump_strength=0.16)

    # Build all true 3D multi-part components!
    upper = build_upper_shell(mat_suede, mat_lining)
    rubber = build_rubber_rand_and_sole(mat_rubber, upper)
    tongue = build_tongue_mesh(mat_mesh, upper)
    strap_parts = build_velcro_strap_assembly(mat_velcro, mat_amber, mat_velcro_pad, upper)
    collar = build_collar_piping(mat_velcro, mat_amber)

    # TWO real hollow heel pull-tabs + ONE tongue pull-tab (exact match to apex-1.jpg!)
    tab_heel_outer = build_pull_tab_loop(
        'DYNO_PullTab_Heel_Outer',
        Vector((-1.00, -0.09, 0.28)),
        Vector((-0.38, -0.18, 0.92)),
        Vector((0.25, 0.95, 0.0)),
        0.26, mat_velcro, mat_amber
    )
    tab_heel_inner = build_pull_tab_loop(
        'DYNO_PullTab_Heel_Inner',
        Vector((-0.96, 0.13, 0.28)),
        Vector((-0.18, 0.16, 0.96)),
        Vector((-0.25, 0.95, 0.0)),
        0.25, mat_velcro, mat_amber
    )
    tab_tongue = build_pull_tab_loop(
        'DYNO_PullTab_Tongue',
        Vector((-0.02, 0.02, 0.42)),
        Vector((-0.35, 0.0, 0.94)),
        Vector((0.0, 1.0, 0.0)),
        0.16, mat_velcro, mat_amber
    )

    # Studio preview renders from the EXACT angles of apex-1..4.jpg!
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = 1000
    scene.render.resolution_y = 750
    scene.world = bpy.data.worlds.new('StudioWorld')
    scene.world.use_nodes = True
    scene.world.node_tree.nodes['Background'].inputs[0].default_value = (0.015, 0.016, 0.019, 1.0)

    def add_area(name, loc, target, energy, size, color=(1, 1, 1)):
        ld = bpy.data.lights.new(name, 'AREA')
        ld.energy = energy; ld.size = size; ld.color = color
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        scene.collection.objects.link(lo)

    add_area('Key', (1.8, -3.6, 3.0), (0, 0, 0), 260, 3.2, (1.0, 0.99, 0.97))
    add_area('Fill', (-3.0, -2.5, 1.8), (0, 0, 0), 100, 3.8, (0.86, 0.92, 1.0))
    add_area('Rim', (-1.5, 3.6, 2.6), (0, 0, 0), 220, 2.5, (1.0, 0.88, 0.62))
    add_area('TopSoft', (0.2, 0.0, 4.2), (0, 0, 0), 120, 4.2, (1.0, 1.0, 1.0))

    cam_d = bpy.data.cameras.new('Cam'); cam_d.lens = 62
    cam = bpy.data.objects.new('Cam', cam_d)
    scene.collection.objects.link(cam); scene.camera = cam

    for name, loc in [
        ('v5_side_outer', (0.05, -4.1, 0.25)),
        ('v5_front_3q', (3.0, -2.8, 0.95)),
        ('v5_rear_3q', (-2.9, -2.7, 0.95)),
        ('v5_sole_oblique', (2.6, -2.6, -1.35)),
    ]:
        cam.location = loc
        cam.rotation_euler = (Vector((0, 0, 0.02)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.join(OUT_DIR, f'{name}.png')
        bpy.ops.render.render(write_still=True)

    print("ITERATION 5 TRUE MULTI-PART 3D RENDERS COMPLETE!")


if __name__ == '__main__':
    main()
