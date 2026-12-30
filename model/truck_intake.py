"""Optional left dry air cleaner, connected to the FH intake on the cab back."""
from math import sin,cos,tau

from truck_exhaust import ring,profile,SIDES,RIM,SOOT

PART='Luftfilter'
X,Z=.904,1.956
BODY='airCleaner'
TOP=3.375


def build(g):
    from geometry import COLORS
    COLORS[BODY]=(.039,.042,.044)
    g.part(PART)

    def lathe(key,*sections):
        profile(g,key,(ring((X,y,Z),r) for y,r in sections))

    def band(y,r,w,mat):
        lathe(mat,(y,r-.006),(y+.002,r),(y+w-.002,r),(y+w,r-.006))

    # From the rectangular black intake on the left through a swept elbow
    # to the lower cone of the filter. Local tangent starts at -Z and ends +Y.
    def bend(a):
        for i in range(SIDES):
            phi=tau*i/SIDES
            radius=.127+.072*cos(phi)
            yield X+.072*sin(phi),1.532-radius*cos(a),Z+.127-radius*sin(a)
    profile(g,BODY,[[(x,y,2.156) for x,y,z in bend(0)]]+
            [bend(tau*i/64) for i in range(17)]+[ring((X,1.65,Z),.072)])
    g.rod('rubber',(X,1.405,2.103),(X,1.405,2.145),.079,32)
    g.rod('tankBand',(X,1.405,2.106),(X,1.405,2.120),.081,32)
    for i in range(5):
        band(1.547+i*.014,.077,.010,'rubber')

    # Drawn steel canister, removable lower cup, lock seam and over-centre clips.
    lathe(BODY,(1.632,.071),(1.639,.095),(1.675,.146),(1.689,.155),
          (2.196,.155),(2.207,.151),(2.219,.134),(2.232,.091),(2.244,.081),
          (2.283,.081),(2.286,.076),(3.206,.076))
    band(1.638,.097,.015,'tankBand')
    band(1.775,.164,.022,'tankBand')
    band(2.175,.161,.014,BODY)
    for side in (-1,1):
        x=X+side*.155
        g.box('tankBand',(x,1.775,Z),(.021,.110,.038),.005)
        g.box('tankSteel',(x+side*.012,1.788,Z),(.010,.060,.023),.003)
        for y in (1.750,1.814):
            g.rod(RIM,(x+side*.013,y,Z-.023),(x+side*.013,y,Z+.023),.005,8)

    # Two padded straps on short stand-offs, plus a steady for the snorkel.
    for y,r in ((1.85,.155),(2.108,.155),(2.84,.076)):
        band(y-.022,r+.005,.044,'rubber')
        band(y-.016,r+.010,.032,'tankBand')
        g.box('truckRahmenlack',(X,y,2.180),(.120,.101,.049),.005)
        start=Z+r-.006
        g.box('tankBand',(X,y,(start+2.17)/2),(.052,.031,2.17-start),.004)
        for dx in (-.044,.044):
            g.rod('tankSteel',(X+dx,y,2.16),(X+dx,y,2.148),.008,6)
        g.box('tankBand',(X,y,Z-r-.010),(.065,.033,.016),.004)
        for dx in (-.021,.021):
            g.rod('tankSteel',(X+dx,y,Z-r-.012),(X+dx,y,Z-r-.024),.006,6)

    # Downturned rain hood, recessed black annulus and slatted intake cage.
    band(2.258,.086,.016,'tankSteel')
    band(3.147,.082,.016,'tankBand')
    lathe(BODY,(3.18,.076),(3.20,.105),(3.205,.121),(3.219,.121),(3.221,.105))
    lathe(SOOT,(3.218,.108),(3.316,.108))
    for i in range(32):
        a=tau*i/32
        x,z=X+.114*sin(a),Z+.114*cos(a)
        g.rod(BODY,(x,3.217,z),(x,3.317,z),.004,6)
    for y in (3.238,3.259,3.280,3.301):
        band(y,.118,.006,BODY)
    lathe(BODY,(3.305,.108),(3.302,.137),(3.306,.144),(3.323,.144),
          (3.337,.135),(3.354,.104),(3.365,.044),(3.365,.013))
    g.rod('tankBand',(X,3.361,Z),(X,TOP,Z),.014,8)
