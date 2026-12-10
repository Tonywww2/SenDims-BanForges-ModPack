# Photon 维度兼容版（photon_v1.4_sdbf.zip）

原版 Photon v1.4 只为主世界、下界、末地写了光影。它没有 `dimension.properties`，Iris 会把其余所有维度都按主世界（地球大气）渲染：太空里出现蓝天白云，没有天光的维度被当成洞穴压黑，模组画的天体全部丢失。

本目录在原版包上加了一层修改，按每个维度的设定分到 21 个档位，生成 `photon_v1.4_sdbf.zip`。Photon 的核心渲染（材质光照、阴影、环境光遮蔽、屏幕反射、水面、彩色光源、抗锯齿与超分、泛光、色调映射）完全不动，只替换天空、光照、雾这些环境参数。

## 文件

| 路径 | 说明 |
| --- | --- |
| `photon_v1.4_sdbf.zip` | 构建好的光影包，同一份也放在实例的 `shaderpacks/` 里 |
| `build_photon_sdbf.py` | 构建脚本，档位与维度的对应表也在这里 |
| `overlay/` | 覆盖到原版包上的文件（新增的 `include/sdbf/` 和改动过的原版文件） |
| `LICENSE-Photon.txt` | Photon 的许可协议原文 |

## 重新构建

```
python build_photon_sdbf.py <原版 photon_v1.4.zip> <输出 photon_v1.4_sdbf.zip>
```

只用 Python 标准库。原版包的 sha256 为 `da0929b38f5fd99befaaa8cd141cbf60e1fad05b92d916d0eeeee7c79f86c0fd`。

## 档位

| 档位文件夹 | 基底 | 维度 | 雾气 | 要点 |
| --- | --- | --- | --- | --- |
| `world0` / `world-1` / `world1`（原样） | — | 不再分配维度 | — | 与原版 Photon 逐字相同，留作对照 |
| `sdbf_stock_overworld` | world0 | 未列出的维度 | 原样 | 与原版相同，只加半透明实体的修正 |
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

## 验证

- 离线：按 Iris 的方式展开 include、注入环境宏后，用 Mesa（llvmpipe，OpenGL 4.5 兼容模式）编译全部维度文件夹的着色器，并链接全部顶点/片元着色器对。除了原版本来就编译不过的 14 个程序（Distant Horizons、Colorwheel、Voxy 和需要关掉的程序），全部通过。
- 原版三个文件夹 411 个程序经 C 预处理器展开后，与原版 Photon 逐字相同。
- 实机：见当次更新说明。

## 许可

Photon 允许修改，也允许作为整合包的一部分再分发，需附带 `LICENSE-Photon.txt`。不允许在 CurseForge、Modrinth 等给作者分成的平台发布 Photon 或其修改版（除非取得作者书面许可）。
