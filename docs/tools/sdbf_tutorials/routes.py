"""Dimension, progression and late-game Ponder scenes for SDBF."""


def add_routes(start, put, box, shot, finish):
    c, u = (2,1,2), (2,2,2)
    left, right = (1,1,2), (3,1,2)
    terra, tf = "confluence:", "twilightforest:"
    ad, air = "ad_astra:", "pneumaticcraft:"

    start("extractinator",terra+"extractinator","向提炼机投料","Feeding the Extractinator")
    put(left,"chest")
    put(right,terra+"extractinator")
    shot(left,"搜查主世界地下或深境一层的箱子，找到提炼机。","Search underground chests in the Overworld or Deep Realm I.",left)
    shot(right,"放下提炼机，手持泥沙右键投料。","Place the machine and use silt on it.",right,icon=terra+"silt_block",click="right")
    shot(right,"雪泥、海洋沙砾和沙漠化石也能提炼。按需换料，收集矿物等随机产物。","Try slush, ocean gravel or desert fossils too. Collect the random materials.",success=True)
    finish()

    start("shimmer",terra+"bottomless_shimmer_bucket","向微光湖投掷物品","Shimmer transmutation")
    box((0,1,0,4,1,4),"deepslate")
    box((1,1,1,3,1,3),terra+"shimmer")
    shot(c,"在主世界地下深处寻找微光湖。","Locate a Shimmer pool deep under the Overworld.",(0,1,0,4,1,4))
    shot(c,"先用 JEI 核对嬗变配方，再从岸边把原料扔入微光。","Check JEI first, then drop the ingredient in from the edge.",drop=terra+"life_crystal")
    shot(c,"留意变化后的产物。部分配方要等世界进入困难模式才生效。","Retrieve the result. Some recipes require hardmode.",success=True)
    finish()

    start("hellforge",terra+"hellforge","在地狱熔炉冶炼","Smelting in a Hellforge")
    box((1,1,1,3,1,3),"nether_bricks")
    put(u,terra+"hellforge")
    shot(u,"在下界塔内找地狱熔炉。","Look for a Hellforge in Nether towers.",(1,1,1,3,1,3),u)
    shot(u,"把粗狱石矿放入熔炉，查看冶炼进度。","Feed raw Hellstone and check smelting progress.",icon=terra+"raw_hellstone",click="right")
    shot(u,"取回狱石矿锭。困难模式的钴、钯金、秘银与山铜也在这里加工。","Take the Hellstone ingots. Later, smelt cobalt, palladium, mythril or orichalcum here.",icon=terra+"hellstone_ingot",success=True)
    finish()

    start("evil_altars",terra+"demon_altar","识别腐化与猩红洞穴","Corruption and Crimson caves",7,.83)
    for x,ground,altar,source,cn,en in [
        (1,"ebonstone","demon_altar","shadow_orb","腐化洞穴下层找黑檀石、恶魔祭坛与暗影珠。","Find ebonstone, Demon Altars and Shadow Orbs in the Corruption."),
        (5,"crimstone","crimson_altar","crimson_heart","猩红洞穴下层找猩红石、猩红祭坛与猩红之心。","Look for crimstone, Crimson Altars and Crimson Hearts in the Crimson.")]:
        layer=(x-1,1,1,x+1,1,5)
        box(layer,terra+ground)
        put((x,2,2),terra+altar)
        put((x,2,4),terra+source)
        shot((x,2,2),cn,en,layer,(x,2,2),(x,2,4))
    shot((1,2,2),"按 JEI 的祭坛配方逐项右键放入材料，取召唤物。","Use ingredients on the altar following JEI for the summon item.",icon="",click="right")
    shot((5,2,4),"每打碎第三颗珠或心都会召唤对应首领。开打前先清场。","Every third orb or heart summons its boss. Prepare the area first.",turn=35)
    shot((1,2,2),"徒手或普通工具拆祭坛会受重伤。等拿到神锤再拆。","Breaking an altar with ordinary tools hurts you. Wait for the Pwnhammer.",icon=terra+"pwnhammer")
    finish()

    start("wall",terra+"guide_voodoo_doll","选择血肉墙或血肉山","Choosing a hardmode encounter")
    box((0,1,0,4,1,4),"netherrack")
    box((1,1,1,3,1,3),"lava")
    shot(c,"先到下界。血肉山会大范围破坏方块，半径 6 区块内不要留重要建筑或物品。","In the Nether, clear valuables and builds within six chunks. The mountain form destroys terrain.",(0,1,0,4,1,4),ticks=135)
    shot((0,1,2),"拿向导巫毒娃娃，长按使用可切换形态。扔出前再看一次物品说明。","Hold use to switch the Guide Voodoo Doll form. Check the tooltip before dropping it.",icon=terra+"guide_voodoo_doll",click="right")
    shot(c,"把选好形态的娃娃扔进下界岩浆。击败任一种都会让世界进入困难模式。","Drop the chosen doll into Nether lava. Defeating either form starts world hardmode.",drop=terra+"guide_voodoo_doll")
    shot((0,1,2),"打开宝藏袋，取出神锤。","Open the treasure bag for the Pwnhammer.",icon=terra+"pwnhammer",success=True)
    finish()

    start("hardmode",terra+"pwnhammer","解锁矿物和机械首领","Hardmode ores and mechanical bosses")
    put(left,terra+"demon_altar")
    put(right,terra+"crimson_altar")
    put((2,1,4),terra+"mythril_anvil")
    shot(left,"困难模式下回深境一层，选恶魔祭坛或猩红祭坛。留一座用于合成。","Return to Deep Realm I in hardmode. Keep at least one altar for crafting.",left,right)
    shot(right,"只用神锤拆除。矿物随进度逐步显形，变化全服共享。","Break an altar with the Pwnhammer. Ore unlocks progress server-wide.",icon=terra+"pwnhammer",click="left",replace="air")
    shot(left,"腐化或猩红洞穴收集暗影之魂，神圣之地收集光明之魂。","Collect Souls of Night in evil caves and Souls of Light in the Hallow.")
    shot((2,1,4),"用秘银砧或山铜砧做地震锤或灯塔装置。夜间去深境二层使用。","Craft the Earthshaker or Lighthouse at a hardmode anvil. Use at night in Deep Realm II.",(2,1,4),icon=terra+"earthshaker_device",success=True)
    finish()

    # Same three layers and activation point as BASE_STRUCTURE_PATTERNS.
    rituals = [
        ("warden","kubejs:finale_sigil","暮刃守卫","Twilight Blade Warden",tf+"castle_brick","kubejs:finale_rune_core",tf+"thick_castle_brick","kubejs:finale_sigil",
         "只在终焉城堡顶端中央平台搭建。48 格内已有守卫时不能重复召唤。","Use the central summit platform of the Final Castle. No second warden within 48 blocks.",
         "城堡砖","终焉符文核心","厚重城堡砖","终焉符印","castle bricks","Finale Rune Core","thick castle bricks","Finale Sigil"),
        ("platinum","aether:ambrosium_block","白金地牢","Platinum Dungeon","aether:cold_aercloud","aether:ambrosium_block","aether:angelic_stone","aether_redux:golden_swet_ball",
         "选一处远离基地的空地，给生成的地牢留足空间。","Choose an open area away from builds. Leave room for the dungeon.",
         "寒风境云","神能晶块","天灵石","金黄史维特球","Cold Aercloud","Ambrosium Block","Angelic Stone","Golden Swet Ball"),
        ("samurai","undergarden:utherium_crystal","武士 X","Samurai X","soul_soil","undergarden:utherium_block","undergarden:virulent_mix","undergarden:utherium_crystal",
         "给战斗留出空间。先围住底层四角，避免致毒混合物流走。","Leave fighting space. Contain the four corners so the Virulent Mix stays in place.",
         "灵魂土","御腐块","致毒混合物","御腐水晶","soul soil","Utherium Block","Virulent Mix","Utherium Crystal")]
    for key,item,cn,en,a,b,d,act,site,location,A,B,D,use,ea,eb,ed,euse in rituals:
        start("ritual_"+key,item,cn+"的三层仪式",en+" ritual",5,.86)
        layers = [[],[],[]]
        for y,pattern in enumerate([("CAC","AAA","CAC"),("A A"," B ","A A"),(" A ","AAA"," A ")],1):
            for z,row in enumerate(pattern,1):
                for x,k in enumerate(row,1):
                    if k != " ":
                        pos=(x,y,z)
                        put(pos,dict(A=a,B=b,C=d)[k])
                        layers[y-1].append(pos)
        shot((2,0,2),site,location,ticks=125)
        shot(c,f"底层 3×3。{A}铺十字，四角填{D}。",f"Bottom layer. Make a cross of {ea} and fill all four corners with {ed}.",*layers[0])
        shot(u,f"中层四角放{A}，中央放{B}。四边留空。",f"Middle. Put {ea} in the corners and the {eb} at the center. Leave the sides open.",*layers[1],turn=40)
        shot((2,3,2),f"顶层只用{A}搭十字，四角留空。",f"Top. Build a cross of {ea}. Keep all four corners empty.",*layers[2])
        shot(u,"潜行空手右键中层核心预览，先修正标出的方块。","Sneak-use the center with an empty hand to preview and fix marked blocks.",icon="",click="sneak right",turn=-40)
        shot(u,f"站在近处，用{use}右键核心。保持结构 2 秒，成功后消耗材料。",f"Stay close and use the {euse} on the core. Keep the build intact for two seconds. Success consumes it.",icon=act,click="right",success=True,ticks=125)
        finish()

    start("haligtree","kubejs:corrupted_crystalotus","腐化晶莲与圣树祈愿石","Offering a Corrupted Crystalotus")
    put(c,"elder_bosses:haligtree_altar")
    shot(c,"按 JEI 将晶莲与绯红材料、下界疣合成腐化晶莲。","Use JEI to combine a Crystalotus, crimson materials and nether wart.",icon="midnight:crystalotus")
    shot(c,"找到圣树祈愿石，检查周围有足够的战斗空间。","Find a Haligtree Altar and make sure you have room to fight.",c)
    shot(c,"准备好后手持腐化晶莲，右键祈愿石开始挑战。","When ready, use the Corrupted Crystalotus on the altar.",icon="kubejs:corrupted_crystalotus",click="right",success=True)
    finish()


    start("twilight_pool","diamond","暮色花池与城堡落点","Entering Twilight Forest",6,.91)
    box((0,1,0,5,1,5),"grass_block")
    box((2,1,2,3,1,3),"water")
    flowers=[]
    for x in range(1,5):
        for z in range(1,5):
            if x in (1,4) or z in (1,4):
                p=(x,2,z)
                flowers.append(p)
                put(p,"poppy" if (x+z)%2 else "dandelion")
    shot(c,"挖 2×2 浅池，四格都填满清水。","Make a 2×2 pool with four water sources.",(0,1,0,5,1,5),icon="water_bucket")
    shot((2,2,1),"沿池边一圈种满花，四个角也种上。","Ring the pool with flowers, including the four corners.",*flowers)
    shot(c,"扔入一颗钻石，等传送门形成再跳入。","Drop a diamond. Wait for the portal before jumping in.",drop="diamond",success=True)
    shot((3,1,3),"落点在最近的终焉城堡。先收集四色碎片，取得余烬之灯后再出城。","You arrive inside the nearest Final Castle. Gather the shards and get the Lamp before leaving.")
    finish()

    start("castle_doors","kubejs:castle_rune_shard_violet","主厅四色路线示意","Castle routes by color",7,.78)
    box((1,1,1,5,1,5),tf+"castle_brick")
    box((0,1,2,0,3,4),tf+"castle_brick")
    box((6,1,1,6,4,1),tf+"castle_brick")
    shot((3,1,3),"用主厅一层作参照。这里压缩了距离，用颜色和楼层记路线。","Use the main hall as a reference. This model shows colors and floors, not distances.",(1,1,1,5,1,5),(0,1,2,0,3,4),(6,1,1,6,4,1))
    for pos,color,cn,en in [
        ((5,2,3),"yellow","一层东墙黄门通往迷宫塔。","Ground floor, east wall. Yellow leads to a maze tower."),
        ((0,4,3),"blue","二层西墙蓝门通往另一座迷宫塔。","Upper floor, west wall. Blue leads to the other maze tower."),
        ((3,2,3),"pink","一层中央走品红门，下地牢后去锻造间。","The central pink door goes down through the dungeon to the forge."),
        ((6,5,1),"violet","角楼顶部走紫门到主厅屋顶。每条路尽头找钥匙守卫和箱子。","Violet leads from the corner tower to the roof. Look for guards and chests at each destination.")]:
        put(pos,tf+color+"_castle_door")
        shot(pos,cn,en,pos,icon="kubejs:castle_rune_shard_"+color)
    finish()

    start("cinders",tf+"lamp_of_cinders","用余烬之灯离开城堡","Leaving the castle with the Lamp")
    box((0,1,2,4,2,2),tf+"brown_thorns")
    shot(c,"在城堡顶端举行仪式，击败暮刃守卫，拾取余烬之灯。","Perform the summit ritual and defeat the warden to get the Lamp of Cinders.",(0,1,2,4,2,2),icon=tf+"lamp_of_cinders")
    shot(u,"手持灯右键荆棘，烧开通道。","Use the Lamp on thorns to burn a route through.",icon=tf+"lamp_of_cinders",click="right",replace=tf+"burnt_thorns")
    shot(c,"清走烧焦的荆棘。带上灯后，荆棘高地的酸雨不再造成伤害。","Clear the burnt thorns. With the Lamp, the highland acid rain no longer hurts.",hide=(2,1,2,2,2,2),success=True)
    finish()

    start("magic_beans",tf+"magic_beans","从肥沃泥土登云","Growing a beanstalk",5,.72)
    put(c,tf+"uberous_soil")
    box((1,6,1,3,6,3),"white_wool")
    box((2,2,2,2,5,2),tf+"huge_stalk")
    shot((2,6,2),"从巨魔或洞穴箱子取得魔豆。白色层示意云，先看准云的位置。","Find Magic Beans on trolls or in cave chests. White marks the cloud overhead.",(1,6,1,3,6,3))
    shot(c,"在云下找到肥沃泥土，给上方留出生长空间，右键使用魔豆。","Use beans on Uberous Soil under the cloud. Leave a clear path upward.",c,icon=tf+"magic_beans",click="right")
    shot((2,4,2),"沿豆茎爬到云上楼阁，找巨人矿工。","Climb the stalk to the cloud cottage and find the Giant Miner.",(2,2,2,2,5,2),success=True)
    finish()

    def frame(key,item,cn,en,material,tool,place,location,action,activate,last,result):
        start(key,item,cn,en,6,.81)
        feet=(1,1,2,4,1,2)
        sides=[(1,2,2,1,4,2),(4,2,2,4,4,2),(1,5,2,4,5,2)]
        for part in [feet,*sides]:
            box(part,material)
        shot(c,place,location,feet)
        shot((1,3,2),"竖起两侧并封顶。示例外框宽 4 高 5，内部留 2×3 空间。","Build the sides and top. The 4×5 example leaves a 2×3 opening.",*sides)
        shot(c,action,activate,icon=tool,click="right")
        shot(u,last,result,success=True)
        finish()

    frame("aether_gate","aether:cold_aercloud","萤石门通往天境","Aether portal","glowstone","water_bucket",
          "以萤石为底边，整圈门框都用萤石。","Start with glowstone and use it around the whole frame.",
          "用水桶在门框内侧放水。","Empty a water bucket inside the frame.",
          "等门面形成再穿过。记住另一端的位置。","Enter once the portal appears. Mark the far side.")
    frame("garden_gate","undergarden:catalyst","石砖与深园催化石","Undergarden portal","stone_bricks","undergarden:catalyst",
          "在主世界铺普通石砖作为底边。","Start in the Overworld with ordinary stone bricks.",
          "手持深园催化石，右键底边朝向门内的一面。","Use the Catalyst on the top face of the bottom rail.",
          "门面出现后进入深园。若未激活，检查门内是否被占用。","Enter the Undergarden. If it fails, check for obstructions.")

    start("crack_bedrock","kubejs:bedrock_breaker","基岩破坏者与下界","Breaking through to the Nether")
    box((0,1,0,4,1,4),"bedrock")
    shot(c,"前往月球或暮色森林，在基岩层选定一个方块。","On the Moon or in Twilight Forest, select one block of bedrock.",(0,1,0,4,1,4))
    shot(c,"手持基岩破坏者右键一次，看准裂纹。","Use the Bedrock Breaker once. Watch for cracks.",icon="kubejs:bedrock_breaker",click="right")
    shot(c,"每次间隔至少 8 刻，继续右键同一格。超过 60 刻未继续会重置。","Wait at least 8 ticks per click. Keep using the same block. Progress resets after 60 ticks.",icon="kubejs:bedrock_breaker",click="right")
    shot(c,"第三次命中打开通路。出发前备好回程物资。","The third hit opens the route. Prepare for the return trip.",icon="kubejs:bedrock_breaker",click="right",success=True)
    finish()

    start("deep_two","aether:sentry_stone","岗哨平台前往深境二层","Sentry platform to Deep Realm II")
    box((1,1,1,3,1,3),"aether:sentry_stone")
    put(u,"aether_redux:sentry_base")
    shot(c,"在主世界备齐 9 个岗哨石、1 个岗哨基石和变量卡。","Prepare nine Sentry Stones, one Sentry Base and a Variable Card in the Overworld.",icon="integrateddynamics:variable")
    shot(c,"铺满 3×3 岗哨石，中央也要铺。","Fill a 3×3 platform with Sentry Stones, including the center.",(1,1,1,3,1,3))
    shot(u,"把岗哨基石叠在正中央的上方。","Stack the Sentry Base on top of the center.",u,turn=35)
    shot(u,"潜行空手预览，确认后站近些，用变量卡右键基石。","Sneak-use empty-handed to preview. Stay nearby and use the Variable Card on the base.",icon="integrateddynamics:variable",click="right",success=True)
    finish()

    start("rift","midnight:rift_placer","开启深境三层裂隙","Opening a Midnight rift")
    put(c,"stone")
    shot(c,"拾取普通裂隙放置器，按 JEI 的激活配方加工。","Find a Rift Placer. Use the activation recipe in JEI.",c,icon="midnight:rift_placer")
    shot(c,"确认是激活版本，手持它对方块右键。","Check it is activated. Use it on a block.",icon="midnight:rift_placer",click="right")
    shot(c,"通过裂隙进入深境三层。再次使用前等待约 10 秒冷却。","Pass through into Deep Realm III. Allow about ten seconds before reusing it.",success=True)
    finish()

    start("end_gate","slashblade_sendims:blessing_petals","深境一层的末地要塞","End stronghold in Deep Realm I",7,.84)
    rim=[]
    for x in range(2,5):
        for p,face in [((x,1,1),"south"),((x,1,5),"north"),((1,1,x),"east"),((5,1,x),"west")]:
            put(p,"end_portal_frame",facing=face,eye="false" if p==(3,1,1) else "true")
            rim.append(p)
    shot((3,1,1),"在深境一层使用末影之眼追踪要塞，找到传送门房间。","Follow Eyes of Ender in Deep Realm I to the stronghold portal room.",*rim,icon="ender_eye")
    shot((3,1,1),"先把祝福之花佩戴在饰品栏。仅放背包里无法通过。","Equip Blessing Petals in Curios. Carrying them in inventory is insufficient.",icon="slashblade_sendims:blessing_petals")
    shot((3,1,1),"往空框架补入末影之眼，门面形成后进入末地。","Fill missing eyes and step into the active portal.",icon="ender_eye",click="right",success=True)
    finish()

    start("bee_gate","slashblade_sendims:the_nectar_quest","从蜂巢进入黄蜂领域","Entering the Bumblezone")
    box((2,1,3,2,3,3),"oak_log")
    put(u,"bee_nest",facing="north")
    shot(u,"先把流金滴萃佩戴在饰品栏，再找蜂巢。","Equip The Nectar Quest in Curios and locate a nest.",(2,1,3,2,3,3),u,icon="slashblade_sendims:the_nectar_quest")
    shot(u,"备好补给，向蜂巢投掷末影珍珠。","Stock up and throw an ender pearl into the nest.",icon="ender_pearl",click="right")
    shot(u,"进入后先确认回程。永恒圣所战斗较难，可等装备成型再挑战。","Mark a way back first. Save the tougher Sanctums for when you are equipped.",success=True)
    finish()

    start("flower_nest","bee_nest","在花旁催熟树苗","Growing trees with bee nests",5,.8)
    box((0,1,0,4,1,4),"grass_block")
    put((1,2,2),"dandelion")
    put(u,"oak_sapling")
    box((2,3,2,2,4,2),"oak_log")
    box((1,5,1,3,5,3),"oak_leaves",persistent="true")
    put((2,3,1),"bee_nest")
    shot(u,"在鲜花旁种橡树、白桦或樱花树苗。","Plant oak, birch or cherry next to a flower.",(0,1,0,4,1,4),(1,2,2),u)
    shot(u,"上方留足空间，用骨粉催熟树苗。","Leave room above it and apply bone meal.",icon="bone_meal",click="right")
    shot(u,"树苗长成树干。","The sapling grows into a trunk.",(2,3,2,2,4,2),(1,5,1,3,5,3),replace="oak_log",ticks=50)
    shot((2,3,1),"树干旁有概率生成蜂巢。没出现就再种一棵。","A nest can appear on the trunk. Grow another tree if it does not.",(2,3,1),success=True)
    finish()


    start("electric_steel",ad+"coal_generator","燃煤发电与电力高炉","Generating power for steel")
    put(c,ad+"coal_generator")
    put(right,ad+"etrionic_blast_furnace")
    shot(c,"放下燃煤发电机，把煤或木炭放入燃料槽。","Place a Coal Generator. Feed coal or charcoal into its fuel slot.",c,icon="charcoal",click="right")
    shot(c,"可充电物品放在充电槽。这里以扫描器为例。","Recharge items such as a scanner in the charging slot.",icon="scannable:scanner")
    shot(right,"让电力高炉接收发电机供电。确认高炉的能量条有读数。","Connect the Etrionic Blast Furnace. Verify the furnace energy bar.",right,turn=30)
    shot(right,"输入区放铁锭，另一个格子放煤或木炭。","Feed an iron ingot and coal or charcoal in separate input slots.",icon="iron_ingot",click="right")
    shot(right,"等进度走完，取出钢锭。","Wait for the cycle to finish and collect the steel.",icon="thermal:steel_ingot",success=True)
    finish()

    start("carbon_dust","kubejs:high_carbon_iron_dust","锤碎、混合与烧制","Crushing and smelting steel")
    put(left,"tetra:basic_workbench")
    put(c,"crafting_table")
    put(right,"blast_furnace")
    shot(left,"在加工台用石级或更好的锤子分别粉碎铁锭和木炭。","Crush iron ingots and charcoal separately with a stone-tier or better hammer.",left,icon="iron_ingot",click="right")
    shot(c,"1 份铁粉与 2 份木炭粉无序合成高碳铁粉。","Combine one iron dust with two charcoal dust in any order.",c,icon="nuclearcraft:charcoal_dust")
    shot(right,"将高碳铁粉放进普通高炉，加燃料烧制。","Put the high-carbon dust and fuel in a vanilla blast furnace.",right,icon="kubejs:high_carbon_iron_dust",click="right")
    shot(right,"取出钢锭。这条路线不用供电。","Collect steel without using electricity.",icon="thermal:steel_ingot",success=True)
    finish()

    for key,machine,cn,en,liquid,in_cn,in_en,out,out_cn,out_en,tip,note in [
        ("refine_fuel","fuel_refinery","燃油精炼","Refining fuel","ad_astra:oil_bucket","备三桶石油，够一次发射。","Prepare three oil buckets for one launch.","ad_astra:fuel_bucket","输出侧用空桶取走燃料，给火箭加油。","Collect fuel in empty buckets and load the rocket.","发射前核对火箭油量和返程计划。","Check the fuel gauge and plan the return trip."),
        ("load_oxygen","oxygen_loader","装填氧气罐","Filling oxygen cans","water_bucket","输入端放水桶，机器把水转换成氧气。","Feed water buckets to make oxygen.","ad_astra_giselle_addon:oxygen_can","氧气输出侧放氧气罐，等充满再取回。","Put a can on the oxygen output side. Wait for it to fill.","佩戴太空呼吸头盔，出发前再核对氧量。去金星还需耐火。","Wear a Space Breathing helmet and verify oxygen. Bring fire resistance for Venus.")]:
        start(key,ad+machine,cn,en)
        put(c,ad+machine)
        put(left,ad+"coal_generator")
        put(right,"iron_block")
        shot(c,"放下机器并供电，检查电量。","Power the machine and check its energy bar.",c,left)
        shot(c,in_cn,in_en,icon=liquid,click="right")
        shot(right,"铁块示意外部储罐位置。在机器内将相邻面设为自动抽入，外部强推无效。","Iron marks the tank side. Enable auto-pull on the machine. External pushing does not work.",right,turn=35)
        shot(c,out_cn,out_en,icon=out)
        shot(c,tip,note,success=True)
        finish()

    start("meteorite","confluence:meteorite_ingot","在月面采陨石矿","Mining meteorites on the Moon")
    box((0,1,0,4,2,4),ad+"moon_stone")
    box((1,2,1,3,2,3),"air")
    box((1,1,1,3,1,3),terra+"meteorite_ore")
    put((4,3,2),"furnace")
    shot((0,2,2),"月表找陨石坑，先检查氧气储备。","Find a lunar crater. Check oxygen reserves first.",(0,1,0,4,2,4))
    shot((1,1,2),"别踩在陨石矿上，会着火。从边缘开采。","Keep off the hot ore. Mine from the rim to avoid catching fire.",icon="",click="left",drop=terra+"raw_meteorite")
    shot((4,3,2),"将粗陨铁送入熔炉，烧制成陨铁锭。","Smelt raw meteorite in a furnace for ingots.",(4,3,2),icon=terra+"meteorite_ingot",success=True)
    finish()

    start("wormhole","wormhole:portal_stabilizer","虫洞门框与目标坐标","Wormhole frame and destination",6,.8)
    frame_parts=[(1,2,2,1,4,2),(4,2,2,4,4,2),(2,5,2,3,5,2)]
    for part in frame_parts:
        box(part,"wormhole:portal_frame")
    put(c,"wormhole:portal_stabilizer")
    put(right,"wormhole:basic_target_cell")
    put((2,1,3),ad+"coal_generator")
    shot(c,"门框底边放稳定器，旁边接基础或高级目标单元。","Start with a stabilizer and a basic or advanced target cell.",c,right)
    shot((1,3,2),"用传送门框架围合两侧和顶部，四角可留空，尺寸可调。","Close the sides and top with portal frames. Corners are optional and size can vary.",*frame_parts)
    shot(c,"空手右键稳定器激活门框。","Use the stabilizer with an empty hand to activate the frame.",icon="",click="right")
    shot(right,"去目的地，用目标选择器保存当前位置。回到门前核对坐标。","At the destination, save the current position in a Target Device. Return and verify it.",icon="wormhole:target_device",click="right")
    shot(c,"用已记录坐标的选择器右键稳定器写入目标。","Use the programmed device on the stabilizer to transfer the target.",icon="wormhole:target_device",click="right")
    shot(c,"确认维度和坐标无误后，接上电源开启传送门。","Check the dimension and coordinates, then supply power to open the portal.",(2,1,3),success=True)
    finish()

    sg="sgjourney:"
    start("milky_way",sg+"sandstone_cartouche","王名圈、DHD 与手动拨号","Cartouche, DHD and manual dialing",9,.66)
    stone,gate,dhd,power=(1,1,2),(4,1,4),(6,1,1),(7,1,3)
    put(stone,sg+"sandstone_cartouche")
    put(gate,sg+"milky_way_stargate")
    put(dhd,sg+"milky_way_dhd")
    put(power,sg+"naquadah_generator_mark_i")
    ring=[]
    for x,y in [(3,1),(5,1),(2,2),(6,2),(1,3),(7,3),(1,4),(7,4),(1,5),(7,5),(2,6),(6,6),(3,7),(4,7),(5,7)]:
        put((x,y,4),sg+"milky_way_ring")
        ring.append((x,y,4))
    shot(stone,"主世界地表下几格找被埋的星门。附近王名圈刻着阿比多斯地址，按顺序记录。","Locate a buried Overworld gate. Record the Abydos address from the nearby cartouche in order.",stone,ticks=125)
    shot(gate,"把整座星门和 DHD 搬至空地。此处仅示意相对位置，保持门前畅通。","Move the complete gate and DHD into the open. This model shows relative placement. Keep the entrance clear.",gate,*ring,dhd)
    shot(power,"用发电机为星门和 DHD 供能，分别检查电量。","Power the gate and DHD. Check both energy levels.",power)
    shot(dhd,"在 DHD 依次输入地址，追加符号 0，再按中间红色按钮。","Dial the address on the DHD. Append symbol 0 and press the red center.",icon="",click="right")
    shot(gate,"没有 DHD 时用红石信号转环。1～7 顺时针，8～14 逆时针。","Without a DHD, rotate the ring with redstone. 1–7 clockwise, 8–14 counterclockwise.",icon="redstone",turn=30)
    shot((4,7,4),"对准符号给 15，再断电回 0 完成锁定。逐个重复，最后选符号 0。信号归零和符号 0 是两步。","At each symbol, pulse 15 then release to 0 to lock. Select symbol 0 last. Releasing power alone does not dial it.",ticks=145,success=True)
    finish()

    start("aggregation","dustandash:integrated_block","聚合框架与投料顺序","Assembly frame tiers and input order",7,.82)
    core=(3,3,3)
    put(core,"dustandash:integrated_block")
    put((3,1,3),"beacon")
    shot(core,"聚合方块按吸入顺序匹配配方。可先供红石信号暂停吸入，按 JEI 整理材料。","The block checks input order. Pause intake with redstone and sort ingredients using JEI.",core,icon="redstone")
    for tier,offsets,cn,en in [
        (1,[(1,0),(-1,0),(0,1),(0,-1)],"一级框架紧贴中心的东南西北四面。","Place tier 1 directly against all four sides."),
        (2,[(1,1),(1,-1),(-1,1),(-1,-1)],"二级框架补满四个斜角。保留一级框架。","Keep tier 1. Add tier 2 in all four diagonals."),
        (3,[(2,0),(-2,0),(0,2),(0,-2)],"三级框架放在四个正方向，距中心两格。三层同高，低级必须齐全。","Tier 3 goes two blocks out on each axis. Keep every tier complete and on one plane.")]:
        parts=[(3+x,3,3+z) for x,z in offsets]
        for p in parts:
            put(p,f"dustandash:integrated_frame_{tier}")
        shot(parts[0],cn,en,*parts)
    shot((3,1,3),"在中心正下方第二格放信标，中间空一格。每次合成多一份产物。","Place a beacon two below the center with a gap. Each craft yields an extra result.",(3,1,3),turn=60)
    shot(core,"撤掉红石信号。按配方顺序逐件扔入，等前一件吸入再扔下一件，从顶部收取。","Remove the signal and drop items in order, waiting for each to be absorbed. Collect above.",success=True,ticks=120)
    finish()

    start("dust_fall","dustandash:dust_source","让灰尘落在木板上","Catching dust on planks")
    put(c,"oak_planks")
    put((2,4,2),"dustandash:dust_source")
    put(u,"dustandash:dust")
    shot(c,"用木板等表面粗糙的方块做落点。","Place a rough surface such as planks below.",c)
    shot((2,4,2),"灰尘源对准木板正上方，中间留空。","Align the Dust Source directly above, leaving a clear gap.",(2,4,2))
    shot(u,"等待灰尘在木板表面堆积。没有生成时检查落点和遮挡。","Wait for dust to accumulate. Check the surface and clear obstructions.",u,success=True)
    finish()


    start("compression",air+"ingot_iron_compressed","从首批压缩铁到压力室","Building the first pressure chamber",5,.87)
    box((1,1,1,3,3,3),air+"pressure_chamber_wall")
    put(u,"air")
    put((1,2,2),air+"pressure_chamber_interface",facing="east")
    put((3,2,2),air+"pressure_chamber_interface",facing="east")
    put((2,2,1),air+"pressure_chamber_valve",facing="north")
    put((2,2,3),air+"pressure_chamber_glass")
    shot((2,0,2),"首批用 JEI 中土星环合金锭的爆炸合成，有 20% 损耗率。","Use the in-game explosion recipe for Saturn Ring Alloy to start. Expect a 20% loss rate.",icon="kubejs:saturn_ring_alloy_ingot")
    shot(c,"用首批材料做压力室组件。示例为中空 3×3×3，先铺满底面。","Make chamber parts from the first batch. Build the floor of a hollow 3×3×3 casing.",(1,1,1,3,1,3))
    shot((1,2,2),"两侧正中放输入和输出接口，分别朝内和朝外。棱角用墙或玻璃。","Put input and output interfaces in opposite face centers. Aim one inward, the other outward. Use walls or glass for edges.",(1,2,1,3,2,3),ticks=125)
    shot((2,2,1),"面中央的阀门对外接气源，封顶后检查是否成型。","Connect the outward valve to the air supply. Seal the top and verify formation.",(1,3,1,3,3,3),turn=50)
    shot((1,2,2),"从入口送入钢锭，配方压力至少为 2.0。","Feed steel ingots through the input. The recipe needs at least 2.0 pressure.",icon="thermal:steel_ingot")
    shot((3,2,2),"从输出接口收集压缩铁锭。","Collect compressed iron from the output interface.",icon=air+"ingot_iron_compressed",success=True)
    finish()

    start("plastic",air+"plastic","从液化石油气到塑料片","From LPG to plastic sheets")
    put(left,air+"thermopneumatic_processing_plant")
    put(right,air+"fluid_mixer")
    put((2,1,4),"chest")
    shot(left,"热气动加工机加入碳化硅粉与 1000 mB LPG。温度至少 373 K，得到 500 mB 塑料。","Feed silicon carbide dust and 1,000 mB LPG at 373 K or above to get 500 mB plastic.",left,icon=air+"lpg_bucket",ticks=125)
    shot(right,"另一条路线用流体混合器。50 mB 生物柴油加 50 mB LPG，压力 2.0，产 200 mB 塑料与灰烬。","Alternatively mix 50 mB biodiesel and 50 mB LPG at 2.0 pressure. Get 200 mB plastic and ash.",right,ticks=135)
    shot((2,1,4),"把热力框架装在箱子上。存入一桶液态塑料，给成品留空位。","Fit a Heat Frame on a chest. Insert a bucket of liquid plastic and leave output space.",(2,1,4),icon=air+"heat_frame",click="right")
    shot((2,1,4),"冷却至 273 K 或以下，收取塑料片。","Cool to 273 K or below and take the plastic sheet.",icon=air+"plastic",success=True)
    finish()

    start("astral_body","deeprealm_4th:base_container","把宝石制成填充物","Making an astral filler",6,.89)
    box((1,1,0,4,1,4),"purple_concrete")
    shot((2,1,2),"紫色格子示意星界躯体的 4×5 盘面。先在背包加工宝石。","Purple cells show the 4×5 Astral Body. Process gems in your inventory first.",(1,1,0,4,1,4))
    shot((2,1,2),"鼠标拿起宝石加工剂，右键宝石，成功后检查词缀。","Pick up an agent and right-click the gem. Inspect its affixes on success.",icon="kubejs:astral_gem_agent_low",click="right")
    shot((2,1,2),"再拿起纸，右键加工好的宝石，得到填充物。","Pick up paper and right-click the processed gem to make a filler.",icon="paper",click="right")
    shot((2,1,2),"打开躯体，把填充物放入空位。亮格只示意占位。","Open the body and put the filler into a free slot. The bright cell marks the example.",replace="sea_lantern",success=True)
    finish()

    for kind,title,eng,cn,en,layout,summary,description in [
        ("rune","星界卢恩","Astral Rune","加卢恩残片和 8 个紫水晶块。","Add a Rune Fragment and eight amethyst blocks.",["XXXXXX"]*6,"6×6 满盘。亮格表示四邻齐全的内部格。","A dense 6×6 board. Bright cells have four neighbors."),
        ("frame","星界框架","Astral Frame","加 4 投影框架、4 透星片和 16 冰晶合金锭。","Add four Projection Frames, four Astral Lenses and 16 Cryo Alloy Ingots.",
         ["....XX...."]*2+["XXXXXXXXXX"]+["...XXXX..."]*2+["XXXXXXXXXX"]+["....XX...."]*2,
         "10×8 外形。亮格是两条十格长轴，中央连接；灰色位置不能填。","Two bright ten-cell lines meet the central hub in this 10×8 outline. Gray gaps are closed.")]:
        width=len(layout[0])
        pad=(width//2,1,0)
        start("astral_"+kind,"kubejs:astral_"+kind,title+"的盘面与迁移",eng+" board and transfer",width+2,.72 if width==10 else .85)
        put(pad,"deeprealm_4th:forging_pad")
        dim,bright=[],[]
        for z,row in enumerate(layout):
            for x,mark in enumerate(row):
                if mark!="X":
                    continue
                accent=(z in (2,5)) if kind=="frame" else (0<x<5 and 0<z<5)
                p=(x+1,1,z+2)
                put(p,"sea_lantern" if accent else "purple_concrete")
                (bright if accent else dim).append(p)
        shot(pad,"锻造会消耗星界躯体。先看成品形状，再决定是否升级。","Forging consumes the Astral Body. Check the resulting layout before choosing.",pad,icon="deeprealm_4th:base_container")
        shot(bright[0],summary,description,*dim,*bright)
        shot(pad,"在锻造皮革垫放躯体、2 神门残片、4 固相星浆和 1 耀魂结晶。","On the Forging Pad combine the body, two Gate Fragments, four stabilized star slurry and a Proud Soul Crystal.",icon="elder_bosses:gate_fragment",ticks=125)
        shot(pad,cn+"按 JEI 核对，准备 30 级经验，完成 6 次锻造。",en+" Check JEI, prepare 30 levels and complete six forging clicks.",icon="",click="right",ticks=125)
        shot(bright[0],"原填充物随盘面迁移。落入关闭格的改放空位，溢出的在腾出位置后自动取回。","Fillers transfer together. Closed cells remap to free slots. Overflow returns when space opens.",success=True,ticks=125)
        finish()

    mah="riichi_mahjong_forge:"
    start("mahjong",mah+"mahjong_altar","麻将祭坛的番数与产物","Mahjong altar payouts",7,.83)
    altar,tile,table,gen=(3,1,3),(3,2,3),(1,1,3),(5,1,3)
    put(altar,mah+"mahjong_altar")
    put(tile,mah+"tile_dragon_white")
    put(table,mah+"mahjong_table_new")
    put(gen,mah+"yaku_generator_tier_1")
    shot(altar,"放下麻将祭坛，顶部留空。","Place a Mahjong Altar with room above.",altar)
    shot(tile,"把白板放在祭坛正上方。","Place a White Dragon tile directly on top.",tile,icon=mah+"tile_dragon_white",click="right")
    shot(table,"在旁边用麻将桌或役种发电机胡牌。","Win nearby at a mahjong table or a Yaku Generator.",table,gen)
    shot(gen,"一级役种发电机配一组对子，1 番产出红中。","A pair in the tier 1 generator scores one han and yields a Red Dragon.",icon=mah+"tile_dragon_red")
    shot(altar,"补上白板再试。2 番或以上产出红中之魂。","Replace the white tile and try again. Two or more han yield a Red Dragon Soul.",icon=mah+"mahjong_red_dragon_soul",success=True)
    finish()

