"""Formed diesel reservoirs on the FH16 saddles, in GIANTS studio metres."""
from math import cos, sin, tau
from geometry import COLORS
from cab import rounded, solid

COLORS.update(
    tankAlloy=(.58,.605,.62), tankWeld=(.38,.405,.42),
    tankRubber=(.016,.019,.022), tankBand=(.115,.133,.15),
    tankSteel=(.50,.525,.54), tankCap=(.035,.04,.043),
    tankAmber=(1,.235,.009),
)
# Blender metallic and roughness
PBR = dict(tankAlloy=(.81,.315), tankWeld=(.72,.4), tankRubber=(.01,.67),
           tankBand=(.69,.34), tankSteel=(.89,.23), tankCap=(.07,.42),
           tankAmber=(.13,.18))

# The sender lines land at y=.976. Both bodies share the same end pressing.
HEIGHT = .619606
TANKS = ((1, .093, 1.450, (.429,1.112)), (-1, .368, 1.202, (.625,.975)))


def section(side,z,offset):
    """CCW rounded rectangle. Parallel offsets keep the strap thickness even."""
    radius = .148 + offset
    for corner,(u,v) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for step in range(13):
            a = tau*(corner+step/12)/4
            yield (side*.8495+u*.1985+radius*cos(a), HEIGHT+v*.208+radius*sin(a), z)


def loft(g,side,key,profile,close=False):
    rings = [list(section(side,z,d)) for z,d in profile]
    if close:
        g.face(key,rings[0][::-1])
        g.face(key,rings[-1])
    for a,b in zip(rings,rings[1:]):
        for i in range(len(a)):
            g.face(key,[a[i-1],a[i],b[i],b[i-1]])


def shell(g,side,start,end):
    # Recessed end panel, raised pressing and rolled shoulder.
    lip = [(.008,-.060),(.007,-.055),(.002,-.049),(0,-.043),
           (0,-.033),(.002,-.022),(.008,-.012),(.017,-.004),(.029,0)]
    loft(g,side,'tankAlloy',[(start+z,d) for z,d in lip]+
         [(end-z,d) for z,d in reversed(lip)],True)
    for seam in (start+.04,end-.04):
        loft(g,side,'tankWeld',[(seam+z,d) for z,d in
             ((-.006,-.001),(-.004,.002),(0,.0035),(.004,.002),(.006,-.001))])


def restraint(g,side,z):
    # Rubber liner visible either side of the folded steel band.
    for key,width,base,top in [('tankRubber',.042,-.001,.005),
                               ('tankBand',.033,.004,.009)]:
        loft(g,side,key,[(z-width,base),(z-width,top-.002),(z-width+.002,top),
                         (z+width-.002,top),(z+width,top-.002),(z+width,base)])
    # Folded foot and bolted tongue at the bottom of the outer face.
    g.box('tankBand',(side*1.204,.453,z),(.018,.082,.074),.005)
    for dz in (-.019,.019):
        g.rod('tankSteel',(side*1.211,.455,z+dz),(side*1.216,.455,z+dz),.012,16)
        g.rod('tankCap',(side*1.216,.455,z+dz),(side*1.224,.455,z+dz),.008,6)
    g.rod('tankSteel',(side*1.213,.482,z-.042),(side*1.213,.482,z+.042),.006)
    # Saddle extension below the tank, tied into the original inner support.
    g.box('tankBand',(side*.829,.243,z),(.342,.026,.084),.005)
    g.box('tankRubber',(side*.829,.257,z),(.33,.009,.078),.002)


def filler(g,side):
    x,z = side*1.085,.785
    def disc(mat,y,h,r):
        g.rod(mat,(x,y,z),(x,y+h,z),r,32)
    disc('tankWeld',.931,.047,.075)
    disc('tankSteel',.978,.014,.066)
    disc('tankRubber',.992,.007,.062)
    disc('tankCap',.999,.028,.064)
    disc('tankRubber',1.027,.003,.052)
    disc('tankSteel',1.030,.003,.016)
    g.box('tankRubber',(x,1.033,z),(.004,.002,.019))
    for i in range(16):
        a = tau*i/16
        u,w = x+.064*cos(a),z+.064*sin(a)
        g.rod('tankCap',(u,1.002,w),(u,1.024,w),.005,8)


def marker_ring(side,z,x,w,h,r):
    return [(side*x,HEIGHT+v,z-side*u) for u,v in rounded(0,0,w,h,r,4)]


def marker(g,side,z):
    # Flanged base directly on the rear strap. The two screws sit outside
    # the lens, in the ears of the moulded housing.
    def ring(x,w,h,r):
        return marker_ring(side,z,x,w,h,r)
    solid(g,'tankRubber',[ring(1.204,.069,.056,.010),ring(1.211,.069,.056,.010)])
    solid(g,'tankCap',[ring(1.210,.131,.058,.015),ring(1.221,.131,.058,.015),
                       ring(1.225,.125,.052,.012)])
    for dz in (-.054,.054):
        g.rod('tankSteel',(side*1.224,HEIGHT,z+dz),(side*1.227,HEIGHT,z+dz),.004,10)
    solid(g,'tankAmber',[ring(1.224,.094,.045,.009),ring(1.231,.094,.045,.009),
                         ring(1.235,.088,.039,.007)])


def markers(g,material):
    """Emit the lit insets only. The caller selects the switchable light group."""
    for side,_,_,straps in TANKS:
        g.face(material,marker_ring(side,straps[0],1.2358,.084,.035,.006))


def build(g):
    for side,start,end,straps in TANKS:
        g.part('TankLinks' if side>0 else 'TankRechts')
        shell(g,side,start,end)
        for z in straps:
            restraint(g,side,z)
        marker(g,side,straps[0])
        filler(g,side)
