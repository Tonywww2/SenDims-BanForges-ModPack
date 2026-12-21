#ifndef INCLUDE_SDBF_GENERATED_NORMALS
#define INCLUDE_SDBF_GENERATED_NORMALS

// SDBF implementation of the relief style in Complementary Reimagined r5.9.3.
// Use the original albedo before tint, AO, glint or damage.
flat in vec4 sdbf_face_bounds;

#ifdef NORMAL_MAPPING
bool sdbf_missing_normal(vec4 sample_n) {
    // Emberlens 1.8.13 fills missing sprites and standalone textures with this
    // RGBA8 value. Keep authored flat normals, AO and height when distinct.
    return all(lessThan(abs(sample_n * 255.0 - vec4(127, 127, 255, 255)), vec4(0.5)));
}
#endif

float sdbf_surface_height(vec4 albedo) {
    float level = length(albedo.rgb);
#if defined PROGRAM_GBUFFERS_WATER
    return 1.5 * albedo.a * level;
#elif defined PROGRAM_GBUFFERS_ENTITIES || defined PROGRAM_GBUFFERS_ENTITIES_TRANSLUCENT
    return 1.0 - abs(1.0 - level);
#else
    return level;
#endif
}

float sdbf_relief_tap(vec2 coord, mat2 grad, float center) {
    // Missing neighbours contribute zero slope. Never wrap to the next sprite.
    if (any(lessThanEqual(coord, sdbf_face_bounds.xy))
        || any(greaterThanEqual(coord, sdbf_face_bounds.zw))) return 0.0;

    vec4 neighbour = textureGrad(gtexture, coord, grad[0], grad[1]);
#ifndef PROGRAM_GBUFFERS_WATER
    if (neighbour.a < 0.1) return 0.0;
#endif
    float delta = center - sdbf_surface_height(neighbour);
#ifndef PROGRAM_GBUFFERS_WATER
    delta = sign(delta) * max(abs(delta) - 0.05, 0.0);
#endif
    return clamp(delta, -0.2, 0.2);
}

void sdbf_generate_normal(inout vec3 tangent_normal, vec4 albedo, vec2 coord, mat2 grad) {
#if defined PROGRAM_GBUFFERS_ENTITIES || defined PROGRAM_GBUFFERS_ENTITIES_TRANSLUCENT
    // Keep player skins (including YSM) on the existing player lighting path.
    if (entityId == SDBF_PLAYER_ID || material_mask == MATERIAL_LIGHTNING_BOLT) return;
#endif
    if (material_mask == MATERIAL_WATER || material_mask == MATERIAL_LAVA
        || material_mask == MATERIAL_END_PORTAL || material_mask == MATERIAL_NETHER_PORTAL) return;
    // Animated soy milk, firefly glow and the Twilight portal have no fixed height field.
    if (material_mask >= 97u && material_mask <= 99u) return;

    // Widen the sampling interval at a distance and reduce the amplitude.
    const float resolution = float(GENERATED_NORMAL_RES);
    vec2 spacing = (16.0 / resolution) / vec2(textureSize(gtexture, 0));
    vec2 stride_uv = max(spacing, abs(grad[0]) + abs(grad[1]));
    vec2 weight = spacing / stride_uv;
    if (max(weight.x, weight.y) < 0.02) return;

    float h = sdbf_surface_height(albedo);
    vec2 du = vec2(stride_uv.x, 0.0);
    vec2 dv = vec2(0.0, stride_uv.y);
    vec2 slope = vec2(
        sdbf_relief_tap(coord + du, grad, h) - sdbf_relief_tap(coord - du, grad, h),
        sdbf_relief_tap(coord + dv, grad, h) - sdbf_relief_tap(coord - dv, grad, h)
    );
#if defined PROGRAM_GBUFFERS_HAND || defined PROGRAM_GBUFFERS_HAND_WATER
    const float gain = 0.015;
#else
    const float gain = 0.025;
#endif
    slope *= weight * (gain * float(GENERATED_NORMAL_MULT) * sqrt(resolution / 128.0));
    tangent_normal = normalize(vec3(clamp(slope, -1.0, 1.0), 1.0));
}

#endif
