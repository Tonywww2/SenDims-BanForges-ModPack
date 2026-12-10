# 千界·万锻 整合包对 Photon v1.4 的修改

这是 Photon Shaders v1.4（作者 SixthSurge）的修改版，只随千界·万锻整合包分发，许可见同目录的 `LICENSE`。

原版 Photon 只为主世界、下界、末地写了光影，其余维度一律按主世界渲染。本修改版新增 `shaders/dimension.properties`，把整合包里的各个维度（包括下界、末地和未列出的维度）分到 21 个 `sdbf_*` 档位文件夹（基于原版的 world0 / world-1 / world1），按每个维度的设定调整天空、光照和雾，并修正半透明实体在 Emberlens 上看不见、发光层抹掉半透明层、半透明实体后面的天空变灰、刀光等发光层在地平线以下消失、被水面盖住的问题。Photon 的核心渲染不变；原版三个文件夹保留且与原版逐字相同，但不再分配维度。

修改内容：

- 新增：`shaders/dimension.properties`、`shaders/sdbf_*/`、`shaders/include/sdbf/`
- 改动（改动处都包在 `SDBF_*` 宏里）：`settings.glsl`、`shaders.properties`、`include/sky/atmosphere.glsl`、`include/sky/sky.glsl`、`include/sky/stars.glsl`、`include/lighting/colors/light_color.glsl`、`include/lighting/colors/end_color.glsl`、`include/lighting/specular_lighting.glsl`、`include/weather/fog.glsl`、`include/fog/simple_fog.glsl`、`program/d4_deferred_shading.fsh`、`program/gbuffers_skytextured.fsh`、`program/gbuffers_skytextured.vsh`、`program/gbuffers_all_translucent.fsh`、`program/d1_clouds.fsh`、`program/d2_clouds_upscaling.fsh`、`program/d3_ao.fsh`、`program/c0_vl.fsh`、`program/c1_blend_layers.fsh`、`program/final.fsh`

档位与维度的对应表见 `shaders/dimension.properties`，各档位的参数见 `shaders/include/sdbf/profile.glsl`。
