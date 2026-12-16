import bpy
import math
import os
from mathutils import Vector, Matrix

SRC_GLB = r'Site de escalada\assets_src\climbing_shoe.glb'
OUT_DIR = r'C:\Users\Felipe\.gemini\antigravity\brain\61b51178-1407-4f35-bc41-73d9b5557f91\scratch\shoe_iter'
os.makedirs(OUT_DIR, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC_GLB)
obj = [o for o in bpy.data.objects if o.type == 'MESH'][0]

# Unparent keeping world transform, then bake world transform into vertices
world_mat = obj.matrix_world.copy()
obj.parent = None
obj.matrix_world = Matrix.Identity(4)

# Direct vertex rotation: +X,-Z needs to go UP (+Z), which is rotating by -42 deg around Y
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

verts = [v.co for v in obj.data.vertices]
print(f"LEVELED BOUNDS X:[{min(v.x for v in verts):.3f}, {max(v.x for v in verts):.3f}] "
      f"Y:[{min(v.y for v in verts):.3f}, {max(v.y for v in verts):.3f}] "
      f"Z:[{min(v.z for v in verts):.3f}, {max(v.z for v in verts):.3f}]")

# Clean coordinate grid shader (every 0.2 in X = red, every 0.2 in Z = green, X=0 = blue, Z=0 = yellow)
mat = bpy.data.materials.new('GridClay')
mat.use_nodes = True
nt = mat.node_tree
bsdf = nt.nodes['Principled BSDF']
bsdf.inputs['Roughness'].default_value = 0.52
tc = nt.nodes.new('ShaderNodeTexCoord')
sep = nt.nodes.new('ShaderNodeSeparateXYZ')
nt.links.new(tc.outputs['Object'], sep.inputs['Vector'])

def grid_line(sock, step=0.2, width=0.008):
    # abs(fract(v/step + 0.5) - 0.5) < width/step
    div = nt.nodes.new('ShaderNodeMath'); div.operation = 'DIVIDE'; div.inputs[1].default_value = step
    nt.links.new(sock, div.inputs[0])
    add = nt.nodes.new('ShaderNodeMath'); add.operation = 'ADD'; add.inputs[1].default_value = 0.5
    nt.links.new(div.outputs['Value'], add.inputs[0])
    fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'
    nt.links.new(add.outputs['Value'], fr.inputs[0])
    sub = nt.nodes.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = 0.5
    nt.links.new(fr.outputs['Value'], sub.inputs[0])
    ab = nt.nodes.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'
    nt.links.new(sub.outputs['Value'], ab.inputs[0])
    lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = width / step
    nt.links.new(ab.outputs['Value'], lt.inputs[0])
    return lt.outputs['Value']

gx = grid_line(sep.outputs['X'], 0.2, 0.007)
gz = grid_line(sep.outputs['Z'], 0.2, 0.007)
zx = grid_line(sep.outputs['X'], 10.0, 0.015)
zz = grid_line(sep.outputs['Z'], 10.0, 0.015)

m1 = nt.nodes.new('ShaderNodeMix'); m1.data_type = 'RGBA'
m1.inputs['A'].default_value = (0.42, 0.43, 0.46, 1)
m1.inputs['B'].default_value = (0.95, 0.22, 0.22, 1)
nt.links.new(gx, m1.inputs['Factor'])

m2 = nt.nodes.new('ShaderNodeMix'); m2.data_type = 'RGBA'
m2.inputs['B'].default_value = (0.20, 0.88, 0.30, 1)
nt.links.new(gz, m2.inputs['Factor']); nt.links.new(m1.outputs['Result'], m2.inputs['A'])

m3 = nt.nodes.new('ShaderNodeMix'); m3.data_type = 'RGBA'
m3.inputs['B'].default_value = (0.15, 0.45, 1.0, 1) # X=0 BLUE
nt.links.new(zx, m3.inputs['Factor']); nt.links.new(m2.outputs['Result'], m3.inputs['A'])

m4 = nt.nodes.new('ShaderNodeMix'); m4.data_type = 'RGBA'
m4.inputs['B'].default_value = (1.0, 0.85, 0.1, 1) # Z=0 YELLOW
nt.links.new(zz, m4.inputs['Factor']); nt.links.new(m3.outputs['Result'], m4.inputs['A'])

nt.links.new(m4.outputs['Result'], bsdf.inputs['Base Color'])
obj.data.materials.clear()
obj.data.materials.append(mat)

scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 1000; scene.render.resolution_y = 650
scene.world = bpy.data.worlds.new('W'); scene.world.use_nodes = True
scene.world.node_tree.nodes['Background'].inputs[0].default_value = (0.04, 0.04, 0.05, 1)

for loc in [(1.5, -4, 3), (1.5, 4, 3)]:
    ld = bpy.data.lights.new('L', 'AREA'); ld.energy = 260; ld.size = 4
    lo = bpy.data.objects.new('L', ld); lo.location = loc; scene.collection.objects.link(lo)

cam_d = bpy.data.cameras.new('Cam'); cam_d.type = 'ORTHO'; cam_d.ortho_scale = 2.85
cam = bpy.data.objects.new('Cam', cam_d); scene.collection.objects.link(cam); scene.camera = cam

for name, loc in [('leveled_outer', (0, -4.5, 0)), ('leveled_inner', (0, 4.5, 0))]:
    cam.location = loc
    cam.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.join(OUT_DIR, f'{name}.png')
    bpy.ops.render.render(write_still=True)
print("DONE LEVELED GRID")
