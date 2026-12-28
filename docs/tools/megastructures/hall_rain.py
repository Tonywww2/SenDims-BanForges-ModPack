"""雨幕隔离院的同层合楼。z=16 接旧舱，z=24 穿过整座设备的中心。

屋面和铺地以 a=距中轴、d=距拼缝放样。跨缝的旋转件用 s*d 作有向
距离，s 为所在舷的符号。这样两半可共用正中一排，叶片也能连续转过它。
"""

from math import hypot

from assemble import Model
from expanse_rain import (
    AMBER, BRICK, CLIP, DAMP, DUST, ICE, IRON, LAMP, LEAF, MILK, MIST, MOSS,
    PEAT, RIB, ROT, RUST, SAP, SCAR, SEAL, SIGNS, STEM, STONE, TAR, TEAL,
    TILE, WET, WHITE,
)


FOG = 'light_gray_concrete'
BLUE = 'light_blue_concrete'
OCHRE = 'orange_terracotta'
_GLAZE = (None, TEAL, RUST, CLIP, SCAR, LEAF, WHITE, BLUE, OCHRE)


# 上两层从房心一直架到下一间。每一行由中线向右读，左舷镜像。
# 伞沟、排泥管、锯床吊轨、供氧管、根茎、风道、分光棱和放归叉。
_SPARS = {
    1: ((MILK, TEAL, MILK), (WET, None, MILK)),
    2: ((IRON, TAR, BRICK), (RUST, None, STONE)),
    3: ((DUST, IRON),       (None, CLIP)),
    4: ((TAR, WHITE),       (SCAR, MILK)),
    5: ((STEM, LEAF),       (SAP,)),
    6: ((WET, DAMP, MILK),  (None, None, WHITE)),
    7: ((ICE, MIST, MILK),  (BLUE, ICE)),
    8: ((DUST, TAR, IRON),  (None, None, CLIP)),
}


def _spine(m, k, top):
    # 四向叠放只在同一只八角座上重叠。其余构件严格在 |x| < z 内，
    # 短撑收在吊耳内侧，(±13, ±13) 的接岩砖、黄箍和双柱全留给原舱。
    base, cap = _SPARS[k]
    for z in range(4):
        for x in range(-3, 4):
            a, b = sorted((abs(x), z))
            if a+b > 4:
                continue
            rim = b == 3 or a+b == 4
            m.put(x, 19, z, IRON if rim else base[0])
            if rim or b <= 1:
                m.put(x, 20, z, MILK if rim else _GLAZE[k] if b else MIST)
    for s in SIGNS:
        # 两道斜分叉。近端在旧顶上方收尖，远端在 y=18 接入吊座内缘。
        for start, length in ((5, 5), (12, 12)):
            for a in range(1, length+1):
                z = start + (a*2)//length
                y = 18 - int(3 <= a <= length-2 or a == 12)
                m.box(s*a, y, z-1, s*a, y+1, z, IRON if a < 3 else DAMP)
                m.put(s*a, y+1, z, base[-1] if a < length else MILK)
        # 两叉之间保留原屋面。短支线随工序改变，长支线向外折回本跨的设备。
        if k == 1:
            for a in range(3, 7):
                m.box(s*a, 18, a+4, s*a, 18, a+5, TEAL)
                m.put(s*a, 19, a+4, MILK)
        elif k == 2:
            for z in range(6, 13):
                a = 4-(z-9)**2//4
                m.box(s*(a-1), 18, z, s*a, 18, z, STONE)
                m.put(s*a, 19, z, RUST)
        elif k == 3:
            for z in (6, 10, 14):
                for a in range(2, 5):
                    m.box(s*a, 17, z, s*a, 21-a, z, IRON)
                    m.put(s*a, 21-a, z, AMBER)
        elif k == 4:
            for a in range(2, 8):
                z = 10+a//2
                m.box(s*a, 18, z, s*a, 18, z+1, WHITE)
                m.put(s*a, 19, z, SCAR)
            m.box(s*7, 18, 14, s*7, 18, 16, SCAR)
        elif k == 5:
            for a in range(2, 6):
                z = 7+a-(s < 0)*2
                m.box(s*a, 18, z-1, s*a, 19, z, STEM)
                m.put(s*a, 19, z-1, LEAF)
            m.put(s*5, 20, z, SAP)
        elif k == 6:
            for z in (7, 9, 11, 19, 24):
                m.box(s*2, 18, z, s*4, 18, z, MILK)
                m.box(s*3, 19, z, s*4, 19, z, WHITE)
                if z >= 16:
                    m.box(s*4, top[4, 24-z][0], z, s*4, 17, z, DAMP)
        elif k == 7:
            for z in range(7, 14):
                a = 5-abs(10-z)
                m.box(s*(a-1), 19, z, s*a, 19, z, ICE)
                m.put(s*a, 20, z, WHITE)
        else:
            # 轨叉在换向座外展开，压住正下方发射橇的两条吊轨。
            for z in range(7, 17):
                a = min(4, (z-3)//2)
                m.box(s*(a-1), 18, z, s*a, 18, z, IRON)
                m.put(s*a, 19, z, CLIP)
    for z in range(4, 25):
        for y, row in ((19, base), (20, cap)):
            for x in range(1-len(row), len(row)):
                block = row[abs(x)]
                if block:
                    m.put(x, y, z, block)
        if z in (5, 12, 17):
            n = len(base)
            m.box(-n, 18, z, n, 18, z, IRON)
            for s in SIGNS:
                m.put(s*n, 19, z, CLIP)
                m.put(s*n, 20, z, MILK)


def _paving(k, a, d, s):
    # 接住旧院两条病床轮槽。第三格的短釉边在大跨里汇入各自工序的地纹。
    if a == 2:
        return IRON if d != 7 else CLIP
    if a == 3 and d >= 7:
        return _GLAZE[k]
    if a >= 13:
        return BRICK if a == 15 else DAMP if a == 14 else TILE
    if k == 1:
        r = round(hypot(a, d))
        if r in (3, 8) or a == 10:
            return TEAL
        if a == 9 or r in (4, 7):
            return WET
        if a == d or not a:
            return MILK
    elif k == 2:
        r = round(hypot(a, d)) + (s < 0 and d > 0 and a > 0)
        if r in (5, 10, 11):
            return RUST if r != 11 else PEAT
        if r in (6, 9):
            return STONE
    elif k == 3:
        if a in (7, 9):
            return IRON
        if a == 8:
            return AMBER if d % 4 else CLIP
        if a >= 4 and (d+a//2) % 5 == 0:
            return STONE
    elif k == 4:
        if a in (6, 8):
            return IRON if d != 6 else SCAR
        if a == 7 or d in (0, 6):
            return WHITE
        if a > 8:
            return DAMP if d < 6 else TAR
    elif k == 5:
        if a+d in (7, 14) or a == 11:
            return LEAF
        if a+d in (8, 15) and a >= 4:
            return SAP
        if a >= 9:
            return DAMP
    elif k == 6:
        if (a//2-d) % 6 in (0, 1):
            return WHITE if a > 4 else TEAL
        if a in (9, 10):
            return WET
    elif k == 7:
        if a+d in (4, 10):
            return MILK
        if a+d in (5, 11):
            return ICE if d < 3 else WET if d < 6 else AMBER
        if a+d <= 3:
            return BLUE
    else:
        if a in (4, 6):
            return IRON
        if a == 5:
            return CLIP if d in (0, 5, 6) else MILK
        if a >= 7 and a+d//2 in (10, 11):
            return OCHRE if a+d//2 == 10 else TAR
    if a < 2:
        return TILE
    return FOG if (a//4 + d//4) % 2 else TILE


def _keel(m, k):
    # 水面仰看能沿 ±13 的托梁和 ±2 的回流管一直追到吊舱腹部。
    # 透底的沟槽留空，弧梁和折梁只在交汇处下探到第三格。
    for x in range(-15, 16):
        a, s = abs(x), -1 if x < 0 else 1
        for z in range(16, 25):
            d = 24-z
            tile = _paving(k, a, d, s)
            m.put(x, 0, z, tile)
            if a in (2, 13):
                m.put(x, -1, z, IRON if a == 2 else BRICK)
                if d == 6:
                    m.put(x, -2, z, SEAL)
                elif a == 2:
                    m.put(x, -2, z, STEM, axis='z')
                else:
                    m.put(x, -2, z, MILK)
            elif a >= 14 or a <= 1:
                m.put(x, -1, z, IRON)
            elif tile.endswith('_glass'):
                continue
            elif k in (2, 4, 8) and a in (6, 10):
                m.box(x, -2, z, x, -1, z, STONE if k == 2 else DAMP)
            if k in (1, 2, 7):
                brace = round(hypot(a, d)) in (5, 11)
            elif k in (5, 6, 8):
                brace = a//2+d in (6, 10)
            else:
                brace = d in (1, 6)
            if brace or d == 0:
                m.put(x, -1, z, BRICK)
                if a not in (2, 13):
                    m.put(x, -2, z, _GLAZE[k] if brace else IRON)
                if d == 0 and (a <= 3 or 11 <= a <= 14):
                    m.put(x, -3, z, MILK if a in (3, 11) else IRON)


# 每个剖面给出封板标高、釉面和高出面材一格的明肋。
def _parasol(a, d):
    # 长轴三十格、短轴十六格的倒伞，八根白骨汇向低处的一只雨斗。
    r = max(a, 2*d, (5*(a+2*d)+6)//7)
    spoke = not a or not d or a in (2*d, 2*d-1)
    rib = MILK if spoke else TEAL if r in (7, 14) else None
    return 12+min(6, r*r//37), WET if r < 12 else ICE, rib


def _drum(a, d):
    r = round(hypot(a, d))
    h = 18 if 7 <= r <= 10 else 15 if r < 13 else 12
    rib = RUST if r in (7, 10) else IRON if a == 0 or not d else None
    return h, DUST if r < 7 else STONE if r < 13 else BRICK, rib


def _saw(a, d):
    # 高边下露出的琥珀斜天窗，正对两列封片台。
    q = (a + d//3) % 7
    h = 18-q if a < 13 else 12
    return h, AMBER if q <= 1 else STONE, IRON if not q else CLIP if q == 6 else None


def _ward(a, d):
    r = max(abs(a-9), d-2, (abs(a-9)+d)//2)
    h = 17 if r <= 3 else 15 if r <= 4 else 12
    if a < 4:
        h = 18 if a <= 1 else 14
    rib = WHITE if r == 4 or a == 2 else SCAR if d == 3 and r < 4 else None
    return h, DUST if r < 4 else TAR, rib


def _nursery(a, d):
    # 接穗台的旧悬根从 (±16, 12..16, 17) 探出，拱脚在这里翻高接枝。
    q = abs(a-2*d)
    rib = STEM if q <= 1 or d == 0 else LEAF if q == 2 else None
    return max(19-a*a//25, 2*d+2), SAP if a < 10 else WET, rib


def _lungs(a, d):
    q = (d+a//3) % 5
    h = max(11, 18-(a-8)**2//10-q)
    rib = WHITE if q == 0 else TEAL if a == 1 else None
    return h, DUST if q <= 2 else DAMP, rib


def _lens(a, d):
    q = a+d
    h = max(11, 19-min(q, 9)//2-max(0, q-9))
    rib = WHITE if q in (4, 9, 14) else BLUE if a == d else None
    return h, MIST if q < 4 else ICE if q <= 9 else WET, rib


def _wings(a, d):
    # 翼根压低，翼尖向外上翻；前缘从双轨上方一直掠过侧窗。
    q = d-(a-4)//2
    h = 18-a if a < 5 else 12+(a-4)**2//20
    if q > 2 and a > 4:
        h -= 2
    rib = CLIP if q == 2 else MILK if q == -1 or a == 4 else None
    return h, MIST if -2 <= q <= 2 else DAMP, rib


def _window(k, d, y, h):
    if y == 1 or y == h-1:
        return IRON
    if d >= 7:
        return CLIP if d == 7 and y in (3, h-3) else RIB if d == 7 else BRICK
    if k == 1:
        if y in (2, h-2):
            return MILK
        if y < (6, 3, 4, 8, 6, 4, 7)[d]:
            return DAMP
        return (WET, ICE, WET, TAR, DUST, WET, TEAL)[d]
    if k == 2:
        if y in (3, 9):
            return RUST
        if 5 <= y <= 7:
            return WET if d < 5 else DUST
        return BRICK if y < 5 else STONE
    if k == 3:
        q = (d+y//3) % 6
        if q < 2:
            return IRON if q else CLIP
        return AMBER if y in (3, 8) else DUST if 3 < y < 8 else TILE
    if k == 4:
        if d in (2, 6):
            return SCAR if y in (2, 5, 7, 10) else IRON
        return WHITE if y == 6 else DUST if y in (3, 4, 5, 8, 9, 10) else TAR
    if k == 5:
        if d == abs(y-6) or not d:
            return STEM
        return BRICK if y < 3 else SAP if y+d < 10 else WET
    if k == 6:
        r = round(hypot(d, y-7))
        return MILK if r == 6 else DUST if r < 6 else DAMP
    if k == 7:
        q = abs(y-6)+d
        return MILK if q in (3, 7) else ICE if q < 3 else WET if q < 7 else DAMP
    if y-d in (3, 4):
        return CLIP if y-d == 4 else TAR
    return DAMP if y-d < 3 else MIST if y < 12 else TILE


def _shell(m, k, section):
    top = {}
    for a in range(16):
        for d in range(9):
            h, panel, rib = section(a, d)
            top[a, d] = (max(h, 18) if d == 8 else h, panel, rib)
    for x in range(-15, 16):
        a = abs(x)
        for z in range(16, 25):
            d = 24-z
            h, panel, rib = top[a, d]
            # 高板一直包到相邻低板同层，纵、横向折边都压实。另一半的
            # 第一个截面就是 d=1，亦在 d=0 的邻接表内。
            low = min(top.get(p, (h,))[0] for p in
                      ((a, d), (a-1, d), (a+1, d), (a, d-1), (a, d+1)))
            if a == 15:
                for y in range(1, h):
                    m.put(x, y, z, _window(k, d, y, h))
            elif d == 8:
                # 旧舱顶在不同转向、房型之间相差数格。整片高窗从第九格
                # 搭到最高封板；两翼收住旧舱削角，中央留下 23×8 的净口。
                sill = 1 if a >= 12 else 9
                glass = DUST if k in (2, 4, 6) else MIST if k == 8 else WET
                for y in range(sill, h):
                    if a in (12, 14):
                        block = CLIP if y in (4, 15) else RIB
                    elif y in (sill, 17):
                        block = MILK if a <= 11 else IRON
                    elif y == 10 + (a+1)//3:
                        block = _GLAZE[k]
                    else:
                        block = IRON if a in (2, 8) else glass
                    m.put(x, y, z, block)
            elif low < h:
                face = AMBER if k == 3 else DUST if k in (2, 4, 6) else panel
                m.box(x, low, z, x, h-1, z, face)
                m.put(x, low, z, IRON if rib else DAMP)
            m.put(x, h, z, IRON if rib else BRICK if a == 15 else panel)
            if rib:
                m.put(x, h+1, z, rib)
                if a < 15 and d < 8:
                    m.put(x, low-1, z, rib)
    return top


def _hang(m, top, x, y, z, block=RIB):
    h = top[abs(x), 24-z][0]
    if y < h:
        m.box(x, y, z, x, h-1, z, block)


def _rain(m, top):
    # 屋脊的承雨槽架在倒伞上方。斗喉向下收尖，最低的一滴仍在视线之上。
    m.box(0, 12, 24, 0, 18, 24, TEAL)
    for x in range(-3, 4):
        for d in range(4):
            r = round(hypot(x, d))
            if r <= 3:
                m.box(x, 8+r, 24-d, x, 11, 24-d, (ICE, MIST, WET, MILK)[r])
    m.put(0, 10, 24, LAMP)
    for s in SIGNS:
        for a in range(1, 6):
            y = 13+a
            m.box(s*a, y-1, 24, s*a, y, 24, MILK)
            m.box(s*a, y, 23, s*a, y, 24, WET)
        _hang(m, top, s*13, 7, 19)
        m.box(s*10, 7, 19, s*13, 7, 19, IRON)
        m.box(s*10, 7, 19, s*10, 7, 23, TEAL)
        _hang(m, top, s*10, 8, 23, MILK)
        # 两面的雨幕错开，一股已落到接水盘，另一股刚离开檐口。
        m.box(s*10, 1, 19, s*11, 1, 22, DAMP)
        m.box(s*11, 1, 20, s*11, 1, 21, WET)
        for i, bottom in enumerate((2, 4, 6, 3, 5) if s < 0 else (5, 3, 2, 6, 4)):
            m.box(s*10, bottom, 19+i, s*10, 6, 19+i, ICE if i == 2 else WET)
        m.put(s*10, 7, 21, LAMP)
        m.put(s*13, 8, 19, CLIP)


def _silt(m, top):
    # 环形沉降槽的底面，两把刮刀从中央轴承切向探入弧堰。
    m.box(0, 9, 24, 0, 18, 24, IRON)
    for x in range(-3, 4):
        for d in range(4):
            r = round(hypot(x, d))
            if r in (2, 3):
                m.box(x, 11+r, 24-d, x, 14, 24-d, PEAT if r == 2 else RUST)
            elif r < 2:
                m.box(x, 10, 24-d, x, 14, 24-d, RIB)
                m.put(x, 11, 24-d, RUST)
    m.put(0, 9, 24, LAMP)
    for s in SIGNS:
        for a in range(1, 12):
            z = 24-a//3
            if s < 0 and z != 24:
                continue
            m.box(s*a, 10, z-1, s*a, 11, z, IRON)
            m.put(s*a, 10, z, RUST)
            if a in (6, 10):
                _hang(m, top, s*a, 12, z)
        if s > 0:
            m.box(10, 6, 21, 11, 9, 21, RIB)
            m.box(10, 5, 20, 11, 6, 22, SCAR)
        # 留出两端切弦的缺口。低侧可跃过，高侧和外窗之间有检修面。
        for d in range(2, 6):
            x = s*(11-d//4)
            y = (1 if s > 0 else 2) + (d in (2, 3, 4))
            m.box(x, 1, 24-d, x+s, y, 24-d, PEAT)
            m.put(x, y, 24-d, RUST)
            m.put(x+s, y, 24-d, SCAR if d in (2, 5) else STONE)
            if d == 3:
                m.put(x, 1, 24-d, LAMP)
        m.box(s*14, 4, 18, s*14, 4, 24, IRON)
        m.box(s*14, 8, 18, s*14, 8, 24, BRICK)


def _slices(m, top):
    # 锯床横梁与两端滑座。刃口对着两侧岩页，中央不垂落到通行层。
    m.box(-11, 10, 20, 11, 10, 20, RIB, axis='x')
    m.box(-9, 9, 20, 9, 9, 20, TILE)
    for x in range(-8, 9, 2):
        m.put(x, 8, 20, IRON)
    for s in SIGNS:
        for a in (1, 8, 11):
            _hang(m, top, s*a, 11, 20, IRON)
        m.box(s*8, 10, 17, s*8, 10, 24, IRON)
        m.put(s*8, 10, 20, CLIP)
        m.box(s*10, 7, 20, s*11, 9, 20, IRON)
        m.put(s*10, 8, 20, LAMP)
        # 同一条地层在封胶里折断。对面的短页留着切去上半部的斜茬。
        m.box(s*10, 1, 18, s*12, 1, 22, TAR)
        for i in range(4):
            height = (3, 5, 6, 6)[i] if s < 0 else (4, 3, 2, 2)[i]
            for y in range(2, height+1):
                z = 18+i+y//4
                layer = (STONE, BRICK, DAMP, STONE, RUST, STONE)[(y+i//2) % 6]
                m.put(s*11, y, z, layer)
                if y == 4:
                    m.put(s*11, y-1, z, layer)
                m.put(s*10, y, z, AMBER if i in (0, 3) or y == height else DUST)
                if y == height:
                    m.put(s*11, y, z, CLIP)
        for z in (18, 22):
            m.put(s*12, 2, z, CLIP)


def _beds(m, top):
    # 下层是推床道，上层是接在红色主管上的隔离匣。靠窗的一对滑架
    # 横跨拼缝，只在每张床的两端设吊点，床下可以穿行。
    for s in SIGNS:
        m.box(s*7, 10, 16, s*7, 10, 24, WHITE)
        m.box(s*7, 11, 16, s*7, 11, 24, SCAR)
        m.box(s*7, 10, 21, s*14, 10, 21, MILK)
        for a in (7, 14):
            _hang(m, top, s*a, 11, 21, RIB)
            m.put(s*a, 11, 21, SCAR)
        m.box(s*10, 6, 21, s*14, 6, 24, IRON)
        m.box(s*10, 10, 21, s*14, 10, 24, WHITE)
        for a in (10, 14):
            m.box(s*a, 7, 21, s*a, 9, 24, DUST)
            m.box(s*a, 6, 21, s*a, 10, 21, SCAR)
            m.put(s*a, 8, 21, MILK)
        m.box(s*11, 7, 21, s*13, 9, 21, MIST)
        m.box(s*11, 7, 22, s*13, 7, 24, DAMP)
        m.box(s*12, 7, 22, s*12, 7, 24, WHITE)
        m.put(s*12, 9, 23, LAMP)
        # 一副担架还停在床轨上，另一侧只留下断开的短管和接驳夹。
        for z in (18, 22):
            m.box(s*10, 1, z, s*12, 1, z, TAR)
            m.put(s*10, 1, z, SCAR)
        if s < 0:
            m.box(-12, 2, 18, -10, 2, 22, DAMP)
            m.box(-11, 2, 18, -11, 2, 21, TEAL)
            m.put(-11, 2, 22, WHITE)
            m.put(-10, 2, 18, SCAR)
        else:
            m.box(7, 10, 18, 11, 10, 18, MILK)
            m.box(11, 5, 18, 11, 9, 18, DAMP)
            m.put(11, 4, 18, SCAR)
            m.put(11, 2, 18, MIST)


def _roots(m, top):
    # 温室的母枝从拱顶往下生。老根在半空分杈，暖孢盘下还有一层矮苗。
    for s in SIGNS:
        for a in range(12):
            y = 17-a*2//3
            z = 24-a//3
            m.box(s*a, y-1, z-1, s*a, y, z, STEM)
            if a in (0, 6, 11):
                _hang(m, top, s*a, y+1, z, STEM)
        m.box(s*11, 1, 21, s*11, 10, 21, STEM)
        m.box(s*10, 1, 19, s*11, 1, 22, PEAT)
        m.box(s*11, 2, 19, s*11, 3, 19, STEM if s > 0 else ROT)
        for x, y, z, r in ((11, 4, 19, 1), (10, 9, 21, 2), (6, 12, 22, 2)):
            sick = s < 0 and z == 19
            for u in range(-r, r+1):
                for v in range(-r, r+1):
                    if u*u+v*v > r*r+1:
                        continue
                    if abs(u)+abs(v) < r:
                        m.put(s*(x+u), y+1, z+v, PEAT if sick else MOSS)
                    else:
                        m.put(s*(x+u), y, z+v, SCAR if sick else LEAF)
            m.put(s*x, y, z, ROT if sick else STEM)
            if z != 19:
                m.put(s*x, y-1, z, LAMP)
        for a, z, end in ((6, 21, 8), (10, 22, 6), (11, 20, 5)):
            y = 12 if a == 6 else 9
            m.box(s*a, end+1, z, s*a, y, z, LEAF)
            m.put(s*a, end, z, SAP)


def _fans(m, top):
    # 玻璃风鼓嵌在两侧立面里。叶片在毂上先径向伸出，再顺着圆周折转。
    for s in SIGNS:
        for d in range(6):
            for v in range(-5, 6):
                r = round(hypot(d, v))
                if r > 5:
                    continue
                z, y = 24-d, 7+v
                if r == 5:
                    if y >= 4:
                        m.put(s*14, y, z, IRON)
                    m.put(s*15, y, z, MILK)
                elif r <= 1:
                    m.box(s*13, y, z, s*15, y, z, RIB, axis='x')
                elif y >= 4:
                    p, q = s*d, v
                    for _ in range(4):
                        if p > 0 and 0 <= q-(p*p//7) <= 1:
                            m.put(s*14, y, z, WHITE if p < 4 else TEAL)
                            break
                        p, q = -q, p
        m.put(s*13, 7, 24, LAMP)
        m.put(s*15, 7, 24, TEAL)
        # 低鳃片斜向外翻，后面一条路直达叶轮底部；高鳃片反向回风。
        for y in range(1, 8):
            a = 10 + y//3
            m.box(s*a, y, 18, s*a, y, 19, WHITE if y % 3 else TILE)
            if y % 3 == 0:
                m.box(s*(a-1), y, 18, s*(a-1), y, 19, TEAL)
        for i in range(3):
            z = 18+2*i
            for a in range(3, 13):
                y = 12-a//3
                m.box(s*a, y, z, s*a, y+1, z, MILK)
                m.put(s*a, y, z+1, WET)
            _hang(m, top, s*3, 13, z, WHITE)
            _hang(m, top, s*12, 10, z, DAMP)


def _stills(m, top):
    # 菱镜中央的冷凝滴。两道白釉折光圈把下方的水纹投到地面。
    for y, r in enumerate((0, 2, 3, 3, 2, 1, 1, 0), 8):
        for x in range(-r, r+1):
            for d in range(r-abs(x)+1):
                m.put(x, y, 24-d, ICE if abs(x)+d == r else MIST)
    m.put(0, 10, 24, LAMP)
    _hang(m, top, 0, 16, 24, BLUE)
    for s in SIGNS:
        for a in range(7):
            z = 24-(6-a)
            m.box(s*a, 12, z, s*a, 12, min(24, z+1), MILK)
            if a in (0, 6):
                _hang(m, top, s*a, 13, z, WET)
        # 热端琥珀、冷端浅蓝。塔身本身是色玻璃，白色蛇管沿四壁盘绕。
        x = s*11
        m.box(s*10, 1, 19, s*12, 1, 21, IRON)
        m.box(s*10, 10, 19, s*12, 10, 21, MILK)
        m.box(x, 2, 20, x, 9, 20, AMBER if s < 0 else ICE)
        m.put(x, 5, 20, LAMP)
        for i, (u, v) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))*2):
            y = 2+i
            m.box(x+s*u, y, 20+v, x+s*(u-v), y, 20+v+u, MILK)
            m.box(x+s*(u-v), y, 20+v+u, x-s*v, y, 20+u, MILK)
            m.put(x-s*u, y, 20-v, WET)
        _hang(m, top, x, 11, 20, TEAL)


def _launch(m, top):
    # 两轨吊住一枚尚未张开的翅果。膜翅朝轨道上游折起，翼缘入滑座。
    for s in SIGNS:
        m.box(s*4, 11, 16, s*4, 11, 24, IRON)
        m.box(s*4, 12, 16, s*4, 12, 24, CLIP)
        for z in (18, 23):
            _hang(m, top, s*4, 13, z)
            m.put(s*4, 11, z, MILK)
        for a in range(2, 11):
            z = 24-a//3
            y = 9+(a-2)**2//24
            m.box(s*a, y, z-1, s*a, y, z, MIST)
            m.box(s*a, y, z-2, s*a, y+1, z-2, CLIP)
            m.put(s*a, y+1, z-1, MILK)
        m.box(s*3, 9, 23, s*3, 11, 23, IRON)
        m.put(s*3, 11, 23, CLIP)
        # 外侧配平块一高一低。伸出叉台的两支空橇仍在地板上。
        z = 19 if s < 0 else 21
        y = 3 if s < 0 else 6
        m.box(s*10, y, z-1, s*12, y+2, z+1, BRICK)
        m.box(s*10, y+1, z-1, s*12, y+1, z+1, OCHRE)
        for a in (10, 12):
            _hang(m, top, s*a, y+3, z)
            m.box(s*a, 1, 18, s*a, 1, 22, IRON)
            m.put(s*a, 2, 18, CLIP)
        m.put(s*10, y, z, LAMP)
    for x in range(-2, 3):
        for d in range(3):
            r = abs(x)+d
            if r <= 3:
                m.box(x, 8+r//2, 24-d, x, 11-r//2, 24-d, LEAF if r < 2 else SAP)
                m.put(x, 8+r//2, 24-d, PEAT if r < 2 else DAMP)


_HALLS = {
    1: (_parasol, _rain), 2: (_drum, _silt), 3: (_saw, _slices), 4: (_ward, _beds),
    5: (_nursery, _roots), 6: (_lungs, _fans), 7: (_lens, _stills), 8: (_wings, _launch),
}


def build(m: Model, zone: int):
    """在空模型上画朝 +Z 的同标高半跨。拼图口、引路砖由运行时处理。"""
    section, interior = _HALLS[zone]
    _keel(m, zone)
    top = _shell(m, zone, section)
    _spine(m, zone, top)
    interior(m, top)
