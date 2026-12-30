"""Cab dimensions in metres above the chassis origin (Y up, Z forward)."""
from math import cos, sin, radians, dist

OFFSET=.296394
WHEEL=(.631,2.14,3.765)
TILT=26
RADIUS=.231
SEAT_TOP=1.819
HIP=(.631,1.795,3.297)
EYE=(.631,2.572,3.398)
LINER=2.885
RIB_DEPTH=.013
FEET=((.755,1.473,3.739),(.51,1.473,3.749))
HANDS=((.2305,0,-.015),(-.230,0,-.022))


def xyz(v):
    return ' '.join(f'{a:.6f}' for a in v)


def frame(v):
    x,y,z=v
    return xyz((x,y+OFFSET,z))


def wheel_point(x,y,z):
    a=radians(TILT)
    return (WHEEL[0]+x,WHEEL[1]+cos(a)*y+sin(a)*z,WHEEL[2]-sin(a)*y+cos(a)*z)


def check_windows(g):
    """Test the cab from the actual eye with back faces culled as in LS25."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    eye=Vector(EYE)
    points=[]
    glass=[]
    for ((_,part),mat),tris in g.parts.items():
        if part not in ('Fahrerhaus','Rueckwand','Tueren','Schlafkabine','Armaturen','Fussraum'):
            continue
        for a,b,c,_ in tris:
            if (b-a).cross(c-a).dot(eye-a)>0:
                points.extend((a,b,c))
                glass.append(mat=='cabGlass')
    tree=BVHTree.FromPolygons(points,[(i,i+1,i+2) for i in range(0,len(points),3)],all_triangles=True)
    # 5 mm grid on four projection planes. Counting glass hits separately
    # prevents a solid patch over an opening from passing as a repaired seal.
    for name,w,h,target,minimum in (
        ('front',504,260,lambda u,v:(1.26-u,3.10-v,4.75),85000),
        ('left',510,260,lambda u,v:(1.26,3.10-v,2.2+u),42000),
        ('right',510,260,lambda u,v:(-1.26,3.10-v,4.75-u),38000),
        ('roof',504,510,lambda u,v:(1.26-u,3.10,4.75-v),0)):
        clear=0
        for j in range(h):
            for i in range(w):
                p=target((i+.5)*.005,(j+.5)*.005)
                hit=tree.ray_cast(eye,Vector(p)-eye)[2]
                assert hit is not None,('Open window surround',name,p)
                clear+=glass[hit]
        assert clear>=minimum,(name,clear)


def check_mesh(g):
    """Check actual upholstery and the local wheel before the binary export."""
    def vertices(part,material):
        return [v for a,b,c,_ in g.parts[(2,part),material] for v in (a,b,c)]
    seat=max(p.y for p in vertices('Polster','cabCloth') if p.x>0 and p.z>3.255)
    ceiling=min(p.y for p in vertices('Schlafkabine','headliner')
                if p.x>.37 and 3.08<p.z<3.6)
    assert abs(seat-SEAT_TOP)<.001 and abs(ceiling-(LINER-RIB_DEPTH))<.001
    rim=[p for p in vertices('Lenkrad','enamel') if p.x*p.x+p.z*p.z>.215**2]
    assert max(abs(p.y) for p in rim)<.016
    for target in HANDS:
        assert min(dist(target,p) for p in rim)<.016
    assert min(p.z for p in vertices('Armaturen','dashPad'))>WHEEL[2]+RADIUS
    check_windows(g)


def check(scene,xml):
    nodes={n.get('name'):n for n in scene.iter()}
    def pos(name):
        return tuple(map(float,nodes[name].get('translation').split()))
    assert dist(pos('column'),WHEEL)<1e-5
    assert nodes['column'].get('rotation')==f'-{TILT} 0 0'
    assert nodes['column'].find("*[@name='steeringWheel']") is not None
    assert pos('chassis')==(0,OFFSET,0)
    for name,p in [('indoorCamera',EYE),('playerSkin',HIP),('playerLeftFootTarget',FEET[0]),
                   ('playerRightFootTarget',FEET[1])]:
        assert dist(pos(name),(p[0],p[1]+OFFSET,p[2]))<1e-5
    assert xml.find('drivable/steeringWheel').get('outdoorRotation')=='25'
    reach=[]
    for side,target in zip(('Left','Right'),HANDS):
        hand='player'+side+'HandTarget'
        assert nodes['steeringWheel'].find(f"*[@name='{hand}']") is not None
        x,y,z=pos(hand)
        assert dist((x,y,z),target)<1e-5
        for turn in (-25,0,25):
            a=radians(turn)
            u,v=x*cos(a)+z*sin(a),z*cos(a)-x*sin(a)
            p=wheel_point(u,y,v)
            assert dist(p,wheel_point(u*RADIUS/(u*u+v*v)**.5,0,v*RADIUS/(u*u+v*v)**.5))<.010
            reach.append(dist(p,(HIP[0]+(.19 if x>0 else -.19),HIP[1]+.52,HIP[2]-.02)))
    assert .35<min(reach) and max(reach)<.71
    assert LINER-RIB_DEPTH-HIP[1]>.99 and .015<SEAT_TOP-HIP[1]<.04
    return dict(hip_to_liner_m=round(LINER-RIB_DEPTH-HIP[1],3),arm_reach_model_m=[round(f(reach),3) for f in (min,max)])
