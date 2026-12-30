"""Long cab, low seating position, two-spoke wheel and sleeper in chassis space."""
from math import pi, tau, sin, cos, copysign
from geometry import COLORS
from emblem import badge
from driving_position import WHEEL, RADIUS, SEAT_TOP, LINER, RIB_DEPTH, wheel_point
import classic_dash

COLORS.update(saddle=(.223,.071,.032), welt=(.088,.025,.009), oat=(.54,.375,.235),
              sand=(.39,.246,.137), headliner=(.685,.55,.37), wovenBrown=(.148,.082,.041),
              boot=(.042,.035,.029), enamel=(.009,.011,.014), piping=(.46,.236,.109))


def bridge(g,mat,a,b):
    for i in range(len(a)):
        g.face(mat,(a[i-1],a[i],b[i],b[i-1]))


def seat_pad(g,x,y,z,w,h,depth,angle,trim=.032):
    # A softly crowned cushion in XY. Its local +Z points out of the cloth.
    def signed(v):
        return copysign(abs(v)**.36,v)
    def ring(inset,d):
        points=[]
        for i in range(40):
            a=tau*i/40
            u,v=signed(cos(a))*(w/2-inset),signed(sin(a))*(h/2-inset)
            points.append((x+u,y+v*cos(angle)-d*sin(angle),z+v*sin(angle)+d*cos(angle)))
        return points
    last=ring(trim,-depth)
    g.face('saddle',last[::-1])
    for material,inset,d in [('saddle',.011,-depth+.012),('saddle',0,-depth+.034),
                             ('saddle',.001,-.034),('saddle',.006,-.019),('saddle',.018,-.009),
                             ('saddle',trim-.005,-.004),('welt',trim-.003,-.002),
                             ('welt',trim,-.005),('cabCloth',trim+.026,-.001),
                             ('cabCloth',trim+.047,0)]:
        row=ring(inset,d)
        bridge(g,material,last,row)
        last=row
    g.face('cabCloth',last)


def seats(g):
    g.part('Polster')
    for s in (-1,1):
        x=s*WHEEL[0]
        g.box('boot',(x,1.525,3.36),(.447,.17,.421),.021)
        for i in range(4):
            g.box('rubber',(x,1.57+i*.029,3.36),(.466,.026,.434),.011)
        for side in (-1,1):
            g.box('steel',(x+side*.185,1.678,3.35),(.032,.035,.477),.005)
        seat_pad(g,x,SEAT_TOP,3.393,.554,.528,.128,-pi/2,.045)
        seat_pad(g,x,2.009,3.15,.539,.613,.132,-.142,.044)
        for side in (-1,1):
            u=x+side*.28
            g.rod('black',(u,1.72,3.185),(u,1.931,3.126),.029,10)
            g.rod('steel',(u,1.8,3.16),(u+side*.031,1.8,3.16),.017,10)
            g.box('black',(u,1.937,3.325),(.069,.055,.405),.024)
            g.box('rubber',(u,1.962,3.333),(.067,.016,.385),.007)
        if s<0:
            for d in (-.11,.11):
                g.rod('steel',(x+d,2.271,3.044),(x+d,2.39,3.044),.012)
            seat_pad(g,x,2.44,3.144,.459,.209,.172,-.10,.033)


def steering(g):
    # The donor steering node turns around local Y. The column points from
    # the hub down and forward, perpendicular to the plane of the wheel.
    p=wheel_point
    g.part('Lenksaeule')
    def axis(mat,h1,h2,r):
        g.rod(mat,p(0,h1,0),p(0,h2,0),r,32)
    axis('boot',-.755,-.109,.046)
    for i in range(7):
        axis('black',-.322+.027*i,-.307+.027*i,.057)
    axis('rubber',-.148,-.064,.06)
    axis('steel',-.083,-.077,.061)
    axis('black',-.077,-.045,.045)
    g.rod('enamel',p(.047,-.111,0),p(.198,-.094,-.01),.009)
    g.rod('black',p(.153,-.099,-.007),p(.2,-.094,-.01),.018)
    g.part('Lenkrad')
    # The rim is a continuous elliptical tube, without individual rod ends.
    def turn(mat,profile,n=48):
        for i,(r,h) in enumerate(profile):
            row=[p(-r*cos(tau*j/n),h,r*sin(tau*j/n)) for j in range(n)]
            if i:
                bridge(g,mat,last,row)
            last=row
    turn('enamel',[(RADIUS+.0125*cos(tau*i/16),.014*sin(tau*i/16)) for i in range(17)],88)
    for s in (-1,1):
        last=None
        for x,width,h in [(.028,.039,-.026),(.067,.026,-.024),(.198,.017,-.008),(.226,.023,-.003)]:
            row=[]
            for j in range(12):
                a=tau*j/12
                row.append(p(s*x,h+.010*sin(a),-.18*x+s*width*copysign(abs(cos(a))**.45,cos(a))))
            if last:
                bridge(g,'enamel',row,last)
            last=row
        g.rod('steel',p(s*.066,-.018,-.033),p(s*.206,-.001,-.051),.0025,8)
    turn('black',[(0,-.071),(.041,-.071),(.052,-.052),(.056,-.024),(.051,-.01),(0,-.01)])
    turn('enamel',[(0,-.011),(.047,-.011),(.043,-.004),(.033,.002),(0,.002)])
    turn('silver',[(.026,.002),(.026,.003),(.024,.003),(.024,.002)])
    class Horn:
        def part(self,*args): pass
        def rod(self,*args): pass
        def face(self,mat,points):
            if mat=='silver':
                g.face(mat,[p(-x,.0036+(z-2.628)*.064,y) for x,y,z in points])
    badge(Horn(),0,.115)


def floor(g):
    g.part('Fussraum')
    g.box('boot',(0,1.398,3.126),(2.222,.087,1.75),.03)
    g.box('black',(0,1.333,4.14),(2.242,.069,.655),.022)
    # Inside face of the scuttle hides wiper pins and the outer grab rails.
    g.box('rubber',(0,1.946,4.466),(2.106,.151,.083),.021,-.245)
    g.box('black',(0,2.018,4.466),(2.087,.021,.082),.008)
    g.box('boot',(0,1.519,4.359),(2.219,.388,.183),.045)
    g.box('boot',(0,1.559,3.489),(.65,.326,1.392),.065)
    g.box('wovenBrown',(0,1.718,3.489),(.585,.027,1.055),.013)
    g.box('black',(0,1.746,3.297),(.524,.046,.621),.016)
    g.box('rubber',(0,1.769,3.297),(.487,.008,.588),.003)
    for s in (-1,1):
        for i in range(19):
            g.box('rubber',(s*(.395+i*.034),1.37,4.076),(.022,.008,.415))
        g.box('boot',(s*.687,1.417,3.87),(.722,.08,.134),.018,.562)
    for x,w in ((.755,.082),(.605,.089),(.494,.055)):
        g.rod('black',(x,1.736,4.088),(x,1.469,3.879),.012)
        g.box('rubber',(x,1.469,3.866),(w,.115,.023),.01,.57)
        for j in range(5):
            g.box('black',(x,1.475+.016*(j-2),3.853+.0102*(j-2)),(w-.01,.005,.006),0,.57)
    # Gearstick with a concertina boot, alloy sleeve and range selector.
    for i in range(5):
        h=1.727+i*.019
        g.rod('black',(.178,h,3.765),(.178,h+.017,3.765),.084-i*.0105,24)
    g.rod('rubber',(.178,1.816,3.765),(.203,1.985,3.693),.017)
    g.rod('silver',(.187,1.873,3.74),(.204,1.992,3.69),.019)
    g.rod('enamel',(.204,1.986,3.691),(.21,2.053,3.66),.029,20)
    g.rod('steel',(.21,2.053,3.66),(.21,2.056,3.659),.02,20)
    g.box('black',(.229,2.002,3.69),(.023,.037,.023),.006,.39)
    g.rod('black',(.307,1.682,3.59),(.31,1.852,3.52),.013)
    g.rod('rubber',(.31,1.812,3.539),(.31,1.87,3.512),.02)


HATCH_Z=3.362
HATCH_WIDTH=.596
HATCH_LENGTH=.488


def sleeper(g):
    g.part('Schlafkabine')
    g.box('sand',(0,2.142,2.327),(2.221,1.482,.059),.017)
    for i in range(-10,11):
        x=i*.103
        g.box('oat',(x,2.178,2.367),(.103,.991,.057),.021)
        g.rod('piping',(x,2.627,2.391),(x,2.627,2.401),.009,8)
    for h in (1.576,2.397):
        g.box('welt',(0,h,2.649),(2.176,.108,.563),.033)
        g.box('saddle',(0,h+.016,2.65),(2.17,.102,.573),.029)
        g.box('cabCloth',(0,h+.062,2.648),(2.134,.034,.539),.016)
        g.box('piping',(0,h+.04,2.935),(2.14,.005,.005))
    # Upper berth retaining net, suspended at the front edge.
    for i in range(-20,21):
        u=i*.051
        g.rod('black',(u,2.455,2.943),(u,2.827,2.943),.0019,5)
    for j in range(9):
        y=2.455+j*.0465
        g.rod('black',(-1.032,y,2.943),(1.032,y,2.943),.005 if j in (0,8) else .002,6)
    for x in (-1.023,-.456,.09,.625,1.023):
        g.box('black',(x,2.644,2.949),(.024,.479,.012),.003)
        g.box('steel',(x,2.422,2.959),(.034,.03,.013),.003)
    g.box('headliner',(0,LINER+.012,3.308),(2.21,.024,1.956),.009)
    for j in range(18):
        g.box('headliner',(0,LINER,2.395+j*.101),(2.18,2*RIB_DEPTH,.1),.012)
    g.box('oat',(0,2.861,HATCH_Z),(HATCH_WIDTH,.039,HATCH_LENGTH),.018)
    g.box('sand',(0,2.84,HATCH_Z),(.548,.016,.445),.007)
    g.box('headliner',(0,2.83,HATCH_Z),(.526,.014,.421),.006)
    for s in (-1,1):
        g.box('oat',(s*.17,2.815,HATCH_Z),(.079,.025,.209),.011)
        g.box('black',(s*.545,2.82,4.084),(1.079,.091,.337),.029)
        g.box('rubber',(s*.545,2.772,4.084),(1.022,.02,.275),.009)
        for x in (.094,.996):
            g.rod('steel',(s*x,2.76,3.982),(s*x,2.765,3.982),.007,8)
        g.box('rubber',(s*1.072,2.482,3.874),(.035,.65,.034),.011)
        g.box('black',(s*1.096,2.173,3.515),(.088,.032,.76),.008)
        g.box('sand',(s*1.082,2.84,3.109),(.061,.108,1.502),.021)
        g.box('sand',(s*1.126,1.905,2.739),(.076,.56,.713),.026)
        g.box('sand',(s*1.091,2.496,3.117),(.063,.663,.094),.015)
        g.box('sand',(s*1.092,2.491,2.382),(.069,.662,.067),.019)
        g.box('rubber',(s*1.103,1.804,3.533),(.09,.721,.759),.028)
        g.box('black',(s*1.088,1.697,3.968),(.131,.522,.361),.038)
        g.box('boot',(s*1.043,1.738,3.524),(.04,.331,.657),.019)
        g.box('black',(s*1.009,1.997,3.49),(.088,.063,.428),.023)
        g.box('steel',(s*1.048,2.086,3.339),(.038,.028,.119),.011)
        g.rod('black',(s*1.065,1.835,3.744),(s*1.007,1.835,3.744),.032)
        g.rod('black',(s*1.007,1.835,3.744),(s*1.007,1.754,3.796),.013)
        g.rod('rubber',(s*1.007,1.754,3.796),(s*.967,1.754,3.796),.02)


def build(g):
    floor(g)
    sleeper(g)
    seats(g)
    steering(g)
    classic_dash.build(g)
