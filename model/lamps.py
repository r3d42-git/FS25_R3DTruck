"""Recessed halogen optics and rear combination lamps. All dimensions in metres."""
from math import cos, sin, sqrt, tau

from geometry import COLORS

COLORS.update(
    opticChrome=(.52,.56,.58), opticShade=(.23,.25,.26),
    opticBright=(.83,.87,.91), opticBulb=(.96,.89,.73),
    opticGlass=(.76,.85,.89,.20),
    ruby=(.43,.006,.009), rubyShade=(.21,.003,.006), amberShade=(.67,.17,.003),
    rubyGlass=(.64,.006,.008,.38), amberGlass=(1,.32,.004,.37),
    rubyFlash=(1,.058,.032), amberFlash=(1,.62,.074),
    litTop=(1,.96,.85), litAux=(1,.975,.90), litTail=(.85,.008,.005), litBrake=(1,.028,.009),
    litTurnLeft=(1,.36,.008), litTurnRight=(1,.36,.008),
    litWorkFront=(1,.97,.86), litWorkRear=(1,.97,.86))


def _optic(g, x, y, z, width, height, work=None):
    """The local depth coordinate is zero at the outer edge of the mirror."""
    sign = 1 if z > 0 else -1
    w, h = width/2, height/2
    depth = .035 if work else .052

    def point(u,v,d):
        return x+sign*u, y+v, z+sign*d

    def ring(a,b,r,d):
        points = []
        for i,(u,v) in enumerate(((a-r,b-r),(-a+r,b-r),(-a+r,-b+r),(a-r,-b+r))):
            for j in range(5):
                t = (i+j/4)*tau/4
                points.append(point(u+r*cos(t), v+r*sin(t), d))
        return points

    def join(a,b,mat):
        for i in range(len(a)):
            g.face(mat,[a[i-1],a[i],b[i],b[i-1]])

    rim = ring(w,h,.012,0)
    if work:
        # Keep the entire reflector ahead of the cab's solid eaves.
        back = ring(w+.008,h+.008,.016,-.11)
        g.face('black',back[::-1])
        for a,b,r,d,mat in [
                (.015,.015,.020,-.074,'black'),(.015,.015,.020,-.008,'black'),
                (.011,.011,.016,.001,'rubber'),(.003,.003,.014,.001,'black')]:
            edge = ring(w+a,h+b,r,d)
            join(back,edge,mat)
            back = edge
        join(back,rim,'steel')
        g.face(work,ring(w,h,.012,.003))

    # From a circular socket to a rounded rectangular aperture. The lower
    # facets catch the sky while the upper row reflects the darker ground.
    outer = rim
    for f in (.80,.60,.40,.22,0):
        edge = ring(.010+(w-.010)*f,.010+(h-.010)*f,
                    .010+.002*f,-depth*(1-f*f))
        for i,p in enumerate(outer):
            u,v,_ = p
            mid = (v+outer[i-1][1])/2-y
            mat = 'opticBright' if mid < -.28*h else 'opticShade' if mid > .32*h else 'opticChrome'
            g.face(mat,[outer[i-1],p,edge[i],edge[i-1]])
        outer = edge
    g.face('steel',outer)
    g.rod('steel',point(0,0,-depth),point(0,0,-.021),.008,12)
    g.rod('opticBulb',point(0,0,-.021),point(0,0,-.010),.006,12)
    g.rod('opticChrome',point(0,0,-.010),point(0,0,-.009),.004,12)

    # Narrow flutes across the clear cover, clipped to its rounded corners.
    # Peak stays < 3 mm in front of the rim, under the switched overlay.
    def strip(u,d):
        v = h-.012+sqrt(max(0,.012**2-max(0,abs(u)-w+.012)**2))
        return point(u,-v,d),point(u,v,d)

    n = round(width/.007)
    a,b = strip(-w,.0003)
    for i in range(1,2*n+1):
        c,e = strip(-w+w*i/n,.0016 if i%2 else .0003)
        g.face('opticGlass',[a,c,e,b])
        a,b = c,e
    for v in (-.48*h, .42*h):
        g.box('opticGlass',point(0,v,.0019),(width-.002,.0016,.0004))
    if work:
        for side in (-1,1):
            g.rod('black',point(side*(w+.002),0,-.003),point(side*(w+.002),0,.0036),.005,8)
