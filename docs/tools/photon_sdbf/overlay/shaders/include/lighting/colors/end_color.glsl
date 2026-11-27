#if !defined INCLUDE_LIGHTING_COLORS_END_COLOR
#define INCLUDE_LIGHTING_COLORS_END_COLOR

#include "/include/utility/color.glsl"

#if defined SDBF_END
// SDBF：末地基底档位的光照（太空、尘埃、林冠、暗夜），参数见 include/sdbf/profile.glsl
#include "/include/sdbf/tint.glsl"

vec3 get_light_color() {
    vec3 tint = mix(
        SDBF_END_LIGHT_TINT,
        sdbf_hue(sdbf_fog_color, 1.0),
        SDBF_END_LIGHT_FROM_FOG
    );
    vec3 light = tint * SDBF_END_LIGHT_I;

#ifdef SDBF_SPACE_DAYNIGHT
    // 白天的光源是太阳；夜里 Photon 把光源换到月亮方向，真空里只剩很弱的地照、星光，偏冷
    light *= mix(vec3(1.0), SDBF_NIGHT_LIGHT * SDBF_NIGHT_TINT, step(0.5, sunAngle));
    // 日出日落时随光源高度淡入淡出
    light *= clamp01(rcp(0.03) * light_dir.y);
#endif

    return light;
}

vec3 get_ambient_color() {
    vec3 tint = mix(
        SDBF_END_AMBIENT_TINT,
        sdbf_hue(sdbf_fog_color, 0.8),
        SDBF_END_AMBIENT_FROM_FOG
    );
    float intensity = SDBF_END_AMBIENT_I;

#ifdef SDBF_SPACE_DAYNIGHT
    float day = smoothstep(-0.1, 0.1, sun_dir.y);
    intensity *= mix(SDBF_NIGHT_AMBIENT, 1.0, day);
    tint *= mix(SDBF_NIGHT_TINT, vec3(1.0), day);
#endif

    return tint * intensity;
}
#else
vec3 get_light_color() {
    return from_srgb(vec3(END_LIGHT_R, END_LIGHT_G, END_LIGHT_B)) * END_LIGHT_I;
}

vec3 get_ambient_color() {
    return from_srgb(vec3(END_AMBIENT_R, END_AMBIENT_G, END_AMBIENT_B))
        * END_AMBIENT_I;
}
#endif

#endif
