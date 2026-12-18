// Ad Astra and SGJourney emit their planets before deferred1. Only remove
// the vanilla End dome and the disc replaced by the procedural sun.
#if defined SDBF_CELESTIAL && !defined CUSTOM_SKYBOXES
    if (renderStage == MC_RENDER_STAGE_CUSTOM_SKY || renderStage == MC_RENDER_STAGE_SKY) {
        if (all(lessThan(abs(glcolor.rgb - 40.0 / 255.0), vec3(0.002)))) discard;
        vec4 body = texture(gtexture, texcoord) * glcolor;
        #if defined SDBF_SUN_ONLY || (defined SDBF_TERRA && defined ROUND_SUN)
            vec3 dir = normalize(sdbf_view_dir);
            vec3 sun = mat3(gbufferModelViewInverse) * sunPosN;
            const float tilt = radians(float(SUN_PATH_ROTATION));
            sun.yz = mat2(cos(tilt), sin(tilt), -sin(tilt), cos(tilt)) * sun.yz;
            vec2 nearSun = vec2(dot(dir, sunPosN), dot(dir, mat3(gbufferModelView) * sun));
            #ifdef SDBF_TERRA
                nearSun = abs(nearSun);
            #endif
            float alignment = max(nearSun.x, nearSun.y);
            #ifdef SDBF_SPACE
                body.a *= 1.0 - smoothstep(SDBF_SKY_OBJECT_FADE, SDBF_SKY_OBJECT_EXCLUDE, alignment);
                if (any(lessThan(glcolor.rgb, vec3(0.98)))) {
                    body.a *= 1.0 - smoothstep(SDBF_SKY_GLOW_FADE, SDBF_SKY_GLOW_EXCLUDE, alignment);
                }
                body.rgb *= sqrt(SDBF_SOLAR_GAIN);
            #else
                if (alignment > 0.990) discard;
            #endif
        #endif
        if (body.a < 0.004) discard;
        Color = vec4(to_linear(body.rgb), body.a);
        return;
    }
#endif
#if !defined CUSTOM_SKYBOXES && (defined SDBF_SUN_ONLY || defined SDBF_DIFFUSE || defined SDBF_DARK || defined SDBF_GROVE)
    discard;
#endif
