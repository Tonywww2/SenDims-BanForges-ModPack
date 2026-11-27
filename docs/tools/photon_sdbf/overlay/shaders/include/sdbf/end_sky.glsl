#if !defined INCLUDE_SDBF_END_SKY
#define INCLUDE_SDBF_END_SKY

/*
--------------------------------------------------------------------------------
  SDBF 末地基底档位的天空（千界·万锻 整合包对 Photon 的修改）

  由 include/sky/sky.glsl 的末地分支引入，替代末地的紫色天空和橙色太阳：
  - 太空 / 尘埃（SDBF_SPACE）：黑天、全天球星空、银河、白色小太阳；
  - 林冠 / 暗夜（SDBF_TINTED_SKY）：用带群系色相的环境光画天空渐变。
  模组在天空阶段画的天体由 gbuffers_skytextured 写进 colortex0，这里叠加上去，
  被天体挡住的地方不画星星。
--------------------------------------------------------------------------------
*/

#if defined SDBF_GALAXY && defined PROGRAM_DEFERRED4
vec3 sdbf_draw_galaxy(vec3 ray_dir) {
    const vec3 galaxy_tint = vec3(0.75, 0.66, 1.0) * GALAXY_INTENSITY * 0.6;

    float lon = atan(ray_dir.x, ray_dir.z);
    float lat = fast_acos(-ray_dir.y);

    vec3 galaxy
        = texture(galaxy_sampler, vec2(lon * rcp(tau) + 0.5, lat * rcp(pi))).rgb;
    galaxy = srgb_eotf_inv(galaxy) * rec709_to_working_color * galaxy_tint;

    float galaxy_luminance = dot(galaxy, luminance_weights_rec709);
    return max0(mix(vec3(galaxy_luminance), galaxy, 2.0));
}
#endif

#if defined SDBF_SPACE && defined PROGRAM_DEFERRED4
// 真空里没有大气散射：只有日面和一圈很窄的日冕
vec3 sdbf_draw_space_sun(vec3 ray_dir) {
    float nu = dot(ray_dir, sun_dir);
    float r = fast_acos(nu);

    // 临边昏暗 I = mu^alpha（mu 为日面上的视线余弦，红光的 alpha 小，所以边缘略偏红）。
    // center_to_edge 按日面半径归一化：不归一化时整个日面都会被压暗并染成橙色，
    // 泛光出来是一圈暖黄的光晕
    const vec3 alpha = vec3(0.429, 0.522, 0.614);
    float center_to_edge = max0(1.0 - r / sun_angular_radius);
    vec3 limb_darkening
        = pow(vec3(1.0 - sqr(1.0 - center_to_edge)), 0.5 * alpha);
    float disk = step(r, sun_angular_radius);

    float corona = exp2(-60.0 * max0(r - sun_angular_radius));

    const vec3 sun_radiance = SDBF_END_LIGHT_TINT * SDBF_END_LIGHT_I;
    return sun_radiance
        * (0.5 * rcp(sun_solid_angle) * disk * limb_darkening + 0.3 * corona);
}
#endif

vec3 draw_sky(vec3 ray_dir) {
    vec3 sky = vec3(0.0);

#if defined SDBF_TINTED_SKY
    // 林冠 / 暗夜：环境光已经带了群系色相，地平线亮、天顶暗
    float up_gradient
        = linear_step(0.0, 0.5, ray_dir.y) + linear_step(0.1, 0.8, -ray_dir.y);
    sky = ambient_color * mix(SDBF_SKY_HORIZON, SDBF_SKY_ZENITH, up_gradient);
#endif

#if defined SDBF_SKY_GLOW
    // 尘埃带：地平线附近一层很淡的尘埃光
    sky += ambient_color * SDBF_SKY_GLOW * exp2(-8.0 * abs(ray_dir.y));
#endif

#if defined PROGRAM_DEFERRED4
#if defined SDBF_SKY_OBJECTS
    vec3 sky_objects = texelFetch(colortex0, ivec2(gl_FragCoord.xy), 0).rgb;
#else
    const vec3 sky_objects = vec3(0.0);
#endif
    float stars_visibility
        = clamp01(1.0 - dot(sky_objects, vec3(0.33) * 256.0));

#if defined SDBF_GALAXY
    sky += sdbf_draw_galaxy(ray_dir) * stars_visibility;
#endif

#if defined SDBF_STARS_I
    vec3 stars = draw_stars(ray_dir, 0.0).xzy * SDBF_STARS_I;
#if !defined SDBF_SPACE
    // 有地面的维度：星星只在地平线以上
    stars *= linear_step(-0.2, 0.0, ray_dir.y);
#endif
    sky += stars * stars_visibility;
#endif

#if defined SDBF_SPACE
    sky += sdbf_draw_space_sun(ray_dir);
#endif

    sky += sky_objects;
#endif

    return sky;
}

#endif // INCLUDE_SDBF_END_SKY
