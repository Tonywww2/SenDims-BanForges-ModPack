#if !defined INCLUDE_SDBF_PLAYER_LIGHTING
#define INCLUDE_SDBF_PLAYER_LIGHTING

// entity.properties 中玩家的 10104 在 gbuffer 里存成 104。
// 仅用作光照标记，解析材质时仍走 Photon 的普通实体分支。
const uint sdbf_player_mask = uint(SDBF_PLAYER_ID - 10000);

#if defined WORLD_OVERWORLD && defined IS_IRIS
#ifndef INCLUDE_LIGHTING_HANDHELD_LIGHTING
uniform vec3 relativeEyePosition;
#endif
uniform bool firstPersonCamera;
uniform ivec2 eyeBrightness;

// Emberlens 的 relativeEyePosition 是相机坐标减去视点实体的眼睛坐标。
// 只校正第三人称自身附近、明显低于眼部采样的天光。进入遮蔽处以即时读数为准。
float sdbf_player_skylight(float sky, vec3 scene_pos) {
    float eye = min(eye_skylight, clamp01(float(eyeBrightness.y) / 240.0));
    if (firstPersonCamera || sky >= eye - 0.15) return sky;

    vec3 offset = scene_pos + relativeEyePosition;
    offset.y -= clamp(offset.y, -1.65, 0.15);
    float nearby = 1.0 - smoothstep(0.36, 1.0, dot(offset, offset));
    return mix(sky, eye, nearby * smoothstep(0.15, 0.45, eye - sky));
}
#endif

#if defined WORLD_OVERWORLD && defined SHADOW
// 用露天环境里的漫反射补足背光面。受光越正，补光越少。
// 沿用场景光色和云影，低天光或日落后不补光。
vec3 sdbf_player_bounce(Material material, float skylight, float NoL,
                        vec3 visibility, float cloud, float ao) {
    float sun = smoothstep(0.03, 0.45, sun_dir.y);
    float exposure = pow4(skylight) * sun * cloud * BOUNCED_LIGHT_I;
    vec3 shade = 1.0 - clamp01(visibility) * smoothstep(0.0, 0.65, NoL);
    return 0.105 * rcp_pi * exposure * ao * shade * light_color * material.albedo
        * mix(1.0, metal_diffuse_amount, float(material.is_metal));
}
#endif

#endif
