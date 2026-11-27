#if !defined INCLUDE_SDBF_TINT
#define INCLUDE_SDBF_TINT

/*
--------------------------------------------------------------------------------
  SDBF 维度档位：取群系颜色的小工具（千界·万锻 整合包对 Photon 的修改）

  sdbf_sky_color 是 shaders.properties 里定义的自定义 uniform：平滑过的原版天空色（sRGB）。
  雾色用不了自定义 uniform（Iris 的自定义 uniform 读不到 fogColor），直接用原版的
  fogColor uniform（原版本身已经按群系平滑过渡）。模组在 Forge 事件里改过的雾色也会反映在这里。
--------------------------------------------------------------------------------
*/

#include "/include/utility/color.glsl"

uniform vec3 sdbf_sky_color;

// d0_sky_map.vsh 自己已经声明了 fogColor，重复声明会编译失败
#if !(defined PROGRAM_DEFERRED0 && defined vsh)
uniform vec3 fogColor;
#endif

// 档位可以用固定颜色代替群系颜色（例如土卫六：现实里整颗星球都笼罩在同一层橙色霾里）
#ifdef SDBF_FIXED_SKY_COLOR
#define sdbf_sky_rgb SDBF_FIXED_SKY_COLOR
#else
#define sdbf_sky_rgb sdbf_sky_color
#endif
#ifdef SDBF_FIXED_FOG_COLOR
#define sdbf_fog_color SDBF_FIXED_FOG_COLOR
#else
#define sdbf_fog_color fogColor
#endif

// 原版颜色 -> 工作色彩空间里亮度为 1 的色相；saturation 为 0 时得到白色
vec3 sdbf_hue(vec3 srgb, float saturation) {
    vec3 c = srgb_eotf_inv(srgb) * rec709_to_working_color;
    c /= max(dot(c, luminance_weights_rec2020), eps);
    return mix(vec3(1.0), c, saturation);
}

// 同上，但按最大分量归一化，用作散射反照率（各分量不超过 1）
vec3 sdbf_albedo(vec3 srgb) {
    vec3 c = srgb_eotf_inv(srgb) * rec709_to_working_color;
    return c / max(max(c.r, max(c.g, c.b)), eps);
}

#if defined SDBF_SKY_SWAP_RB || defined SDBF_SKY_HUE_MIX
// 主世界基底的异星天空：在 Photon 的地球大气散射结果上换色相，亮度与日夜变化不动
vec3 sdbf_sky_tint(vec3 atmosphere) {
    float luminance = dot(atmosphere, luminance_weights_rec2020);
#if defined SDBF_SKY_SWAP_RB
    // 红蓝互换：白天的蓝天变成橙色，日落的橙红变成冷蓝
    vec3 swapped = atmosphere.bgr;
    swapped *= luminance / max(dot(swapped, luminance_weights_rec2020), eps);
    atmosphere = mix(vec3(luminance), swapped, SDBF_SKY_HUE_SAT);
#else
    vec3 hue = sdbf_hue(sdbf_sky_rgb, SDBF_SKY_HUE_SAT);
    atmosphere = mix(atmosphere, luminance * hue, SDBF_SKY_HUE_MIX);
#endif
    return atmosphere * SDBF_SKY_BRIGHTNESS;
}
#elif !defined sdbf_sky_tint
#define sdbf_sky_tint(atmosphere) atmosphere
#endif

#endif // INCLUDE_SDBF_TINT
