"""Chamfered fittings for the Nameless greatswords, including Crownless' sun seal."""

import numpy as np

from generate_damnation_models import Mesh
from generate_zenith_model import orient, triangulate
from gen_nameless_textures import uv

AX = 3.6
GUARD = -35

def plate(outline,z,material,rim=.83,edge='metal',side='dark',center=GUARD):
    """Bevelled, faceted solid in the front view of the character prop."""
    p=np.array(outline,float)
    if (p[:,0]@np.roll(p[:,1],-1)-p[:,1]@np.roll(p[:,0],-1))<0:p=p[::-1]
    base=np.mean(p,0)
    r=base+(p-base)*rim
    m=Mesh();n=len(p)
    layers=[(r,-z),(p,-z+.92),(p,z-.92),(r,z)]
    origin=p.min(0);sz=np.maximum(np.ptp(p,axis=0),1)
    for q,d in layers:m.vertices.extend((center+y,AX+x,d) for x,y in q)
    def tri(idx,tile):
        m.triangle(idx,[uv(tile,*((p[i%n]-origin)/sz)) for i in idx])
    for k in range(3):
        for j in range(n):
            a=k*n+j;b=k*n+(j+1)%n
            vec=p[b%n]-p[j]
            brightness=vec[0]-vec[1]
            mat=side if k==1 else (edge if brightness>.1 else 'dark')
            tri((a,b,b+n),mat);tri((a,b+n,a+n),mat)
    for a,b,c in triangulate(r):
        tri((c,b,a),material)
        tri((a+3*n,b+3*n,c+3*n),material)
    return orient(m)

def rect(x,y,w,h,c=.7):
    return [(x-w+c,y-h),(x+w-c,y-h),(x+w,y-h+c),(x+w,y+h-c),
            (x+w-c,y+h),(x-w+c,y+h),(x-w,y+h-c),(x-w,y-h+c)]

def crossguard(stage, width, g):
    m=Mesh()
    # Lower guard rim, main bar and individual end blocks.
    m.add(plate(rect(0,-7,width+3,3.1,1),5.9,'dark',.84,'metal'))
    if stage==0:
        poly=[(-g,-5),(-23,-5),(-22,-7),(20,-7),(22,-5),(g,-5),(g,5),(14,6),(12,9),(-14,9),(-16,6),(-g,5)]
    elif stage==1:
        poly=[(-g,-4),(-14,-6),(-10,-8),(10,-8),(14,-6),(g,-4),(g,4),(13,6),(11,9),(-11,9),(-13,6),(-g,4)]
    elif stage==2:
        poly=[(-g,-6),(-13,-6),(-10,-8),(11,-8),(14,-6),(g,-6),(g,3),(g-6,5),(10,5),(8,9),(-8,9),(-10,5),(-g+6,5),(-g,3)]
    else:
        poly=[(-g,-7),(-g+10,-7),(-g+11,-3),(-14,-3),(-13,-7),(13,-7),(14,-3),
              (g-11,-3),(g-10,-7),(g,-7),(g,7),(g-10,7),(g-11,5),(12,5),(11,10),(-11,10),(-12,5),(-g+11,5),(-g+10,7),(-g,7)]
    m.add(plate(poly,6.95,'inset' if stage in (2,4) else 'dark',.93,'metal'))
    for side in (-1,1):
        def stripe(shape,z,tile,r=.77):
            m.add(plate([(side*x,y) for x,y in shape],z,tile,r,'light'))
        if stage in (0,1,2):
            stripe(rect(g-3.2,0,3.6,5.5,1),7.45,'metal')
            stripe([(7,-3),(g-6,-3.4),(g-6,-.7),(11,-.35),(10,3),(7,3)],7.3,'metal',.88)
        else:
            stripe(rect(g-5,0,5.5,8.3,.75),7.45,'metal',.88)
            stripe(rect(g-5,1,3.65,4.8,.3),7.93,'dark' if stage==3 else 'inset')
            stripe([(10,-1.5),(g-12,-1.5),(g-12,-6.8),(g-9,-6.8),(g-9,1.4),(10,1.4)],7.47,'metal',.93)
    if stage==4:
        p=[(-14,0),(-13,-5),(-9,-10),(-5,-12),(0,-13),(5,-12),(9,-10),(13,-5),
           (14,0),(12,6),(9,10),(-9,10),(-12,6)]
        m.add(plate(p,8.85,'mark',.9,'metal'))
        m.add(plate(rect(0,9,7.8,1.6,.5),9.15,'metal',.88,'light'))
    elif stage==3:
        m.add(plate(rect(0,-.7,8.5,12.6,1),8.15,'metal',.84,'light'))
        m.add(plate(rect(0,0,4.7,8,.8),8.96,'dark'))
        m.add(plate(rect(0,0,2.1,6.4,.35),9.43,'metal'))
    elif stage==2:
        m.add(plate([(-9,-6),(-6,-11),(6,-11),(9,-6),(9,4),(4,9),(-4,9),(-9,4)],7.87,'metal',.85,'light'))
        m.add(plate(rect(0,-1,3.5,8,.7),8.57,'core'))
    else:
        m.add(plate(rect(0,0,9,9.45,1),8.24,'metal',.81,'light'))
        m.add(plate(rect(0,0,5.3,6.9,1),8.74,'trim',.75,'metal'))
    return m
