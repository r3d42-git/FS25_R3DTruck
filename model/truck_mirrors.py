"""FH16-style planar mirrors on the three original long-cab mounts."""
from math import acos, atan2, cos, degrees, dist, sin

from driving_position import EYE, OFFSET, xyz

# Chassis coordinates. The left head looks through the main window, the
# right pair through the quarter light, clear of the vertical division bar.
#             glass centre,          centre ray target,   height, curvature radius
MIRRORS = {
    'mirrorLeft':       (( 1.454,2.462,3.952), ( 1.86,1.24,-6.8), .416, 5.2),
    'mirrorRight':      ((-1.454,2.553,4.111), (-1.84,1.18,-7.2), .410, 4.5),
    'mirrorRightLower': ((-1.454,2.232,4.111), (-1.99, .42,1.06), .205, .69),
}
SHADER = 'shaders/mirrorShader.xml'
FILE_ID = '101'


def direction(a,b):
    return tuple((y-x)/dist(a,b) for x,y in zip(a,b))


def orientation(name):
    origin,target,_,_=MIRRORS[name]
    # The surface normal bisects directions to the eye and the reflected scene.
    bisector=[a+b for a,b in zip(direction(origin,EYE),direction(origin,target))]
    x,y,z=direction((0,0,0),bisector)
    return -acos(y),atan2(-x,-z)


def axes(pitch,yaw):
    # Local +Y is the reflection normal of the original FH16 mirror shapes.
    a,b,c,d=cos(pitch),sin(pitch),cos(yaw),sin(yaw)
    return ((c,0,-d),(b*d,a,b*c),(a*d,-b,a*c))


def build(g,side,rounded,band):
    """The mounting arms still use cab.py's pre-fit sheet coordinates."""
    for name,(center,_,height,radius) in MIRRORS.items():
        if side*center[0]<0:
            continue
        right,normal,up=axes(*orientation(name))

        def point(u,v,depth):
            x,y,z=(center[i]+right[i]*u+normal[i]*depth+up[i]*v for i in range(3))
            return x,1.77+(y-1.75)/.855,z

        # A continuous opaque back, rolled rim and recessed rubber seal.
        g.part('Spiegel')
        lip=-.004 if name.endswith('Lower') else .001
        for i,(width,h,r,depth) in enumerate((
            (.157,height-.067,.030,-.122),(.205,height-.019,.039,-.110),
            (.224,height,.047,-.086),(.224,height,.047,-.006),
            (.218,height-.006,.044,lip),(.194,height-.030,.032,lip),
            (.194,height-.030,.032,-.018))):
            row=[point(u,v,depth) for u,v in rounded(0,0,width,h,r)]
            if i:
                band(g,'black' if i<5 else 'cabGasket',row,last)
            else:
                g.face('black',row)
            last=row
        # The lower glass has a shorter radius to show the near wheel track.
        g.part(name)
        for i in range(1,7):
            row=[]
            for x,z in rounded(0,0,.196,height-.028,.033):
                u,v=x*i/6,z*i/6
                row.append(point(u,v,-(u*u+v*v)/(2*radius)))
            if i==1:
                g.face('cabMirror',row[::-1])
            else:
                band(g,'cabMirror',last,row)
            last=row
        g.part('Spiegel')
