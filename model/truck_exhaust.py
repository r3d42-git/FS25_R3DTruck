"""Right-hand silencer outlets. Chassis coordinates, +Y up, -X to the right."""
from math import cos, sin, tau, radians


SHORT, STACK, FLAP = 'Endrohr', 'Hochrohr', 'Auspuffklappe'
X, Z, TOP = -.955, 2.003, 3.405
HINGE = (X+.086, TOP+.008, Z)
ANGLE = -82
BEND = radians(69)
EFFECT = '$data/effects/exhaust/exhaust.i3d'
PIPE, BRUSH, RIM, SOOT = 'exhaustSteel','exhaustSatin','exhaustEdge','exhaustSoot'
MATERIALS = {PIPE:(.225,.222,.21), BRUSH:(.362,.373,.385),
             RIM:(.58,.585,.57), SOOT:(.009,.008,.007)}
SIDES = 48


def elbow(angle,extension=0):
    # From the underside of the can, around a mandrel bend, then 21 deg down.
    return (-1.107-.112*(1-cos(angle))-extension*sin(angle),
            .401-.112*sin(angle)-extension*cos(angle),1.799)


EXTENSION = .125
TIP = elbow(BEND,EXTENSION)
OUTLETS = ((SHORT,'smokeSide',TIP,(0,0,111),.31),
           (STACK,'smokeTop',(X,TOP,Z),(0,0,0),.78))


def ring(origin,r,angle=None):
    x,y,z=origin
    for i in range(SIDES):
        a=tau*i/SIDES
        if angle is None:
            yield x+r*sin(a),y,z+r*cos(a)
        else:
            yield x+r*cos(a)*cos(angle),y-r*cos(a)*sin(angle),z+r*sin(a)


def join(g,mat,a,b):
    for i in range(SIDES):
        g.face(mat,[a[i-1],a[i],b[i],b[i-1]])


def profile(g,mat,sections):
    it=iter(sections)
    last=list(next(it))
    for section in it:
        current=list(section)
        join(g,mat,last,current)
        last=current


def collar(g,mat,y,h,r,inner=.062):
    edge=min(.003,h*.2,(r-inner)*.4)
    profile(g,mat,(ring((X,v,Z),w) for v,w in (
        (y,inner),(y,r-edge),(y+edge,r),(y+h-edge,r),(y+h,r-edge),(y+h,inner))))


def short_pipe(g):
    g.part(SHORT)
    def end(t,r):
        return ring(elbow(BEND,t),r,BEND)
    profile(g,PIPE,[ring(elbow(BEND*i/14),.064,BEND*i/14) for i in range(15)]+[end(EXTENSION-.010,.064)])
    # Rolled edge and a continuous soot-lined bore back into the bend.
    profile(g,RIM,[end(EXTENSION+t,r) for t,r in ((-.010,.064),(-.007,.066),(-.002,.066),(0,.064),(0,.060))])
    profile(g,SOOT,[end(EXTENSION,.060)]+[ring(elbow(BEND*i/14),.060,BEND*i/14) for i in range(14,-1,-1)])
    g.face(SOOT,list(ring(elbow(0),.060,0)))
    profile(g,BRUSH,[end(t,r) for t,r in ((.018,.063),(.021,.069),(.048,.069),(.051,.063))])
    for dz in (-.009,.009):
        g.box(PIPE,(-1.211,.327,1.860+dz),(.043,.027,.009),.003)
    g.rod(RIM,(-1.213,.327,1.842),(-1.213,.327,1.878),.007,6)


def shield(g):
    # Open rolled heat shield. Actual through-slots show the darker tube.
    r=.094
    def p(a,y,radius=r):
        return X+radius*sin(a),y,Z+radius*cos(a)
    for col in range(16):
        a=tau*(col+.5)/16
        half=tau/32
        for row in range(11):
            y=1.414+.116*row
            # Rounded vertical slot with a narrow reveal on the cut edge.
            slot=[(-.103,-.033),(-.073,-.040),(0,-.043),(.073,-.040),(.103,-.033),
                  (.103,.033),(.073,.040),(0,.043),(-.073,.040),(-.103,.033)]
            box=[(-half,-.033),(-half,-.058),(0,-.058),(half,-.058),(half,-.033),
                 (half,.033),(half,.058),(0,.058),(-half,.058),(-half,.033)]
            outer=[p(a+u,y+v) for u,v in box]
            cut=[p(a+u,y+v) for u,v in slot]
            edge=[p(a+u,y+v,r-.002) for u,v in slot]
            for i in range(len(cut)):
                g.face(BRUSH,[outer[i-1],outer[i],cut[i],cut[i-1]])
                g.face(PIPE,[cut[i-1],cut[i],edge[i],edge[i-1]])
    for y in (1.330,2.630):
        collar(g,RIM,y,.029,.097,.083)
        collar(g,PIPE,y+.006,.016,.085)
        # Welded stand-offs against the pressed rear panel.
        g.box('truckRahmenlack',(X,y+.015,2.181),(.114,.112,.050),.005)
        g.box(PIPE,(X,y+.015,2.122),(.054,.028,.082),.004)
        for dx in (-.043,.043):
            g.rod(RIM,(X+dx,y+.015,2.161),(X+dx,y+.015,2.148),.008,6)


def stack(g):
    g.part(STACK)
    def tube(y,r):
        return ring((X,y,Z),r)
    profile(g,PIPE,[tube(.975,.064),tube(2.717,.064)])
    profile(g,BRUSH,[tube(2.717,.064),tube(TOP-.008,.064)])
    profile(g,RIM,[tube(TOP+h,r) for h,r in ((-.008,.064),(-.005,.066),(-.002,.066),(0,.064),(0,.060))])
    profile(g,SOOT,[tube(TOP,.060),tube(TOP-.27,.060)])
    g.face(SOOT,list(tube(TOP-.27,.060)))
    collar(g,PIPE,.982,.036,.101)
    for i in range(6):
        x,z=X+.085*sin(tau*i/6),Z+.085*cos(tau*i/6)
        g.rod(RIM,(x,1.017,z),(x,1.026,z),.008,6)
    for i in range(13):
        collar(g,PIPE,1.065+i*.014,.012,.072)
    for y in (1.030,1.250,2.688,TOP-.056):
        collar(g,RIM,y,.026,.07)
        g.box(PIPE,(X-.069,y+.013,Z),(.017,.020,.032),.003)
        g.rod(RIM,(X-.070,y+.013,Z-.022),(X-.070,y+.013,Z+.022),.005,8)
    shield(g)
    # Fixed ears and pivot pin, offset to the inboard side of the stack.
    for dz in (-.024,.024):
        g.rod(PIPE,(X+.065,TOP-.041,Z+dz),(HINGE[0],HINGE[1],Z+dz),.008,12)
    g.rod(RIM,(HINGE[0],HINGE[1],Z-.038),(HINGE[0],HINGE[1],Z+.038),.008,12)
    # Local zero is closed. Negative rotation about Z lifts the outboard rim.
    g.part(FLAP)
    def lid(y,r):
        return ring((X-HINGE[0],y,Z-HINGE[2]),r)
    profile(g,BRUSH,[lid(y,r) for y,r in ((-.007,.072),(-.003,.072),(.002,.067),(.007,.032))])
    g.face(PIPE,list(lid(-.007,.072))[::-1])
    g.face(BRUSH,list(lid(.007,.032)))
    g.rod(PIPE,(0,0,-.017),(0,0,.017),.013,20)
    g.box(PIPE,(.002,.003,0),(.099,.012,.025),.003)
    g.box(BRUSH,(.045,.001,0),(.027,.024,.044),.005)


def build(g):
    from geometry import COLORS
    COLORS.update(MATERIALS)
    short_pipe(g)
    stack(g)
