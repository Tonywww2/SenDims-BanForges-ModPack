// Emberlens runs shadow compute before updating the camera uniforms. Only
// mark the redraw there. Begin sees the same camera as the voxel vertices.
#include "/include/global.glsl"

layout(local_size_x = 1) in;
const ivec3 workGroups = ivec3(1, 1, 1);

#ifdef COLORED_LIGHTS
layout(rgba32f) uniform image2D sdbf_origin_img;

#ifndef SDBF_LPV_MARK_SHADOW
uniform mat4 gbufferModelViewInverse;
uniform vec3 cameraPosition;
#include "/include/lighting/lpv/voxelization.glsl"
#endif
#endif

void main() {
#ifdef COLORED_LIGHTS
    #ifdef SDBF_LPV_MARK_SHADOW
    imageStore(sdbf_origin_img, ivec2(0), vec4(0.0, 0.0, 0.0, 1.0));
    #else
    if (imageLoad(sdbf_origin_img, ivec2(0)).w == 1.0) {
        vec3 center = get_voxel_volume_center(gbufferModelViewInverse[2].xyz);
        vec3 origin = floor(cameraPosition) - center;
        imageStore(sdbf_origin_img, ivec2(0), vec4(origin, 0.0));
    }
    #endif
#endif
}
