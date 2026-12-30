"""Incandescent three-chamber lamps. Depth increases aft, towards negative Z."""
from math import cos, exp, pi, sin, sqrt

X, Y, PITCH = .925, .751, .108
REVERSE_X = .641


def casting(g, key, x, y, width, height, radius, back, front, bevel):
    from cab import rounded, solid
    def loop(depth, inset):
        return [(x-u,y+v,-depth) for u,v in rounded(0,0,width-2*inset,height-2*inset,radius-inset,4)]
    solid(g,key,[loop(back,0),loop(front-bevel,0),loop(front,bevel)])


def lens(g, x, amber):
    from cab import band, rounded
    dark, base, cover = (('rearOchre','cabAmberCup','amberGlass') if amber else
                         ('rearWine','rubyShade','rubyGlass'))
    casting(g,dark,x,Y,.107,.112,.012,1.479,1.485,.002)
    # Shoulder around the recessed reflector. A solid slab would hide the bulb.
    def lip(w,h,r,d):
        return [(x-u,Y+v,-d) for u,v in rounded(0,0,w,h,r,5)]
    band(g,dark,lip(.107,.112,.012,1.484),lip(.107,.112,.012,1.495))
    band(g,base,lip(.107,.112,.012,1.495),lip(.101,.105,.010,1.500))
    band(g,base,lip(.101,.105,.010,1.500),lip(.095,.099,.007,1.499))
    # A full rectangular lens with vertical ribs. The outer rim rolls back
    # onto the gasket. Keep the switched panel behind the entire diffuser.
    band(g,cover,lip(.103,.107,.011,1.496),lip(.099,.103,.009,1.505))
    band(g,cover,lip(.099,.103,.009,1.505),lip(.095,.099,.007,1.507))
    # Clip each flute to the same corner radius as the rim.
    def rib(u,depth):
        h=.0425+sqrt(max(0,.007**2-max(0,abs(u)-.0405)**2))
        return [(x+u,Y+v,-depth) for v in (-h,h)]
    a=rib(-.0475,1.507)
    for i in range(1,COLUMNS+1):
        u=2*i/COLUMNS-1
        b=rib(.0475*u,1.507+.002*(1-u*u)+(.00092 if i%2 else 0))
        g.face(cover,(a[0],a[1],b[1],b[0]))
        a=b


def build(g):
    from geometry import COLORS
    COLORS.update(BASE)
    COLORS.update(rearWine=(.103,.002,.003),rearOchre=(.23,.046,.001))
    g.part('Heckleuchten')
    for s in (1,-1):
        x=s*X
        # The original fender's lip ends at Y=.822, above the steel carrier.
        casting(g,'black',x,Y,.356,.137,.018,1.394,1.475,.006)
        casting(g,'steel',x,Y,.346,.129,.016,1.474,1.481,.003)
        casting(g,'cabDark',x,Y,.337,.120,.014,1.480,1.483,.002)
        for i in (-1,0,1):
            lens(g,x+s*i*PITCH,i==1)
        for sign in (-1,1):
            u=x+sign*PITCH/2
            g.rod('black',(u,Y,-1.49),(u,Y,-1.505),.008,16)
            g.rod('steel',(u,Y,-1.505),(u,Y,-1.507),.005,12)
            g.box('cabDark',(u,Y,-1.5072),(.006,.0014,.0006))
            g.box('steel',(x+sign*.118,.818,-1.455),(.036,.012,.092),.003)
        # Reverse lamp on its own inboard tab. No white segment in the block.
        u=s*REVERSE_X
        g.box('steel',(s*.683,Y,-1.422),(.158,.039,.037),.004)
        casting(g,'black',u,Y,.113,.087,.013,1.422,1.468,.005)
        from cab import band, rounded
        def edge(w,h,d):
            return [(u-a,Y+b,-d) for a,b in rounded(0,0,w,h,.006,5)]
        band(g,'opticChrome',edge(.100,.074,1.467),edge(.090,.065,1.480))
        for i in range(-7,8):
            v=u+i*.006
            g.face('opticGlass',[(v+.003,Y-.032,-1.483),(v-.003,Y-.032,-1.485),
                                 (v-.003,Y+.032,-1.485),(v+.003,Y+.032,-1.483)])
    casting(g,'black',X,.611,.541,.134,.009,1.405,1.498,.004)
    for sign in (-1,1):
        g.box('black',(X+sign*.108,.684,-1.490),(.063,.015,.045),.004)
        g.box('opticGlass',(X+sign*.108,.676,-1.502),(.049,.003,.018),.001)


# Material, reflector centre, width, height, rim depth, LS25 light intensity.
# The same profile drives the studio preview and the packed vertex colours.
CHANNELS={
    'Tail': ('tailRed', X, .099,.103,1.501, 2.5),
    'Brake': ('stopRed', X-PITCH, .099,.103,1.501, 4.8),
    'BlinkLeft': ('litTurnLeft', X+PITCH, .099,.103,1.501, 6),
    'BlinkRight': ('litTurnRight', X+PITCH, .099,.103,1.501, 6),
    'Reverse': ('reverseWhite', REVERSE_X,.090,.065,1.480, 4),
}
BASE={'tailRed':(.153,.003,.006), 'stopRed':(.153,.003,.006),
      'reverseWhite':(.39,.42,.46)}
COLUMNS, ROWS = 32, 16


def intensity(name,x,y,z):
    # The front indicators share the turn channel but retain their old colour.
    if z>0:
        return (1,.30,.008,1)
    _,center,w,h,_,_=CHANNELS[name]
    u,v=(abs(x)-center)*2/w,(y-Y)*2/h
    # A broad reflector, two highlights either side of the bulb shield and
    # the warmer filament behind the flutes. No circular edge or dark corners.
    spread=exp(-1.35*u*u-1.79*v*v)
    core=exp(-10*(u+.045)**2-19*(v-.054)**2)
    filament=exp(-24*(u+.047)**2-164*(v-.056)**2)
    glints=exp(-42*(abs(u)-.56)**2-6*(v+.095)**2)
    ribs=cos(pi*COLUMNS*u/2+.63*sin(7*v)+.51*sin(9*u))
    weight=(.067+.34*spread+.205*core+.28*filament+.125*glints)
    weight*=1+.24*ribs+.09*cos(22*v+3*u*u)+.05*sin(17*u+13*v)
    # Low graphics profiles clamp the XML intensity to one. Preserve the
    # brightness difference between tail and stop there, too.
    value=min(1,weight)*(.66 if name=='Tail' else 1)
    warmth=.02*spread+.085*core+.135*filament
    if name.startswith('Blink'):
        rgb=(1,.235+warmth,.008+.14*warmth)
    elif name=='Reverse':
        rgb=(1,.83+.4*warmth,.58+warmth)
    else:
        rgb=(1,.005+.42*warmth,.003+.08*warmth)
    return tuple(value*c for c in rgb)+(1,)


def sources(g,s,side):
    for name in ('Blink'+side,'Tail','Brake','Reverse'):
        key,center,w,h,d,_=CHANNELS[name]
        g.part(name)
        # Recessed fluted bowl. Align the front edge with the rolled glass
        # and trim the four corners so no light leaks past the gasket.
        r=.006 if name=='Reverse' else .009
        depth=.010 if name=='Reverse' else .014
        def row(j):
            v=2*j/ROWS-1
            inset=r-sqrt(max(0,r*r-max(0,r-h/2*(1-abs(v)))**2))
            points=[]
            for i in range(COLUMNS+1):
                u=2*i/COLUMNS-1
                dish=depth*(1-u*u)*(1-v*v)
                flute=.00078*(i%2)*(1-v**4)
                points.append((s*center-u*(w/2-inset),Y+v*h/2,-d+dish-flute))
            return points
        a=row(0)
        for j in range(1,ROWS+1):
            b=row(j)
            for i in range(COLUMNS):
                g.face(key,(a[i],a[i+1],b[i+1],b[i]))
            a=b
