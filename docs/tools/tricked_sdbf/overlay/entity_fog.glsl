// Translucent draws run after deferred1. Apply fog to their own surfaces
// without reading or replacing the background. Leave fullbright effects alone.
#if defined SDBF_TRANSLUCENT
    if (ScreenPos.z >= 0.56 && LightmapCoords.x < 0.99) {
        vec3 viewDir = normalize(ViewPos);
        float vDotL = dot(viewDir, sunPosN);
        vec3 sky = get_sky_main(viewDir, normalize(PlayerPos), get_sun_glare(vDotL));
        Color.rgb = get_fog_main(ScreenPos, PlayerPos, Color.rgb, ScreenPos.z, sky, vDotL, Dither, false);
    }
#endif
