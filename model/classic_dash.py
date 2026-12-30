"""Classic two-level truck dashboard. All dimensions in final cab metres."""
from functools import lru_cache
from math import cos, sin, radians, tau
from typing import NamedTuple

ANGLE = 29
C,S = cos(radians(ANGLE)),sin(radians(ANGLE))
# Panel coordinates measured from the driver's line of sight, right/up/out.
class Dial(NamedTuple):
    u: float
    v: float
    radius: float
    source: str
    value: str
    low: int
    high: int
    direction: int = 0
    sweep: int = 125


# Auxiliary hands point outwards at mid-scale. Their base orientations are
# baked into the mesh so all four can use the same short rotation range.
DIALS = {
    'ZeigerSpeed':Dial(-.141,.001,.079,'motorized','speed',0,120),
    'ZeigerRPM':Dial(0,.028,.055,'motorized','rpm',0,3000),
    'ZeigerLuft':Dial(.141,.031,.033,'air','fillLevel',0,4000,0,46),
    'ZeigerWasser':Dial(.171,.001,.033,'motorized','motorTemperature',40,120,90,46),
    'ZeigerOel':Dial(.141,-.029,.033,'motorized','rpm',0,2500,180,46),
    'ZeigerDiesel':Dial(.111,.001,.033,'diesel','fillLevel',0,755,270,46),
}
# Warning bands are fractions of the indicated scale, not meter readings.
AUX = {
    'ZeigerLuft':('bar',('0','5','10'),(0,.625)),
    'ZeigerWasser':('°C',('40','80','120'),(.8125,1)),
    'ZeigerOel':('bar',('0','2.5','5'),(0,.135)),
    'ZeigerDiesel':('L',('0','1/2','1'),(0,.12)),
}
SIGNALS = dict(Park='red',Luft='amber',Batterie='red',Links='green',Fern='blue',
               Rechts='green',Wasser='red',Oel='red',Warn='amber')
HAND_DEPTH = .018


def point(u,v,d):
    return .631-u, 1.98+C*v+S*d, 4.105+S*v-C*d


def pivot(name):
    u,v=DIALS[name][:2]
    return ' '.join(f'{q:.8f}' for q in point(u,v,HAND_DEPTH))


def localize(g):
    """Unpose the six needles for GIANTS. Group Euler angles are -29 180 0."""
    from mathutils import Vector
    for ((_,name),key),tris in g.parts.items():
        if name not in DIALS:
            continue
        assert key=='dashNeedle'
        origin=Vector(point(*DIALS[name][:2],HAND_DEPTH))
        def local(p):
            x,y,z=p-origin
            return Vector((-x,C*y+S*z,S*y-C*z))
        for i,(a,b,c,_) in enumerate(tris):
            a,b,c=map(local,(a,b,c))
            tris[i]=(a,b,c,(b-a).cross(c-a).normalized())


@lru_cache(None)
def glyphs(text):
    """Small printed markings using the font bundled with Blender."""
    import bpy
    font=bpy.data.curves.new('Skala','FONT')
    font.body=text
    font.align_x=font.align_y='CENTER'
    font.resolution_u=2
    font.fill_mode='BOTH'
    obj=bpy.data.objects.new('Skala',font)
    mesh=obj.to_mesh()
    result=[]
    for tri in mesh.loop_triangles:
        a,b,c=(mesh.vertices[i].co for i in tri.vertices)
        if (b-a).cross(c-a).z>0:
            result.append([(p.x,p.y) for p in (a,b,c)])
    obj.to_mesh_clear()
    bpy.data.objects.remove(obj)
    bpy.data.curves.remove(font)
    assert result,text
    return result


def build(g):
    from geometry import COLORS
    COLORS.update(dashPad=(.048,.053,.054),dashRim=(.096,.105,.106),
                  dashFace=(.012,.013,.014),dashIvory=(.90,.83,.66),
                  dashNeedle=(1,.61,.143),dashGlass=(.38,.47,.52,.057),
                  dashGreen=(.07,.39,.11),dashWine=(.24,.018,.009),
                  dashAmber=(.56,.128,.012),dashSwitch=(.026,.028,.029),
                  dashScale=(.9,.83,.66),dashGlyph=(.26,.224,.183),
                  lensRed=(.073,.008,.004),lensGreen=(.005,.047,.016),
                  lensBlue=(.008,.02,.067),lensAmber=(.109,.037,.006))
    g.part('Armaturen')
    def panel(u,v,d):
        return .631-u, 1.814+C*v+S*d, 4.089+S*v-C*d

    def box(mat,u,v,d,w,h,b,bevel=0,at=point):
        g.box(mat,at(u,v,d),(w,h,b),bevel,radians(ANGLE))

    def knob(mat,u,v,r,d1,d2,k=20,at=point):
        g.rod(mat,at(u,v,d1),at(u,v,d2),r,k)

    def label(t,u,v,size,d=.012,ink='dashScale'):
        for tri in glyphs(str(t)):
            g.face(ink,[point(u+x*size,v+y*size,d) for x,y in tri])

    def join(mat,a,b):
        for i in range(len(a)):
            g.face(mat,(a[i-1],a[i],b[i],b[i-1]))

    # The upper surface slopes gently into the defroster shelf. The front
    # follows the instrument face so the inset controls sit flush on it.
    profile=[panel(0,-.168,0),panel(0,.154,0),panel(0,.165,-.004),
             panel(0,.173,-.014),(0,1.965,4.195),(0,1.959,4.416),
             (0,1.95,4.433),(0,1.666,4.433),(0,1.657,4.423),(0,1.657,4.031)]
    ends=[[(x,y,z) for _,y,z in profile] for x in (-1.096,1.096)]
    join('dashPad',*ends)
    g.face('dashPad',ends[0][::-1])
    g.face('dashPad',ends[1])
    box('black',.631,-.149,.004,2.184,.038,.019,.006,panel)
    box('dashRim',.631,.149,.001,2.175,.003,.004,0,panel)
    # Padded hood with a rolled upper lip and tapered returns.
    shape=[(-.295,-.132),(.295,-.132),(.318,-.12),(.327,-.096),
           (.327,.097),(.323,.119),(.309,.14),(.284,.15),
           (-.284,.15),(-.309,.14),(-.323,.119),(-.327,.097),
           (-.327,-.096),(-.318,-.12)]
    def shell(scale,d):
        return [point(u*scale,v*scale,d) for u,v in shape]
    back=[(.631-u*.925,1.919+v*.63,4.388) for u,v in shape]
    g.face('dashPad',back[::-1])
    for scale,depth,mat in ((.998,-.018,'dashPad'),(1,.005,'dashPad'),
                             (.983,.013,'dashRim'),(.963,.015,'dashSwitch'),
                             (.946,.012,'black'),(.937,0,'black')):
        edge=shell(scale,depth)
        join(mat,back,edge)
        back=edge
    g.face('dashSwitch',back)

    def arc(mat,u,v,r,R,start,end,d,steps=1):
        for i in range(steps):
            a,b=(radians(start+(end-start)*k/steps) for k in (i,i+1))
            g.face(mat,[point(u+t*sin(q),v+t*cos(q),d)
                        for t,q in ((r,a),(r,b),(R,b),(R,a))])

    def instrument(u,v,r):
        steps=48 if r>.06 else 40
        def ring(radius,d):
            return [point(u+radius*cos(tau*i/steps),v+radius*sin(tau*i/steps),d)
                    for i in range(steps)]
        previous=ring(r,-.001)
        for radius,d,mat in ((r,.018,'black'),(r-.002,.025,'dashRim'),
                             (r-.005,.026,'black'),(r-.007,.024,'steel'),
                             (r-.008,.01,'black')):
            edge=ring(radius,d)
            join(mat,previous,edge)
            previous=edge
        g.face('dashFace',previous)
        g.face('dashGlass',ring(r-.007,.0235))

    def scale(u,v,r,start,end,n,major,labels,size):
        for i in range(n+1):
            t=start+(end-start)*i/n
            big=i%major==0
            da=(.001 if big else .00046)/r*57.29578
            arc('dashScale',u,v,r*(.882 if big else .938),r,t-da,t+da,.0115)
            if big and labels:
                a=radians(t)
                label(labels[i//major],u+r*.738*sin(a),v+r*.738*cos(a),size)

    def hub(u,v,r):
        knob('black',u,v,r,.012,.021,16)
        knob('dashRim',u,v,r*.60,.021,.022,16)

    # Tachograph left, rev counter in the centre, four functions on the right.
    for name in ('ZeigerSpeed','ZeigerRPM'):
        u,v,r=DIALS[name][:3]
        instrument(u,v,r)
        hub(u,v,.007)
    x,y,r=DIALS['ZeigerSpeed'][:3]
    scale(x,y,.067,-125,125,60,10,range(0,121,20),.013)
    label('km/h',x,y+.023,.010)
    box('dashRim',x,y-.025,.011,.051,.014,.001)
    box('dashFace',x,y-.025,.0117,.049,.012,.0006)
    label('018600',x,y-.025,.011,.0123)
    x,y,r=DIALS['ZeigerRPM'][:3]
    arc('dashGreen',x,y,.039,.043,-42,34,.0106,17)
    arc('dashAmber',x,y,.039,.043,42,58,.0106,5)
    arc('red',x,y,.039,.043,58,125,.0106,15)
    scale(x,y,.044,-125,125,30,5,range(0,31,5),.009)
    label('x100',x,y-.017,.008)
    instrument(.141,.001,.079)
    for name,(unit,labels,(lo,hi)) in AUX.items():
        dial=DIALS[name]
        x,y,r=dial[:3]
        mid=dial.direction
        a=radians(mid)
        scale(x,y,r,mid-46,mid+46,10,5,[],.006)
        arc('dashWine',x,y,.0288,.030,mid-46+92*lo,mid-46+92*hi,.0107,10)
        label(unit,x-.010*sin(a),y-.010*cos(a),.0075)
        for t,txt in zip((-42,0,42),labels):
            q=radians(mid+t)
            label(txt,x+.022*sin(q),y+.022*cos(q),.0058)
        hub(x,y,.004)
    # Illuminator strip with period telltale inserts and two banks of rockers.
    box('dashFace',0,.116,.002,.528,.027,.009,.003)
    # Inset symbols for parking brake, low air, battery, indicators, high
    # beam, coolant, oil and hazard lights. Strokes are in millimetres.
    for i,(name,colour) in enumerate(SIGNALS.items()):
        g.part('Kontrolle'+name)
        ink='lens'+colour.title()
        u=(i-4)*.033
        box(ink,u,.116,.007,.029,.017,.002)
        def stroke(*points):
            for (x,y),(X,Y) in zip(points,points[1:]):
                a,b=(Y-y)*.0005,(x-X)*.0005
                t=.00068/(a*a+b*b)**.5
                g.face('dashGlyph',[point(u+px*.001+s*a*t,.116+py*.001+s*b*t,.0086)
                                    for px,py,s in ((x,y,1),(X,Y,1),(X,Y,-1),(x,y,-1))])
        if i in (0,1):
            arc('dashGlyph',u,.116,.005,.006,0,360,.0086,20)
            label('P' if i==0 else '!',u,.116,.010,.0086,'dashGlyph')
        elif i==2:
            stroke((-7,-4),(7,-4),(7,4),(-7,4),(-7,-4))
            for s in (-1,1):
                stroke((4*s-1,5),(4*s+1,5))
                stroke((4*s-2,0),(4*s+2,0))
            stroke((4,-2),(4,2))
        elif i in (3,5):
            s=i-4
            stroke((-8*s,0),(7*s,0))
            stroke((s,-5),(7*s,0),(s,5))
        elif i==4:
            stroke((-1,-5),(4,-5),(7,-3),(7,3),(4,5),(-1,5),(-1,-5))
            for j in (-4,0,4):
                stroke((-9,j),(-3,j))
        elif i==6:
            stroke((0,6),(0,-2))
            for j in (-5,-2):
                stroke((-8,j),(-4,j+1),(0,j),(4,j+1),(8,j))
            for j in (1,3,5):
                stroke((0,j),(3,j))
        elif i==7:
            stroke((-7,2),(4,2),(8,4),(9,2),(7,2),(3,-4),(-4,-4),(-7,2))
            stroke((-4,5),(1,5))
            stroke((-2,5),(-2,2))
        else:
            stroke((-7,-5),(0,6),(7,-5),(-7,-5))
            label('!',u,.115,.008,.0086,'dashGlyph')
    g.part('Armaturen')
    for u in (-.285,.285):
        knob('steel',u,.107,.0045,.001,.005,10)
        box('black',u,.107,.0055,.006,.001,.001)
    for v in (.052,-.014,-.079):
        knob('dashRim',-.263,v,.024,0,.009)
        knob('black',-.263,v,.019,.009,.032)
        knob('dashSwitch',-.263,v,.016,.032,.035)
        box('dashIvory',-.263,v+.011,.0355,.002,.006,.001)
        for u in (.249,.284):
            box('black',u,v,.003,.033,.055,.009,.003)
            box('dashRim',u,v,.011,.026,.046,.013,.003)
            box('dashFace',u,v-.011,.018,.021,.012,.002)
    knob('steel',.136,-.097,.017,0,.009)
    knob('black',.136,-.097,.013,.009,.011)
    box('steel',.136,-.097,.012,.002,.015,.003)

    # Recessed glove compartment, a pair of sliding heater controls, radio
    # blanking plate and ribbed vents with individual direction vanes.
    def trim(u,v,w,h):
        box('black',u,v,.002,w,h,.010,.004,panel)
        box('dashPad',u,v,.006,w-.012,h-.012,.009,.003,panel)
    trim(1.165,.009,.705,.242)
    box('dashFace',1.165,.090,.012,.107,.026,.009,.003,panel)
    box('dashRim',1.165,.096,.019,.098,.013,.013,.004,panel)
    knob('steel',1.165,.072,.010,.011,.019,16,panel)
    trim(.584,.009,.408,.242)
    box('dashSwitch',.651,.055,.014,.218,.108,.011,.004,panel)
    box('black',.651,.089,.020,.183,.020,.005,.002,panel)
    for i,u in enumerate((.418,.461,.504)):
        box('black',u,.009,.013,.022,.187,.007,.002,panel)
        box('dashRim',u,.009,.017,.004,.159,.004,0,panel)
        box('dashSwitch',u,(-.045,.055,.012)[i],.027,.035,.021,.024,.004,panel)
        box('dashIvory',u,(-.045,.055,.012)[i],.040,.023,.002,.001,0,panel)
    for u,v,w,h in ((.651,-.054,.219,.08),(-.394,.014,.094,.16),(1.637,.014,.094,.16)):
        box('dashFace',u,v,.012,w,h,.019,.006,panel)
        for i in range(1,6):
            box('dashRim',u,v+h*(i/6-.5),.023,w-.012,.004,.009,0,panel)
        for i in (-1,0,1):
            box('dashSwitch',u+i*w*.246,v,.021,.004,h-.009,.006,0,panel)
    for x in (-.954,-.429,-.071,.254,.973):
        g.rod('black',(x,1.952,4.294),(x,1.967,4.294),.056,32)
        g.rod('dashRim',(x,1.967,4.294),(x,1.969,4.294),.049,32)
        g.rod('dashFace',(x,1.969,4.294),(x,1.97,4.294),.045,32)
        for i in range(-2,3):
            g.box('dashSwitch',(x,1.972,4.294+i*.015),
                  (2*(.044**2-(i*.015)**2)**.5,.004,.004))

    # Each needle sits between the print and the common glass.
    for name,dial in DIALS.items():
        g.part(name)
        u,v,r=dial[:3]
        a=radians(dial.direction)
        def contour(depth):
            w,tail,tip=(.00115,.004,.031) if name in AUX else (.0021,.013,r-.013)
            return [point(u+x*cos(a)+y*sin(a),v+y*cos(a)-x*sin(a),depth)
                    for x,y in ((-w,-tail),(w,-tail),(.00055,tip),(-.00055,tip))]
        base,tip=contour(HAND_DEPTH-.001),contour(HAND_DEPTH+.001)
        g.face('dashNeedle',base[::-1])
        join('dashNeedle',base,tip)
        g.face('dashNeedle',tip)
