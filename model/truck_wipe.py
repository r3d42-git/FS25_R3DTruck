"""Paired lower-mounted wipers on the raked classic cab windscreen."""
from math import atan, cos, sin, degrees, radians, hypot

SCRIPT='R3DTruckWipe.lua'
SHADER='r3dTruckWipeShader.xml'
ARMS={'WischerLinks':.720,'WischerRechts':-.160}
# Finished cab space. The spindle origin lies on the extended plane of
# the glass, 13 mm below the sill before vertical cab fitting.
RAKE=(4.635-4.31)/(3.09-1.77)
TILT=-atan(RAKE/.855)
C,S=cos(TILT),sin(TILT)
Y=1.65+(2.073-.013-1.77)*.855+.055+.045
Z=4.635-(2.073-.013-1.77)*RAKE-.009
OFFSET=.092
INNER,OUTER=.108,.760
STROKE=100
ANIM='wiperFrontAnim'


def build(g):
    import cab
    assert abs(cab.nose(cab.SILL-.013)-.009-Z)<1e-6
    assert abs(cab.RAKE-RAKE)<1e-6
    for name,x in ARMS.items():
        def at(r,h,d):
            return x-r,Y+C*h-S*d,Z+S*h+C*d
        g.part('Scheibenwischer')
        g.rod('black',at(0,0,-.004),at(0,0,.033),.029,20)
        g.rod('grey',at(0,0,.032),at(0,0,.045),.013,16)
        g.part(name)
        g.rod('black',at(0,0,.040),at(0,0,.060),.022,16)
        g.rod('grey',at(0,0,.060),at(0,0,.065),.011,6)
        mid=(INNER+OUTER)/2
        cab.line(g,'black',[at(0,0,.049),at(.24,OFFSET,.045),at(mid,OFFSET,.040)],.010)
        g.box('grey',at(mid,OFFSET,.031),(.043,.020,.023),.003,TILT)
        g.box('cabGasket',at(mid,OFFSET,.005),(OUTER-INNER,.005,.009),.001,TILT)
        g.box('black',at(mid,OFFSET,.012),(OUTER-INNER,.014,.006),.002,TILT)
        for side in (-1,1):
            joint=mid+side*.158
            g.rod('cabFlute',at(mid,OFFSET,.030),at(joint,OFFSET,.023),.005)
            for direction in (-1,1):
                g.rod('cabFlute',at(joint,OFFSET,.023),at(joint+direction*.108,OFFSET,.014),.0035)
