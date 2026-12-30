"""Rear rail, automatic pin coupling and K80. Y up, rear towards -Z."""
from math import cos, sin, tau


# Local to chassis (nominal road height). The two heads slide separately,
# with the joint at the pin centre or the top of the K80 ball.
Z = -1.765
RAIL, PIN, BALL = 'Hecktraeger', 'Zugmaul', 'K80'
HEADS = (
    (PIN, 'trailerAttacherJointBack', 'trailer', .825, .44, .99),
    (BALL, 'trailerAttacherJointBackLow', 'trailerLow', .575, .44, .85),
)
# GIANTS supplies the sockets, moving covers and connection reference points.
FACE = -1.596
PORTS = {
    'rearRed': ('airDoubleRed', 'air_red', .316, 1.040),
    'rearYellow': ('airDoubleYellow', 'air_yellow', .216, 1.040),
    'rearPower': ('electric', 'electric_metal', .260, .934),
    'rearIn1': ('hydraulicIn', 'hydraulic01', -.214, 1.040),
    'rearOut1': ('hydraulicOut', 'hydraulic02', -.298, 1.040),
    'rearIn2': ('hydraulicIn', 'hydraulic01', -.214, .937),
    'rearOut2': ('hydraulicOut', 'hydraulic02', -.298, .937),
}
BAR_X = .20


def ball(g,x,y,z,radius,segments):
    """Keep the contact surface smooth down to the shoulder of the neck."""
    from cab import solid
    from mathutils import Vector
    center=Vector((x,y,z))
    rings=[]
    for i in range(-4,7):
        a=tau*i/24
        r=radius*cos(a)
        rings.append([center+Vector((r*cos(tau*j/segments),radius*sin(a),-r*sin(tau*j/segments)))
                      for j in range(segments)])
    tris=g.parts[g.current,'silver']
    start=len(tris)
    solid(g,'silver',rings)
    for i in range(start,len(tris)):
        a,b,c,_=tris[i]
        tris[i]=(a,b,c,tuple((p-center).normalized() for p in (a,b,c)))


def build(g):
    from cab import rounded, solid
    paint='truckRahmenlack'
    g.part(RAIL)
    # Backing plate lies against the recessed Volvo crossmember.
    g.box(paint,(0,.800,-1.471),(.754,.234,.042),.010)
    for side in (-1,1):
        x=side*.128
        g.box(paint,(x,.71,-1.511),(.065,.65,.065),.007)
        g.box('steel',(x,.71,-1.544),(.041,.626,.008),.002)
        for i in range(13):
            y=.41+.05*i
            g.rod('black',(x,y,-1.547),(x,y,-1.550),.010,10)
        # Diagonal brace from the dropped guide to the bottom flange.
        g.rod(paint,(x,.414,-1.506),(x,.699,-1.298),.024,8)
        # Raised socket panels shorten the free hose span at full lock.
        g.box(paint,(side*.264,.986,FACE+.009),(.194,.210,.018),.005)
        for u in (.186,.342):
            g.box(paint,(side*u,.912,-1.534),(.022,.194,.110),.005)
        for y in (.897,1.075):
            for u in (.181,.347):
                g.rod('steel',(side*u,y,FACE+.003),(side*u,y,FACE-.007),.007,6)
        for y in (.707,.782):
            for u in (.175,.357):
                g.rod('steel',(side*u,y,-1.489),(side*u,y,-1.501),.010,6)
    g.box(paint,(0,.392,-1.514),(.328,.036,.076),.005)
    for _,_,x,y in PORTS.values():
        g.rod('rubber',(x,y,FACE+.002),(x,y,FACE-.003),.036,16)

    # Everything below is in the local coordinates of its sliding carriage.
    for part,*_ in HEADS:
        g.part(part)
        g.box(paint,(0,0,.196),(.313,.124,.044),.006)
        for s in (-1,1):
            for y in (-.033,.033):
                x=s*.127
                g.rod('steel',(x,y,.176),(x,y,.161),.013,6)
    g.part(PIN)
    g.rod('steel',(0,0,.177),(0,0,.113),.059,20)
    g.box(paint,(0,0,.100),(.121,.148,.057),.011)
    # Open, flared jaws with a steel through-pin and a release handle.
    for sign in (-1,1):
        rings=[]
        for z,w,gap,thickness in ((-.086,.119,.074,.017),(-.082,.124,.068,.026),
                                  (-.076,.125,.064,.029),(-.012,.084,.039,.029),
                                  (.002,.079,.038,.029),(.086,.067,.038,.029)):
            rings.append([(x,y,z) for x,y in rounded(0,sign*(gap+thickness/2),2*w,thickness,.009,3)])
        solid(g,paint,rings)
    g.rod('silver',(0,-.079,0),(0,.073,0),.019,16)
    g.rod('steel',(0,-.077,0),(0,-.062,0),.031,16)
    g.box(paint,(0,.100,.024),(.084,.075,.106),.013)
    g.rod('steel',(0,.136,.021),(0,.150,.021),.026,12)
    g.rod('steel',(0,.145,.024),(-.080,.180,.042),.007,10)
    g.rod('rubber',(-.076,.178,.041),(-.145,.180,.042),.012,12)
    g.rod('red',(.030,.106,0),(.049,.106,0),.009,10)

    g.part(BALL)
    # The Big Body socket extends 71 mm below its joint. Keep the centre
    # of the 80 mm ball one radius below that joint, even when uncoupled.
    g.box(paint,(0,-.048,.164),(.170,.125,.051),.009)
    g.box(paint,(0,-.104,.115),(.197,.058,.176),.009)
    g.box(paint,(0,-.120,.014),(.124,.035,.137),.008)
    g.rod('steel',(0,-.110,0),(0,-.065,0),.027,20)
    ball(g,0,-.040,0,.040,32)
    g.box(paint,(0,-.022,.134),(.075,.142,.060),.009)
    g.box(paint,(0,.043,.063),(.056,.032,.159),.007)
    g.rod('steel',(0,.016,0),(0,.063,0),.015,8)
    g.rod('steel',(-.046,.036,.131),(.046,.036,.131),.012,10)
    # Auxiliary balls for trailers with forced steering.
    for side in (-1,1):
        x=side*BAR_X
        g.rod(paint,(side*.101,-.032,.185),(x,-.032,.035),.025,8)
        g.rod('steel',(x,-.048,.035),(x,-.014,.035),.013,12)
        ball(g,x,0,.035,.025,16)
