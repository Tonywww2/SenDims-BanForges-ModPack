# 千界·万锻 整合包对 Photon v1.4 的修改

这是 Photon Shaders v1.4（作者 SixthSurge）的修改版，只随千界·万锻整合包分发，许可见同目录的 `LICENSE`。

彩色光照适配了 Emberlens 的阴影更新间隔。`shadow.csh` 标记本帧是否重绘阴影，`begin.csh` 在相机矩阵更新后记录体素图原点。两个入口共用 `program/lpv/voxel_origin.csh`。光照扩散时按上一次实际重绘的原点读取方块，避免转动视角或跨格移动时光源错位。需要同时使用整合包的 Emberlens 阴影纹理保留补丁。

原版 Photon 只为主世界、下界、末地写了光影，其余维度一律按主世界渲染。本修改版新增 `shaders/dimension.properties`，把整合包里的各个维度（包括下界、末地和未列出的维度）分到 21 个 `sdbf_*` 档位文件夹（基于原版的 world0 / world-1 / world1），按每个维度的设定调整天空、光照和雾，并修正半透明实体在 Emberlens 上看不见、发光层抹掉半透明层、半透明实体后面的天空变灰、刀光等发光层在地平线以下消失、被水面盖住的问题。原版三个入口文件夹保留且与原版逐字相同，但不再分配维度。

渲染开销

- 没有 Distant Horizons 或 Voxy 时，13 套下界或末地基底的档位跳过云生成和云重建。主世界基底保留云与极光。环境反射关闭后，仅保留场景历史基础层供时间抗锯齿使用。
- 透明合成按需读取云。保留发光层的加权距离、玻璃和水面遮挡。动态模糊在所有采样都位于同一颜色像素和同一深度像素时直接返回原色。
- 光影根据材质设置自动选择缓冲格式。资源包高光、视差阴影、TAAU 和相关渲染扩展需要的完整格式仍保留，其余配置只分配两个法线通道。

自动生成法线

- 参考 [Complementary Reimagined](https://www.complementary.dev/shaders/) r5.9.3 的 Generated Normals 效果，在 `shaders/include/sdbf/generated_normals.glsl` 中为 Photon 独立实现。默认开启，强度 100，分辨率 128。在「材质」里调节，资源包法线开启时优先使用已有法线。
- 调整 `program/gbuffers_all_solid` 和 `program/gbuffers_all_translucent` 的顶点与片元程序，传递模型面边界并限制采样。`program/gbuffers_basic.fsh` 与 `program/d4_deferred_shading.fsh` 同步处理法线缓冲。`shaders/lang/` 增加中英文设置说明。

玩家模型的光照调整

- `shaders/entity.properties` 新增玩家标记 10104。不透明玩家的环境光遮蔽和弯曲法线影响减弱，转动视角时面部与衣物细节更稳定。
- `shaders/include/sdbf/player_lighting.glsl` 在主世界基底档位下，参考眼部天光校正第三人称自身附近偏低的读数。启用阴影时，日间按天光和云影给玩家背光面补少量漫反射。保留对地面的投影。

暮色光源与模组流体

- 豆浆、暮色萤火虫和暮色传送门跳过自动法线。豆浆和萤火虫不写入遮光体素，暮色传送门使用固定的紫色光源，表面动画保持原样。
- 常规 TAA 对中心像素和周围八个像素各执行一次亮度映射，并在开方前将方差限制为非负数。

其余修改

- 新增：`shaders/dimension.properties`、`shaders/sdbf_*/`、`shaders/include/sdbf/`
- 改动（改动处都包在 `SDBF_*` 宏里）：`settings.glsl`、`shaders.properties`、`include/sky/atmosphere.glsl`、`include/sky/sky.glsl`、`include/sky/stars.glsl`、`include/lighting/colors/light_color.glsl`、`include/lighting/colors/end_color.glsl`、`include/lighting/specular_lighting.glsl`、`include/weather/fog.glsl`、`include/fog/simple_fog.glsl`、`program/d4_deferred_shading.fsh`、`program/gbuffers_skytextured.fsh`、`program/gbuffers_skytextured.vsh`、`program/gbuffers_all_translucent.fsh`、`program/d1_clouds.fsh`、`program/d2_clouds_upscaling.fsh`、`program/d3_ao.fsh`、`program/c0_vl.fsh`、`program/c1_blend_layers.fsh`、`program/final.fsh`

档位与维度的对应表见 `shaders/dimension.properties`，各档位的参数见 `shaders/include/sdbf/profile.glsl`。
