"""Frame-mounted rear PTO. GIANTS owns the driven implement's telescopic shaft."""
from math import cos, sin, tau


SCRIPT='R3DTruckPto.lua'
MOUNT='Zapfwelle'
COVER='Zapfwellenschutz'
HIGH,LOW=1.010,.615
PLANE=-1.490
STUB=-.115


def build(g):
    from geometry import COLORS
    COLORS['ptoYellow']=(.94,.53,.024)
    paint='truckRahmenlack'
    # Gearbox behind the two guides. Both carriage positions bear on it.
    g.part('Hecktraeger')
    g.box(paint,(0,.811,-1.426),(.176,.544,.125),.012)
    for x in (-.074,.074):
        g.box('steel',(x,.810,-1.490),(.012,.521,.008),.002)
    g.part(MOUNT)
    g.box(paint,(0,0,-.010),(.172,.146,.028),.008)
    for x in (-.065,.065):
        for y in (-.052,.052):
            g.rod('steel',(x,y,-.021),(x,y,-.034),.010,6)
    for mat,r,a,b in ((paint,.062,-.023,-.043),('steel',.051,-.043,-.050),
                      ('black',.040,-.050,-.054),('steel',.029,-.054,-.070)):
        g.rod(mat,(0,0,a),(0,0,b),r,32)
    # Folded guard over the coupling bell, open below.
    g.box(paint,(0,.087,-.071),(.174,.009,.138),.003)
    for side in (-1,1):
        g.box(paint,(side*.083,.057,-.070),(.008,.061,.137),.002)
        g.rod('steel',(side*.066,.078,-.024),(side*.066,.091,-.024),.006,6)
    # This cover is only removed by the PTO input, never by a plain drawbar.
    g.part(COVER)
    g.rod('black',(0,0,-.065),(0,0,-.079),.031,24)
    g.rod('ptoYellow',(0,0,-.078),(0,0,-.147),.026,32)
    for i in range(12):
        x,y=.026*cos(tau*i/12),.026*sin(tau*i/12)
        g.rod('ptoYellow',(x,y,-.091),(x,y,-.137),.002,6)
    g.rod('ptoYellow',(0,0,-.146),(0,0,-.151),.023,24)
