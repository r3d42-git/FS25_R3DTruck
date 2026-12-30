"""Build the R3D cab and add-on parts in an empty Blender background process."""
import os
import sys
from pathlib import Path
import bpy
from mathutils import Vector

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run with --background --factory-startup in a new Blender process.")
here = Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import cab, carrier, tanks, rear, rear_hitch, truck_pto, truck_exhaust, truck_intake
import truck_mirrors, upholstery
from geometry import Geometry, COLORS

out = here.parent/'build'/'R3D-Aufbau.blend'
out.parent.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def collection(name):
    group = bpy.data.collections.new(name)
    scene.collection.children.link(group)
    return group

def material(name, color, metal=0., rough=.42):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    rgba = (*color, 1.) if len(color)==3 else color
    mat.diffuse_color = rgba
    if bpy.app.version < (5, 0, 0):
        mat.use_nodes = True
    shader = mat.node_tree.nodes['Principled BSDF']
    for key, value in [('Base Color',rgba), ('Metallic',metal), ('Roughness',rough), ('Alpha',rgba[3])]:
        shader.inputs[key].default_value = value
    if name in ('cabHeadlightGlass','cabPrism','opticGlass','cabAmberGlass','rubyGlass','amberGlass'):
        # A single prismatic sheet refracts the chrome reflector behind it.
        shader.inputs['Transmission Weight'].default_value = 1
        shader.inputs['IOR'].default_value = 1.46
        shader.inputs['Alpha'].default_value = .88
    if name=='cabCloth':
        nodes = mat.node_tree.nodes
        import numpy as np
        size=upholstery.SIZE
        cloth=bpy.data.images.new('Hahnentritt',size,size)
        rgba=np.ones((size,size,4),dtype='float32')
        rgba[:,:,:3]=upholstery.weave()[::-1]/255.
        cloth.pixels.foreach_set(rgba.ravel())
        cloth.pack()
        tex=nodes.new('ShaderNodeTexImage')
        tex.image=cloth
        mat.node_tree.links.new(tex.outputs['Color'],shader.inputs['Base Color'])
        shader.inputs['Roughness'].default_value = .83
    # Match the game's single-sided sheet metal on inspection renders.
    # The game mesh explicitly includes both sides of each transparent pane.
    if os.getenv('CULL') and name!='cabGlass':
        nodes=mat.node_tree.nodes
        link=mat.node_tree.links.new
        mix=nodes.new('ShaderNodeMixShader')
        link(nodes.new('ShaderNodeNewGeometry').outputs['Backfacing'],mix.inputs[0])
        link(shader.outputs[0],mix.inputs[1])
        link(nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[2])
        link(mix.outputs[0],nodes['Material Output'].inputs['Surface'])
    return mat

def mesh(group, name, verts, faces, mat, normals=()):
    geo = bpy.data.meshes.new(name)
    geo.from_pydata(verts, [], faces)
    geo.materials.append(mat)
    if normals:
        geo.polygons.foreach_set('use_smooth', [True]*len(faces))
        geo.normals_split_custom_set_from_vertices(normals)
    obj = bpy.data.objects.new(name, geo)
    group.objects.link(obj)
    return obj

def panel_normals(tris):
    # The cab export uses split vertices. Share normals across the short
    # arc segments in the studio, while keeping the pressed waist sharp.
    adjacent = {}
    for a,b,c,n in tris:
        for v in (a,b,c):
            adjacent.setdefault(tuple(v),set()).add(tuple(n))
    result = []
    for a,b,c,n in tris:
        for v in (a,b,c):
            avg = Vector()
            for other in adjacent[tuple(v)]:
                if n.dot(other) > .986:
                    avg += Vector(other)
            avg.normalize()
            result.append((avg.x,-avg.z,avg.y))
    return result


def assemble():
    g = Geometry()
    cab.build(g,switched=True)
    for module in (carrier,tanks,rear,rear_hitch,truck_pto,truck_exhaust,truck_intake):
        module.build(g)
    COLORS['truckRahmenlack']=(.043,.051,.062)
    position={part:(0,-rear_hitch.Z,height) for part,_,_,height,*_ in rear_hitch.HEADS}
    for part in (truck_pto.MOUNT,truck_pto.COVER):
        position[part]=(0,-truck_pto.PLANE,truck_pto.HIGH)
    x,y,z=truck_exhaust.HINGE
    position[truck_exhaust.FLAP]=(x,-z,y)
    house = collection("R3D-truck")
    for ((_,part),key),tris in g.parts.items():
        bright = key in ('silver','steel','cabReflector','cabMirror','cabHeadlightRim')
        rough = .24 if bright or key=='cabPaint' else .44
        if key in ('cabGlass','cabMirror','cabReflector','opticBright','opticChrome','opticShade'):
            rough = .09
        if key in ('cabHeadlightGlass','cabPrism','opticGlass','cabAmberGlass','rubyGlass','amberGlass'):
            rough = .035
        metal=.85 if bright or key in ('opticBright','opticChrome','opticShade') else .06
        metal,rough=tanks.PBR.get(key,(metal,rough))
        if key=='cabMirror':
            metal,rough=1,.04
        mat=material(key,COLORS[key],metal,rough)
        xyz = [(x,-z,y) for a,b,c,_ in tris for x,y,z in (a,b,c)]
        smooth = (part,key) in {('Fahrerhaus','cabPaint'),('Windabweiser','cabGasket'),
                                ('Stossfaenger','cabGasket'),('Sonnenblende','cabShade')}
        normals=panel_normals(tris) if smooth or part.startswith('Tank') else ()
        if key=='cabMirror':
            origin,_,_,radius=truck_mirrors.MIRRORS[part]
            axis=truck_mirrors.axes(*truck_mirrors.orientation(part))[1]
            centre=Vector(origin)-radius*Vector(axis)
            normals=[(Vector(p)-Vector((centre.x,-centre.z,centre.y))).normalized() for p in xyz]
        obj=mesh(house, part + '_' + key, xyz, [(i,i+1,i+2) for i in range(0,len(xyz),3)],mat,normals)
        obj.location=position.get(part,(0,0,0))
        if part==truck_exhaust.SHORT:
            obj.hide_viewport=obj.hide_render=True
        if part.startswith('Kontrolle'):
            obj.data.materials[0]=mat.copy()
        if key=='cabCloth':
            uv=obj.data.uv_layers.new()
            uv.data.foreach_set('uv',[f for x,z,y in xyz for f in upholstery.uv(x,y,-z)])


assemble()
assert len(scene.objects)>100
print("R3D objects:",len(scene.objects))
bpy.ops.wm.save_as_mainfile(filepath=str(out))
