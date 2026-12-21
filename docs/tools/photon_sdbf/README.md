# Photon 维度兼容版（photon_v1.4_sdbf.zip）

原版 Photon v1.4 只为主世界、下界、末地写了光影。它没有 `dimension.properties`，Iris 会把其余所有维度都按主世界（地球大气）渲染：太空里出现蓝天白云，没有天光的维度被当成洞穴压黑，模组画的天体全部丢失。

本目录在原版包上加了一层修改，按每个维度的设定分到 21 个档位，生成 `photon_v1.4_sdbf.zip`。包内还提供自动生成法线的功能，并修正了半透明实体、发光层的混合和玩家模型的光照。

## 文件

| 路径 | 说明 |
| --- | --- |
| `photon_v1.4_sdbf.zip` | 构建好的光影包，同一份也放在实例的 `shaderpacks/` 里 |
| `build_photon_sdbf.py` | 构建脚本，档位与维度的对应表也在这里 |
| `overlay/` | 语言词条追加到原版文件，其他文件按路径新增或覆盖（新增的 `include/sdbf/` 和改动过的原版文件） |
| `LICENSE-Photon.txt` | Photon 的许可协议原文 |

## 重新构建

```
python build_photon_sdbf.py <原版 photon_v1.4.zip> <输出 photon_v1.4_sdbf.zip>
```

只用 Python 标准库。原版包的 sha256 为 `da0929b38f5fd99befaaa8cd141cbf60e1fad05b92d916d0eeeee7c79f86c0fd`。

要复现本次整合包产物，使用归档的构建输入 `docs/archive/photon-rotation-20261219/base-input.zip`，其 SHA-256 为 `d50088201e6cbe9250b937a1d8597dd568e27f8ef4cba21474b47f5d4dff45bd`。它已包含上一轮的部分适配。请勿直接把已发布的成品作为构建输入。

## 性能与材质预设

实例启用[性能预设](presets/performance.txt)。云时域放大倍率 3，保留动态模糊、泛光、自动法线和人物光照修正。使用含专用法线、高光或高度贴图的资源包时，可在光影设置的「材质」页打开法线贴图、高光贴图和视差映射，或使用[完整材质预设](presets/full-materials.txt)。[改动前的配置](presets/previous.txt) 同时保留原先的云倍率 2。退出游戏后，可将选定的预设复制到 `shaderpacks/photon_v1.4_sdbf.zip.txt`。重新构建 ZIP 不会覆盖该文件。

- `build_photon_sdbf.py` 只在没有 Distant Horizons 和 Voxy 时关掉下界、末地基底的 deferred1 和 deferred2。主世界基底的浓霾、极光等档位保留历史数据。远景模组需要 deferred2 合并深度。
- `program/d4_deferred_shading.fsh` 在无环境反射时省去 5 号历史纹理的 mipmap，仍保留 TAA 所需的基础层。非主世界省去 11 号云历史的 mipmap。
- `program/c1_blend_layers.fsh` 对不参与透明或发光层合成的像素跳过第二次云采样。闪电采样使用显式层级。动态模糊在采样线段覆盖同一颜色及深度像素时提前返回。
- `program/final.fsh` 在材质不需要额外通道时使用 RG16。高光贴图、视差阴影、TAAU 或远景模组等需要完整缓冲时保留 RGBA16。可以独立开关自动法线。
- [Emberlens 补丁](../pipeline_release/README.md) 在跳过阴影绘制的帧保留光源体素图，修复彩色光照隔帧闪烁，并负责色彩转换资源回收。补丁独立于光影 ZIP，修改后需重启客户端。见[光源闪烁对照](../../archive/photon-flicker-20261219/results.md)和[实施与验收](../../development/Photon-SDBF-implementation-2026-12-11.md)。

面向密集工厂的[工厂预设](presets/factory.txt)在性能预设上只关闭「照明 → 阴影 → 实体阴影」。生物等普通实体不再投射光影阴影，玩家独立投影设置保持开启。使用当前性能预设时可直接切换这一个选项，避免覆盖个人设置。切回常规效果时重新勾选即可。详见[实测和限制](../../development/Photon-SDBF-factory-2026-12-11.md)。

## 彩色光照与阴影更新间隔

使用整合包的 [Emberlens 管线补丁](../pipeline_release/README.md) 保留未重绘的光源体素图。Photon 的前置体素区域会随视线转动，阴影图和光照历史在跳帧时可能来自不同的相机位置。

在 Emberlens 1.8.14 中，`shadow.csh` 仅在重绘阴影时调度，此时相机参数尚未刷新。因此它只标记重绘。随后 `begin.csh` 用更新后的相机和体素中心计算方块图原点。两个入口共用一张 1×1 的 RGBA32F 纹理。扩散程序分别换算方块图和上一帧光照的坐标，超出旧图范围的格子按空气处理。保留前方覆盖距离、体素分辨率和用户设置的阴影间隔。见[旋转与移动验证](../../archive/photon-rotation-20261219/results.md)。

## 自动生成法线

在「光影设置 → 材质」中切换「自动生成法线」。它参考 [Complementary Reimagined](https://www.complementary.dev/shaders/) r5.9.3 的 Generated Normals 效果，使用 Photon 的材质和光照流程实时计算，无需额外资源包。可在「自动法线设置」调节以下选项。

| 选项 | 默认 | 效果 |
| --- | --- | --- |
| `GENERATED_NORMAL_MULT` | 100 | 调节凹凸强度，范围 25–400 |
| `GENERATED_NORMAL_RES` | 128 | 调节采样间距，范围 16–512。值越大，边缘越细 |
| `GENERATED_NORMAL_ENTITIES` | 开 | 控制普通实体和第一人称手持物品。玩家模型跳过 |

石砖在相同时间与机位下的游戏截图可对照[关闭自动法线](examples/generated-normals-off.png)与[开启自动法线](examples/generated-normals-on.png)。观察斜照下的砖缝和砖面边缘。

自动生成在所有 `sdbf_*` 档位中默认开启，覆盖地形、方块实体和半透明方块。水面继续使用 Photon 的波浪法线，岩浆、传送门和独立发光层不参与。它仅影响表面光照，不生成 POM 高度图，也不在磁盘写入纹理。

- `NORMAL_MAPPING` 控制是否读取资源包法线。与自动生成同时开启时，优先使用资源包。关闭资源包法线后，自动生成仍然可用。
- `include/sdbf/generated_normals.glsl` 从未乘染色、环境光遮蔽和附魔光效的底色提取高度。四个相邻采样限制在当前模型面的 UV 范围内，远景按像素覆盖范围衰减。地形开启 POM 时使用同一套视差坐标和纹理梯度。
- Emberlens 1.8.13 在缺少 `_n` 时以 RGBA8 `(127, 127, 255, 255)` 填充。开启资源包法线时逐采样点识别这个值，保留其余法线、遮蔽和高度数据。资源包里刻意写成相同值的平坦像素也会触发生成。
- 不透明与半透明通道分别由 `gbuffers_all_solid` 和 `gbuffers_all_translucent` 处理。前者通过 `colortex2.xy` 将结果传给 `d4_deferred_shading`，`gbuffers_basic` 同步写入平面法线。构建器向原版的简体中文、繁体中文和英文语言文件追加菜单词条。

## 档位

| 档位文件夹 | 基底 | 维度 | 雾气 | 要点 |
| --- | --- | --- | --- | --- |
| `world0` / `world-1` / `world1`（原样） | — | 不再分配维度 | — | 与原版 Photon 逐字相同，留作对照 |
| `sdbf_stock_overworld` | world0 | 未列出的维度 | 原样 | 保留原版环境参数，应用实体渲染和玩家光照修正 |
| `sdbf_stock_nether` | world-1 | 下界 | 原样 | 同上 |
| `sdbf_stock_end` | world1 | 末地、末地之内 | 原样 | 同上 |
| `sdbf_overworld` | world0 | 主世界、`minecraft:the_overworld`、豆腐世界、核废土 | 低 | Photon 原样，只把空气雾调到 0.3 倍 |
| `sdbf_terra` | world0 | 以太、第四层、格拉西欧、Abydos、Chulak、Athos、Rima、Lantea、Unitas | 低 | 空气雾 0.35 倍；地平线雾往群系雾色靠；显示模组天体 |
| `sdbf_twilight` | world0 | 暮色森林 | 低 | 月光与月光天空 ×3；天空往群系天空色偏；空气雾 0.35 倍；关云、彩虹 |
| `sdbf_mars` | world0 | 火星 | 高 | 大气散射红蓝互换（白天奶油橙、日落冷蓝）；阳光 0.8 倍、被尘埃略微染黄；太阳为地球上的 2/3 大；不画 Photon 的月面，夜里只有火卫一的微光；浓尘埃雾；关云、体积雾、彩虹、水坑、极光 |
| `sdbf_venus` | world0 | 金星 | 高 | 天空取群系颜色的橙黄阴天；不画日面月面；只有云层漫射下来的光（0.3 倍，偏橙）；浓雾；关阴影计算、云、体积雾、星、彩虹、极光 |
| `sdbf_haze` | world0 | 土卫六 | 高 | 天空与霾固定为惠更斯号拍到的橙色（整颗星球笼罩在同一层霾里，不跟群系的蓝灰色）；霾下看不到日面、没有清晰的影子（关阴影计算），只有昏暗的橙色漫射光（阳光 0.25 倍，天空 0.4 倍）；不画月面；关云、体积雾、星、彩虹、极光；丢掉模组在 AFTER_SKY 里画的天穹 |
| `sdbf_tollan` | world0 | Tollan | 低 | 同浓霾档位，但天空与霾跟随每个群系的天空色和雾色，有日面和影子，阳光 0.45 倍偏暖，雾气低 |
| `sdbf_vacuum` | world1 | 月球、地球 / 月球 / 金星 / 火星 / 格拉西欧 / 末地之内轨道、Destiny（按 1 AU） | 无 | 黑天、全天球星空、银河；中性白阳光（7.0 倍，略亮于地球正午直射光）；背光面只有中性弱光；光照随太阳高度变化，夜里只剩偏冷的地照星光；太阳附近的模组太阳贴图与光晕渐隐；关末地体积雾 |
| `sdbf_mercury` | world1 | 水星、水星轨道（0.387 AU） | 无 | 同真空；太阳 2.6 倍大、阳光 1.6 倍 |
| `sdbf_vacuum_belt` | world1 | 小行星带轨道（2.7 AU） | 无 | 同真空；太阳 0.37 倍大、阳光 0.61 倍 |
| `sdbf_vacuum_saturn` | world1 | 土卫六轨道、土星环轨道（9.5 AU） | 无 | 同真空；太阳 0.11 倍大、阳光 0.32 倍 |
| `sdbf_dust` | world1 | 小行星带（2.7 AU） | 低 | 恒定的中性白阳光（太阳大小与亮度同小行星带轨道）；环境光与很淡的尘雾取群系雾色；地平线尘埃光；阴影距离外仍有阳光；丢掉模组在 AFTER_SKY 里画的天穹 |
| `sdbf_ring` | world1 | 土星环（9.5 AU） | 高 | 同尘埃档位，太阳与阳光按土星的日距，环带尘雾浓；SenDims 画的土星和环里的冰块被同一个太阳照亮，亮度相近 |
| `sdbf_grove` | world1 | 深境二层 | 低 | 头顶的绿色柔光；天空渐变、环境光、雾都取群系颜色 |
| `sdbf_dark` | world1 | Cavum Tenebrae | 低 | 没有日光，关阴影计算；群系色环境光 |
| `sdbf_midnight` | world1 | 午夜 | 中 | 同暗夜档位，雾气中等 |
| `sdbf_cave` | world-1 | 深境一层、地底花园、迷雾、空间存储 | 低 | 群系雾色作环境光，比下界稍亮 |
| `sdbf_hive` | world-1 | 蜂巢 | 低 | 蜂蜜色，比下界亮 |

所有 `sdbf_*` 文件夹都带半透明实体的修正：Photon 在 MC 1.21.11 及以下按老版 Iris 处理，关掉半透明实体程序，让半透明实体和发光层（蜘蛛、末影人的眼睛，GeckoLib 的发光贴图）走不透明程序。整合包用的 Emberlens 是 Iris 1.8 的 1.20.1 移植版，这样画出来全都看不见（实测：史莱姆外壳、悦灵、甲烷浮游体、甲烷微浮群）。修正后与 Photon 在新版 MC 上的做法一致：打开 `gbuffers_entities_translucent`，发光层走半透明程序；方块破坏裂纹仍按 1.20.1 的方式画。

半透明层的四处配套修正（同样只在 `sdbf_*` 文件夹）：

- 发光层单独一层：发光层（spidereyes：生物眼睛、拔刀剑刀光、`entityTranslucentEmissive` 一类的发光特效）不写深度，又在水面、玻璃之前画。原来写进半透明层，一是以覆盖方式写，会抹掉先画进去的血条、文字和别的刀光；二是后画的水面整片盖在它上面，刀光在水面前也看不见。现在没有 LoD 模组时，发光层写进单独的 `colortex15`（改为 RGBA16F、每帧清零），整层按加法叠加（与 Iris 对 spidereyes 的默认混合一致）；alpha 存按亮度加权的视距。`c1` 在半透明层、边界雾、云都混合完之后再把它加上去：最前面的表面比它近（后画的水面、玻璃、血条挡在前面）时按半透明层的不透明度减弱，云比它近时按云的透过率减弱，被实心手挡住的部分不画。
- 加法混合：其余半透明程序里，渲染类型本身是加法混合的（目标因子为 `GL_ONE`，从 Iris 的 `blendFunc` uniform 读取），alpha 输出 0，等于只往画面上加光，不挡住后面的东西，也不再额外叠一份雾。
- 半透明实体后面的天空：Emberlens 不分开画实体（`separateEntityDraws` 没开：打开后 Emberlens 会把粒子在 deferred 前后各画一遍、并且不做视锥剔除），Iris 实体批次里的半透明东西（Neat 血条底板、名牌背景、文字、不走 Accelerated Rendering 的半透明实体）和不透明实体一起在 deferred 之前画，写了深度却没有写 gbuffer，后面的天空、星星、云原来会被当成没有材质的表面算成一块灰。现在每帧把 gbuffer 0（`colortex1`）清零，deferred 和合成阶段（云、环境光遮蔽、着色、体积雾、半透明层混合）遇到深度小于 1 而 gbuffer 0 全零的像素按天空处理，跟水面后面是天空时一样混合。半透明实体后面是不透明表面时不变。
- 不写深度的半透明与边界雾：不写深度的半透明（原来包括发光层）画在天空前面时深度仍是 1。Photon 在半透明层混合后按深度算边界雾，把这种像素当成无限远，又把结果混回天空：刀光在地平线以下（云海、虚空）整段消失，靠近地平线渐隐，天上也只剩 75%。现在深度为 1 的像素跳过这一步（边界雾是让视距边缘的地形和水面淡入天空，天空像素本身用不着），没有半透明内容的天空像素结果不变。

雾气等级由维度文件夹入口文件里的 `SDBF_FOG_LEVEL` 决定（0 低，只在视距边界附近看得到；1 中；2 高，用于设定上能见度低的维度），同一档位的不同维度可以取不同等级。

真实天体的光照按现实设定：

- 日距 `SDBF_SUN_AU`（天文单位）决定太阳的视大小（与日距成反比，以 Photon 的太阳大小为 1 AU）和阳光亮度。阳光辐照度与日距平方成反比，但人眼会适应亮度，画面亮度只按辐照度的四次方根变化（日距^-0.5），远处的天体更暗但不至于看不清。
- 没有大气的天体上阳光取中性白。Photon 的阳光颜色是相对 D65 略偏暖的太阳光谱，在地球上被蓝色天光抵消；真空里没有天光，阳光是唯一的光源，人眼以它为白点。
- 有大气的天体按大气调整：火星的直射光被尘埃略微染黄、天空奶油橙；金星和土卫六只有云霾漫射下来的橙色光，看不到日面，也没有清晰的影子。

各档位的具体数值在 `overlay/shaders/include/sdbf/profile.glsl`。

## 第三人称人物光照

- `entity.properties` 将 `minecraft:player` 标成 10104。Photon 在材质缓冲区里存 104，`d4_deferred_shading.fsh` 和 `gbuffers_all_translucent.fsh` 识别后仍用普通实体材质。第一人称手部不参与，阴影贴图的生成和地面上的投影保持原样。
- 不透明玩家保留一半的屏幕空间环境光遮蔽，弯曲法线的权重降至 25%，减轻转动视角时头发、脸和衣领之间的大块暗斑。
- `include/sdbf/player_lighting.glsl` 在主世界基底档位下校正第三人称人物附近的天光。模型天光比眼部采样低 0.15 以上时逐步校正，差值达到 0.45 时在身体中心附近完全采用眼部值，距身体轴线 1 格外不校正。即时和缓动的眼部天光取较小值，进入暗处时不会拖着上一帧的亮度。
- 主世界基底启用阴影时，按天光、云影、太阳高度和材质给玩家背光面补少量漫反射。此项跟随 `BOUNCED_LIGHT_I`，夜间关闭。

## 实现

- `shaders/dimension.properties`（脚本生成）：按维度 ID 分文件夹；未列出的维度（`*`）、下界、末地也分到 `sdbf_stock_*`，原版三个文件夹不再使用。
- `sdbf_*` 文件夹（脚本生成）：复制基底文件夹的入口文件，每个文件多一行 `#define SDBF_<档位>`。档位差异全部在编译期决定，运行时没有额外分支。Iris 本来就为每个维度单独编译一套着色器，首次进入维度的编译卡顿与原版相同。
- `include/sdbf/profile.glsl`：由 `settings.glsl` 末尾引入，把档位翻译成对 Photon 选项的强制覆盖和 `SDBF_*` 参数。
- `include/sdbf/tint.glsl`：取群系颜色（档位也可以指定固定颜色）、异星天空换色。天空色用自定义 uniform `sdbf_sky_color`（平滑过的原版天空色）；雾色直接读原版 `fogColor`，因为 Iris 的自定义 uniform 读不到它。
- `include/sdbf/end_sky.glsl`：末地基底档位的天空。
- 改动的原版文件（改动处都包在 `SDBF_*` 宏里）：`settings.glsl`、`shaders.properties`、`include/sky/atmosphere.glsl`、`include/sky/sky.glsl`、`include/sky/stars.glsl`、`include/lighting/colors/light_color.glsl`、`include/lighting/colors/end_color.glsl`、`include/lighting/specular_lighting.glsl`（高光大小跟着太阳视大小）、`include/weather/fog.glsl`、`include/fog/simple_fog.glsl`、`program/d4_deferred_shading.fsh`、`program/gbuffers_skytextured.fsh` / `.vsh`、`program/gbuffers_all_translucent.fsh`（加法混合判断）、`program/d1_clouds.fsh`、`program/d2_clouds_upscaling.fsh`、`program/d3_ao.fsh`、`program/c0_vl.fsh`、`program/c1_blend_layers.fsh`、`program/final.fsh`（半透明实体后面的天空）。
- `include/sdbf/opaque_depth.glsl`：判断像素上有没有不透明表面（gbuffer 0 全零），供上面几个程序用。
- 模组天体：模组在 `DimensionSpecialEffects.renderSky` 里画的贴图天体（Iris 下渲染阶段为 `CUSTOM_SKY`）原样输出，与 Photon 自己的太阳、月亮重合的部分让位；模组按原版太阳轨道画的太阳（不带 Photon 的 sunPathRotation 倾角，和 Photon 的太阳不在一处）同样让位，不会出现两个太阳。真空档位里太阳附近的模组太阳贴图渐隐；Ad Astra 用光晕颜色作为顶点色画的背光在更大范围内去掉（真空里没有光晕），行星本体不受影响；原版末地天空盒不输出。`gbuffers_skytextured` 的混合改为相加，行星和它的光晕不会互相覆盖；原版只往这里写黑色或互不重叠的日月，结果不变。
- 太空档位里模组画的行星、卫星被同一个太阳照亮，亮度跟着阳光按日距变化（1 AU 处为 4 倍贴图亮度，土星附近约 1.3 倍）。
- 模组在 `AFTER_SKY` 事件里关掉深度测试画的天穹（土卫六）在光影下会变成盖住整个画面的半透明层，浓霾和尘埃档位把这类绘制丢掉，天空交给 Photon。土星环的天空（含土星）由 SenDims 在 `DimensionSpecialEffects.renderSky` 里画，属于上面的模组天体，不受影响；旧版 SenDims 仍在 `AFTER_SKY` 里画，这时土星会被丢掉。

## 暮色光源与模组流体

方块编号 10097、10098、10099 分别留给豆浆、暮色萤火虫和暮色传送门。它们跳过自动法线，豆浆和萤火虫跳过实体方块遮光写入。传送门仅在光照传播时使用固定的紫光，保留水平表面和原有动画。普通水和下界传送门仍使用各自原有的材质。

常规 TAA 在裁剪历史颜色前只对中心像素做一次亮度映射，和周围八个像素处在同一颜色空间。方差开方前会去掉浮点误差导致的负值。

## 验证

- 离线：按 Iris 的方式展开 include、注入环境宏后，用 Mesa（llvmpipe，OpenGL 4.5 兼容模式）编译全部维度文件夹的着色器，并链接全部顶点/片元着色器对。除了原版本来就编译不过的 14 个程序（Distant Horizons、Colorwheel、Voxy 和需要关掉的程序），全部通过。
- 构建后逐文件对照原版的 world0、world-1、world1 三个入口目录。共享着色器中的 SDBF 自动法线仅对 sdbf_* 档位启用。
- 自动法线在 RTX 5080 上测试了 21 个档位、6 组设置和每组 16 对着色器，共 2,016 项编译和链接。主世界通过 Emberlens 实测开关切换、强度与分辨率调节、关闭资源包法线和视差时单独启用自动法线。
- 人物光照回归测试使用 Emberlens 和 YSM。在日间雪地固定时间，切换第三人称前后视角并转向，观察头发和衣领，再对照屋檐下与午夜的亮度。另在测试副本中将不透明玩家的天光置零，确认异常读数下仍能恢复可见细节。此模拟只验证校正逻辑，无法确定原场景的天光是否丢失。

## 许可

Photon 允许修改，也允许作为整合包的一部分再分发，需附带 `LICENSE-Photon.txt`。不允许在 CurseForge、Modrinth 等给作者分成的平台发布 Photon 或其修改版（除非取得作者书面许可）。
