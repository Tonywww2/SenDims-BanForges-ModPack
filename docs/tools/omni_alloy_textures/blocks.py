"""Seamless 16x16 block textures; pnoise is shared with fluids.py."""
import random
from common import reg
from core import hx
from palette import PALETTES
from PIL import Image

def pnoise(seed, cell=4, octaves=2, size=16, cell_y=None):
    """Periodic noise. Unequal horizontal and vertical spans are used for flowing strips."""
    rng = random.Random(seed)
    out = [[0.0]*size for _ in range(size)]
    sy = cell_y or cell
    sx = cell
    total = 0
    for octave in range(octaves):
        amplitude = .5**octave
        nx, ny = size//sx, size//sy
        lattice = [[rng.random() for _ in range(nx)] for _ in range(ny)]
        for y in range(size):
            y0, dy = divmod(y,sy)
            y1 = (y0+1)%ny
            v = dy/sy
            v = v*v*(3-2*v)
            for x in range(size):
                x0, dx = divmod(x,sx)
                x1 = (x0+1)%nx
                u = dx/sx
                u = u*u*(3-2*u)
                a = lattice[y0][x0]*(1-u)+lattice[y0][x1]*u
                b = lattice[y1][x0]*(1-u)+lattice[y1][x1]*u
                out[y][x] += amplitude*(a*(1-v)+b*v)
        total += amplitude
        sx,sy = max(1,sx//2),max(1,sy//2)
    return [[value/total for value in row] for row in out]


class Tex:
    """A single toroidally wrapped face, without antialiasing or per-pixel grain."""
    def __init__(self):
        self.px = [[None] * 16 for _ in range(16)]

    def put(self, x, y, colour):
        self.px[y % 16][x % 16] = hx(colour) if isinstance(colour, str) else colour

    set = put

    def img(self):
        im = Image.new('RGBA', (16, 16))
        im.putdata([c for row in self.px for c in row])
        return im


# Sparse clusters, not single-pixel noise. Surfaces stay lighter than their inlays.
ROCK = {
    'dfe6c4': '76865c 99a378 b5be94 ced1ab e3e3be f6f0d7',
    'ebe3c4': '845637 b78a57 d3ab72 e8cc95 f5e2b9 fff3d9',
    'cfd2d6': '565368 74768a 9295a7 b3b6c2 cccecf e9e8de',
    '7ab8e8': '274579 3864ac 538ccf 73b3e3 99d4f2 d9f5ff',
    'a8dcf0': '345177 487bab 609dc7 88bfdf b3e3ef e8fffe',
    '7ec0e8': '254c88 366aab 508ccc 71b3df 92d1ea d5f3ff',
    'bfe8f6': '4e6b9f 6d90be 87b6da a4d5e9 ccebf3 f7fff9',
    'b8c4cc': '374354 5b6d85 8294a5 9eafba bdcacc e1eaec',
    '3a3448': '161527 211e34 302942 403656 594774 715793',
    'ece8dc': '82737c a89a94 c4b7a8 d9cebc e9decc fcf0d9',
    '6a3a3a': '28131e 421e27 642d34 823c3e a75147 be6451',
    '8ab8e0': '2d4b87 4568a7 5e8ac8 83b2e0 a8d9ed e3f9ff',
    'e8783a': '76212c a13625 c85527 e77732 fda955 ffd989',
    'e8d8e8': '865583 a16ea8 c083ac d991b0 eab0bd f7d6d1',
    'd8e8e0': '4b7471 6c9380 7eb8a1 9bceb0 c3e1bc dbecce',
    'e8e0c8': 'a0694b c08760 dca771 e8c282 f3da9a fdeec4',
    'd0d8f0': '595482 7776ad 8c96cc adb8df c3d1ea e5effd',
    '5ab8a0': '123741 255856 338271 51af8e 7ad2b1 c8f5cc',
    '8a6ab0': '352442 463455 634674 8261a2 b481c6 edbcff',
}
TINTS = {
    '8fbf5e':'leaf', '9cc47a':'leaf', 'e9bd4e':'wax', 'a66ee0':'amethyst',
    'b07ad0':'amethyst', 'e8b83a':'gold', '5ec8d8':'mint', 'f08a3a':'redh',
    'd9884c':'copper', 'b06a3a':'copper', 'ece6e0':'tofu',
}


def RP(h):
    if h in TINTS:
        return PALETTES[TINTS[h]]
    return tuple(hx(colour) for colour in ROCK[h].split())


def base(ramp, seed, cell=4, lo=1):
    """The low-contrast ground stays visible between ore deposits."""
    t = Tex()
    masses = pnoise(seed, cell, 2)
    for y, row in enumerate(masses):
        for x, height in enumerate(row):
            step = round(3 + (height - .5) * 3)
            t.put(x, y, ramp[max(lo, min(4, step))])
    # Small shelves interrupt the soft masses in the stone. Each lip has a shadow.
    if cell == 4:
        for dx, dy, lines in [
            (1, 1, ('.2222', '3444.')), (10, 3, ('22.', '.44')),
            (4, 8, ('..22', '2244', '44..')), (11, 12, ('222.', '.444')),
            (0, 13, ('32', '44')), (7, 15, ('22', '.4'))
        ]:
            mineral(t, dx+seed, dy+seed//4, ramp, *lines)
    return t


def mineral(t, x, y, ramp, *rows):
    for dy, row in enumerate(rows):
        for dx, level in enumerate(row):
            if level != '.':
                t.put(x + dx, y + dy, ramp[int(level)])


@reg('block/omni_bio_01_block','盐卤凝固构件','block')
def _():
    curd, leaf = RP('dfe6c4'), RP('9cc47a')
    t = base(curd, 11)
    for x,y in [(3,2), (11,5), (7,12), (15,10)]:
        mineral(t, x,y, leaf, '.44', '32.')
        mineral(t, x-1,y+1, curd, '5..5', '.54.')
    mineral(t, 4,6,curd, '255.', '.45.', '...2')
    return t


@reg('block/omni_bio_13_precursor','蜜蜂方块转化前驱块','block')
def _():
    r, honey = RP('ebe3c4'), RP('e9bd4e')
    t = base(r, 21, cell=8)
    mineral(t, 1,2, honey, '.222.', '23443', '24453', '.433.')
    mineral(t, 10,9, honey, '.323', '2344', '.435')
    mineral(t, 6,12, honey, '32', '44')
    mineral(t, 13,1, r, '222', '.34')
    mineral(t, 15,9, r, '.22.', '4554')
    mineral(t, 8,4, r, '..2', '.24', '44.')
    return t


@reg('block/omni_bio_13_block','蜜蜂方块转化构件','block')
def _():
    wax, leaf = RP('e9bd4e'), RP('8fbf5e')
    t = Tex()
    cell = ('44333344','43211123','32lllll2','3lllllll',
            '3lllllll','42lllll2','45233325','34555554')
    for y in range(16):
        for x in range(16):
            k = cell[y%8][(x + 4*(y//8))%8]
            t.put(x,y, leaf[3] if k=='l' else wax[int(k)])
    for x,y in ((1,2),(9,2),(5,10),(13,10)):
        mineral(t,x,y,leaf,'.2222.','244332','343333','.3444.')
    mineral(t, 2,3,leaf,'54','4.')
    mineral(t, 6,11,wax,'44.','245','333')
    mineral(t, 14,12,leaf,'.54','44.')
    return t


def holystone(seed):
    return base(RP('cfd2d6'), seed)


@reg('block/omni_aether_03_precursor','圣石碎片转化前驱块','block')
def _():
    t, p = holystone(31), RP('a66ee0')
    mineral(t, 1,3,p, '..12','1452','342.')
    mineral(t, 9,9,p, '.1..','1452','24.3')
    mineral(t, 6,12,p,'34','2.')
    mineral(t, 12,1,RP('e8b83a'),'13','34')
    return t


@reg('block/omni_aether_09_precursor','枯萎孢子转化前驱块','block')
def _():
    t, p = holystone(41), RP('8a6ab0')
    mineral(t, 2,2,p, '.111.', '15332','13122','.222.')
    mineral(t, 11,6,p, '..12', '.143','122.')
    mineral(t, 6,11,p, '.12','142','22.')
    mineral(t, 1,10,p, '23','3.')
    mineral(t, 9,1,p,'12')
    return t


@reg('block/omni_aether_12_precursor','金色史维特球转化前驱块','block')
def _():
    t, gold, p = holystone(51), RP('e8b83a'), RP('b07ad0')
    mineral(t,1,4, gold,'.122.', '15442','14332','.321.')
    mineral(t,10,9,gold,'.12','154','23.')
    mineral(t,6,11,p,'1..','341','23.')
    mineral(t,10,2,p,'.12','242')
    return t


@reg('block/omni_aether_03_block','圣石碎片转化构件','block')
def _():
    t, a = holystone(61), RP('e8b83a')
    mineral(t,1,2,a,'.111.', '25442', '.4331', '...25')
    mineral(t,12,2,a,'.22','34.')
    mineral(t,6,9,a,'....1', '..134', '.253.', '34...')
    mineral(t,1,11,a,'12', '43')
    mineral(t,12,13,a,'24')
    return t


@reg('block/omni_aether_04_block','史维特球转化构件','block')
def _():
    j = RP('7ab8e8')
    t = base(j,71,cell=8)
    mineral(t,1,2,j, '.4454.', '453332', '433332', '.3322.', '..22..')
    mineral(t,9,8,j, '.544.', '44332', '43332', '.222.')
    mineral(t,12,1,j,'44','32')
    mineral(t,3,12,j,'.44', '432', '.2.')
    return t


@reg('block/omni_aether_05_block','冰石冻结构件','block')
def _():
    i = RP('a8dcf0')
    t = base(i,81,cell=8)
    for x,y,n in [(1,9,7),(3,10,4),(9,15,5),(13,4,6),(11,6,2)]:
        for d in range(n):
            t.set(x+d,y-d,i[5 if 1 <= d < n-2 else 4])
            t.set(x+d,y-d+1,i[4 if d < n//2 else 3])
    mineral(t,8,6,RP('a66ee0'),'43','.2')
    mineral(t,4,13,RP('a66ee0'),'43.')
    return t


@reg('block/omni_aether_06_block','冰饰品冻结构件','block')
def _():
    i = RP('7ec0e8')
    t = base(i,91,cell=8)
    mineral(t,3,2,i,'..4..','.454.','45554','.454.','..4..')
    mineral(t,11,10,i,'.5.','454','.4.')
    mineral(t,1,11,i,'..44','.43.','43..')
    mineral(t,10,4,i,'..44','.54.','44..')
    return t


@reg('block/omni_aether_07_block','群系放置转化构件','block')
def _():
    # A single 16px rhombus is shared by the four corners.
    i = RP('bfe8f6')
    t = Tex()
    for y in range(16):
        for x in range(16):
            u,v = (x+y)%16, (x-y)%16
            k = 3 if u>v else 2
            if min(u,v) < 2:
                k = 4 if v>1 else 5
            elif (u<8 and v<8) or (u>10 and v>10):
                k = 3
            t.put(x,y,i[k])
    return t


@reg('block/omni_aether_14_block','瓦解号角构件','block')
def _():
    stone = RP('b8c4cc')
    t = base(stone,131)
    mineral(t,0,3,stone,'...........11...', '.........11.4111', '11.....11.44...4',
            '4411121.4.......', '...4414.........', '....14..........', '...14...........')
    mineral(t,3,9,stone,'14.....', '.144...', '..114..', '...41..','.....1.')
    mineral(t,9,2,stone,'14..','.14.','..1.')
    return t


@reg('block/omni_mana_feed','虹移腔室基座','block')
def _():
    t = base(RP('3a3448'),141)
    seam = [hx(c) for c in ('765087','a25f96','d58c95','dfba76','80ba95','66aab3','8774bf')]
    # Short branching iridescent inclusions sit in the dark strata.
    mineral(t,1,2,seam,'..22......','.12334....','11....4455','........56')
    mineral(t,6,9,seam,'......11..','..66543211','65....3...','......2...')
    mineral(t,1,12,seam,'45','6.')
    return t


@reg('block/omni_mana_01_block','白雏菊转化构件','block')
def _():
    r = RP('ece8dc')
    t = base(r,151)
    for x,y in ((2,2),(10,9)):
        mineral(t, x,y,r,'..5..','.454.','55.55','.454.','..5..')
        t.put(x+2,y+2,'e7af50')
        mineral(t, x-1,y+4,RP('9cc47a'),'43','34')
    mineral(t,9,3,r, '..22','244.')
    return t


def ore(t, ramp, sx, sy):
    for x,y,shape in [
        (1,2,('.11.', '1542', '.432','..2.')),
        (10,1,('12.', '452','23.')),
        (7,7,('..21', '.351', '33..')),
        (2,11,('123', '.54', '.3.')),
        (12,12,('13', '42')),
    ]:
        mineral(t,x+sx,y+sy,ramp,*shape)
    return t


@reg('block/omni_mana_02_block','凝矿兰构件','block')
def _():
    return ore(base(RP('ece8dc'),161),RP('5ec8d8'),0,0)


@reg('block/omni_mana_03_block','狱火凝矿兰构件','block')
def _():
    return ore(base(RP('6a3a3a'),171),RP('f08a3a'),1,-1)


@reg('block/omni_mana_04_block','石莲转化构件','block')
def _():
    t = Tex()
    bands = [RP(c) for c in ('e8d8e8','d8e8e0','e8e0c8','d0d8f0')]
    shifts = (0,0,0,1,1,1,2,2,2,1,1,0,0,-1,-1,0)
    for y in range(16):
        for x in range(16):
            b, line = divmod(y+shifts[x],4)
            level = (2,3,3,4)[line]
            if (x + b*5) % 11 < 3 and line == 2:
                level = 4
            t.put(x,y,bands[b%4][level])
    return t


def panel(charged):
    t = Tex()
    copper = RP('d9884c')
    inset = RP('5ab8a0' if charged else 'ece6e0')
    # The copper rails stay put while the electrode changes colour.
    for x,y in [(0,0),(8,0),(0,8),(8,8)]:
        mineral(t,x,y,copper,'54444443','43333332','43222222','43222222',
                '43222222','43222222','43222222','32222221')
        if charged:
            mineral(t,x+1,y+1,inset, '111112','135433','154333','143332','133322','233222')
        else:
            mineral(t,x+1,y+1,inset, '222222','235443','254433','244333','243333','233333')
    return t


@reg('block/omni_engineering_08_precursor','万用电解前驱块','block')
def _():
    return panel(False)


@reg('block/omni_engineering_08_block','万用电解构件','block')
def _():
    return panel(True)


@reg('block/omni_pneumatic_15_precursor','AE 熵变前驱块','block')
def _():
    b = RP('8ab8e0')
    t = base(b,201,cell=8)
    for x,y in ((3,2),(10,9),(13,3),(2,12)):
        mineral(t,x,y,b,'.44.', '4532', '.32.')
    return t


@reg('block/omni_pneumatic_15_block','AE 熵变构件','block')
def _():
    ice, heat = RP('8ab8e0'), RP('e8783a')
    t = Tex()
    # Jagged thermal front: narrow lit edges and larger quiet areas of ice and slag.
    drift = (0,0,1,1,1,0,0,-1,-1,0,1,1,0,0,0,0)
    for y in range(16):
        for x in range(16):
            d = (x+y+drift[x])%16
            if d<8:
                t.put(x,y,ice[(2,2,3,3,3,3,4,5)[d]])
            else:
                t.put(x,y,heat[(5,4,3,3,3,2,2,2)[d-8]])
    mineral(t,2,1,ice,'44','5.')
    mineral(t,12,7,ice,'.44','44.')
    mineral(t,4,7,heat,'34','23')
    return t
