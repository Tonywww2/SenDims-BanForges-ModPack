from items_common import *
# ---------- AETHER ----------
mat('ice','bfe6f0'); mat('frost','eef8fb'); mat('cryo','8fb3cc'); mat('amb','e8b83a'); mat('star','b9a6e8')
mat('amber','d99a2b'); mat('biocr','49c2b0'); mat('poison','8a4fb0'); mat('spore','5fe0c8'); mat('veri','3fb59a')
mat('liner','ddd2b4'); mat('iron','a9adb2')

@reg('item/omni_aether_feed','冰晶光学毛坯')
def _():
    c=I('CHUNK',['ice'])
    Sx(c,[(6,9),(9,7),(10,10)],'star',3); Sx(c,[(7,9)],'star',4)
    Sx(c,[(5,5),(4,6),(8,4)],'frost',4)
    return fin(c)

@reg('item/omni_aether_01','祭坛附魔加工构件')
def _():
    c=I('CHUNK',['ice'])
    Sx(c,[(4,6),(5,5),(6,4),(7,3)],'frost',5)
    for (x,y) in [(5,8),(6,7),(8,9),(9,8),(10,11),(11,10),(7,11)]: c.set(x,y,'amb',4)
    for (x,y) in [(6,8),(9,9),(11,11)]: c.set(x,y,'amb',5)
    return fin(c)

@reg('item/omni_aether_02','冰冻器加工构件')
def _():
    c=I('CHUNK',['ice'])
    for y in range(2,8):
        for x in range(16):
            cell=c.get(x,y)
            if cell and cell[1]>0: c.set(x,y,'frost',min(5,cell[1]+1))
    # icicles hanging below
    for (x,y0,l) in [(4,14,2),(7,15,1),(10,14,1),(12,13,2)]:
        for k in range(l): c.set(x,y0+k,'frost',3)
        c.set(x,y0+l,'frost',0)
    return fin(c)

@reg('item/omni_aether_assembly_1','极寒折射镜坯')
def _():
    c=I('LENS',['ice','ice','cryo'])
    Sx(c,[(6,8),(9,6),(10,10),(5,11)],'frost',5)
    return fin(c)

@reg('item/omni_aether_10','深天境组合构件')
def _():
    c=I('LENS',['ice','ice','amber'])
    for (x,y) in [(8,1),(1,8),(14,8),(8,14)]:
        c.set(x,y,'biocr',4); 
    for (x,y) in [(7,1),(9,1),(1,7),(1,9),(14,7),(14,9),(7,14),(9,14)]: c.set(x,y,'biocr',2)
    return fin(c)

@reg('item/omni_aether_11','毒液浸泡构件')
def _():
    c=I('LENS',['poison','poison','amber'])
    Sx(c,[(5,4),(6,4),(4,5),(4,6)],'frost',5)
    H(c,[(5,15),(10,15),(5,14),(10,14),(4,13),(11,13)],'6b3a8a')
    return fin(c)

@reg('item/omni_aether_assembly_2','孢光镀层镜片')
def _():
    c=I('LENS',['poison','poison','amber'])
    for x,y in [(3,6),(7,4),(8,10)]:
        g(c, ['.ah','aa.','.d.'], {'a':('spore',3),'h':('spore',5),'d':('spore',1)},x,y)
    return fin(c)

# ---------- MANA ----------
mat('lrock','e8e4d6'); mat('mana','5ec8f0'); mat('petal1','e86a9a'); mat('petal2','f2d04a'); mat('petal3','8ad86a')
mat('rune','8f6fe8'); mat('terra','4fbf4a'); mat('elem','f08ac8'); mat('ameth','a66ee0'); mat('lapis','3a5bc8')
mat('gemd','cfd3e0'); mat('brew','f0d040'); mat('diam','9fe8f4'); mat('ignem','e8683a'); mat('ore','7ad0c0')

def wall(base):
    return I('WALLSEG',[base])

@reg('item/omni_mana_assembly_1','四相活石腔壁')
def _():
    c=wall('lrock')
    for x, y in region(c, 'lrock'):
        level=c.lv(x,y)
        if level > 1:
            m = ('lrock' if x < 8 else 'ignem') if y < 7 else ('ore' if x < 8 else 'rune')
            c.set(x,y,m,4 if level >= 4 else 2)
    S(c, [(6,1),(7,1),(8,1),(9,1),(7,2),(8,2)], 'lrock', 5)
    return fin(c)

@reg('item/omni_mana_05','花瓣药剂台构件')
def _():
    c=wall('lrock')
    for x, y in [(1,5),(11,3),(1,10),(12,9)]:
        g(c, ['.p.', 'pyp', '.r.'], {'p':('petal1',3),'y':('petal2',4),'r':('petal1',2)}, x, y)
    g(c, ['..g..', '.gDg.', 'ggdgg', '..g..'], {'g':('petal3',2),'D':('diam',4),'d':('diam',2)},5,0)
    return fin(c)

@reg('item/omni_mana_06','魔力池注入构件')
def _():
    c=wall('mana')
    for x,y in region(c,'mana'):
        lv=c.lv(x,y)
        if lv > 0 and (y >= 12 or y in (6,7)):
            c.set(x,y,'lrock', 4 if lv>=3 else 2)
    for x,y in [(3,3),(10,3),(7,0)]:
        g(c, ['.h', 'hh', 'd.'], {'h':('mana',5),'d':('mana',2)},x,y)
    for x in (2,13):
        c.set(x,15,'mana',2)
        c.set(x,14,'mana',4)
    return fin(c)

@reg('item/omni_mana_07','符文祭坛构件')
def _():
    c=wall('lrock')
    sigils = {'a':('rune',1),'b':('rune',3),'c':('rune',5)}
    g(c, ['.aa.', 'abca', 'acab', '.ab.', '.aa.'], sigils,6,0)
    for x in (1,12):
        g(c, ['.a.','aca','b.b','.b.','aba'],sigils,x,7)
    return fin(c)

@reg('item/omni_mana_08','泰拉凝聚板构件')
def _():
    c=wall('terra')
    for x,y in [(1,3),(11,3),(6,0)]:
        g(c, ['..a.', '.aha', 'ahda', '.da.'], {'a':('terra',1),'h':('terra',5),'d':('terra',3)},x,y)
    for x in (0,11):
        g(c,['00000','14431','02220','00000'],{k:('lrock',int(k)) for k in '01234'},x,12)
    return fin(c)

@reg('item/omni_mana_09','精灵门交易构件')
def _():
    c=wall('elem')
    gold = {'o':('gold',0),'g':('gold',3),'h':('gold',5)}
    g(c, ['o.....o', 'og...go', '.gh.hg.', '..ogo..','...o...'],gold,5,0)
    for x in (0,11):
        g(c, ['ohhgo','.ogo.','..o..'],gold,x,7)
        g(c, ['.hgg.', '.ooo.'],gold,x,13)
    return fin(c)

@reg('item/omni_mana_assembly_2','符文谐振内衬')
def _():
    c=I('LINER',['rune'])
    for x,y in [(4,9),(7,6),(10,3)]:
        g(c, ['.aa', 'a.h', '.h.'], {'a':('mana',2),'h':('mana',5)}, x,y)
    return fin(c)

@reg('item/omni_mana_14','武器融合构件')
def _():
    c=I('LINER',['rune'])
    for x,y in [(3,8),(7,4)]:
        g(c, ['h...', 'aha.', '.aha', '..da'], {'a':('terra',3),'h':('terra',5),'d':('terra',1)},x,y)
    return fin(c)

@reg('item/omni_mana_15','紫晶祝福构件')
def _():
    c=I('LINER',['rune'])
    g(c,["..o...",
         ".o5o.o",
         ".o4oo5o",
         "o54o43o"],{'o':('ameth',0),'5':('ameth',5),'4':('ameth',4),'3':('ameth',3)},ox=4,oy=2)
    g(c,[".o.",
         "o5o",
         "o3o"],{'o':('ameth',0),'5':('ameth',5),'3':('ameth',3)},ox=11,oy=4)
    return fin(c)

@reg('item/omni_mana_11_precursor','神化附魔原料')
def _():
    c=I('MIX',['ameth','lapis'])
    return fin(c)

@reg('item/omni_mana_11','神化附魔构件')
def _():
    c=I('GEM',['ameth'])
    H(c,[(13,1),(2,12),(14,10)],'ffffff'); H(c,[(12,1),(13,0),(14,1),(13,2)],'d8b8ff')
    return fin(c)

@reg('item/omni_mana_12_precursor','神化分解原料')
def _():
    c=I('MIX',['gemd','ameth'])
    return fin(c)

@reg('item/omni_mana_12','神化分解构件')
def _():
    c=I('SHARDS',['ameth'])
    for (x,y) in region(c,'ameth'):
        l=c.get(x,y)[1]
        if l >= 2 and y>=10 and x<6: c.set(x,y,'mana',4 if l>=4 else 2)
        elif l >= 2 and x>=11: c.set(x,y,'terra',4 if l>=4 else 2)
    return fin(c)
