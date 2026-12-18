// Runs with init_colors at vertex frequency. All four varyings are linear RGB.
vec3 sdbf_fog_hue() {
    vec3 c = to_linear(max(fogColor, vec3(0.0)));
    return (c + 0.015) / (max(max(c.r, c.g), c.b) + 0.015);
}

void sdbf_colors() {
#if defined SDBF_TERRA
    SKY_GROUND = mix_preserve_c1lum(SKY_GROUND, sdbf_fog_hue(), 0.50);
#elif defined SDBF_TWILIGHT
    SKY_TOP = mix_preserve_c1lum(SKY_TOP, to_linear(skyColor) + 0.001, 0.45);
    float boost = 1.0 + 2.0 * nightStrength;
    SKY_TOP *= boost;
    SKY_GROUND *= boost;
    SUN_DIRECT *= boost;
    SUN_AMBIENT *= sqrt(boost);
#elif defined SDBF_MARS
    // Blue sunsets, dusty orange daylight and weak moonlight.
    SKY_TOP = apply_saturation(SKY_TOP.bgr, 0.6) * 0.9;
    SKY_GROUND = apply_saturation(SKY_GROUND.bgr, 0.6) * 0.9;
    SUN_DIRECT *= vec3(1.0, 0.90, 0.78) * mix(0.80, 0.30, nightStrength);
    SUN_AMBIENT *= vec3(1.0, 0.84, 0.70);
#elif defined SDBF_DIFFUSE
    float daylight = 1.0 - 0.86 * nightStrength;
    #ifdef SDBF_TITAN
        SKY_TOP = to_linear(vec3(0.78, 0.52, 0.26)) * (0.4 * daylight);
        SKY_GROUND = to_linear(vec3(0.80, 0.55, 0.30)) * (0.4 * daylight);
    #else
        vec3 gold = mix(vec3(1.0, 0.62, 0.21), sdbf_fog_hue(), 0.28);
        SKY_TOP = gold * (0.38 * daylight);
        SKY_GROUND = gold * (0.57 * daylight);
    #endif
    SUN_AMBIENT = SKY_GROUND * 0.6 + SKY_TOP * 0.25;
    SUN_DIRECT = vec3(0.0);
#elif defined SDBF_HAZE
    SKY_TOP = mix_preserve_c1lum(SKY_TOP, to_linear(skyColor) + 0.001, 0.85) * 0.60;
    SKY_GROUND = mix_preserve_c1lum(SKY_GROUND, sdbf_fog_hue(), 0.85) * 0.60;
    SUN_DIRECT *= vec3(1.0, 0.8, 0.6) * 0.45;
#elif defined SDBF_SPACE
    SKY_TOP = vec3(0.0);
    #ifdef SDBF_DUST
        SKY_GROUND = sdbf_fog_hue() * 0.042;
        SUN_AMBIENT = mix(vec3(1.0), sdbf_fog_hue(), 0.6) * 0.12;
        SUN_DIRECT = vec3(1.10 * SDBF_SOLAR_GAIN);
    #else
        SKY_GROUND = vec3(0.0);
        float day = smoothstep(-0.18, 0.14, dot(gbufferModelView[1].xyz, sunPosN));
        SUN_AMBIENT = vec3(0.024, 0.030, 0.043) + 0.075 * day;
        SUN_DIRECT = vec3(1.10 * SDBF_SOLAR_GAIN * day);
    #endif
#elif defined SDBF_GROVE
    vec3 tint = mix(vec3(0.48, 0.86, 0.57), sdbf_fog_hue(), 0.60);
    SKY_TOP = tint * 0.045;
    SKY_GROUND = tint * 0.14;
    SUN_AMBIENT = tint * 0.23;
    SUN_DIRECT = mix(vec3(1.0), tint, 0.35) * 0.48;
#elif defined SDBF_DARK
    vec3 tint = mix(vec3(1.0), sdbf_fog_hue(), 0.90);
    SKY_TOP = tint * 0.012;
    SKY_GROUND = tint * 0.040;
    SUN_AMBIENT = tint * 0.075;
    SUN_DIRECT = vec3(0.0);
#elif defined SDBF_CAVE || defined SDBF_HIVE
    #ifdef SDBF_HIVE
        vec3 tint = mix(vec3(1.0, 0.58, 0.17), sdbf_fog_hue(), 0.33);
        SUN_AMBIENT = tint * 0.37;
    #else
        vec3 tint = mix(vec3(1.0), sdbf_fog_hue(), 0.60);
        SUN_AMBIENT = tint * 0.15;
    #endif
    SKY_TOP = SUN_AMBIENT * 0.4;
    SKY_GROUND = SKY_TOP;
    SUN_DIRECT = vec3(0.0);
#endif
}
