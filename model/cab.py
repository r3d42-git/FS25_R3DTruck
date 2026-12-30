"""Classic R3D forward-control cab in metres. GIANTS Y up, Z forward."""
from math import cos, sin, pi, tau, acos, sqrt, atan
from mathutils import Vector
from geometry import COLORS
from emblem import badge
import type_badge
import classic_interior
from lamps import _optic

COLORS.update(
    cabPaint=(.84,.816,.748), cabGasket=(.014,.016,.019),
    cabGlass=(.11,.20,.245,.30), cabShade=(.032,.039,.065),
    cabMirror=(.46,.56,.63), cabCloth=(.42,.133,.037),
    cabLeather=(.245,.071,.028), cabLining=(.38,.23,.135),
    cabFlute=(.038,.044,.052), cabDark=(.005,.006,.008),
    cabReflector=(.57,.62,.65), cabPrism=(.69,.81,.87,.21),
    cabAmberGlass=(1,.31,.013,.43),cabAmberCup=(.49,.082,.002),
    roofWarm=(1,.85,.56),roofAmber=(1,.27,.005),
    cabHeadlightGlass=(.78,.86,.89,.19), cabHeadlightRim=(.38,.405,.41),
)

PAINT = 'cabPaint'
SEAL = 'cabGasket'
# Dimensions before the vertical fit to the measured reference. The small
# forward light meets the screen. The large door window stops above it.
SILL = 2.073
GRIP_Y = SILL-.058
JOINT_Y = GRIP_Y-.031
HEADER = 3.035
ROOF_JOINT = 3.09
POST_INSET = .066
SCREEN_HALF = 1.081
# Longitudinal stations at the windows, before shortening the sleeper.
PILLAR = 3.118
DIVIDER = 3.902
SLEEPER_START = 3.014
SLEEPER_SCALE = .86
CAB_RISE = .055
# Extra sheet metal in metres, after fitting the original reference.
BELT_RISE = .045
HEADER_RISE = .035
CROWN_RISE = .055
ARCH_AXIS = .774
ARCH_INNER, ARCH_OUTER = .590, .666
VENT_SILL = SILL-.029
SIDE_TOP = 3.041
LINING_DEPTH = -.050
INSIDE_POST = SCREEN_HALF-.014
INSIDE_TOP = 3.084
DOOR_SILL = 2.233
BUMPER_SETBACK = .065
BUMPER_FACE = 4.643
FOLD_Y, FOLD_Z = 1.77, 4.635
RAKE = (FOLD_Z-4.31)/(ROOF_JOINT-FOLD_Y)
LOWER_RAKE = .122
# Common join of the two lower stampings, above the tire opening.
SKIN_JOIN = 1.427


def rounded(u, v, w, h, r, steps=6):
    """CCW perimeter in a panel's local plane."""
    r = min(r, w*.49, h*.49)
    for k,(a,b) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(steps+1):
            t = (k+j/steps)*pi/2
            yield u+a*(w*.5-r)+r*cos(t), v+b*(h*.5-r)+r*sin(t)


def band(g, mat, a, b, closed=True):
    for i in range(0 if closed else 1,len(a)):
        g.face(mat, (a[i-1],a[i],b[i],b[i-1]))


def solid(g, mat, rings):
    g.face(mat, rings[0][::-1])
    for a,b in zip(rings,rings[1:]):
        band(g,mat,a,b)
    g.face(mat,rings[-1])


def panel(g, mat, x, y, z, w, h, depth, r, bevel=.004, slope=0):
    """Rounded rectangular casting. The specified z is its forward face."""
    d = min(bevel,depth*.44,r*.8)
    def loop(offset, inset):
        return [(u,v,z+offset+slope*(v-y))
                for u,v in rounded(x,y,w-2*inset,h-2*inset,r-inset)]
    solid(g,mat,[loop(-depth,0),loop(-d,0),loop(0,d)])


def shell(g, mat, levels):
    # Horizontal sections run from the rear towards the nose, normal up.
    solid(g,mat,[[(x,y,-v) for x,v in rounded(0,-(back+front)/2,2*half,front-back,r,16)]
                 for y,half,back,front,r in levels])


def line(g,mat,points,r,sides=8):
    for a,b in zip(points,points[1:]):
        g.rod(mat,a,b,r,sides)


def glazing(g, project, u, v, w, h, r, gasket, border, trim):
    # The paint fills the corners up to the square opening. The gasket has
    # a raised lip, a narrow return into the opening and only one glass face.
    def ring(inset,d,radius):
        return [project(a,b,d) for a,b in rounded(u,v,w-2*inset,h-2*inset,radius)]
    outside=ring(0,0,.001)
    edge=ring(border,.001,r)
    lip=ring(border+.007,.012,r-.007)
    inner=ring(border+gasket,.009,r-gasket)
    seat=ring(border+gasket+.004,-.009,r-gasket-.004)
    band(g,PAINT,outside,edge)
    band(g,SEAL,edge,lip)
    band(g,'cabFlute',lip,inner)
    band(g,SEAL,inner,seat)
    g.face('cabGlass',seat)
    # Work outwards from exactly the same glass edge. This winds the
    # return towards the occupant even when the game culls the outer skin.
    stop=border+gasket+.004
    last=seat
    for mat,i,d in ((SEAL,stop+.001,-.017),('cabFlute',stop-.004,-.026),
                    (SEAL,stop-.017,-.042),(SEAL,stop-.021,-.054),
                    ('rubber',stop-.027,LINING_DEPTH),(trim,0,LINING_DEPTH)):
        row=ring(i,d,r-i if i else 0)
        band(g,mat,last,row)
        last=row


def nose(y):
    return FOLD_Z+(y-FOLD_Y)*(-RAKE if y>=FOLD_Y else LOWER_RAKE)


def grille_plane(y):
    # The slats sit in a recess. Their leading edges stay behind the crease.
    return nose(y)-.063


def half_width(y):
    if y<=1.277:
        return 1.187
    if y<=FOLD_Y:
        return 1.187+.022*(y-1.277)/(FOLD_Y-1.277)
    return 1.196+.013*max(0,(1.91-y)/(1.91-FOLD_Y))


# The leading corner is a pressed panel. Its broad base tapers towards
# the glass. The door meeting edge runs along the side tangent.
STEPS = 40
POST_RX = .224
POST_START = 1.196-POST_RX
POST_ARC = acos((SCREEN_HALF-POST_START)/POST_RX)


def screen(x,y,d):
    t = max(0,abs(x)-POST_START)/POST_RX
    return (x,y,nose(y)+d-shoulder(y)*(1-sqrt(1-t*t)))


def side_scale(y):
    rise=min(1,max(0,(y-1.91)/(ROOF_JOINT-1.91)))
    return 1-POST_INSET*rise/1.196


def scuttle(g,half):
    # Recess the horizontal joint directly below the handles. Keep both
    # ends on the vertical panel lines after the cab narrows at the top.
    rows=[]
    for y,d in ((1.91,0),(JOINT_Y-.005,0),(JOINT_Y-.0026,-.004),
                (JOINT_Y+.0026,-.004),(JOINT_Y+.005,0),(SILL,0)):
        x=.90/side_scale(y)
        rows.append([screen(-half,y,0),screen(-x-.001,y,0),screen(-x,y,d),
                     screen(x,y,d),screen(x+.001,y,0),screen(half,y,0)])
    for i,(lo,hi) in enumerate(zip(rows,rows[1:])):
        for j in range(5):
            mat='cabDark' if i==2 and j==2 else PAINT
            g.face(mat,[lo[j],lo[j+1],hi[j+1],hi[j]])


def windscreen(g):
    # Concentric quarter arcs around the four corners. Pair each column
    # with its lower end, so the glass and the lip follow the return.
    outline={}
    for sign in (-1,1):
        for top in (True,False):
            y = HEADER if top else SILL
            dy = 1 if top else -1
            r = .148
            cx,cy = SCREEN_HALF-r,y-dy*r
            def arc(inset,d):
                return [screen(sign*(cx+(r-inset)*cos(a)),cy+dy*(r-inset)*sin(a),d)
                        for a in (i*pi/32 for i in range(17))]
            edge = arc(0,0)
            rows = [edge,arc(.019,.001),arc(.026,.012),arc(.048,.009),arc(.052,-.009)]
            outline[sign,top]=[rows[-1],arc(.053,-.019),arc(.049,-.030),
                               arc(.036,-.049),arc(.031,-.055),arc(.024,LINING_DEPTH)]
            # Extend the painted corners all the way to the two posts.
            outer = [screen(p[0],y,0) for p in edge]
            end = ROOF_JOINT if top else 1.91
            cap = [screen(p[0],end,0) for p in edge]
            def strip(mat,first,second):
                if sign*dy<0:
                    first,second=second,first
                band(g,mat,first,second,closed=False)
            strip(PAINT,cap,outer)
            strip(PAINT,outer,edge)
            for mat,row,nxt in zip((PAINT,SEAL,'cabFlute',SEAL),rows,rows[1:]):
                strip(mat,row,nxt)
            strip('cabGlass',rows[-1],[screen(x,(HEADER+SILL)/2,-.009) for x,_,_ in rows[-1]])
            if top:
                upper=rows
            else:
                for mat,hi,lo,hi2,lo2 in zip((PAINT,SEAL,'cabFlute',SEAL),upper,rows,upper[1:],rows[1:]):
                    strip(mat,[hi[0],lo[0]],[hi2[0],lo2[0]])
            if sign==1:
                path=[cap[-1]]+[row[-1] for row in rows]+[screen(cx,(HEADER+SILL)/2,-.009)]
                for mat,u,v in zip((PAINT,PAINT,SEAL,'cabFlute',SEAL,'cabGlass'),path,path[1:]):
                    if not top and u==cap[-1]:
                        scuttle(g,cx)
                    else:
                        strip(mat,[u,(-cx,*u[1:])],[v,(-cx,*v[1:])])
    # A continuous, inward-facing seal, including the straight runs
    # between the four radiused corners of the split windscreen mesh.
    loops=[[] for _ in range(7)]
    for s,top in ((1,True),(-1,True),(-1,False),(1,False)):
        for loop,row in zip(loops,outline[s,top]):
            loop.extend(row if (s>0)==top else row[::-1])
        corner=screen(s*INSIDE_POST,INSIDE_TOP if top else 1.91,LINING_DEPTH)
        loops[-1].extend([corner]*len(outline[s,top][0]))
    for mat,a,b in zip((SEAL,'cabFlute',SEAL,'rubber',SEAL,'boot'),loops,loops[1:]):
        band(g,mat,a,b)


def inner_posts(g):
    """Tie both glass returns into the pillars, headliner and dash shelf."""
    half=1.196+LINING_DEPTH
    def rim(y):
        z=nose(y)-shoulder(y)
        points=[screen(INSIDE_POST,y,LINING_DEPTH),
                (INSIDE_POST,y,z+.004),(INSIDE_POST+.011,y,z-.012),
                (half,y,z),(half,y,2.232),(1.035,y,2.212)]
        return points+[(-x,y,z) for x,y,z in reversed(points)]
    top=rim(INSIDE_TOP)
    low=rim(1.91)
    # The sides between the two corners are filled by glazing() and its
    # sill panels. The two rear returns disappear under the sleeper trim.
    for i,mat in enumerate(('boot','rubber','boot',None,'sand',None,
                            'sand',None,'boot','rubber','boot')):
        if mat:
            g.face(mat,[low[i],top[i],top[i+1],low[i+1]])
    # Fold the top edge in to meet the lined roof. A centre fan keeps
    # the small corners from cutting across the concave pillar notches.
    for i in range(len(top)):
        g.face('headliner',[(0,INSIDE_TOP,3.32),top[i],top[i-1]])
    # Continue behind the upholstered door cards. In particular the
    # passenger-side B-post is visible below the armrest from the driver's eye.
    bottom=[(x*.976,SKIN_JOIN,min(z,4.39)) for x,_,z in low]
    band(g,'boot',low,bottom)


def shoulder(y):
    return .255 - .115*(y-FOLD_Y)/(ROOF_JOINT-FOLD_Y)


def apron_ring(y,half,back,front,rear_radius,rx,rz):
    ring=[]
    for i,(sx,sz) in enumerate(((1,-1),(-1,-1),(-1,1),(1,1))):
        for k in range(STEPS+1):
            t=(i+k/STEPS)*pi/2
            dx,dz=(rx,rz) if sz>0 else (rear_radius,rear_radius)
            ring.append((sx*(half-dx)+dx*cos(t),y,
                         (front-dz if sz>0 else back+dz)-dz*sin(t)))
    return ring


def door_edge(y):
    if y<=FOLD_Y:
        return 4.342-.088*(FOLD_Y-y)
    if y<=1.91:
        return 4.342-.002*(y-FOLD_Y)/(1.91-FOLD_Y)
    if y<SILL:
        return 4.340+(nose(SILL)-shoulder(SILL)-.005-4.340)*(y-1.91)/(SILL-1.91)
    return nose(y)-shoulder(y)-.005


def door_joint(g,side,rows):
    """Fold the side skin inward along the hinge edge, down to the step."""
    previous=None
    for front,rear in rows:
        x,y,z=front
        # The hinge axis sits just behind the rounded front stamping.
        hinge=door_edge(y)
        assert rear[2]<hinge-.005 and hinge+.005<=z
        current=[front,(x,y,hinge+.005),(x-side*.004,y,hinge+.003),
                 (x-side*.004,y,hinge-.003),(x,y,hinge-.005),rear]
        if previous is not None:
            for i in range(5):
                face=[previous[i],previous[i+1],current[i+1],current[i]]
                g.face('cabFlute' if i==2 else PAINT,face if side>0 else face[::-1])
        previous=current


def lower_sections():
    return [
        (.806,1.161,grille_plane(.806)+.018,.203,.185),
        (.831,1.183,grille_plane(.831)+.042,.215,.193),
        (1.015,1.187,grille_plane(1.015)+.032,.222,.198),
        (1.036,1.187,grille_plane(1.036),.225,.199),
        (1.277,1.187,grille_plane(1.277),.237,.204),
        (SKIN_JOIN,half_width(SKIN_JOIN),grille_plane(SKIN_JOIN),.237,.204)]


def lower_skin(g):
    # Front and rear stampings share the same side plane. End each side
    # at the circular opening, including the compressed rear of the sleeper.
    sections=lower_sections()
    rings=[apron_ring(y,x,2.073,z,.16,rx,rz) for y,x,z,rx,rz in sections]
    cut=2*(STEPS+1)
    # Leave the centre of the back open below the rear wall for the FH
    # hoses and frame. Close the returns on either side of that opening.
    panels=[[r[cut:] for r in rings]]
    for s in (-1,1):
        returns=[]
        for r in rings[2:]:
            corner=r[:cut//2] if s>0 else r[cut//2:cut][::-1]
            y=corner[0][1]
            row=corner+[(s*.86,y,2.073),(s*.86,y,2.233)]
            returns.append(row if s>0 else row[::-1])
        panels.append(returns)
    for panel_rows in panels:
        for lo,hi in zip(panel_rows,panel_rows[1:]):
            band(g,PAINT,lo,hi,closed=False)
        g.face(PAINT,panel_rows[0][::-1])
    g.box(PAINT,(0,1.35,2.083),(1.72,.158,.02))
    radius=ARCH_OUTER-.035
    for s in (-1,1):
        for direction in (-1,1):
            wall=[]
            def row(y,x,depth):
                height=1.65+CAB_RISE+(y-FOLD_Y)*.75-ARCH_AXIS
                z=3.06+direction*sqrt(max(0,radius**2-height**2))
                if z<SLEEPER_START:
                    z=SLEEPER_START+(z-SLEEPER_START)/SLEEPER_SCALE
                # Use the tangency of the corner at this height.
                return ((s*x,y,2.233 if direction<0 else depth),(s*x,y,z))
            levels=sections[2:] if direction<0 else sections
            for i,(y,x,z,rx,rz) in enumerate(levels):
                if i:
                    y0,x0,z0,_,rz0=levels[i-1]
                    for j in range(1,17):
                        t=j/17
                        wall.append(row((1-t)*y0+t*y,(1-t)*x0+t*x,(1-t)*(z0-rz0)+t*(z-rz)))
                wall.append(row(y,x,z-rz))
            if direction>0:
                door_joint(g,s,wall)
            else:
                for lo,hi in zip(wall,wall[1:]):
                    face=[lo[0],lo[1],hi[1],hi[0]]
                    g.face(PAINT,face if s<0 else face[::-1])


def body(g):
    g.part('Fahrerhaus')
    rings=[apron_ring(*level) for level in [
        (SKIN_JOIN,half_width(SKIN_JOIN),2.073,grille_plane(SKIN_JOIN),.16,.237,.204),
        (1.648,half_width(1.648),2.064,grille_plane(1.648),.169,.272,.211),
        (1.665,half_width(1.665),2.064,nose(1.665),.169,.235,.257),
        (FOLD_Y,half_width(FOLD_Y),2.063,FOLD_Z,.169,.237,shoulder(FOLD_Y)),
        (1.91,1.196,2.063,nose(1.91),.169,POST_RX,shoulder(1.91)),
    ]]
    # Join the upper and lower folds on the same station. Only the two
    # straight sides need a door gap, the front and back stay continuous.
    cut=2*(STEPS+1)
    # The cab is hollow between the floor pan and the window ledge.
    for lo,hi in zip(rings,rings[1:]):
        band(g,PAINT,lo[:cut],hi[:cut],closed=False)
        band(g,PAINT,lo[cut:],hi[cut:],closed=False)
    door_joint(g,1,[(r[-1],r[0]) for r in rings])
    door_joint(g,-1,[(r[cut],r[cut-1]) for r in rings])
    lower_skin(g)
    g.box('grey',(0,2.202,2.155),(2.19,1.75,.057),.02)
    # Rear skin. Two upper stampings and three lower beads clear
    # the existing FH line carrier. Negative Z faces the fifth wheel.
    g.part('Rueckwand')
    g.box(PAINT,(0,2.50,2.113),(2.09,1.185,.10),.018)
    g.box(PAINT,(0,2.166,2.063),(2.025,1.786,.024),.011)
    for s in (-1,1):
        cx = s*.508
        rings = [[(x,y,z) for x,y in rounded(cx,2.742,.955-2*t,.507-2*t,.088-t)]
                 for t,z in ((0,2.054),(.009,2.038),(.018,2.038),(.028,2.050))]
        for outer,inner in zip(rings,rings[1:]):
            band(g,PAINT,inner,outer)
        for h in (2.647,2.835):
            g.box(PAINT,(cx,h,2.046),(.779,.063,.029),.012)
        for h in (1.39,1.75,2.109,2.45,2.946):
            g.rod('steel',(s*1.014,h,2.057),(s*1.014,h,2.037),.007,8)
    for h in (1.998,2.187,2.376):
        g.box(PAINT,(0,h,2.046),(2.017,.067,.029),.012)
    g.part('Fahrerhaus')

    # A-pillars wrap around the front corners and follow the rake of the screen.
    for s in (-1,1):
        for back in (False,True):
            def corner(y):
                rad = .169 if back else POST_RX
                depth = .169 if back else shoulder(y)
                z0 = 2.232 if back else nose(y)-depth
                pts = [(1.196-rad if back else SCREEN_HALF,z0)]
                for k in range(STEPS+1):
                    a=k*(pi/2 if back else POST_ARC)/STEPS
                    pts.append((1.196-rad+rad*cos(a),z0+(-1 if back else 1)*depth*sin(a)))
                # Horizontal rings must face upwards.
                if (s==1) != back:
                    pts.reverse()
                return [(s*x,y,z) for x,z in pts]
            solid(g,PAINT,[corner(1.91),corner(SILL),corner(ROOF_JOINT)])
        side=lambda z,y,d: (s*(1.196+d),y,-s*z)
        # The quarter light is a separate, tapered opening. The mirror
        # foot sits on the sheet below it, never on a transparent pane.
        # Match the clear widths after shortening the sleeper. Horizontal
        # margins at the B-pillar are wider than the margins at the sill.
        # Leave 82 mm on each side of the door seam. The two outer
        # margins compensate for the shorter sleeping compartment.
        pane_width=.632
        post=.082
        rear_edge=SLEEPER_START+(PILLAR-post-pane_width-SLEEPER_START)/SLEEPER_SCALE
        for start,end,lo,hi in ((2.232,PILLAR,rear_edge-2.232,post),
                                (PILLAR,DIVIDER,post,DIVIDER-PILLAR-post-pane_width)):
            def pane(z,y,d):
                along=-s*z
                inset=.064
                if along<start+inset:
                    along=start+(along-start)*lo/inset
                elif along>end-inset:
                    along=end-(end-along)*hi/inset
                else:
                    t=(along-start-inset)/(end-start-2*inset)
                    along=start+lo+t*(end-start-lo-hi)
                return side(-s*along,y,d)
            trim='sand' if start<PILLAR else 'oat'
            glazing(g,pane,-s*(start+end)/2,(DOOR_SILL+SIDE_TOP)/2,end-start,
                    SIDE_TOP-DOOR_SILL,.088,.024,.036,trim)
            for low,high in ((1.91,DOOR_SILL),(SIDE_TOP,ROOF_JOINT)):
                corners=[(-s*start,low),(-s*end,low),(-s*end,high),(-s*start,high)]
                if s>0:
                    corners.reverse()
                g.face(PAINT,[side(u,y,0) for u,y in corners])
                g.face(trim,[side(u,min(y,INSIDE_TOP),LINING_DEPTH) for u,y in reversed(corners)])
        def vent(u,y,d):
            width=nose(y)-shoulder(y)-DIVIDER
            return side(-s*DIVIDER + (u-s*.5)*width,y,d)
        for low,high in ((1.91,VENT_SILL),(SIDE_TOP,ROOF_JOINT)):
            corners=[(-.5,low),(.5,low),(.5,high),(-.5,high)]
            g.face(PAINT,[vent(u,y,0) for u,y in corners])
            g.face('oat',[vent(u,min(y,INSIDE_TOP),LINING_DEPTH) for u,y in reversed(corners)])
        glazing(g,vent,0,(VENT_SILL+SIDE_TOP)/2,1,SIDE_TOP-VENT_SILL,.114,.036,.034,'oat')
    windscreen(g)
    inner_posts(g)

    # Rolled rain gutter, roof stamping and raised central crown.
    shell(g,PAINT,[(3.088,1.196,2.06,4.31,.169),(3.143,1.197,2.061,4.31,.17),
                   (3.173,1.188,2.070,4.301,.174),(3.183,1.181,2.077,4.294,.177),
                   (3.193,1.179,2.079,4.292,.178),(3.232,1.168,2.091,4.282,.181),
                   (3.27,1.132,2.127,4.246,.188),
                   (3.304,1.075,2.184,4.19,.201),(3.326,.969,2.285,4.093,.225),
                   (3.341,.71,2.53,3.85,.244)])
    shell(g,PAINT,[(3.102,1.214,2.043,4.324,.185),(3.118,1.214,2.043,4.324,.185),
                   (3.126,1.202,2.055,4.314,.175)])


def arches(g):
    # The arch is built in final coordinates so the paint and the rubber
    # lip share a circular opening even though the lower cab is scaled.
    g.part('Radbogen')
    for s in (-1,1):
        def arc(r,x):
            curve=[(s*x,ARCH_AXIS+r*sin(i*pi/64),3.06+s*r*cos(i*pi/64))
                   for i in range(65)]
            return [(s*x,.685,3.06+s*r)]+curve+[(s*x,.685,3.06-s*r)]
        for mat,r1,x1,r2,x2 in (
            (SEAL,ARCH_INNER,.82,ARCH_INNER,1.231),('rubber',ARCH_INNER,1.231,.603,1.266),
            ('grey',.603,1.266,.621,1.274),('rubber',.621,1.274,.647,1.26),
            ('cabFlute',.647,1.26,ARCH_OUTER,1.22),(SEAL,ARCH_OUTER,1.22,ARCH_OUTER,1.10),
            # Fold the return inboard of the painted edge to clear the FH tank.
            (SEAL,ARCH_OUTER,1.10,.602,1.045),(SEAL,.602,1.045,ARCH_INNER,.82)):
            band(g,mat,arc(r1,x1),arc(r2,x2),closed=False)
        # Recess the upper liner and leave the steering knuckle and
        # lower sweep open. A flat wall at x=.82 cuts through turned tires.
        liner=arc(ARCH_INNER,.82)[15:-15]
        inner=arc(ARCH_INNER,.61)[15:-15]
        band(g,'rubber',inner,liner,closed=False)
        g.face('rubber',inner[::-1])
        g.box(SEAL,(s*1.254,1.374,3.186),(.041,.077,.139),.016)
        g.box('amber',(s*1.28,1.376,3.186),(.026,.05,.106),.011)
    g.part('Radlaeufe')
    for s in (-1,1):
        g.box(SEAL,(s*1.112,.851,3.988),(.178,.068,.466),.008)
        # Rubber flaps behind the bumper. The lower edge remains visible
        # through the open tread, even from the front.
        g.box(SEAL,(s*1.004,.338,3.772),(.438,.269,.032),.008)
        for k in range(13):
            g.box('rubber',(s*(.817+k*.031),.327,3.79),(.012,.235,.012),.003)
        g.box('steel',(s*1.004,.455,3.799),(.431,.032,.019),.005)
        for x in (.84,1.168):
            g.rod('steel',(s*x,.455,3.803),(s*x,.455,3.819),.011,6)
        g.box(SEAL,(s*1.021,.468,3.705),(.465,.34,.037),.013)
        for k in range(10):
            g.box('rubber',(s*(.841+k*.04),.46,3.728),(.011,.287,.012),.003)
        # Open stirrup with a folded lip instead of a filled-in footwell.
        g.box(SEAL,(s*.953,.665,3.981),(.067,.41,.453),.012)
        for z in (3.794,4.149):
            g.box(SEAL,(s*1.069,.657,z),(.277,.369,.033),.009)
        for x in (.997,1.259):
            g.box('steel',(s*x,.463,3.991),(.037,.042,.423),.009)
        for z in (3.787,4.195):
            g.box('steel',(s*1.128,.463,z),(.295,.042,.036),.008)
        for k in range(8):
            g.box('steel',(s*1.13,.463,3.819+k*.049),(.25,.023,.024),.003)


def folded_hatch(g):
    # Both stampings break on the same line as the sheet around them.
    for mat,w,h,depth in (('grey',.407,.238,.003),(PAINT,.397,.227,.006)):
        bottom,top = 1.826-h/2,1.826+h/2
        for sign,limit in ((-1,bottom),(1,top)):
            row = [(-w/2,FOLD_Y),(w/2,FOLD_Y),(w/2,limit-sign*.015),
                   (w/2-.005,limit-sign*.004),(w/2-.015,limit),
                   (-w/2+.015,limit),(-w/2+.005,limit-sign*.004),(-w/2,limit-sign*.015)]
            outside=[(x,y,nose(y)+depth) for x,y in row[::sign]]
            g.face(mat,outside)
            band(g,mat,[(x,y,z-depth-.001) for x,y,z in outside],outside)
    z = nose(1.9)
    g.rod('steel',(0,1.9,z-.006),(0,1.9,z+.017),.039,24)
    g.rod('silver',(0,1.9,z+.017),(0,1.9,z+.022),.028,24)
    g.box('grey',(0,1.898,z+.023),(.006,.026,.008),.002)


def deflectors(g):
    # A thin curved blade in front of each complete painted corner. Two
    # stand-offs are the only connection to the cab. The rear stays open.
    for s in (-1,1):
        g.part('Windabweiser')
        mid=49*pi/180
        normal=Vector((s*sin(mid),0,cos(mid)))
        def centre(y):
            t=(y-1.06)/.56
            return Vector((s*(1.157+.009*t),y,grille_plane(y)-.003-.012*t))
        def blade(y,trim,bevel):
            cx,_,cz=centre(y)
            r=.42
            def point(u,d):
                angle=mid+u/r
                x=abs(cx)+(r+d)*sin(angle)-r*sin(mid)
                z=cz+(r+d)*cos(angle)-r*cos(mid)
                return (s*x,y,z)
            span=.133-trim
            row=[point(span*(i/12-1),.006-bevel) for i in range(25)]
            row+=[point(span*(1-i/12),-.006+bevel) for i in range(25)]
            return row if s>0 else row[::-1]
        rings=[blade(*level) for level in (
            (1.06,.031,.003),(1.064,.016,0),(1.074,.005,0),(1.092,0,0),
            (1.588,0,0),(1.606,.005,0),(1.616,.016,0),(1.62,.031,.003))]
        for lower,upper in zip(rings,rings[1:]):
            band(g,SEAL,lower,upper)
        for rim in (rings[0][::-1],rings[-1]):
            band(g,SEAL,rim[:25],rim[::-1][:25],closed=False)
        g.part('Blendenhalter')
        for y in (1.09,1.59):
            end=centre(y)
            g.rod('black',end-normal*.132,end-normal*.004,.012,8)
            g.rod('rubber',end-normal*.017,end-normal*.005,.021,12)


def front(g):
    g.part('Kuehler')
    mid=grille_plane(1.345)
    panel(g,SEAL,0,1.345,mid+.014,1.984,.622,.111,.065,.01,LOWER_RAKE)
    panel(g,'cabDark',0,1.345,mid+.019,1.924,.584,.022,.048,slope=LOWER_RAKE)
    for k in range(10):
        y=1.084+k*.058
        span=1.902 if k in (0,9) else 1.944
        g.box(SEAL,(0,y,grille_plane(y)+.032),(span,.025,.048),.006,.115)
        g.box('cabFlute',(0,y+.006,grille_plane(y)+.056),(span-.01,.009,.006),.002)
    for x in (-.785,-.405,0,.405,.785):
        g.box('rubber',(x,1.345,mid+.026),(.022,.562,.019),.004,atan(LOWER_RAKE))
    for s in (-1,1):
        g.box('silver',(s*.466,1.345,mid+.062),(.555,.012,.014),.004)
        g.box('black',(s*.466,1.345,mid+.035),(.543,.010,.048),.002)
        line(g,SEAL,[(s*.90,y,nose(y)+.002) for y in (1.665,FOLD_Y,1.91,SILL)],.003)
        hinge=GRIP_Y
        panel(g,SEAL,s*.429,hinge,nose(hinge)+.013,.216,.037,.034,.014,slope=-RAKE)
        panel(g,'cabFlute',s*.429,hinge+.009,nose(hinge+.009)+.026,.166,.024,.021,.009,slope=-RAKE)
        for x in (.35,.508):
            y=hinge+.011
            g.rod('steel',(s*x,y,nose(y)+.023),(s*x,y,nose(y)+.031),.006)
    folded_hatch(g)
    g.part('Fronttritt')
    tread = grille_plane(.914)+.100
    panel(g,PAINT,0,.914,tread,1.402,.096,.095,.037,.009)
    for x in (-.62,-.49,.49,.62):
        g.rod('steel',(x,.918,tread-.002),(x,.918,tread+.008),.011,6)
    for s in (-1,1):
        panel(g,'black',s*.196,.913,tread+.002,.328,.033,.014,.016)

    g.part('Kuehler')
    # Reuse the notebook emblem at its original relief depth, translated
    # from the tractor's radiator to the face of the truck's louvres.
    for x in (-.11,.11):
        g.rod('black',(x,1.35,mid+.014),(x,1.35,mid+.079),.022,12)
    def on_grille(p):
        return Vector((p.x,p.y,grille_plane(p.y)+.08+p.z-2.628))
    badge(g,1.35,1.047)
    for ((_,part),mat),tris in g.parts.items():
        if part=='Triquetta':
            tris[:] = [(on_grille(a),on_grille(b),on_grille(c),
                        Vector((n.x,n.y-LOWER_RAKE*n.z,n.z)).normalized()) for a,b,c,n in tris]


def bumper_skin(g):
    # Keep the original rolled ends. Split the flat front at the two
    # inboard margins so the pockets replace the skin instead of covering it.
    levels=[(.506,1.198,4.119,4.606,.126),(.537,1.229,4.091,4.637,.157),
            (.575,1.235,4.085,BUMPER_FACE,.163),(.786,1.235,4.085,BUMPER_FACE,.163),
            (.819,1.228,4.089,4.634,.157),(.846,1.194,4.116,4.605,.123)]
    rings=[]
    cut=3*17  # three quarter arcs, 16 segments each
    for y,half,back,front,r in levels:
        ring=[(x,y,-v) for x,v in rounded(0,-(back+front)/2,2*half,front-back,r,16)]
        ring[cut:cut]=[(-.54,y,front),(.54,y,front)]
        rings.append(ring)
    g.face(SEAL,rings[0][::-1])
    g.face(SEAL,rings[-1])
    for i,(lo,hi) in enumerate(zip(rings,rings[1:])):
        for j in range(len(lo)):
            if 1<=i<=3 and j in (cut,cut+2):
                continue
            g.face(SEAL,[lo[j-1],lo[j],hi[j],hi[j-1]])
    for s in (-1,1):
        j=cut if s<0 else cut+2
        # Walk the surround counterclockwise, starting at the upper right.
        right=[r[j] for r in rings[1:5]]
        left=[r[j-1] for r in rings[1:5]]
        surround=([right[2]]*3+[right[3]]*4+[left[3]]*4+[left[2]]*3+
                  [left[1]]*3+[left[0]]*4+[right[0]]*4+[right[1]]*3)
        # The mouth follows the slight roll at the top and bottom. Blend
        # into the deep black seat behind the offset metal retaining ring.
        def mouth(inset,depth):
            def face_z(y):
                return BUMPER_FACE-depth-max(0,.575-y)*.006/.038-max(0,y-.786)*.009/.033
            points=[]
            for x,y in rounded(s*.817,.678,.490-2*inset,.276-2*inset,.063-inset):
                if not inset:
                    if abs(y-.575)<.005:
                        y=.575
                    elif abs(y-.786)<.005:
                        y=.786
                points.append((x,y,face_z(y)))
            return points
        for inset,depth in ((0,0),(.005,.001),(.010,.005),(.014,.014),(.020,.045)):
            inner=mouth(inset,depth)
            band(g,SEAL,surround,inner)
            surround=inner
        seat=[(x,y,BUMPER_FACE-.060) for x,y in rounded(s*.817,.678,.436,.222,.037)]
        band(g,SEAL,surround,seat)
        g.face(SEAL,seat)


def headlamp(g,s):
    # The indicator shares the frame. The wider dark reveal is inboard.
    x=s*.841
    z=BUMPER_FACE-.020
    panel(g,'cabDark',x,.678,z-.034,.397,.235,.012,.041,.004)
    def frame(w,h,r,d):
        return [(u,v,z-d) for u,v in rounded(x,.678,w,h,r)]
    outer=frame(.390,.231,.038,.012)
    band(g,'steel',frame(.390,.231,.038,.035),outer)
    bevel=frame(.386,.227,.036,.010)
    band(g,'cabHeadlightRim',outer,bevel)
    inner=frame(.340,.193,.024,.010)
    band(g,'cabHeadlightRim',bevel,inner)
    band(g,'cabDark',inner,frame(.334,.187,.021,.022))
    # Faceted reflector behind the fluted lens. Keep the centre below
    # the glass and retain a narrow polished edge around the opening.
    def bowl(w,h,r,d):
        return [(u,v,z-d) for u,v in rounded(s*.796,.678,w,h,r)]
    lip=bowl(.238,.181,.020,.005)
    band(g,'steel',bowl(.238,.181,.020,.034),lip)
    band(g,'cabHeadlightGlass',lip,bowl(.216,.158,0,0))
    for w,h,r,d in ((.230,.173,.016,.003),(.216,.160,.015,.013),
                    (.174,.123,.023,.023),(.112,.073,.028,.030),(.045,.037,.018,.032)):
        ring=bowl(w,h,r,d)
        # The lower mirror picks up the sky, the upper facets the ground.
        for i,v in enumerate(lip):
            height=(v[1]+lip[i-1][1])*.5
            metal='opticBright' if height<.656 else 'opticShade' if height>.702 else 'cabReflector'
            g.face(metal,[lip[i-1],v,ring[i],ring[i-1]])
        lip=ring
    for diameter,d in ((.030,.029),(.020,.017),(.016,.014),(.006,.013)):
        ring=bowl(diameter,diameter,diameter*.48,d)
        band(g,'silver',lip,ring)
        lip=ring
    g.face('steel',lip)
    g.rod('opticBulb',(s*.796,.678,z-.013),(s*.796,.678,z-.007),.009,16)
    g.rod('opticChrome',(s*.796,.678,z-.007),(s*.796,.678,z-.006),.006,16)
    panel(g,'cabAmberCup',s*.964,.678,z-.009,.085,.181,.013,.013,.005)
    for k in range(7):
        g.box('amber',(s*.964,.611+k*.022,z-.007),(.072,.011,.003),.001)
    panel(g,'cabAmberGlass',s*.964,.678,z-.001,.085,.181,.003,.013,.001)
    for h in (.633,.711):
        g.box('cabPrism',(s*.796,h,z-.001),(.214,.002,.001))
    # Low, narrow flutes catch highlights across the face of the glass.
    for centre,width,count,mat in ((.796,.216,26,'cabHeadlightGlass'),(.964,.071,10,'cabAmberGlass')):
        for k in range(count):
            a=s*(centre+width*(k/count-.5))
            b=s*(centre+width*((k+1)/count-.5))
            mid=(a+b)/2
            # Run the ridges out into the smooth border at both ends.
            low,high=(mid,.604,z+.002),(mid,.752,z+.002)
            al,ah=(a,.599,z),(a,.757,z)
            bl,bh=(b,.599,z),(b,.757,z)
            for face in ((al,low,high,ah),(low,bl,bh,high),(al,bl,low),(ah,high,bh)):
                g.face('cabPrism' if mat=='cabHeadlightGlass' and k%4==0 else mat,face if s>0 else face[::-1])
    for dx,dy in ((-.181,0),(.181,0),(-.068,.105),(.068,.105),(-.068,-.105),(.068,-.105)):
        g.rod('cabDark',(x+dx,.678+dy,z-.011),(x+dx,.678+dy,z-.008),.006,8)


def bumper(g):
    g.part('Stossfaenger')
    bumper_skin(g)
    panel(g,'cabDark',0,.748,4.65,.365,.094,.035,.038)
    g.rod('steel',(0,.702,4.651),(0,.793,4.651),.014)
    panel(g,'grey',0,.602,4.665,.568,.144,.034,.015)
    panel(g,'white',0,.607,4.671,.535,.111,.013,.008)
    # Coupling caps tucked under the crossmember, left of the plate.
    for x in (-.408,-.299):
        g.rod('black',(x,.473,4.284),(x,.473,4.504),.049,16)
        g.rod('red',(x,.473,4.504),(x,.473,4.542),.046,20)
        g.rod('red',(x,.473,4.542),(x,.473,4.557),.032,12)
    for s in (-1,1):
        # Exposed mounting brackets in the gap between the cab and bumper.
        g.box('black',(s*.501,.85,4.198),(.14,.238,.32),.012)
        g.box('steel',(s*.501,.837,4.227),(.153,.061,.356),.009)
        g.box('black',(s*.991,.859,4.239),(.139,.21,.16),.011)
        headlamp(g,s)
        for y in (.60,.757):
            g.rod('cabDark',(s*.394,y,4.629),(s*.394,y,4.662),.031)
            g.rod('grey',(s*.394,y,4.658),(s*.394,y,4.67),.017,6)
        g.box('black',(s*.835,.467,4.452),(.096,.127,.106),.01)
        # Hollow cast housing and separate fluted driving-light lens.
        x=s*.835
        panel(g,'grey',x,.39,4.501,.277,.167,.094,.023,.009)
        def ring(w,h,r,z):
            return [(u,v,z) for u,v in rounded(x,.39,w,h,r)]
        back=ring(.277,.167,.023,4.497)
        for w,h,r,z,material in ((.277,.167,.023,4.537,'grey'),(.266,.156,.020,4.548,'steel'),
                                (.236,.136,.013,4.548,'silver'),(.228,.126,.012,4.557,'rubber')):
            edge=ring(w,h,r,z)
            band(g,material,back,edge)
            back=edge
        _optic(g,x,.39,4.557,.228,.126)


def drip_edge(g,s):
    # Rolled lip on the fixed side of the door gap. The rear face stands
    # proud of the skin, the small return faces the rounded front corner.
    profile=[(-.003,.010),(-.003,.028),(.003,.027),(.010,.023),
             (.014,.019),(.016,.016),(.016,.013),(.014,.011)]
    rings=[]
    # Continue at full depth behind the deflector, following even the
    # short inward roll at the bottom of the stamped panel over the step.
    levels=[(y,x) for y,x,*_ in lower_sections()]
    levels.extend((y,half_width(y)) for y in (1.648,1.665,FOLD_Y,1.91,SILL,ROOF_JOINT,3.109))
    for y,x in levels:
        ring=[(s*(x+dx),y,door_edge(y)+dz) for dx,dz in profile]
        rings.append(ring if s>0 else ring[::-1])
    solid(g,PAINT,rings)


def fittings(g,switched=False):
    for s in (-1,1):
        g.part('Tueren')
        # Pressed lower door, narrow panel gaps, bright handle and lock.
        def seam(points,thickness=.004):
            line(g,'grey',[(s*half_width(y),y,z) for z,y in points],thickness,6)
        seam([(PILLAR,y) for y in (1.405,SKIN_JOIN,FOLD_Y,1.91,3.088)])
        seam([(door_edge(y),y) for y in (1.91,SILL,ROOF_JOINT)])
        drip_edge(g,s)
        # Lower edge of the door returns to the front wheel opening.
        line(g,'grey',[(s*1.184,.892,z) for z in (door_edge(.892),3.634)],.0035,6)
        seam([(PILLAR+.007,1.525),(PILLAR+.031,1.56),(PILLAR+.074,1.57),(4.071,1.57),
              (4.112,1.56),(4.143,1.525),(4.143,1.277)],.006)
        line(g,'grey',[(s*1.189,y,z) for z,y in ((4.143,1.277),(4.143,1.06),
             (4.131,1.021),(4.098,1.004),(3.603,1.004))],.006)

        g.part('Tuergriffe')
        g.box(SEAL,(s*1.208,1.861,PILLAR+.166),(.034,.079,.186),.015)
        g.box('silver',(s*1.23,1.868,PILLAR+.165),(.043,.029,.199),.012)
        for z in (PILLAR+.092,PILLAR+.24):
            g.rod('steel',(s*1.205,1.868,z),(s*1.25,1.868,z),.018)
        g.rod('silver',(s*1.206,1.794,PILLAR+.13),(s*1.224,1.794,PILLAR+.13),.016)

    import truck_mirrors
    g.part('Spiegel')
    for s in (-1,1):
        back=4.059 if s>0 else 4.201
        pts=[(1.194,3.052,4.114),(1.45,3.052,back),(1.494,3.026,back),
             (1.511,2.987,back),(1.511,2.27,back),(1.49,2.211,back),
             (1.243,2.014,4.006),(1.19,2.014,4.006)]
        line(g,SEAL,[(s*x,y,z) for x,y,z in pts],.012,10)
        for y,z in ((3.052,4.114),(2.014,4.006)):
            g.box('black',(s*1.2,y,z),(.088,.046,.09),.014)
        truck_mirrors.build(g,s,rounded,band)
        for y in ((2.426,2.78) if s>0 else (2.334,2.709)):
            g.box('rubber',(s*1.508,y,back),(.048,.053,.078),.014)

    g.part('Sonnenblende')
    # The upper brow curves into the A pillars. A small rolled lower lip
    # projects farther than the top, shading the windscreen.
    def brow(x,y):
        return 4.431-.51*(y-3.115)-.141*(abs(x)/1.147)**12
    def rim(y,extra,half):
        return [(x,y,brow(x,y)+extra) for x in (half*(i/24-1) for i in range(49))]
    levels=[(2.958,-.042,1.105),(2.968,.006,1.131),(2.983,.019,1.143),
            (3.009,.013,1.147),(3.035,0,1.147),(3.199,0,1.147),
            (3.238,-.006,1.128),(3.261,-.018,1.092),(3.27,-.052,1.05)]
    edges=[rim(*section) for section in levels]
    for i,(a,b) in enumerate(zip(edges,edges[1:])):
        band(g,'cabFlute' if i in (1,2,3) else 'cabShade',a,b,closed=False)
    band(g,'cabShade',edges[-1],edges[0],closed=False)
    for s in (-1,1):
        cap=[row[0 if s<0 else -1] for row in edges]
        g.face('cabShade',cap if s<0 else cap[::-1])
        g.box('grey',(s*1.101,3.105,4.256),(.074,.224,.183),.032)
        panel(g,'black',s*.858,3.121,4.442,.174,.071,.063,.029,.008,-.51)
        panel(g,'steel',s*.858,3.119,4.445,.137,.047,.012,.017,.003,-.51)
        panel(g,'opticChrome',s*.834,3.119,4.448,.080,.035,.005,.012,.002,-.51)
        panel(g,'amber',s*.899,3.119,4.448,.044,.035,.005,.011,.002,-.51)
        for x,w,mat in ((.834,.083,'cabPrism'),(.899,.047,'cabAmberGlass')):
            panel(g,mat,s*x,3.119,4.455,w,.037,.004,.012,.001,-.51)
        if switched:
            for name,key,x,w in (('RoofPosition','roofWarm',.834,.073),('RoofCorner','roofAmber',.899,.038)):
                g.part(name)
                panel(g,key,s*x,3.119,4.450,w,.029,.001,.010,.0003,-.51)
            g.part('Sonnenblende')
        for x in (.403,.466):
            g.rod('steel',(s*x,2.997,4.493),(s*x,2.997,4.517),.008)


def roof_fittings(g):
    """Closed steel vent and a spring-base CB whip in finished chassis space."""
    from mathutils.bvhtree import BVHTree
    from classic_interior import HATCH_Z,HATCH_WIDTH,HATCH_LENGTH
    pts=[p for a,b,c,_ in g.parts[(2,'Fahrerhaus'),PAINT]
         if min(a.y,b.y,c.y)>3.05 for p in (a,b,c)]
    skin=BVHTree.FromPolygons(pts,[(i,i+1,i+2) for i in range(0,len(pts),3)],all_triangles=True)
    def surface(x,z):
        return skin.ray_cast((x,4,z),(0,-1,0))[0].y

    g.part('Dachluke')
    y=surface(0,HATCH_Z)
    def stamping(mat,x,width,length,r,steps):
        solid(g,mat,[[(u,y+h,-v) for u,v in rounded(x,-HATCH_Z,width-2*d,length-2*d,r-d)]
                     for h,d in steps])
    stamping(PAINT,0,HATCH_WIDTH,HATCH_LENGTH,.056,[(-.003,0),(.006,.003),(.012,.011)])
    stamping(SEAL,0,.58,.472,.05,[(.008,.003),(.013,0),(.021,0),(.023,.002)])
    stamping(PAINT,0,.586,.478,.052,[(.019,.001),(.021,0),(.032,.002),
                                   (.038,.008),(.041,.016),(.044,.045)])
    for s in (-1,1):
        stamping(PAINT,s*.145,.072,.352,.032,[(.043,0),(.048,.005),(.051,.012)])
        x,z=s*.176,HATCH_Z-HATCH_LENGTH/2
        # Two rolled rear hinges with painted straps and exposed pin ends.
        g.box(SEAL,(x,y+.003,z-.027),(.078,.009,.055),.004)
        g.box('steel',(x,y+.009,z-.027),(.072,.007,.052),.003)
        for dx in (-.027,.027):
            g.box('steel',(x+dx,y+.016,z-.010),(.018,.007,.023),.002,-.57)
        g.box(PAINT,(x,y+.042,z+.036),(.058,.008,.063),.003)
        g.box(PAINT,(x,y+.035,z+.005),(.032,.009,.021),.002,-.8)
        g.rod('steel',(x-.041,y+.023,z),(x+.041,y+.023,z),.006,12)
        for a,b in ((-.036,-.018),(-.016,.016),(.018,.036)):
            g.rod(PAINT,(x+a,y+.023,z),(x+b,y+.023,z),.011,12)
        for dx in (-.021,.021):
            g.rod('silver',(x+dx,y+.012,z-.039),(x+dx,y+.015,z-.039),.004,8)

    g.part('Funkantenne')
    x,z=.803,3.956
    foot=Vector((x,surface(x,z),z))
    # Tapered weather boot, hex nut, insulator and stainless loading spring.
    def turned(mat,origin,axis,profile,n=16):
        u=Vector((1,0,0))
        v=axis.cross(u)
        around=[cos(2*pi*i/n)*u+sin(2*pi*i/n)*v for i in range(n)]
        solid(g,mat,[[origin+axis*h+r*p for p in around] for h,r in profile])
    up=Vector((0,1,0))
    turned(SEAL,foot,up,[(-.008,.043),(.005,.043),(.009,.039),(.012,.029)],24)
    turned('black',foot,up,[(.008,.03),(.017,.029),(.033,.023),(.037,.016)])
    turned('steel',foot,up,[(.036,.016),(.047,.016),(.049,.013)],6)
    axis=Vector((0,1,-.155)).normalized()
    root=foot+.047*up
    turned('rubber',root,axis,[(0,.013),(.009,.015),(.034,.012),(.039,.008)])
    turned('black',root,axis,[(.037,.007),(.101,.007)])
    u=Vector((1,0,0))
    v=axis.cross(u)
    spring=[]
    for i in range(97):
        a=i*pi/6
        radial=cos(a)*u+sin(a)*v
        centre=root+(.039+i*.0006)*axis+.0095*radial
        spring.append([centre+.0027*(cos(j*pi/3)*radial-sin(j*pi/3)*axis) for j in range(6)])
    solid(g,'steel',spring)
    turned('silver',root,axis,[(.096,.01),(.11,.01),(.117,.006)])
    turned('boot',root,axis,[(.115,.0055),(.143,.0047),(.705,.0024)],10)
    turned('black',root,axis,[(.703,.004),(.706,.005),(.718,.005),(.721,.003)],10)


def sheet_rise(part,y):
    if part=='Tuergriffe':
        return BELT_RISE
    def ramp(lo,hi):
        return min(1,max(0,(y-lo)/(hi-lo)))
    if part in ('Sonnenblende','RoofPosition','RoofCorner'):
        # The inset running lamps sit above the added strip.
        return BELT_RISE+(HEADER_RISE+CROWN_RISE)*ramp(2.985,3.027)
    return (BELT_RISE*ramp(FOLD_Y,1.91)
            +HEADER_RISE*ramp(SIDE_TOP,3.088)
            +CROWN_RISE*ramp(3.143,3.27))


def build(g,switched=False,*,all_badges=False):
    body(g)
    arches(g)
    front(g)
    deflectors(g)
    bumper(g)
    fittings(g,switched)
    for number in (type_badge.TYPES.values() if all_badges else (type_badge.TYPES[600],)):
        type_badge.build(g,number)
    # Different vertical stations below and above the waist, from the
    # photograph. The standing chassis, fifth wheel and wheel radii stay fixed.
    for ((_,part),mat),tris in g.parts.items():
        def place(p):
            x,y,z=p
            if part=='Stossfaenger':
                return Vector((x,.593+(y-.506)*.89,z-BUMPER_SETBACK))
            if part in ('Sonnenblende','RoofPosition','RoofCorner'):
                y -= .05
                z += .012
            # Cab sides converge towards the gutter. Keep the mirror heads
            # upright and move only the brackets where they meet the door.
            scale = side_scale(y)
            if part in ('Fahrerhaus','Tueren',*type_badge.PARTS,'Sonnenblende','RoofPosition','RoofCorner','Rueckwand'):
                x *= scale
            elif part=='Spiegel' and abs(x)<1.32:
                x -= (1 if x>0 else -1)*1.196*(1-scale)
            if part=='Radbogen':
                return Vector((x,y,z))
            if part=='Radlaeufe':
                return Vector((x,y+.135,z))
            if part=='Triquetta':
                # Retain the circular profile of the emblem.
                y2=1.65+(1.35-FOLD_Y)*.75+(y-1.35)*.91
                x*=.91
            else:
                y2=1.65+(y-FOLD_Y)*(.75 if y<FOLD_Y else .855)
            y2+=sheet_rise(part,y)
            # Bring the rear wall forward over the short frame. Only the
            # sleeper section changes depth, the door hinges stay fixed.
            if z<SLEEPER_START:
                z=SLEEPER_START+(z-SLEEPER_START)*SLEEPER_SCALE
            return Vector((x,y2 if part=='Fronttritt' else y2+CAB_RISE,z))
        result=[]
        for a,b,c,_ in tris:
            a,b,c=map(place,(a,b,c))
            result.append((a,b,c,(b-a).cross(c-a).normalized()))
        tris[:]=result
    # Interior dimensions and animation pivots are in finished chassis space.
    classic_interior.build(g)
    roof_fittings(g)
    import truck_wipe
    truck_wipe.build(g)
