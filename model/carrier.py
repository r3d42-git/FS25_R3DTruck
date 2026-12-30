"""Rear cab connection rail. Coordinates in metres, GIANTS +Z forward."""
from math import cos, sin, tau, radians

# build.py also imports this table outside Blender. Only the game anchors
# include the height of the chassis origin above the studio floor.
OFFSET = .296394
ANCHORS = {
    293: (.076, 2.160 + OFFSET, 2.046),
    296: (-.076, 2.160 + OFFSET, 2.046),
    299: (-.220, 2.182 + OFFSET, 2.036),
    303: (.220, 2.182 + OFFSET, 2.036),
}


def hose(g, color, side):
    """Sweep a continuous hose from the feed through the coil to its dock."""
    from mathutils import Vector
    path = []

    def bend(a, b, c, d):
        a,b,c,d = map(Vector,(a,b,c,d))
        for i in range(12):
            t = i/12
            path.append(a*(1-t)**3 + b*(3*t*(1-t)**2) + c*(3*t*t*(1-t)) + d*t**3)

    # Enter the winding tangentially. The loose end returns outside the
    # winding, leaving the space between both electrical sockets accessible.
    bend((.220,2.182,2.036),(.220,2.242,1.954),(.220,2.208,1.867),(.220,2.154,1.883))
    bend((.220,2.154,1.883),(.220,2.082,1.905),(.220,2.066,2.056),(.220,2.020,1.940))
    for k in range(120):
        t = tau*k/16
        path.append(Vector((.274-.054*cos(t),2.020-.002*k,1.940-.054*sin(t))))
    bend((.328,1.780,1.940),(.328,1.771,2.041),(.430,1.708,2.038),(.430,1.771,1.956))
    bend((.430,1.771,1.956),(.430,1.837,1.870),(.430,1.997,1.880),(.430,2.043,1.958))
    path.append(Vector((.430,2.072,2.007)))

    sweep(g,color,side,path)


SEGMENTS = 10


def connected(g, preview=False):
    """Two leads and eight complete turns. Lua moves each along its own +Z."""
    from mathutils import Vector
    for color,side in (('airRed',-1),('airYellow',1)):
        if not preview:
            for i in range(SEGMENTS):
                g.part(f'{color}_coil_{i:02d}')
                if i in (0, SEGMENTS-1):
                    path = [Vector((0,0,z)) for z in (0,.15625)]
                else:
                    # The bottom of each turn is the pivot. Bring both ends
                    # onto the local axis, even as the winding ramps in/out.
                    path = []
                    for j in range(25):
                        t = j/24
                        a = t if i == 1 else 1-t if i == SEGMENTS-2 else 1
                        r = .052*a*a*(3-2*a)
                        path.append(Vector((r*sin(tau*t),.052*a-r*cos(tau*t),.1171875*t)))
                # Extend by a few millimetres along each tangent to hide seams.
                if i:
                    path.insert(0,path[0]+.005*(path[0]-path[1]).normalized())
                if i < SEGMENTS-1:
                    path.append(path[-1]+.005*(path[-1]-path[-2]).normalized())
                sweep(g,color,side,path)
            continue
        # The static studio study uses the continuous relaxed span.
        g.part(color+'_coil')
        path=[]
        for i in range(193):
            t=i/192
            phase=8*tau*(t-.125)/.75
            a=max(0,min(1,(min(t,1-t)-.125)/.09))
            radius=.052*a*a*(3-2*a)
            path.append(Vector((radius*cos(phase),radius*sin(phase)-.095*4*t*(1-t),1.25*t)))
        sweep(g,color,side,path)


def sweep(g,color,side,path):
    from mathutils import Vector
    # Parallel transport keeps the cross section stable through the bends.
    u = Vector((1,0,0))
    for i,p in enumerate(path):
        axis = (path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
        v = axis.cross(u).normalized()
        u = v.cross(axis)
        ring = []
        for j in range(8):
            t = side*tau*j/8
            x,y,z = p + .009*(u*cos(t)+v*sin(t))
            ring.append((x*side,y,z))
        if i:
            for j in range(8):
                g.face(color,(prev[j-1],prev[j],ring[j],ring[j-1]))
        prev = ring


def build(g):
    from geometry import COLORS
    from mathutils import Vector

    COLORS.update(airYellow=(.97,.55,.009),airRed=(.72,.026,.015))
    g.part('Leitungstraeger')
    # Folded steel rail on two stand-offs spanning the rear panel ribs.
    g.box('cabFlute',(0,2.145,2.118),(1.095,.157,.034),.010)
    for y in (2.070,2.220):
        g.box('steel',(0,y,2.101),(1.090,.012,.027),.004)
    for side in (-1,1):
        x = side*.496
        g.box('cabGasket',(x,2.145,2.177),(.077,.235,.026),.008)
        g.box('steel',(x,2.145,2.147),(.060,.215,.040),.007)
        for y in (2.099,2.191):
            g.rod('silver',(x,y,2.104),(x,y,2.093),.011,6)

    # Fixed feeds behind the parked leads. The chassis ends return through
    # rubber sleeves into the existing stand-offs below the rear panel.
    for side,x,z in ((-1,-.34,2.082),(1,.378,2.105)):
        a=side*.073
        g.rod('steel',(a,2.074,2.115),(a,2.034,2.115),.029,8)
        g.rod('cabGasket',(a,2.040,2.115),(a,1.595,2.115),.020)
        last=Vector((a,1.595,2.115))
        for i in range(1,13):
            t=i/12
            point=Vector((a+(x-a)*t*t*(3-2*t),1.595-.44*t,2.115+(z-2.115)*t))
            g.rod('cabGasket',last,point,.020,8)
            last=point
        g.rod('cabFlute',last,(x,1.06,z),.029)
        g.rod('steel',(x,1.16,z),(x,1.174,z),.030)
    g.box('steel',(0,1.822,2.145),(.243,.035,.092),.006)
    for x in (-.11,.11):
        g.rod('silver',(x,1.822,2.106),(x,1.822,2.090),.009,6)

    for num,(x,y,z) in ANCHORS.items():
        side = 1 if x>0 else -1
        origin = Vector((x,y-OFFSET,z))
        g.part('Leitungstraeger')
        if num in (293,296):
            # GIANTS electric DEFAULT has a 35.2 mm insert, a 41.6 mm
            # shoulder and 19.53 mm insertion depth. Leave the bore open.
            from cab import band
            g.rod('steel',(x,origin.y,2.105),(x,origin.y,2.092),.033,24)
            g.rod('cabDark',(x,origin.y,2.093),(x,origin.y,z+.022),.025,24)
            def rim(r,d):
                return [(x-r*cos(i*tau/24),origin.y+r*sin(i*tau/24),z+d) for i in range(24)]
            last=rim(.025,.023)
            for radius,depth in [(.025,.003),(.023,0),(.019,0),(.0185,.001),(.0185,.022)]:
                ring=rim(radius,depth)
                band(g,'cabGasket',last,ring)
                last=ring
            g.part('electric01_contacts' if num==293 else 'electric02_contacts')
            g.rod('cabDark',origin+Vector((0,0,.022)),origin+Vector((0,0,.006)),.0184,24)
            for k in range(7):
                t=k*tau/6
                r=.0097 if k<6 else 0
                a,b=x+r*cos(t),origin.y+r*sin(t)
                g.rod('steel',(a,b,z+.006),(a,b,z+.003),.0025,10)
                g.rod('black',(a,b,z+.003),(a,b,z+.0028),.00155,10)
            continue

        color = 'airRed' if num==299 else 'airYellow'
        angle = radians(36.184689)
        axis = Vector((0,sin(angle),-cos(angle)))
        g.rod('steel',origin-.095*axis,origin-.030*axis,.032,6)
        g.rod(color,origin-.033*axis,origin-.008*axis,.027)
        g.rod('silver',origin-.009*axis,origin,.021)
        # Permanent cradle and removable coupling with a rubber strain relief.
        x = side*.430
        g.rod('steel',(x,2.129,2.104),(x,2.129,2.054),.038)
        g.rod('cabGasket',(x,2.129,2.055),(x,2.129,2.042),.031)
        g.part(color+'_detached')
        g.rod('cabGasket',origin-.003*axis,origin+.032*axis,.015)
        g.rod('silver',(x,2.129,2.047),(x,2.129,2.004),.035,8)
        g.box(color,(x,2.130,2.000),(.073,.054,.021),.008)
        g.rod('steel',(x,2.116,2.024),(x,2.075,2.009),.021,6)
        g.rod('cabGasket',(x,2.082,2.013),(x,2.052,1.974),.015)
        hose(g,color,side)
