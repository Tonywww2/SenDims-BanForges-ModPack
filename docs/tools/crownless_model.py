"""Construct Crownless in the coordinate system of its approved broadside view.

Landmarks are in pixels of the 1672 x 941 design sheet. The last coordinate
of each mesh vertex is actual model depth. The two sides share UVs.
"""

from pathlib import Path

import numpy as np
from gen_nameless_textures import atlas_uv, bake_atlas, section_outline

from generate_damnation_models import Mesh
from generate_zenith_model import orient, triangulate


REFERENCE = Path(__file__).resolve().parents[1] / "model-previews/crownless-reference.png"
SIZE = (512, 256)
# Reference rectangles and their packed atlas rectangles, with 2px gutters.
PATCHES = {
    "steel": ((22, 82, 1228, 226), (2, 2, 510, 63)),
    "scabbard": ((20, 265, 1374, 427), (2, 68, 510, 129)),
    "guard": ((1208, 32, 1332, 255), (2, 134, 65, 248)),
    "grip": ((1300, 82, 1658, 197), (71, 134, 254, 193)),
}
BLADE = ((27,88.8,90.3),(50,93,109),(90,99,135),(158,109,171),(290,125,192),
         (420,135,207),(650,141,219),(785,137,219),(920,128,215),(1070,115,209),
         (1190,103,202),(1225,100,200))
SAYA = ((26,310,314),(42,289,342),(80,295,373),(155,307,385),(240,316,396),
        (390,327,411),(580,332,420),(730,330,420),(900,323,415),(1060,314,408),
        (1140,305,404),(1250,286,399),(1300,273,404),(1340,273,405),(1367,297,385))
GUARD = ((1215,88),(1223,76),(1241,76),(1237,49),(1241,38),(1270,43),
         (1288,59),(1297,86),(1308,95),(1316,113),(1319,146),(1315,182),
         (1303,192),(1290,221),(1275,241),(1249,249),(1243,244),
         (1241,223),(1221,214),(1213,205),(1218,175),(1219,117))
GRIP = ((1303,99,190,5.5),(1320,103,188,6.4),(1380,102,179,6.1),
        (1470,98,170,5.9),(1583,94,160,5.4),(1597,89,166,6.1),
        (1616,90,165,6.5),(1642,103,145,4.8),(1651,112,124,1.8))
BREAK_X = 872


def texture():
    outlines = {
        "steel": section_outline(BLADE),
        "scabbard": section_outline(SAYA),
        "grip": section_outline([ring[:3] for ring in GRIP]),
        "guard": GUARD,
    }
    return bake_atlas(REFERENCE, PATCHES, SIZE, outlines)


def uv(material, x, y):
    return atlas_uv(PATCHES[material], SIZE, x, y)


def bounds(contour, x):
    xx, top, bottom = zip(*contour)
    return np.interp(x,xx,top), np.interp(x,xx,bottom)


def world(x,y,z,material):
    if material == "scabbard":
        # Register the mouth and tip to the corresponding blade coordinates.
        # Comparing the two drawings requires correcting for their scale/tilt.
        s = (1367-x)/(1367-26)
        wx = -35-266*s
        y = (y-341)*.255 + 7.1 - 9*s
    else:
        wx = -36 + (x-1225)*(258/1198 if x<1225 else 78/427)
        y = (y-139)*.214 + 3.6
    return (wx,y,z)


def surface(rings, material, caps=None, *, position=world, texcoord=uv):
    """Close the ring strip; each point stores its own reference-space UV."""
    mesh = Mesh()
    points = [p for ring in rings for p in ring]
    mesh.vertices = [position(*p,material) for p in points]
    coords = [texcoord(material,x,y) for x,y,_ in points]
    def face(a,b,c):
        mesh.triangle((a,b,c),(coords[a],coords[b],coords[c]))
    n = len(rings[0])
    for r in range(len(rings)-1):
        for j in range(n):
            a,b = r*n+j,r*n+(j+1)%n
            face(a,b,b+n)
            face(a,b+n,a+n)
    for end in (0,len(rings)-1):
        triangles = caps(rings[end]) if caps else [(0,j,j+1) for j in range(1,n-1)]
        for a,b,c in triangles:
            order=(a,c,b) if end==0 else (a,b,c)
            face(*(i+end*n for i in order))
    return orient(mesh)


def scaled_relief(material, outline, ridge, side, base, height):
    """A closed solid scale. Its lower lip embeds into the underlying surface."""
    mesh=Mesh()
    vertices=[(x,y,side*base) for x,y in outline]
    vertices += [(*ridge,side*(base+height))]
    n=len(outline)
    mesh.vertices=[world(*p,material) for p in vertices]
    coords=[uv(material,x,y) for x,y,_ in vertices]
    def face(a,b,c):
        mesh.triangle((a,b,c),(coords[a],coords[b],coords[c]))
    for i in range(n):
        j=(i+1)%n
        face(i,j,n)
    for i in range(1,n-1):
        face(0,i+1,i)
    return orient(mesh)


def blade(start, end):
    # Cross-section through the spine, physically recessed fuller and edge.
    fractions=(0,.11,.29,.38,.63,.77,1)
    default=(.48,1,1.12,.60,.60,1.02,.055)
    rings=[]
    stations=(90,158,290,420,650,785,920,1070)
    for x in sorted({start,end,*(k for k in stations if start<k<end)}):
        top,bottom=bounds(BLADE,x)
        thickness=np.interp(x,(27,90,420,1225),(.065,.94,1.68,2.45))
        hollow=np.interp(x,(27,420,530,785,1225),(0,0,.20,1,1))
        front=[]
        for f,z in zip(fractions,default):
            if f in (.38,.63):
                z += .36*(1-hollow)
            front.append((x,top+(bottom-top)*f,thickness*z))
        rings.append(front+[(a,b,-c) for a,b,c in reversed(front)])
    def cap(ring):
        pts=[(y,z) for _,y,z in reversed(ring)]
        n=len(pts)-1
        return [(n-a,n-c,n-b) for a,b,c in triangulate(pts)]
    mesh=surface(rings,"steel",cap)
    # The six upper plates have long diagonal ridges and swept-back points.
    for tip in (788,833,878,922,966,1009):
        # At the fracture, assign each entire overlapping plate to the half
        # carrying its base, so the two complementary pieces keep all six.
        if not start<tip+58<=end:
            continue
        def point(dx,f):
            a,c=bounds(BLADE,tip+dx)
            return tip+dx,a+(c-a)*f
        edge=[point(0,.34),point(26,.075),point(61,.052),point(78,.12),
              point(59,.35),point(72,.47),point(38,.53)]
        for side in (-1,1):
            mesh.add(scaled_relief("steel",edge,point(36,.275),side,2.07,1.85))
    return mesh


def grip():
    rings=[]
    # Taper and incline the cord-wrapped grip through the native hand pivot.
    for x,top,bottom,z in GRIP:
        front=[(x,top+(bottom-top)*f,z*t) for f,t in ((0,.55),(.17,1),(.80,1),(1,.55))]
        rings.append(front+[(a,b,-c) for a,b,c in reversed(front)])
    return surface(rings,"grip")


def guard():
    # Trace the stepped, hooked boundary itself, then bevel it in depth.
    outline=np.array(GUARD,float)
    center=np.array((1264,148))
    rings=[]
    for inset,depth in ((.79,-9),(1,-4.0),(1,4.0),(.79,9)):
        rings.append([(*p,depth) for p in center+(outline-center)*inset])
    def cap(points):
        return triangulate([(x,y) for x,y,_ in points])
    mesh=surface(rings,"guard",cap)
    for shape,ridge,z in (
        ([(1243,41),(1266,48),(1285,61),(1294,82),(1297,114),(1268,94),(1256,73)],(1271,74),8.3),
        ([(1226,78),(1248,77),(1261,89),(1273,111),(1268,138),(1240,120)],(1244,98),9.0),
        ([(1240,125),(1269,144),(1272,165),(1265,201),(1250,241),(1247,210),(1235,176)],(1252,171),9.2)):
        for side in (-1,1):
            mesh.add(scaled_relief("guard",shape,ridge,side,z,2.6))
    return mesh


def sheath(aura=False):
    # The cap's three left-hand vertices and diagonal seam are offset along
    # the length rather than represented by a round, perpendicular collar.
    profile=((0,.51),(.14,1),(.83,1),(1,.52))
    entries=(33,44,83,155,390,580,900,1140,1300,1340,1367)
    if aura:
        entries=(33,83,390,730,1140,1300,1367)
    rings=[]
    def ring(x,inner):
        top,bottom=bounds(SAYA,x)
        half=(bottom-top)*.5
        mid=(top+bottom)*.5
        half=half*.88 if inner else half
        thick=4.6 if inner else 5.8
        if not inner and x>=1300: thick+=1.35
        if aura: thick+=.6;half+=2
        slope=np.interp(x,(33,44,83,115,240),(8,15,18,13,0))
        front=[(x+(f-.5)*slope,mid+(2*f-1)*half,thick*z) for f,z in profile]
        return front+[(a,b,-c) for a,b,c in reversed(front)]
    for x in entries:
        rings.append(ring(x,False))
    if not aura:
        for x in (1367,1140,730,390,155,52):
            rings.append(ring(x,True))
    mesh=surface(rings,"scabbard")
    if aura:
        # The charge pass samples the moving creeper texture, independently
        # of the item's atlas. Let its UVs span the full envelope.
        effect_uv=[]
        for ring in rings:
            for x,y,_ in ring:
                top,bottom=bounds(SAYA,x)
                effect_uv.append((np.clip((x-26)/1341,0,1), np.clip((y-top)/(bottom-top),0,1)))
        mesh.uvs=[tuple(effect_uv[i] for i in face) for face in mesh.faces]
    if not aura:
        # Interleave the tips of the two rows across the throat.
        for row,tips in enumerate(((1117,1165,1216),(1148,1196,1243))):
            for tip in tips:
                t,b=bounds(SAYA,tip)
                y=t+(b-t)*(.42 if row==0 else .83)
                outline=[(tip,y),(tip+26,y-36),(tip+55,y-40),(tip+85,y-36),
                         (tip+65,y-9),(tip+44,y+13)]
                for side in (-1,1):
                    mesh.add(scaled_relief("scabbard",outline,(tip+43,y-12),side,5.45,2.8))
    return mesh


def parts():
    hilt=grip()
    hilt.add(guard())
    intact=blade(27,1225)
    broken=blade(BREAK_X,1225)
    intact.add(hilt)
    broken.add(hilt)
    return {"blade":intact,"blade_damaged":broken,"sheath":sheath(),
            "blade_fragment":blade(27,BREAK_X),"effect":sheath(aura=True)}
