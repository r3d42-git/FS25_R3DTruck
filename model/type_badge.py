"""Raised black door badges, contours in millimetres. No font dependency."""


# The last model name is rounded up. Its donor remains the 780 hp diesel.
TYPES = {600: '1860', 700: '1870', 780: '1880'}
PARTS = tuple('Typ'+number for number in TYPES.values())


def contours(number):
    from cab import rounded
    def oblong(x,y,w,h,r):
        return list(rounded(x+w/2,y+h/2,w,h,r,4))

    yield [[(0,44),(18,60),(29,60),(29,0),(17,0),(17,44),(6,34)]]
    def eight(x):
        return [oblong(x,0,48,60,14),oblong(x+12,10,24,15,5),oblong(x+12,35,24,15,5)]
    yield eight(36)
    # Open shoulder and a continuous stem around the lower counter.
    six=[(91,16),(91,42),(92,49),(95,54),(100,58),(108,60),(123,60),
         (129,59),(134,56),(137,52),(139,46),(139,42),(127,42),(126,47),
         (123,49),(109,49),(105,48),(103,44),(103,33),(109,36),(125,36),
         (131,35),(136,31),(139,24),(139,14),(137,8),(133,3),(126,0),
         (106,0),(100,1),(95,4),(92,9)]
    if number[2]=='6':
        yield [six,oblong(103,11,24,15,5)]
    elif number[2]=='7':
        yield [[(91,60),(139,60),(139,50),(126,30),(121,20),(118,10),
                (117,0),(104,0),(105,10),(108,21),(114,33),(125,49),(91,49)]]
    else:
        yield eight(91)
    yield [oblong(146,0,48,60,16),oblong(158,11,24,38,7)]


def build(g,number):
    import bpy
    from geometry import COLORS
    COLORS['typeBlack']=(.009,.010,.014)
    assert number in TYPES.values()
    g.part('Typ'+number)
    # A two-level plinth runs behind the feet. Bevel the extruded profiles
    # once, then orient their reading direction separately on each door.
    for sign in (-1,1):
        for y,thick,h in ((2.049,.005,.018),(2.043,.008,.005)):
            g.box('typeBlack',(sign*(1.196+thick/2-.0005),y,3.737),(thick,h,.198),.001)
    for paths in contours(number):
        curve=bpy.data.curves.new('Gussform','CURVE')
        curve.dimensions='2D'
        curve.fill_mode='BOTH'
        curve.extrude=3.0
        curve.bevel_depth=.7
        curve.bevel_resolution=1
        for path in paths:
            spline=curve.splines.new('POLY')
            spline.points.add(len(path)-1)
            for p,(u,v) in zip(spline.points,path):
                p.co=(u,v,0,1)
            spline.use_cyclic_u=True
        obj=bpy.data.objects.new('Ziffer',curve)
        mesh=obj.to_mesh()
        for sign in (-1,1):
            points=[(sign*(1.199+z*.001),2.052+y*.001/.855,3.737-sign*(x-97)*.001)
                    for x,y,z in (p.co for p in mesh.vertices)]
            for tri in mesh.loop_triangles:
                g.face('typeBlack',[points[i] for i in tri.vertices])
        obj.to_mesh_clear()
        bpy.data.objects.remove(obj)
        bpy.data.curves.remove(curve)
