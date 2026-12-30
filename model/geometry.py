"""Blender geometry in GIANTS world coordinates (Y up, +Z forwards)."""
from collections import defaultdict
from math import cos, sin, tau
from xml.etree import ElementTree as ET
import bmesh
from mathutils import Vector

COLORS = dict(lime=(.7339,.8491,.1304), pine=(.1134,.1334,.0607),
              black=(.013,.016,.018), rubber=(.024,.027,.029), steel=(.154,.17,.18),
              silver=(.62,.65,.66), white=(.91,.92,.89), amber=(1,.25,.015),
              red=(.66,.018,.012), lamp=(.76,.81,.8), grey=(.055,.065,.072),
              glass=(.14,.28,.29,.16), ivory=(.6482,.6423,.5483))

COLORS.update(litLens=(1,.94,.79),cap=COLORS['lime'],wing=COLORS['lime'],edge=COLORS['pine'],
              letter=COLORS['black'],tank=COLORS['black'],
              grille=COLORS['lime'],roofTrim=COLORS['pine'])

def vec(numbers):
    return ' '.join(f'{v:.7g}' for v in numbers)

class Geometry:
    def __init__(self):
        self.parts = defaultdict(list)
        self.part('Aufbau')

    def part(self, name, anchor=2):
        self.current = (anchor, name)

    def face(self, mat, points):
        points = list(map(Vector, points))
        for i in range(1,len(points)-1):
            a,b,c = points[0],points[i],points[i+1]
            n = (b-a).cross(c-a)
            if n.length > 1e-10:
                self.parts[self.current,mat].append((a,b,c,n.normalized()))

    def box(self, mat, center, size, bevel=0, angle=0):
        mesh = bmesh.new()
        bmesh.ops.create_cube(mesh, size=1)
        for v in mesh.verts:
            v.co = Vector([a*b for a,b in zip(v.co,size)])
        if bevel:
            bmesh.ops.bevel(mesh, geom=list(mesh.edges), offset=min(bevel,min(size)*.45),
                            segments=1, affect='EDGES')
        for f in mesh.faces:
            points=[]
            for v in f.verts:
                x,y,z = v.co
                points.append(Vector(center)+Vector((x,y*cos(angle)-z*sin(angle),
                                                     y*sin(angle)+z*cos(angle))))
            self.face(mat,points)
        mesh.free()

    def rod(self, mat, start, end, radius, sides=12):
        a,b = Vector(start),Vector(end)
        axis=(b-a).normalized()
        u=axis.orthogonal().normalized()*radius
        v=axis.cross(u)
        ring=[u*cos(tau*i/sides)+v*sin(tau*i/sides) for i in range(sides)]
        for i,r in enumerate(ring):
            s=ring[i-1]
            self.face(mat,[a+s,a+r,b+r,b+s])
        self.face(mat,[a+r for r in reversed(ring)])
        self.face(mat,[b+r for r in ring])

    def save(self, path, *, smooth_parts=(), vertex_color=None, material_uv=None):
        root=ET.Element('i3D',name='Trac320',version='1.6')
        sub=ET.SubElement
        sub(root,'Files')
        mats=sub(root,'Materials')
        shapes=sub(root,'Shapes')
        scene=sub(root,'Scene')
        anchors={}
        for i,(name,col) in enumerate(COLORS.items(),1):
            attrs=dict(name='fw_'+name,materialId=str(i),diffuseColor=vec(col if len(col)==4 else (*col,1)))
            if len(col)==4:
                attrs.update(alphaBlending='true')
            sub(mats,'Material',attrs)
        groups={}
        for ((anchor,part),mat),tris in self.parts.items():
            if part not in groups:
                node=str(len(groups)+1)
                groups[part]=sub(scene,'TransformGroup',name='FW_'+part,nodeId=node)
                if anchor!=2:
                    anchors[node]=anchor
        # Keep each mesh below the 16-bit index limit, including split normals.
        for (key,tris) in self.parts.items():
            (_,part),mat=key
            # Additional machined parts share normals only along gentle curves.
            smooth = (part in smooth_parts or part in ('Fahrersitz','Beifahrersitz','Seitenpult') and mat in ('seatHide','seatInset','seatSeam')
                      or part=='Handrad' and mat in ('rubber','black'))
            adjacent=defaultdict(list)
            if smooth:
                for a,b,c,n in tris:
                    for p in (a,b,c):
                        adjacent[tuple(p)].append(n)

            def normal(p,n):
                if not smooth:
                    return n
                threshold=.986 if part in smooth_parts else .53
                return sum((q for q in adjacent[tuple(p)] if q.dot(n)>threshold),Vector()).normalized()

            for start in range(0,len(tris),20000):
                indices=[]
                vertices={}
                for a,b,c,n in tris[start:start+20000]:
                    # Imported meshes may carry a separate normal per corner.
                    ns=n if isinstance(n,tuple) else (normal(a,n),normal(b,n),normal(c,n))
                    indices.append([vertices.setdefault((*p,*q),len(vertices)) for p,q in zip((a,b,c),ns)])
                sid=str(len(shapes)+1)
                name=part+'_'+mat+('_'+str(start) if start else '')
                xyz=[Vector(p[:3]) for p in vertices]
                center=Vector([(min(a)+max(a))/2 for a in zip(*xyz)])
                radius=max((p-center).length for p in xyz)+.001
                shape=sub(shapes,'IndexedTriangleSet',name=name,shapeId=sid,meshUsage='0',
                          bvCenter=vec(center),bvRadius=str(radius))
                vs=sub(shape,'Vertices',count=str(len(vertices)),normal='true',uv0='true')
                paint = vertex_color.get(part) if vertex_color else None
                signal = mat in ('litTurnLeft', 'litTurnRight', 'cabLeft', 'cabRight')
                if paint or signal:
                    vs.set('color','true')
                uv=material_uv.get(mat) if material_uv else None
                for x,y,z,a,b,c in vertices:
                    vertex=sub(vs,'v',p=vec((x,y,z)),n=vec((a,b,c)),t0=vec(uv(x,y,z) if uv else (x+z,y+z)))
                    if paint:
                        vertex.set('c',vec(paint(x,y,z)))
                    elif signal:
                        vertex.set('c','0.038 1 0.104 1' if mat.startswith('cab') else '1 0.30 0.008 1')
                ts=sub(shape,'Triangles',count=str(len(indices)))
                for t in indices:
                    sub(ts,'t',vi=' '.join(map(str,t)))
                sub(sub(shape,'Subsets',count='1'),'Subset',firstVertex='0',numVertices=str(len(vertices)),
                    firstIndex='0',numIndices=str(len(indices)*3),uvDensity0='1')
                sub(groups[part],'Shape',name=name,shapeId=sid,nodeId=str(1000+int(sid)),
                    materialIds=str(list(COLORS).index(mat)+1),clipDistance='300',collision='false',
                    castsShadows='false' if len(COLORS[mat])==4 else 'true',receiveShadows='true')
        ET.indent(root)
        ET.ElementTree(root).write(path,encoding='utf-8',xml_declaration=True)
        return anchors
