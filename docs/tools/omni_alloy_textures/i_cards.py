from items_common import *
mat('paper','eee4c8'); mat('ironb','b8bcc4')

def card(icon, cmap, ox=3, oy=3, clip=True):
    c=I('CARD',['paper'],extra={'k':('ironb',3)})
    for y,row in enumerate(icon):
        for x,ch in enumerate(row):
            if ch=='.': continue
            c.rgba(ox+x,oy+y,cmap[ch])
    if clip:
        # Keep the stamped mark clear of the folded lip.
        S(c, [(6,0),(7,0),(8,0),(9,0)],'ironb',1)
        S(c, [(6,1),(7,1),(8,1),(9,1)],'ironb',3)
        c.set(7,1,'ironb',5)
    return fin(c)

@reg('item/omni_aether_08','注入加工构件')
def _():
    return card([
".....ooo.",
"....ottop",
"...ottTpo",
"..ottTph.",
".ottTpho.",
".oTTpho..",
"..opho...",
"..pho....",
".pho.....",
"po......."],{'o':'1c4a40','T':'3fb59a','t':'9af0d8','h':'a86331','p':'543625'},ox=3,oy=3)

@reg('item/omni_mana_10','植物酿造构件')
def _():
    return card([
"...ooo...",
"...oWo...",
"...ooo...",
"..oGGGo..",
".oGyyyGo.",
".oyYYYyo.",
".oyYYYyo.",
".oyyYyyo.",
"..oyyyo..",
"...ooo..."],{'o':'34424a','W':'e8e0d0','G':'d8eef0','y':'d8a830','Y':'f6dc58'},ox=3,oy=2)

@reg('item/omni_engineering_12','灵魂绑定构件')
def _():
    return card([
"..oooo...",
".oSSSSo..",
"oSsSsSSo.",
"oSddSdSo.",
"oSddSdSo.",
"oSSsssSo.",
".oSSSSo..",
"..oooo..."],{'o':'153a3c','S':'4fd8d0','s':'b8fff6','d':'1f5a5e'},ox=3,oy=3)

def pcb(trace):
    rows=[
"ooooooooo",
"oGGGGGGGo",
"oGhttGtGo",
"oGGGtGtGo",
"oGtGtttGo",
"oGtGGGtGo",
"oGtthGhGo",
"oGGGGGGGo",
"ooooooooo"]
    cm={'o':'1e3a24','G':'3a8a4a','t':trace,'h':'fff0bf'}
    return rows,cm

@reg('item/omni_pneumatic_16','PCB 紫外曝光构件')
def _():
    rows,cm=pcb('c890ff'); cm['G']='4a6a8a'
    return card(rows,cm,ox=3,oy=3)

@reg('item/omni_pneumatic_17','PCB 蚀刻构件')
def _():
    rows,cm=pcb('e09a50')
    return card(rows,cm,ox=3,oy=3)

@reg('item/omni_nuclear_22','固体裂变构件')
def _():
    return card([
"...ooo...",
"..oRRRo..",
"..oRrRo..",
"..oRRRo..",
"..oGGGo..",
"..oGgGo..",
"..oGGGo..",
"..oGgGo..",
"..oGGGo..",
"...ooo..."],{'o':'2a2c30','R':'b05a4a','r':'f08a6a','G':'7a8a7a','g':'a8b8a0'},ox=3,oy=2)

@reg('item/omni_nuclear_23','熔盐反应堆构件')
def _():
    return card([
"..oooo...",
".oKKKKo..",
"oKkkkkKo.",
"oKkCCkKo.",
"oKkCCkKo.",
"oKkkkkKo.",
".oKKKKo..",
"..oooo..."],{'o':'101012','K':'3a3a42','k':'6a6a74','C':'f0903a'},ox=3,oy=3)

@reg('item/omni_precision_15','炼药锅淬火构件')
def _():
    return card([
"......w.o",
".....w.oB",
"......oBo",
".....oBo.",
"....oBo..",
"...oBo...",
"..oBo....",
".ohoo....",
"ohho.....",
".oo......"],{'o':'2a2c30','B':'c8ccd4','h':'7a5a34','w':'f0f2f0'},ox=3,oy=2)

@reg('item/omni_precision_08','胶卷显影构件')
def _():
    return card([
"ooooooooo",
"o.o.o.o.o",
"oFFoFFoFo",
"oFfoFfoFo",
"oFFoFFoFo",
"o.o.o.o.o",
"ooooooooo"],{'o':'18181c','.':'5a5a62','F':'d8d8d0','f':'8a8a84'},ox=3,oy=4)

def photo(sky, land, frame='f4f2ea', sun='f0e070'):
    return [
"ooooooooo",
"offfffffo",
"ofSSSssfo",
"ofSLSSSfo",
"ofLLLSLfo",
"ofLLLLLfo",
"ofLLLLLfo",
"offfffffo",
"ooooooooo"],{'o':'554e49','f':frame,'S':sky,'s':sun,'L':land}

@reg('item/omni_precision_16','照片打印构件')
def _():
    rows,cm=photo('8ac8f0','5aa84a')
    return card(rows,cm,ox=3,oy=3)

@reg('item/omni_precision_10','照片老化构件')
def _():
    rows,cm=photo('d8b888','8a6a40',frame='e4d4b0',sun='f0d8a0')
    return card(rows,cm,ox=3,oy=3)

@reg('item/omni_precision_17','照片叠放构件')
def _():
    return card([
"..ooooooo",
"..offffo.",
".ooooooof",
".offffffo",
"oooooooo.",
"offffffo.",
"ofSSSsfo.",
"ofLLSSfo.",
"ofLLLLfo.",
"offffffo.",
"oooooooo."],{'o':'554e49','f':'f4f2ea','S':'8ac8f0','s':'f0e070','L':'5aa84a'},ox=3,oy=2,clip=False)

@reg('item/omni_precision_12','原版酿造构件')
def _():
    return card([
"...ooo...",
"...oWo...",
"...ooo...",
"..oGGGo..",
".oGbbbGo.",
"obbBBBbbo",
"obBBBBBbo",
"obbBBBbbo",
".obbbbbo.",
"..ooooo.."],{'o':'34424a','W':'c8a070','G':'d8eef0','b':'5ab8e8','B':'8ad8ff'},ox=3,oy=2)
