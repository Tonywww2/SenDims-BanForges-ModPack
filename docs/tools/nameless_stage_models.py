"""Build the first four tachi from the broadside landmarks on the design sheet."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from crownless_model import bounds, surface
from gen_nameless_textures import atlas_uv, bake_atlas, section_outline
from generate_zenith_model import triangulate


REFERENCE = Path(__file__).resolve().parents[1] / "model-previews/nameless-series-reference.png"
SIZE = (512, 128)


@dataclass(frozen=True)
class Design:
    length: float
    grip_y: int
    steel: tuple
    guard: tuple
    grip: tuple
    scabbard: tuple


# Sections are (sheet X, spine Y, edge Y). The guard is traced separately so
# a hooked or forked outline does not need additional two-sided surfaces.
DESIGNS = {
    "faded": Design(250, 90,
        ((104,80,81),(128,84,98),(145,87,108),(231,96,121),(235,97,121),
         (238,97,117),(242,97,121),(375,102,130),(460,101,131),
         (520,98,129),(580,93,125),(710,81,116),(780,72,111)),
        ((774,69),(780,67),(780,58),(789,44),(804,43),(816,61),(821,64),
         (822,115),(815,118),(806,136),(789,136),(780,118),(776,118)),
        ((810,65,116),(824,69,111),(903,68,108),(956,65,110),(963,59,115),
         (981,59,116),(989,71,104)),
        ((1065,65,110),(1073,64,119),(1084,63,122),(1095,65,123),(1115,68,126),
         (1138,73,127),(1270,84,135),(1360,85,136),(1555,74,129),(1668,65,122),
         (1695,57,124),(1710,52,126),(1721,52,125),(1732,60,114))),
    "lone": Design(254, 244,
        ((78,226.8,228),(110,232,252),(145,237,263),(231,245,278),(335,252,287),
         (414,253,288),(520,250,286),(650,238,277),(752,225,267),(802,218,264)),
        ((788,216),(799,211),(799,193),(793,187),(783,187),(779,194),(771,194),
         (767,189),(777,175),(803,175),(819,191),(819,209),(824,212),(834,212),
         (837,218),(844,219),(847,226),(847,262),(840,270),(833,275),(822,275),
         (822,295),(810,309),(785,310),(777,300),(777,293),(785,292),(791,298),
         (799,298),(804,292),(804,273),(797,268),(797,227),(788,223)),
        ((837,220,267),(848,224,265),(902,223,263),(960,223,265),(967,214,271),
         (981,214,271),(991,227,258)),
        ((1065,218,272),(1075,216,283),(1084,216,285),(1095,218,285),(1115,223,287),
         (1138,229,289),(1270,238,294),(1360,241,296),(1555,235,289),(1625,230,285),
         (1668,222,282),(1695,218,285),(1710,217,284),(1721,213,286),(1733,213,284),
         (1740,224,274))),
    "thunder": Design(258, 408,
        ((79,383,384),(111,388,407),(145,392,421),(231,403,439),(335,408,450),
         (414,409,453),(520,403,451),(650,392,443),(752,381,435),(799,377,434)),
        ((755,378),(769,380),(775,388),(791,386),(792,380),(799,371),(787,367),
         (773,368),(790,348),(845,330),(809,359),(826,368),(817,379),(832,380),
         (838,390),(838,429),(834,436),(819,436),(819,441),(828,447),(811,455),
         (855,481),(798,469),(776,458),(798,444),(794,438),(784,437),(783,401),
         (767,401)),
        ((827,381,434),(839,389,430),(902,388,428),(959,387,430),(966,380,436),
         (981,378,436),(991,389,423)),
        ((1065,378,435),(1074,376,444),(1084,376,448),(1095,376,449),(1115,381,452),
         (1138,389,453),(1270,397,461),(1360,400,462),(1555,394,457),(1668,385,451),
         (1695,377,452),(1710,375,450),(1723,371,452),(1733,371,447),(1741,381,437))),
    "judgement": Design(262, 574,
        ((72,545,546),(111,550,577),(145,554,589),(231,560,610),(335,564,622),
         (414,565,625),(520,561,623),(650,553,616),(752,543,611),(783,539,611)),
        ((779,518),(788,515),(789,506),(797,504),(812,486),(812,519),(799,526),
         (799,535),(825,536),(828,542),(838,546),(844,553),(844,595),(840,602),
         (828,604),(826,613),(806,614),(800,617),(800,625),(815,634),(815,665),
         (802,648),(794,647),(791,639),(780,635),(780,609),(789,600),(789,554),
         (779,544)),
        ((831,546,601),(845,554,596),(903,553,594),(958,553,595),(967,545,602),
         (981,544,602),(991,555,590)),
        ((1062,543,609),(1075,541,624),(1084,540,627),(1095,540,629),(1115,544,631),
         (1138,551,633),(1160,553,634),(1270,560,636),(1360,561,638),(1555,556,634),
         (1625,553,631),(1668,545,629),(1695,543,631),(1710,537,631),(1720,536,634),
         (1733,536,631),(1744,544,620))),
}

# Brass plates extend past the end bands on the green and violet scabbards.
FITTINGS = {
    "lone": (
        ((1089,219),(1117,222),(1114,229),(1114,251),(1127,253),(1127,265),
         (1143,267),(1143,284),(1090,280)),
        ((1666,222),(1718,216),(1720,279),(1683,283),(1686,266),(1699,264),
         (1699,252),(1710,250),(1710,245),(1695,246),(1691,233),(1674,236))),
    "judgement": (
        ((1091,542),(1121,545),(1115,552),(1115,580),(1126,581),(1129,591),
         (1151,593),(1168,618),(1168,630),(1093,627)),
        ((1653,549),(1704,544),(1716,555),(1716,603),(1706,626),(1671,630),
         (1684,605),(1707,602),(1708,592),(1692,593),(1685,573),(1662,574))),
}


def beveled_section(x, top, bottom, depth, profile):
    face = [(x, top + (bottom-top)*fraction, depth*z) for fraction,z in profile]
    return face + [(xx,y,-z) for xx,y,z in reversed(face)]


def rect(points, pad=2):
    xx, yy = np.asarray(points).T
    return (int(np.floor(min(xx)))-pad, int(np.floor(min(yy)))-pad,
            int(np.ceil(max(xx)))+pad+1, int(np.ceil(max(yy)))+pad+1)


class StageModel:
    def __init__(self, name):
        self.name = name
        self.design = d = DESIGNS[name]
        self.tip, self.root = d.steel[0][0], d.steel[-1][0]
        self.scale = d.length / (self.root-self.tip)
        self.patches = {"guard": (rect(d.guard), (2,64,70,126))}
        for part,sections,box in (("steel",d.steel,(2,2,510,57)),
                                  ("scabbard",d.scabbard,(75,63,510,99)),
                                  ("grip",d.grip,(75,104,231,126))):
            points = [(x,y) for x,t,b in sections for y in (t,b)]
            self.patches[part] = rect(points), box

    def texture(self):
        design = self.design
        outlines = {
            "steel": section_outline(design.steel),
            "scabbard": section_outline(design.scabbard),
            "grip": section_outline(design.grip),
            "guard": design.guard,
        }
        return bake_atlas(REFERENCE, self.patches, SIZE, outlines)

    def uv(self, material, x, y):
        return atlas_uv(self.patches[material], SIZE, x, y)

    def position(self, x, y, z, material):
        d = self.design
        if material == "scabbard":
            left, mouth = d.scabbard[0][0], d.scabbard[-1][0]
            fraction = (mouth-x)/(mouth-left)
            wx = -35 - fraction*(d.length+8)
            blade_x = max(self.tip, self.root+(wx+36)/self.scale)
            bt,bb = bounds(d.steel,blade_x)
            st,sb = bounds(d.scabbard,x)
            # Fit the cavity to the blade's bend along its entire travel.
            half = max((sb-st)*self.scale/2, (bb-bt)*self.scale/2 + 2.8)
            wy = ((bt+bb)/2-d.grip_y)*self.scale + 3.6
            return wx, wy + (2*y-st-sb)*half/(sb-st), z
        xscale = self.scale if x <= self.root else 78/(d.grip[-1][0]-self.root)
        return -36+(x-self.root)*xscale, (y-d.grip_y)*self.scale+3.6, z

    def solid(self, rings, material, caps=None):
        return surface(rings, material, caps, position=self.position, texcoord=self.uv)

    def blade(self, start, end):
        d = self.design
        profile = ((0,.38),(.18,.95),(.48,1),(.80,.66),(1,.045))
        rings = []
        for x in sorted({start,end,*(x for x,_,_ in d.steel if start<x<end)}):
            top,bottom = bounds(d.steel,x)
            depth = np.interp(x,(self.tip,self.tip+55,self.root),(.08,1.2,2.1))
            rings.append(beveled_section(x,top,bottom,depth,profile))
        return self.solid(rings,"steel")

    def guard(self):
        outline = np.asarray(self.design.guard,dtype=float)
        area = np.sum(outline[:,0]*np.roll(outline[:,1],-1) - outline[:,1]*np.roll(outline[:,0],-1))
        if area < 0:
            outline = outline[::-1]
        # Cut individual bevels on both faces, preserving pinched corners
        # and large notches in the paired hooks/lightning bolts.
        edges = np.roll(outline,-1,axis=0)-outline
        edges /= np.linalg.norm(edges,axis=1)[:,None]
        normals = np.column_stack((-edges[:,1],edges[:,0]))
        directions = normals + np.roll(normals,1,axis=0)
        inset = outline + directions * (1.25 / np.maximum(.48,np.sum(directions*normals,axis=1)))[:,None]
        rings = [[(x,y,z) for x,y in points] for z,points in
                 ((-4.7,inset),(-2.7,outline),(2.7,outline),(4.7,inset))]
        mesh = self.solid(rings,"guard",lambda ring: triangulate([(x,y) for x,y,_ in ring]))
        # A central, thicker ferrule surrounds the tang behind the quillons.
        cx = {"faded":800,"lone":819,"thunder":809,"judgement":811}[self.name]
        height = {"faded":43,"lone":31,"thunder":34,"judgement":38}[self.name]
        top = self.design.grip_y-height
        bottom = self.design.grip_y+height
        profile = ((0,.55),(.19,1),(.81,1),(1,.55))
        rings = [beveled_section(cx+dx,top+bevel,bottom-bevel,z,profile)
                 for dx,bevel,z in ((-9,4,4.8),(-6,0,6.3),(5,0,6.3),(9,5,4.8))]
        mesh.add(self.solid(rings,"guard"))
        return mesh

    def hilt(self):
        d = self.design
        profile = ((0,.53),(.15,1),(.83,1),(1,.53))
        sections = [(x,top,bottom,4.65 if x < d.grip[-2][0] else 5.35)
                    for x,top,bottom in d.grip]
        # A shallow ridge under each broad turn of the wrap catches side light.
        first,last = sections[1][0], sections[3][0]
        wraps = {"faded":8,"lone":5,"thunder":5,"judgement":5}[self.name]
        for i,x in enumerate(np.linspace(first,last,wraps+1)[1:-1]):
            top,bottom = bounds(d.grip,x)
            sections.append((x,top,bottom,4.30 if i % 2 else 4.90))
        rings = [beveled_section(x,top,bottom,depth,profile)
                 for x,top,bottom,depth in sorted(sections)]
        mesh = self.solid(rings,"grip")
        mesh.add(self.guard())
        return mesh

    def sheath(self, aura=False):
        d = self.design
        profile = ((0,.53),(.14,1),(.84,1),(1,.53))
        rings = []
        def ring(x, inner):
            top,bottom = bounds(d.scabbard,x)
            mid = (top+bottom)/2
            half = (bottom-top)/2
            cuff = x < 1120 or x > d.scabbard[-1][0]-49
            if inner:
                half *= .89
            depth = 3.65 if inner else 5.2 + .9*cuff + .6*aura
            return beveled_section(x,mid-half,mid+half,depth,profile)
        for x,_,_ in d.scabbard:
            rings.append(ring(x,False))
        if not aura:
            stations = [s[0] for s in d.scabbard]
            for x in (stations[-1], *stations[-3:1:-3], stations[1]):
                rings.append(ring(x,True))
        mesh = self.solid(rings,"scabbard")
        if aura:
            left,mouth = d.scabbard[0][0],d.scabbard[-1][0]
            coords = []
            for points in rings:
                for x,y,_ in points:
                    top,bottom=bounds(d.scabbard,x)
                    coords.append(((x-left)/(mouth-left), (y-top)/(bottom-top)))
            mesh.uvs = [tuple(coords[i] for i in face) for face in mesh.faces]
        else:
            for outline in FITTINGS.get(self.name, ()):
                poly = np.asarray(outline,dtype=float)
                inset = poly.mean(axis=0) + (poly-poly.mean(axis=0))*.97
                for side in (-1,1):
                    rings = []
                    for contour,offset in ((poly,-.40),(inset,.80)):
                        rim = []
                        for x,y in contour:
                            top,bottom = bounds(d.scabbard,x)
                            fraction = (y-top)/(bottom-top)
                            exposed = 5.2 + .9*(x < 1120 or x > d.scabbard[-1][0]-49)
                            depth = exposed*np.interp(fraction,(0,.14,.84,1),(.53,1,1,.53))
                            rim.append((x,y,side*(depth+offset)))
                        rings.append(rim)
                    mesh.add(self.solid(rings,"scabbard",
                             lambda ring: triangulate([(x,y) for x,y,_ in ring])))
        return mesh

    def parts(self):
        cut = self.root - .295*(self.root-self.tip)
        hilt = self.hilt()
        blade = self.blade(self.tip,self.root)
        broken = self.blade(cut,self.root)
        blade.add(hilt)
        broken.add(hilt)
        return {"blade":blade, "blade_damaged":broken, "sheath":self.sheath(),
                "blade_fragment":self.blade(self.tip,cut), "effect":self.sheath(aura=True)}
