#if !defined INCLUDE_SDBF_OPAQUE_DEPTH
#define INCLUDE_SDBF_OPAQUE_DEPTH

// SDBF：deferred 之前画的半透明实体后面按天空处理（只在 sdbf_* 文件夹生效）。
//
// Emberlens 不分开画实体（separateEntityDraws 关着；打开会让粒子在 deferred 前后各画一遍），
// Iris 实体批次里的半透明东西（Neat 血条底板、名牌背景、文字、不走 Accelerated Rendering 的
// 半透明实体）和不透明实体一起在 deferred 之前画进半透明层，同时写深度，但不写 gbuffer。
// Photon 的 deferred 只按深度判断天空，这些像素后面的天空、星星、云就被当成一块没有材质的
// 不透明表面，算成灰色。
//
// sdbf_* 文件夹每帧把 colortex1（gbuffer 0）清零（见 final.fsh），读到全零说明没有不透明表面
// 写过这个像素，深度按天空（1.0）处理。不透明表面的 gbuffer 0 不会全零（法线编码、光照等级）。

#if defined SDBF_FOLDER
bool sdbf_no_opaque(vec4 gbuffer_data_0) {
    return gbuffer_data_0 == vec4(0.0);
}

// 深度小于 1 但没有不透明表面写过：按天空
float sdbf_opaque_depth(sampler2D gbuffer_0, ivec2 texel, float depth) {
    return depth < 1.0 && sdbf_no_opaque(texelFetch(gbuffer_0, texel, 0))
        ? 1.0
        : depth;
}

// 云（d1_clouds）用的 4x4 区域：区域里有没被不透明表面写过的像素就按天空算云。
// textureGather 只取 x、z 两个分量判断，够用：不透明表面这两个分量同时为零的情况
// （纯黑反照率并且法线落在编码的角上）几乎不会出现，出现了也只是多算一点云，
// d4 会按云的距离把它挡在地形后面。
bool sdbf_any_empty_4x4(sampler2D gbuffer_0, vec2 coord, vec2 pixel_size) {
    const vec2 offsets[4] = vec2[4](
        vec2( 2.0,  2.0),
        vec2(-2.0,  2.0),
        vec2( 2.0, -2.0),
        vec2(-2.0, -2.0)
    );

    for (int i = 0; i < 4; ++i) {
        vec2 c = coord + offsets[i] * pixel_size;
        vec4 x = textureGather(gbuffer_0, c, 0);
        vec4 z = textureGather(gbuffer_0, c, 2);
        if (any(equal(x + z, vec4(0.0)))) return true;
    }

    return false;
}
#endif

#endif // INCLUDE_SDBF_OPAQUE_DEPTH
