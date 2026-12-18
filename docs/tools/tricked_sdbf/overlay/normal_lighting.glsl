// Keep pack AO, height and the original normal decode. If it is Emberlens'
// placeholder we can replace it using the albedo fetched by this pass.
vec3 PackNormal = TBN[2];
#ifdef PBR_NORMAL
    float PackAo;
    decode_normal(texcoord, PackNormal, PackAo);
    LightColorFinal *= PackAo;
#endif
#ifdef SDBF_GENERATE_HERE
    #ifdef PBR_NORMAL
    if (sdbf_missing_normal(sdbf_packed_normal))
    #endif
    {
        PackNormal = vec3(0.0, 0.0, 1.0);
        sdbf_generate_normal(PackNormal, sdbf_albedo, texcoord, mat2(dCoordx, dCoordy));
        // Keep some relief under diffuse cave/torch lighting. Use a world-space
        // direction so the highlights do not follow the camera.
        vec3 slope = TBN[0] * PackNormal.x + TBN[1] * PackNormal.y;
        vec3 fill = mat3(gbufferModelView) * vec3(-0.49, 0.76, 0.42);
        sdbf_relief = 0.25 * dot(slope, fill) - 0.35 * (1.0 - PackNormal.z);
    }
#endif
#if defined PBR_NORMAL || defined SDBF_GENERATE_HERE
    PackNormal = TBN * PackNormal;
#endif
