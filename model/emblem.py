"""Interwoven ring and three-pointed knot from R3D's notebook embossing."""
from math import atan2, cos, hypot, pi, sin, tau

def badge(g, center_y, factor):
    g.part('Triquetta')
    # Preserve the visual centre between the top tip and the lower ring edge.
    # The mounting depth stays fixed so the relief clears the grille slats.
    scale = .000407 * factor
    y = center_y - (450 + 31*1.29 - (306 + 31)) * .5 * scale
    # The four crossing points on each arc alternate in relief. At the
    # pointed tips both edges meet on the bisector rather than a round cap.
    def strip(samples):
        previous = None
        for x, v, nx, ny, height in samples:
            cross = [(x + nx*r, v + ny*r, h) for r,h in
                     [(-31,0),(-31,.003),(-25,.005),(0,.006),(25,.005),(31,.003),(31,0)]]
            current = [(a*scale, y + b*scale, 2.628 + height + h) for a,b,h in cross]
            if previous:
                for i in range(len(current)-1):
                    g.face('steel' if i in (0,5) else 'silver',
                           [previous[i],current[i],current[i+1],previous[i+1]])
                g.face('grey',[previous[-1],current[-1],current[0],previous[0]])
            previous=current

    for k in range(3):
        curve=[]
        a=-k*tau/3
        cx=250
        cy=cx/(3**.5)
        radius=hypot(cx,450-cy)
        start=atan2(450-cy,-cx)
        sweep=2*(7*pi/6-start)
        for i in range(85):
            t=i/84
            p=start+t*sweep
            x,v=cx+radius*cos(p),cy+radius*sin(p)
            nx,ny=-cos(p),-sin(p)
            # Ease into the common mitre to avoid pinched bevels at the tips.
            weight=max(0,1-min(i,84-i)/4)
            angle=0 if i<42 else tau/3
            nx=nx*(1-weight)-1.29*sin(angle)*weight
            ny=ny*(1-weight)-1.29*cos(angle)*weight
            curve.append((x*cos(a)-v*sin(a),x*sin(a)+v*cos(a),
                          nx*cos(a)-ny*sin(a),nx*sin(a)+ny*cos(a),.010*sin(4*pi*t)))
        strip(curve)
    ring=[]
    for i in range(181):
        a=tau*i/180
        ring.append((306*cos(a),306*sin(a),-cos(a),-sin(a),-.010*sin(3*(a-pi/2))))
    strip(ring)
    for i in range(3):
        a=pi/2+i*tau/3
        x,v=306*scale*cos(a),y+306*scale*sin(a)
        g.rod('black',(x,v,2.597),(x,v,2.629),.008*factor,10)
