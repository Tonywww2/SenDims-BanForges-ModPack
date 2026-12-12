"""Ponder templates and bilingual storyboards. Requires nbtlib."""
import gzip
import io
import json
import sys
from pathlib import Path
from nbtlib import Byte, Compound, File, Int, List, String

sys.dont_write_bytecode = True
from routes import add_routes

here = Path(__file__).resolve().parent
assets = here / "resources/assets/sdbf_tutorials"
pack = here.parents[2] / "kubejs/assets/sdbf_guide"
scenes = []
zh, en = {}, {}

def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf8")

def full(name):
    return name if not name or ":" in name else "minecraft:" + name

def structure(path, blocks, n):
    palette, entries = [], []
    for (x,y,z), (name, props, data) in sorted(blocks.items(), key=lambda b: b[0][1]):
        state = Compound(Name=String(full(name)))
        if props:
            state["Properties"] = Compound({k: String(v) for k,v in props.items()})
        if state not in palette:
            palette.append(state)
        block = Compound(pos=List[Int]([x,y,z]), state=Int(palette.index(state)))
        if data:
            block["nbt"] = data
        entries.append(block)
    nbt = File({"DataVersion":Int(3465), "size":List[Int]([n,max(p[1] for p in blocks)+1,n]),
                "palette":List[Compound](palette), "blocks":List[Compound](entries), "entities":List[Compound]()})
    buf = io.BytesIO()
    nbt.write(buf)
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_bytes(gzip.compress(buf.getvalue(),mtime=0))

def box(bounds, name, data=None, **props):
    x,y,z,X,Y,Z = bounds
    for a in range(x,X+1):
        for b in range(y,Y+1):
            for c in range(z,Z+1):
                blocks[a,b,c] = (name,props,data)

def put(p, name, data=None, **props):
    box((*p,*p),name,data,**props)

def start(key, item, title, english, n=5, scale=1.0):
    global blocks, prefix, shots
    blocks, shots = {}, []
    box((0,0,0,n-1,0,n-1),"smooth_stone")
    prefix = "sdbf_tutorials.ponder." + key + "."
    zh[prefix+"header"], en[prefix+"header"] = title, english
    scenes.append(dict(id=key,item=full(item),title=english,size=n,scale=scale,shots=shots))

def shot(at, cn, english, *show, icon=None, click="", ticks=100, **kw):
    if icon is not None:
        kw["icon"] = full(icon)
    for key in ("mob","drop","replace"):
        if key in kw and kw[key] != "stand":
            kw[key] = full(kw[key])
    shots.append(dict(at=at, text=english, show=show, click=click, ticks=ticks, **kw))
    k = prefix + "text_" + str(len(shots))
    zh[k], en[k] = cn, english

def finish():
    scene = scenes[-1]
    structure(assets / "ponder" / (scene["id"] + ".nbt"), blocks, scene["size"])

# The original storyboard points at (2,1,2). The service pattern is AAA/AAA/AAA at y=-1.
for key, floor, core in [("portal_ritual","tofucraft:blocktofugrilled","moss_block"),
                         ("return_ritual","obsidian","crying_obsidian")]:
    blocks = {}
    box((0,0,0,4,0,4),"smooth_stone")
    box((1,0,1,3,0,3),floor)
    put((2,1,2),core)
    structure(pack / "ponder" / (key+".nbt"), blocks, 5)
for lang, a, b in [
    ("zh_cn","在主世界铺满 3×3 烤豆腐块，共 9 块。把苔藓放在正中央的烤豆腐上方。",
     "找到 3×3 黑曜石平台，哭泣的黑曜石在中心上方。"),
    ("en_us","Place nine grilled tofu blocks in a 3 by 3 square in the Overworld. Put moss on top of the middle block.",
     "Find the nine obsidian blocks. The crying obsidian sits on top of the center block.")]:
    write(pack / "lang" / (lang+".json"), {"sdbf_guide.ponder.portal_ritual.text_1":a,
                                          "sdbf_guide.ponder.return_ritual.text_1":b})

c,u=(2,1,2),(2,2,2)
start("bonsai","bonsaitrees3:bonsaipot","让盆栽自动伐木","Automating a bonsai pot")
put(c,"chest",facing="south")
put(u,"bonsaitrees3:bonsaipot")
shot(c,"先放一个有空位的箱子，留出上方空间。","Start with a chest that has room for logs.",c)
shot(u,"盆栽盆紧贴箱子上方。在盆内放合适的土壤和树苗。","Place the pot directly on the chest. Add soil and a compatible sapling.",u,icon="oak_sapling",click="right")
shot(u,"把斧头放进盆的工具槽。斧头损坏后要更换。","Put an axe in the tool slot. Replace it when it breaks.",icon="stone_axe")
shot(u,"把漏斗装在盆内的输出槽。箱子和盆之间不用另放漏斗。","Fit a hopper inside the pot. Leave the pot touching the chest.",icon="hopper")
shot(c,"等一轮生长后打开下方箱子检查木材。没有输出时，先看斧头和箱子余量。","Check the chest after a growth cycle. If empty, check the axe and available space.",icon="oak_log",success=True)
finish()

start("villagers","easy_villagers:villager","收纳村民与选择职业","Moving villagers and choosing jobs")
put((1,1,2),"fletching_table")
put((3,1,2),"lectern",facing="south")
shot((2,0,2),"潜行并空手右键村民，将村民收进背包。","Sneak and right-click a villager with an empty hand to pick them up.",mob="villager",icon="",click="sneak right")
shot((1,1,2),"用未锁定职业的村民搭配制箭台，找用木棍换绿宝石的交易。","Offer a fletching table to an unlocked villager and look for a stick trade.",(1,1,2),icon="stick")
shot((3,1,2),"要附魔书时改用讲台。先挑好交易再成交，交易后职业会锁定。","Use a lectern for enchanted books. Check the offers before trading locks the job.",(3,1,2),icon="enchanted_book")
finish()

start("trader","easy_villagers:trader","配置村民交易所","Setting up a trader")
put(c,"easy_villagers:trader",facing="south")
shot(c,"先放交易所。准备一个可就业的村民和一个工作站。","Place a trader and bring an employable villager and a workstation.",c)
shot(c,"把村民放入交易所，再装入对应工作站。","Insert the villager and then the workstation.",icon="easy_villagers:villager",click="right")
shot(c,"以讲台为例，打开交易界面。首次成交前先看附魔书种类和价格。","For a librarian, add a lectern and check the book and price before the first trade.",icon="lectern",click="right",success=True)
finish()

start("breeder","easy_villagers:breeder","村民繁殖所","Feeding a breeder")
put(c,"easy_villagers:breeder",facing="south")
shot(c,"放置繁殖所，准备两名成年村民。","Place a breeder and bring two adult villagers.",c,icon="easy_villagers:villager")
shot(c,"放入两名村民，再打开界面放面包等食物。","Insert both adults. Open the breeder and supply food such as bread.",icon="bread",click="right")
shot(c,"给输出槽留出空间。等候繁殖结束后取出幼年村民。","Leave the output slot free and collect the baby villager when ready.",icon="easy_villagers:villager",success=True)
finish()

start("tofu_press","tofucraft:blocktofuishi","豆腐的两段锻打","Pressing tofu at the workbench")
a,b,d=(1,1,2),(2,1,2),(3,1,2)
put(a,"tofucraft:blocktofukinu")
put(b,"tetra:basic_workbench")
put(d,"tofucraft:blocktofuishi")
shot(a,"先准备嫩豆腐块或豆腐块。若已有石豆腐块，直接做第二次锻打。","Bring soft or firm tofu blocks. Start at the second step if you have stone tofu.",a)
shot(b,"打开 Tetra 加工台，把豆腐块放入中央，选择锻打。需要至少 2 级的锤子。","Place the block in the center of a Tetra workbench. Hammering requires a level 2 hammer or better.",b,icon="tofucraft:blocktofukinu",click="right")
shot(d,"第一次的目标是石豆腐块。确认产物再继续。","Check for a stone tofu block before continuing.",d,icon="tofucraft:blocktofuishi")
shot(b,"将石豆腐块作为下一次输入，锻打得到钢豆腐。","Hammer the stone tofu block again for metal tofu.",icon="tofucraft:tofumetal",success=True)
finish()

start("deep_gate","biomemakeover:cracked_bricks","前往深境一层","Entering Deep Realm I")
box((1,1,1,3,1,3),"biomemakeover:cracked_bricks")
put(u,"bricks")
shot(c,"在主世界铺满 3×3 裂纹砖块。中央也要有裂纹砖块。","In the Overworld, build a solid 3 by 3 square of cracked bricks, including the center.",(1,1,1,3,1,3))
shot(u,"正中上方放一块红砖块。整个结构共 10 块。","Put one block of bricks on top of the middle block. You now have ten blocks.",u,turn=45)
shot(u,"潜行空手右键红砖块预览缺块。","Sneak and right-click the raised bricks with an empty hand to check the pattern.",icon="",click="sneak right")
shot(u,"站起后用深境证章右键红砖块，前往深境一层。带木棍用于返程。","Stand up and use the certificate on the bricks to travel. Bring a stick for the return trip.",icon="slashblade_sendims:deeprealm_certificate",click="right",success=True)
finish()

start("platform","industrial_platform:industrial_platform","预览并展开工业平台","Planning a platform",7,.78)
p=(3,1,3)
box((1,1,1,5,1,5),"deepslate_tiles")
for x in range(1,6):
    for z in range(1,6):
        put((x,1,z),"light_gray_concrete" if (x+z)%2 else "white_concrete")
box((1,2,1,5,3,5),"stone")
put(p,"industrial_platform:industrial_platform",type="checkerboard_light")
shot(p,"把平台方块放在目标高度。这里用缩小的局部示意展开范围。","Place the platform block at floor height. This scene shows a small cutaway.",p)
shot(p,"手持填充调节器或扳手站立右键切换样式，查看范围边界。","Right-click with a fill adjuster or wrench to cycle styles and inspect the boundary.",icon="industrial_platform:fill_adjuster",click="right")
shot(p,"潜行空手右键打开搭建界面。核对尺寸和向上、向下填充层数。","Sneak and right-click empty-handed. Check the size and fill depth above and below.",icon="",click="sneak right")
shot(p,"先移走范围内的设备和箱子。放入材料再点搭建，或用合适的石料右键展开。","Clear machines and chests first. Supply materials and build, or use a valid stone directly.",icon="stone",click="right",ticks=130)
shot(p,"不加填充时，棋盘格只铺一层，和平台方块同高。","With no extra fill, the checkerboard is one block thick at platform height.",(1,1,1,2,1,5),(4,1,1,5,1,5),(3,1,1,3,1,2),(3,1,4,3,1,5),replace="white_concrete")
shot((2,3,2),"对比向上填充两格的占用范围。实际铺设前检查上下方，完成后补光。","Compare the space taken by two layers of upper fill. Check clearance both ways and light the finished surface.",(1,2,1,5,3,5),turn=45,success=True)
finish()

start("logic_storage","integratedterminals:part_terminal_storage","把箱子连到存储终端","Connecting a storage terminal")
put((1,1,1),"chest",facing="south")
put((3,1,1),"barrel",facing="up")
for index, v in enumerate((a,b,d,(3,1,3))):
    tag = Compound(realCable=Byte(1))
    if v != b:
        terminal = v == (3,1,3)
        part = Compound(__side=String("south" if terminal else "north"),
                        __partType=String("integratedterminals:terminal_storage" if terminal else "integratedtunnels:interface_item"),
                        id=Int(index + 1))
        tag["partContainer"] = Compound(parts=List[Compound]([part]))
    put(v,"integrateddynamics:cable",tag)
shot((1,1,1),"准备两个容器。在左边箱子里留一根木棍，方便最后检验。","Prepare two inventories. Leave a stick in the chest for a final check.",(1,1,1),(3,1,1),icon="stick")
shot(a,"把物品接口贴在箱子外侧，接口朝向箱子。","Mount an item interface against the chest, facing the chest.",a,icon="integratedtunnels:part_interface_item",click="right")
shot(d,"木桶也需要独立的物品接口，只接线缆不能读取内容。","Add a second item interface against the barrel. A cable alone cannot read its contents.",d,icon="integratedtunnels:part_interface_item",click="right")
shot(b,"用逻辑线缆把两个接口连在同一条线上。","Join the two interfaces with logic cable.",b,icon="integrateddynamics:cable")
shot((3,1,3),"在空闲面安装存储终端，打开它搜索木棍。少了某个容器时检查对应接口。","Mount the terminal on a free face. Search for the stick. Check the interface if a container is missing.",(3,1,3),icon="integratedterminals:part_terminal_storage",click="right",success=True)
finish()

start("ae_basics","ae2:storage_bus","最小 ME 仓储网络","A minimal ME network")
put(a,"barrel",facing="up")
put(d,"ae2:crystal_resonance_generator")
put(b,"ae2:cable_bus",Compound(cable=Compound(id=String("ae2:fluix_glass_cable")),
                              west=Compound(id=String("ae2:storage_bus")),
                              south=Compound(id=String("ae2:terminal"))))
shot(d,"先放水晶共振发电机。同一个 ME 网络只能放一台。需更多能量时用能源接收器接 FE。","Use one crystal resonance generator per network. Add an energy acceptor to supply external FE.",d)
shot(a,"与发电机留一格间隔放木桶，放入一根木棍。","Leave one empty block between the barrel and the generator. Put a stick in the barrel.",a,icon="stick")
shot(b,"把 ME 存储总线贴在木桶朝向发电机的一面。接口要朝着木桶。","Attach the ME storage bus to the side of the barrel facing the generator.",b,icon="ae2:storage_bus",click="right")
shot(b,"用福鲁伊克斯玻璃线缆连接总线和电源。石英纤维只传能量，不能代替数据线。","Join the bus to power with fluix glass cable. Quartz fiber carries energy only.",icon="ae2:fluix_glass_cable",turn=-35)
shot(b,"把 ME 终端放在线缆空闲面。打开后搜索木棍，再取回它。","Install a terminal on a free face. Open it, search for the stick and take it out.",icon="ae2:terminal",click="right",success=True)
finish()

for mode, token, item, label, eng in [
    ("sa","slashblade:proudsoul_sphere","耀魂宝珠","主动剑技","active art"),
    ("se","slashblade:proudsoul_crystal","耀魂结晶","可复制的被动效果","copyable effect")]:
    start("copy_"+mode,token,"在刀挂台复制 "+mode.upper(),"Copying "+mode.upper()+" at a blade stand")
    put(c,"polished_blackstone")
    shot(c,"摆好刀挂台，把带有所需"+label+"的刀放上去。","Place a blade with the desired "+eng+" on the stand.",c,mob="stand",icon="slashblade:bladestand_1")
    shot(c,"准备附魔的"+item+"。刀上要有相同附魔，等级达到原版上限。","Match an enchantment on the catalyst to one at its vanilla maximum on the blade.",icon=token)
    shot(c,"手持"+item+"左键点击刀挂台，查看产物上的"+mode.upper()+"。","Left-click the stand with the catalyst. Inspect the resulting "+mode.upper()+".",icon=token,click="left")
    if mode=="se":
        shot(c,"多数 SE 无法复制。先确认技能支持复制，再考虑换结晶。","Most effects cannot be copied. Check the effect before trying another crystal.",icon=token)
    else:
        shot(c,"复制 SA 用的是耀魂宝珠。耀魂铁锭不能替代它。","Use a proudsoul sphere for an art. An ingot will not work.",icon=token,success=True)
    finish()

start("gem_dust","apotheosis:gem_dust","用铁砧制取宝石粉","Crushing gems",5,.84)
put((1,3,2),"anvil",facing="east")
put(d,"apotheosis:salvaging_table")
shot((1,0,2),"选一颗用不到的神化宝石，丢在坚固地面。","Drop a spare Apotheosis gem onto solid ground.",drop="apotheosis:gem")
shot((1,1,2),"让铁砧从正上方落下，砸中地上的宝石。","Drop an anvil directly onto the gem.",(1,3,2),fall=True,icon="anvil")
shot((1,1,2),"捡起宝石粉。原宝石会被消耗。","Collect the dust. Crushing consumes the gem.",icon="apotheosis:gem_dust",success=True)
shot(d,"需要批量处理时，改用回收台。先看产出再回收。","For larger batches, check the salvage preview at a salvaging table.",d,click="right",icon="apotheosis:gem")
finish()

start("spawner","spawner","采集和改造刷怪笼","Modifying a spawner")
put(c,"spawner")
shot(c,"用带精准采集的工具采集刷怪笼，放在准备好的刷怪区。","Use Silk Touch to collect a spawner. Place it in a prepared spawning area.",c,icon="diamond_pickaxe")
shot(c,"用带捕捉附魔的装备击败目标生物，有机会获得它的刷怪蛋。","Defeat the desired mob with Capturing for a chance to get its spawn egg.",icon="zombie_spawn_egg")
shot(c,"以僵尸为例，用刷怪蛋右键刷怪笼，确认笼中模型。","Use a zombie spawn egg on the spawner and check the displayed mob.",icon="zombie_spawn_egg",click="right")
shot(c,"用糖调整最小延迟，查看数值。其他材料效果和上限见任务书的材料节点。","Use sugar to adjust minimum delay. Check the value and consult the quest book for other modifiers.",icon="sugar",click="right",success=True)
finish()

start("housing","confluence:guide_spawn_egg","为城镇 NPC 准备空房","Building a home for an NPC",7,.76)
box((1,1,1,5,1,5),"oak_planks")
box((1,2,1,5,4,1),"oak_planks")
for x in (1,5): box((x,2,2,x,4,5),"oak_planks")
box((2,2,5,4,4,5),"oak_planks")
put((3,2,5),"oak_door",half="lower",facing="south")
put((3,3,5),"oak_door",half="upper",facing="south")
box((1,5,1,5,5,5),"oak_slab",type="bottom")
put((2,2,2),"crafting_table")
put((4,2,2),"red_bed",part="head",facing="north")
put((4,2,3),"red_bed",part="foot",facing="north")
put((2,2,4),"torch")
shot((3,1,3),"先铺地板，围出 3×3 的室内活动空间。","Build a floor with a clear 3 by 3 interior.",(1,1,1,5,1,5))
shot((3,3,1),"立起三面墙。这里暂时留开正面，方便摆家具。","Build three walls. Leave the front open while placing furniture.",(1,2,1,5,4,1),(1,2,2,1,4,5),(5,2,2,5,4,5))
shot((2,2,2),"放一张桌子或工作台，再放一把椅子或一张床。","Provide a table or crafting table, plus a chair or bed.",(2,2,2),(4,2,2,4,2,3))
shot((2,2,4),"照亮屋内。确保家具旁还有可站立空间。","Light the interior and keep space beside the furniture.",(2,2,4))
shot((3,2,5),"补上门、正面墙和屋顶。每个待入住的 NPC 都需要空房，还要满足各自条件。","Close the front and roof. Keep a vacant room for each NPC and meet their individual requirements.",(2,2,5,4,4,5),(1,5,1,5,5,5),success=True)
finish()

start("silver_pedestal","umapyoi:silver_uma_pedestal","银色基座与支援相册","Using a silver pedestal")
put(c,"umapyoi:silver_uma_pedestal")
shot(c,"放下银色马娘召唤基座，准备萝卜宝石或适用的抽取券。","Place a silver pedestal and prepare jewels or compatible tickets.",c,icon="umapyoi:jewel")
shot(c,"向基座投料。银色基座抽取普通或金色稀有度的褪色马娘之魂。","Supply the cost. This pedestal draws common or gold faded souls.",icon="umapyoi:jewel",click="right")
shot(c,"要抽支援卡时，用书右键将它转成银色支援相册基座。","To draw support cards, use a book to convert the pedestal into a support album.",icon="book",click="right",replace="umapyoi:silver_support_album_pedestal")
finish()

start("goddess","umapyoi:three_goddess","激活马娘之魂与继承","Activating a soul and inheriting factors")
put(c,"umapyoi:three_goddess",facing="south")
put(u,"umapyoi:three_goddess_upper")
shot(c,"上方留出一格空间，放下三女神像。","Leave a block of headroom and place the statue.",c,u)
shot(c,"要继承因子时，先选好两份马娘的意志，放在两侧槽位。","For inheritance, place the two chosen legacies in the side slots first.",icon="umapyoi:uma_factor_item",click="right")
shot(u,"顶部槽放褪色马娘之魂。开始前核对两侧的因子。","Check the parent factors, then place a faded soul in the top slot.",icon="umapyoi:blank_uma_soul")
shot(c,"等待完成，取出激活的马娘之魂。查看因子后再训练。","Wait, collect the active soul and review its factors before training.",icon="umapyoi:uma_soul",success=True)
finish()

add_routes(start, put, box, shot, finish)
write(assets / "scenes.json", scenes)
write(assets / "lang/zh_cn.json", zh)
write(assets / "lang/en_us.json", en)
print(len(scenes), "scenes,", sum(len(s["shots"]) for s in scenes), "shots")

