#if defined SDBF_ENTITY_PASS && defined DIMENSION_OVERWORLD && defined IS_IRIS
uniform bool firstPersonCamera;
uniform ivec2 eyeBrightness;

float sdbf_player_skylight(float sky, vec3 playerPos) {
    float eye = clamp(float(min(eyeBrightnessSmooth.y, eyeBrightness.y)) / 240.0, 0.0, 1.0);
    if (firstPersonCamera || sky >= eye - 0.15) return sky;
    vec3 delta = playerPos + relativeEyePosition;
    delta.y -= clamp(delta.y, -1.65, 0.15);
    float nearSelf = 1.0 - smoothstep(0.36, 1.0, dot(delta, delta));
    return mix(sky, eye, nearSelf * smoothstep(0.15, 0.45, eye - sky));
}
#endif
