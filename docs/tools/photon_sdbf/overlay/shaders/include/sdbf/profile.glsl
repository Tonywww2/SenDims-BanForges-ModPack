#if !defined INCLUDE_SDBF_PROFILE
#define INCLUDE_SDBF_PROFILE

/*
--------------------------------------------------------------------------------
  SDBF 维度档位（千界·万锻 整合包对 Photon 的修改）

  每个 sdbf_* 维度文件夹的入口文件定义一个 SDBF_<档位> 宏，这里把档位翻译成：
  - 对 Photon 自身选项的强制覆盖（例如金星关掉阴影、太空关掉体积雾）；
  - SDBF_* 参数，供 include/sdbf/ 下的少量钩子使用。
  全部在编译期决定，运行时没有额外分支。原版 world0 / world-1 / world1 不定义任何
  SDBF 宏，编译结果与原版 Photon 一致。

  本文件由 settings.glsl 末尾引入，此时 global.glsl 里的工具函数还没定义，
  所以这里只能写宏。
--------------------------------------------------------------------------------
*/

// -------------------------------------
//   基底分组
// -------------------------------------

#if defined SDBF_PLAIN || defined SDBF_TERRA || defined SDBF_TWILIGHT || defined SDBF_MARS || defined SDBF_VENUS || defined SDBF_HAZE
#define SDBF_OW
#endif

#if defined SDBF_VACUUM || defined SDBF_DUST || defined SDBF_GROVE || defined SDBF_DARK
#define SDBF_END
#endif

// 所有 sdbf_* 文件夹（SDBF_STOCK：保留原版环境参数，应用通用实体渲染修正，供下界、末地和未列出的维度使用）
#if defined SDBF_OW || defined SDBF_END || defined SDBF_CAVE || defined SDBF_HIVE || defined SDBF_STOCK
#define SDBF_FOLDER
#define SDBF_PLAYER_ID 10104
#define SDBF_PLAYER_CANDIDATE_MASK 105u
#endif

// 自动生成与资源包 NORMAL_MAPPING 独立。所有不透明程序须保持相同的法线缓冲布局。
#ifdef GENERATED_NORMALS
#ifdef SDBF_FOLDER
#define SDBF_GENERATED_NORMALS
#endif
#endif

#if defined SDBF_GENERATED_NORMALS && !defined COLORWHEEL
#if defined PROGRAM_GBUFFERS_TERRAIN || defined PROGRAM_GBUFFERS_WATER \
    || defined PROGRAM_GBUFFERS_BLOCK || defined PROGRAM_GBUFFERS_BLOCK_TRANSLUCENT
#define SDBF_GENERATE_HERE
#endif
#ifdef GENERATED_NORMAL_ENTITIES
#if defined PROGRAM_GBUFFERS_ENTITIES || defined PROGRAM_GBUFFERS_ENTITIES_TRANSLUCENT \
    || defined PROGRAM_GBUFFERS_HAND || defined PROGRAM_GBUFFERS_HAND_WATER
#define SDBF_GENERATE_HERE
#endif
#endif
#endif

// 半透明实体：Photon 在 MC 1.21.11 及以下按老版 Iris 处理，关掉 gbuffers_entities_translucent，
// 让半透明实体退回不透明的 gbuffers_entities，发光层（spidereyes）也走不透明程序。整合包用的
// Emberlens 是 Iris 1.8 的 1.20.1 移植版，这样画出来的半透明实体和发光层全都看不见（实测：史莱姆外壳、
// 悦灵、甲烷浮游体、甲烷微浮群、蜘蛛和末影人的眼睛）。改成 Photon 在新版 MC 上的做法：打开半透明实体
// 程序（shaders.properties 的程序开关），发光层也走半透明程序。方块破坏裂纹仍按 1.20.1 的方式画
#if defined SDBF_FOLDER && !defined PROGRAM_GBUFFERS_DAMAGEDBLOCK && !defined USE_SEPARATE_ENTITY_DRAWS
#define USE_SEPARATE_ENTITY_DRAWS
#endif

// 雾气等级：0 = 低，只在视距边界附近看得到（默认）；1 = 中；2 = 高，用于设定上
// 能见度就低的维度。由维度文件夹的入口文件定义，同一档位的不同维度可以取不同等级
#ifndef SDBF_FOG_LEVEL
#define SDBF_FOG_LEVEL 0
#endif

// 日距 SDBF_SUN_AU（天文单位，真实天体的维度由入口文件定义；不定义按 1，即地球、月球）：
// - 太阳视半径与日距成反比（以 Photon 的 SUN_ANGULAR_RADIUS 为 1 AU 处的大小）；
// - 阳光辐照度与日距平方成反比，但人眼会适应亮度，画面亮度只按辐照度的四次方根变化，
//   即日距^-0.5：水星 1.6 倍，小行星带 0.61 倍，土星 0.32 倍
#ifdef SDBF_SUN_AU
#define SDBF_SUN_SIZE (1.0 / SDBF_SUN_AU)
#define SDBF_SUN_FALLOFF inversesqrt(SDBF_SUN_AU)
#else
#define SDBF_SUN_FALLOFF 1.0
#endif

// 无大气天体的阳光强度：Photon 主世界的阳光是 7.0 * SUN_I 再乘大气透射率，
// 真空里没有大气衰减，所以 1 AU 处略亮于地球正午的直射光
#define SDBF_SPACE_SUNLIGHT (7.0 * SUN_I * SDBF_SUN_FALLOFF)

// 太空里模组画的行星、卫星被同一个太阳照亮，亮度跟着阳光按日距变化
// （例如土星环上看到的土星，和环里被照亮的冰块差不多亮）
#define SDBF_SPACE_SKY_OBJECT_BRIGHTNESS (4.0 * SDBF_SUN_FALLOFF)

// -------------------------------------
//   主世界基底的档位（world0）
// -------------------------------------

// 主世界类（主世界、the_overworld、豆腐世界、核废土）：Photon 原样，只把空气雾调低
#ifdef SDBF_PLAIN
#define SDBF_AIR_FOG_MUL 0.3
#endif

// 类地异星：Photon 大气不变，地平线雾往群系雾色靠，保留模组天体；空气雾调低
#ifdef SDBF_TERRA
#define SDBF_SKY_OBJECTS
#define SDBF_FOG_HUE_MIX 0.5
#define SDBF_AIR_FOG_MUL 0.35
#endif

// 暮色森林：固定 13000 的永久黄昏。提亮月光与月光天空，天空往群系天空色偏
#ifdef SDBF_TWILIGHT
#define SDBF_NO_CLOUDS
#undef RAINBOWS
#define SDBF_SKY_HUE_MIX 0.45
#define SDBF_SKY_HUE_SAT 0.8
#define SDBF_MOON_BOOST 3.0
#define SDBF_AIR_FOG_MUL 0.35
#endif

// 火星（日距 1.52 AU）：散射颜色红蓝互换（白天奶油橙、日落冷蓝），浓尘埃雾（设定上能见度低）。
// 阳光是地球的 43%，按日距^-0.5 取 0.8 倍，直射光被尘埃略微染黄；太阳只有地球上看到的
// 三分之二大。火卫一、火卫二由 Ad Astra 自己画，Photon 不画月面；火卫一很小，夜里只有微光
#ifdef SDBF_MARS
#define SDBF_NO_CLOUDS
#define SDBF_NO_VL
#define SDBF_NO_AURORA
#undef RAINBOWS
#undef RAIN_PUDDLES
#undef DESERT_SANDSTORM
#define SDBF_SKY_OBJECTS
#define SDBF_SKY_SWAP_RB
#define SDBF_SKY_HUE_SAT 0.6
#define SDBF_SKY_BRIGHTNESS 0.9
#define SDBF_NO_MOON_DISK
#define SDBF_SUNLIGHT_TINT vec3(1.00, 0.90, 0.78)
#define SDBF_SUNLIGHT_I 0.8
#define SDBF_MOONLIGHT_I 0.3
#define SDBF_DUST_FOG 0.007
#define SDBF_DUST_FOG_ALBEDO 0.85
#define SDBF_RAYLEIGH_FOG_MUL 0.3
#undef AIR_FOG_MIE_FALLOFF_START
#define AIR_FOG_MIE_FALLOFF_START 20.0
#undef AIR_FOG_MIE_FALLOFF_HALF_LIFE
#define AIR_FOG_MIE_FALLOFF_HALF_LIFE 60.0
#endif

// 金星：厚云层下的橙黄色阴天。92 个大气压的二氧化碳把蓝光散射殆尽，地面只收到云层漫射下来的
// 几个百分点的阳光（亮度约为地球阴天），看不到日面，也没有直射光，所以连阴影计算一起关掉
#ifdef SDBF_VENUS
#define SDBF_NO_CLOUDS
#define SDBF_NO_VL
#define SDBF_NO_AURORA
#undef SHADOW
#undef SHADOW_SSRT
#undef STARS
#undef RAINBOWS
#undef DESERT_SANDSTORM
#define SDBF_SKY_HUE_MIX 0.9
#define SDBF_SKY_HUE_SAT 0.85
#define SDBF_SKY_BRIGHTNESS 0.75
#define SDBF_SUN_DISK 0.0
#define SDBF_NO_MOON_DISK
#define SDBF_SUNLIGHT_TINT vec3(1.00, 0.85, 0.60)
#define SDBF_SUNLIGHT_I 0.3
#define SDBF_DUST_FOG 0.016
#define SDBF_DUST_FOG_ALBEDO 0.9
#define SDBF_RAYLEIGH_FOG_MUL 0.2
#undef AIR_FOG_MIE_FALLOFF_START
#define AIR_FOG_MIE_FALLOFF_START 20.0
#undef AIR_FOG_MIE_FALLOFF_HALF_LIFE
#define AIR_FOG_MIE_FALLOFF_HALF_LIFE 80.0
#endif

// 浓霾异星（土卫六、Tollan）：天空和霾的颜色跟着每个群系的天空色、雾色走，光照昏暗偏暖
#ifdef SDBF_HAZE
#define SDBF_NO_CLOUDS
#define SDBF_NO_VL
#define SDBF_NO_AURORA
#undef STARS
#undef RAINBOWS
#undef DESERT_SANDSTORM
#define SDBF_SKY_OBJECTS
#define SDBF_DROP_SKY_DOMES
#define SDBF_SKY_HUE_MIX 0.85
#define SDBF_SKY_HUE_SAT 0.75
#define SDBF_NO_MOON_DISK
#define SDBF_SUNLIGHT_TINT vec3(1.00, 0.80, 0.60)
#ifdef SDBF_TITAN
// 土卫六（日距 9.5 AU）：大气顶的阳光只有地球的 1%，又被橙色霾吸收、散射掉大半，地面只剩
// 约千分之一，看不到日面，也没有清晰的影子（关掉阴影计算）。按辐照度的四次方根，整体亮度
// 约为地球白天的五分之一。整颗星球笼罩在同一层橙色的有机物霾里，所以天空和霾不跟群系的
// 蓝灰色走，固定为惠更斯号拍到的橙色
#undef SHADOW
#undef SHADOW_SSRT
#define SDBF_SUN_DISK 0.0
#define SDBF_FIXED_SKY_COLOR vec3(0.78, 0.52, 0.26)
#define SDBF_FIXED_FOG_COLOR vec3(0.80, 0.55, 0.30)
#define SDBF_SKY_BRIGHTNESS 0.4
#define SDBF_SUNLIGHT_I 0.25
#else
#define SDBF_SKY_BRIGHTNESS 0.6
#define SDBF_SUNLIGHT_I 0.45
#endif
// 土卫六设定上是浓霾（雾气等级 2），Tollan 只是颜色特别（等级 0）
#if SDBF_FOG_LEVEL >= 2
#define SDBF_DUST_FOG 0.006
#else
#define SDBF_DUST_FOG 0.0015
#endif
#define SDBF_DUST_FOG_ALBEDO 0.85
#define SDBF_RAYLEIGH_FOG_MUL 0.3
#undef AIR_FOG_MIE_FALLOFF_START
#define AIR_FOG_MIE_FALLOFF_START 20.0
#undef AIR_FOG_MIE_FALLOFF_HALF_LIFE
#define AIR_FOG_MIE_FALLOFF_HALF_LIFE 50.0
#endif

// -------------------------------------
//   末地基底的档位（world1）
// -------------------------------------

// 真空（月球、水星、各轨道、Destiny）：黑天、星空、银河，光照随太阳高度变化。
// 太阳的大小与亮度按日距（水星 0.387 AU，小行星带轨道 2.7 AU，土星轨道 9.5 AU）。
// 阳光是唯一的光源，人眼以它为白点，所以取中性白：Photon 的 sunlight_color 是相对 D65
// 略偏暖的太阳光谱，在地球上被蓝色天光抵消，真空里没有天光可以抵消，照原样用会整片发黄。
// 背光面只有周围地面反射的中性弱光；夜里只剩地照与星光，偏冷
#ifdef SDBF_VACUUM
#define SDBF_SPACE
#define SDBF_SPACE_DAYNIGHT
#define SDBF_SKY_OBJECTS
#define SDBF_GALAXY
#define SDBF_STARS_I 1.0
#define SDBF_STAR_COVERAGE 0.03
#define SDBF_END_LIGHT_I SDBF_SPACE_SUNLIGHT
#define SDBF_END_AMBIENT_I 0.10
#define SDBF_NIGHT_TINT vec3(0.80, 0.88, 1.00)
#define SDBF_SKY_OBJECT_BRIGHTNESS SDBF_SPACE_SKY_OBJECT_BRIGHTNESS
// Ad Astra 自己画的太阳贴图和它的黄色、橙色光晕在真空里不存在：
// - 太阳 10 度内的模组天体全部丢掉，15 度内渐隐；
// - 带颜色的背光（光晕）在 25 度内丢掉、35 度内渐隐，行星本体不受影响。
// 入口文件可以给更大的范围（例如水星的太阳贴图和光晕都很大）
#ifndef SDBF_SKY_OBJECT_EXCLUDE
#define SDBF_SKY_OBJECT_EXCLUDE 0.985
#endif
#ifndef SDBF_SKY_OBJECT_FADE
#define SDBF_SKY_OBJECT_FADE 0.966
#endif
#ifndef SDBF_SKY_GLOW_EXCLUDE
#define SDBF_SKY_GLOW_EXCLUDE 0.906
#endif
#ifndef SDBF_SKY_GLOW_FADE
#define SDBF_SKY_GLOW_FADE 0.819
#endif
#endif

// 尘埃太空（小行星带 2.7 AU、土星环 9.5 AU）：固定时间，恒定的中性白阳光，太阳大小与亮度
// 按日距；薄尘雾和环境光取群系雾色
#ifdef SDBF_DUST
#define SDBF_SPACE
#define SDBF_SKY_OBJECTS
#define SDBF_GALAXY
#define SDBF_STARS_I 1.0
#define SDBF_STAR_COVERAGE 0.03
#define SDBF_END_LIGHT_I SDBF_SPACE_SUNLIGHT
#define SDBF_SKY_OBJECT_BRIGHTNESS SDBF_SPACE_SKY_OBJECT_BRIGHTNESS
#define SDBF_END_AMBIENT_FROM_FOG 0.6
#define SDBF_END_AMBIENT_I 0.20
#define SDBF_SKY_GLOW 0.15
#define SDBF_DROP_SKY_DOMES
// 土星环设定上满是环带尘埃（雾气等级 2），小行星带只留很淡的尘雾（等级 0）
#if SDBF_FOG_LEVEL >= 2
#define SDBF_SIMPLE_FOG 0.005
#else
#define SDBF_SIMPLE_FOG 0.0008
#endif
#endif

// 林冠（深境二层）：光从头顶来，光和环境光都带群系绿色
#ifdef SDBF_GROVE
#define SDBF_TINTED_SKY
#define SDBF_STARS_I 0.3
#define SDBF_END_LIGHT_FROM_FOG 0.35
#define SDBF_END_LIGHT_I 1.4
#define SDBF_END_AMBIENT_FROM_FOG 0.6
#define SDBF_END_AMBIENT_I 0.70
#define SDBF_SKY_HORIZON 0.45
#define SDBF_SKY_ZENITH 0.15
#define SDBF_SIMPLE_FOG 0.0012
#endif

// 暗夜（午夜、Cavum Tenebrae）：没有日光，只有群系色的环境光和雾
#ifdef SDBF_DARK
#undef SHADOW
#undef SHADOW_SSRT
#define SDBF_TINTED_SKY
#define SDBF_SKY_OBJECTS
#define SDBF_STARS_I 0.6
#define SDBF_END_LIGHT_I 0.0
#define SDBF_END_AMBIENT_FROM_FOG 0.9
#define SDBF_END_AMBIENT_I 0.18
#define SDBF_SKY_HORIZON 0.40
#define SDBF_SKY_ZENITH 0.12
// 午夜设定上是中等强度的雾（雾气等级 1），Cavum Tenebrae 用低等级
#if SDBF_FOG_LEVEL >= 1
#define SDBF_SIMPLE_FOG 0.005
#else
#define SDBF_SIMPLE_FOG 0.0015
#endif
#endif

// 末地基底的档位都不用末地体积雾：它的高度按末地主岛写死在 y=64 附近，
// 换到别的维度会错位，改用 SDBF_SIMPLE_FOG 的简单雾
#ifdef SDBF_END
#define SDBF_NO_VL
#endif

// -------------------------------------
//   下界基底的档位（world-1）
// -------------------------------------

// 洞穴（深境一层、地底花园、迷雾、空间存储）：用群系雾色作环境光，比下界稍亮（黑色雾的
// 群系会退成灰色，太暗就看不清），雾比下界薄很多
#ifdef SDBF_CAVE
#undef NETHER_I
#define NETHER_I 1.20
#undef NETHER_S
#define NETHER_S 0.60
#undef NETHER_FOG_INTENSITY
#define NETHER_FOG_INTENSITY 0.15
#endif

// 蜂巢：蜂蜜色，比下界亮，雾很淡
#ifdef SDBF_HIVE
#undef NETHER_I
#define NETHER_I 1.60
#undef NETHER_S
#define NETHER_S 0.85
#undef NETHER_FOG_INTENSITY
#define NETHER_FOG_INTENSITY 0.08
#endif

// -------------------------------------
//   通用开关
// -------------------------------------

#ifdef SDBF_NO_CLOUDS
#undef CLOUDS_CUMULUS
#undef CLOUDS_ALTOCUMULUS
#undef CLOUDS_CUMULUS_CONGESTUS
#undef CLOUDS_CIRRUS
#undef CLOUDS_NOCTILUCENT
#undef CLOUDS_CUMULUS_PRECOMPUTE_LOCAL_COVERAGE
#undef BLOCKY_CLOUDS
#undef CLOUD_SHADOWS
#undef CREPUSCULAR_RAYS
#endif

#ifdef SDBF_NO_VL
#undef VL
#endif

#ifdef SDBF_NO_AURORA
#undef AURORA_NORMAL
#define AURORA_NORMAL AURORA_NEVER
#undef AURORA_SNOW
#define AURORA_SNOW AURORA_NEVER
#endif

// -------------------------------------
//   参数默认值
// -------------------------------------

#ifndef SDBF_SKY_HUE_SAT
#define SDBF_SKY_HUE_SAT 1.0
#endif

#ifndef SDBF_SKY_BRIGHTNESS
#define SDBF_SKY_BRIGHTNESS 1.0
#endif

#ifndef SDBF_SUN_DISK
#define SDBF_SUN_DISK 1.0
#endif

#ifndef SDBF_MOONLIGHT_I
#define SDBF_MOONLIGHT_I 1.0
#endif

#ifndef SDBF_SKY_OBJECT_BRIGHTNESS
#define SDBF_SKY_OBJECT_BRIGHTNESS 4.0
#endif

// 天空阶段的模组贴图与 Photon 自己的太阳（以及主世界基底下的月亮）重合时让位，
// 避免出现两个太阳。数值是夹角余弦，0.990 约为 8 度
#ifndef SDBF_SKY_OBJECT_EXCLUDE
#define SDBF_SKY_OBJECT_EXCLUDE 0.990
#endif

#ifndef SDBF_END_LIGHT_TINT
#define SDBF_END_LIGHT_TINT vec3(1.0)
#endif

#ifndef SDBF_END_LIGHT_FROM_FOG
#define SDBF_END_LIGHT_FROM_FOG 0.0
#endif

#ifndef SDBF_END_AMBIENT_TINT
#define SDBF_END_AMBIENT_TINT vec3(1.0)
#endif

#ifndef SDBF_END_AMBIENT_FROM_FOG
#define SDBF_END_AMBIENT_FROM_FOG 0.0
#endif

#ifndef SDBF_NIGHT_LIGHT
#define SDBF_NIGHT_LIGHT 0.01
#endif

#ifndef SDBF_NIGHT_AMBIENT
#define SDBF_NIGHT_AMBIENT 0.5
#endif

#ifndef SDBF_NIGHT_TINT
#define SDBF_NIGHT_TINT vec3(1.0)
#endif

#ifndef SDBF_SKY_HORIZON
#define SDBF_SKY_HORIZON 0.0
#endif

#ifndef SDBF_SKY_ZENITH
#define SDBF_SKY_ZENITH 0.0
#endif

#endif // INCLUDE_SDBF_PROFILE
