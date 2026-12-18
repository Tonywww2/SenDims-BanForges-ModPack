// Use Tricked's existing noise texture for the Milky Way, without a new buffer.
vec3 sdbf_starfield(vec3 dir) {
    vec3 pole = normalize(vec3(0.37, 0.48, -0.79));
    float latitude = dot(dir, pole);
    float glow = exp(-32.0 * latitude * latitude);
    vec3 band = vec3(0.0);
    if (glow > 0.018) {
        vec2 uv = vec2(dir.x + dir.z * 0.46, dir.y - dir.z * 0.2);
        float clusters = fbm_fast(uv * 56.0, 3);
        float dust = fbm_fast(dir.zx * 145.0, 2);
        band = mix(vec3(0.45, 0.54, 0.85), vec3(0.92, 0.72, 0.60), clusters);
        band *= glow * (0.003 + 0.022 * clusters * clusters) * (1.0 - 0.6 * dust);
    }
    if (dir.y < 0.0) dir.xyz = vec3(-dir.z, -dir.y, dir.x);
    return band + get_stars(dir);
}
