// Flags come from the SDBF dimension entry points, never from the biome ID.
#if defined SDBF_VACUUM || defined SDBF_DUST
    #define SDBF_SPACE
    #ifndef SDBF_SUN_AU
        #define SDBF_SUN_AU 1.0
    #endif
    #define SDBF_SOLAR_GAIN inversesqrt(SDBF_SUN_AU)
    #define SDBF_CELESTIAL
    #define SDBF_SUN_ONLY
    #ifndef SDBF_SKY_OBJECT_EXCLUDE
        #define SDBF_SKY_OBJECT_EXCLUDE 0.985
        #define SDBF_SKY_OBJECT_FADE 0.966
        #define SDBF_SKY_GLOW_EXCLUDE 0.906
        #define SDBF_SKY_GLOW_FADE 0.819
    #endif
    #ifdef SDBF_DUST
        #if SDBF_FOG_LEVEL >= 2
            #define SDBF_MIST 0.005
        #else
            #define SDBF_MIST 0.0008
        #endif
    #endif
#elif defined SDBF_PLAIN
    #define SDBF_AIR 0.30
#elif defined SDBF_TERRA
    #define SDBF_AIR 0.35
    #define SDBF_CELESTIAL
#elif defined SDBF_TWILIGHT
    #define SDBF_AIR 0.35
    #define SDBF_NO_CLOUDS
#elif defined SDBF_MARS
    #define SDBF_MIST 0.007
    #define SDBF_CELESTIAL
    #define SDBF_SUN_ONLY
#elif defined SDBF_VENUS
    #define SDBF_MIST 0.016
    #define SDBF_DIFFUSE
#elif defined SDBF_HAZE
    #define SDBF_CELESTIAL
    #ifdef SDBF_TITAN
        #define SDBF_MIST 0.006
        #define SDBF_DIFFUSE
    #else
        #define SDBF_MIST 0.0015
        #define SDBF_SUN_ONLY
        #define SDBF_SUN_AU 1.0
    #endif
#elif defined SDBF_GROVE
    #define SDBF_MIST 0.0012
#elif defined SDBF_DARK
    #define SDBF_CELESTIAL
    #if SDBF_FOG_LEVEL >= 1
        #define SDBF_MIST 0.005
    #else
        #define SDBF_MIST 0.0015
    #endif
#elif defined SDBF_HIVE
    #define SDBF_MIST 0.0008
#elif defined SDBF_CAVE
    #define SDBF_MIST 0.0015
#endif

#if defined SDBF_SPACE || defined SDBF_GROVE || defined SDBF_DARK
    #undef END_FOG
#endif
#if defined SDBF_MIST || defined SDBF_SPACE
    #define SDBF_NO_CLOUDS
    #undef ATMOSPHERIC_FOG
    #undef AURORA_BOREALIS
#endif
#if defined SDBF_NO_CLOUDS
    #undef RAINBOWS
    #define RAINBOWS 0
#endif
#if defined SDBF_DIFFUSE
    #undef DYNAMIC_SHADOWS
#endif
#if defined SDBF_SPACE || defined SDBF_MARS
    #undef PUDDLES
#endif
