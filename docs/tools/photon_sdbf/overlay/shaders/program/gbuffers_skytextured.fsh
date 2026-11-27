/*
--------------------------------------------------------------------------------

  Photon Shader by SixthSurge

  program/gbuffers_skytextured:
  Handle vanilla sun and moon and custom skies

--------------------------------------------------------------------------------
*/

#include "/include/global.glsl"

layout(location = 0) out vec3 frag_color;

/* RENDERTARGETS: 0 */

in vec2 uv;
in vec3 view_pos;

#if MC_VERSION >= 260100
in vec2 uv_mid;
#endif

flat in vec3 tint;
flat in vec3 sun_color;
flat in vec3 moon_color;

#ifdef SDBF_SKY_OBJECTS
in vec4 sdbf_vertex_color;

uniform vec3 sun_dir;
uniform mat4 gbufferModelView;
#endif

// ------------
//   Uniforms
// ------------

uniform sampler2D gtexture;
uniform sampler2D noisetex;

uniform int moonPhase;
uniform float rainStrength;
uniform int renderStage;

uniform vec3 view_sun_dir;

#include "/include/sky/atmosphere.glsl"
#include "/include/utility/color.glsl"

const float vanilla_sun_luminance = 10.0;
const float moon_luminance = 10.0;

void main() {
    vec2 new_uv = uv;
    vec2 offset;

#ifdef SDBF_SKY_OBJECTS
    // SDBF：模组在 DimensionSpecialEffects.renderSky 里自己画的天体（行星、额外的太阳和
    // 月亮、黑洞、全景天空）原样输出，延迟着色时叠加到 Photon 的天空上。
    // Iris 在调用 renderSky 之前就把阶段设为 CUSTOM_SKY，模组接管天空时不会再切到 SKY，
    // 所以这些绘制的 renderStage 是 CUSTOM_SKY（与原版末地天空盒相同）
    if (renderStage == MC_RENDER_STAGE_CUSTOM_SKY || renderStage == MC_RENDER_STAGE_SKY) {
        // 原版末地天空盒（顶点色固定为 40/255 灰）不要，例如土星环沿用末地效果时
        if (all(lessThan(abs(sdbf_vertex_color.rgb - 40.0 / 255.0), vec3(0.002)))) {
            discard;
        }

        // 和 Photon 自己画的太阳重合时让位，避免出现两个太阳。
        // 模组（例如 Ad Astra）按原版的太阳轨道画自己的太阳，没有光影包的 sunPathRotation
        // 倾角，和 Photon 的太阳不在同一处：Iris 的太阳方向是 Ry(-90) Rz(sunPathRotation)
        // Rx(天空角)，所以把 Photon 的太阳绕世界 x 轴转回 sunPathRotation 就是原版太阳的方向。
        // 两处都让位
        vec3 sdbf_dir = normalize(view_pos);
        const float sdbf_tilt = sunPathRotation * degree;
        vec3 sdbf_vanilla_sun = vec3(
            sun_dir.x,
            sun_dir.y * cos(sdbf_tilt) - sun_dir.z * sin(sdbf_tilt),
            sun_dir.y * sin(sdbf_tilt) + sun_dir.z * cos(sdbf_tilt)
        );
        sdbf_vanilla_sun = mat3(gbufferModelView) * sdbf_vanilla_sun;
        float cos_photon_sun = dot(sdbf_dir, view_sun_dir);
        float cos_vanilla_sun = dot(sdbf_dir, sdbf_vanilla_sun);
#if defined SDBF_OW && !defined SDBF_NO_MOON_DISK
        // 主世界基底还会画月亮（在太阳正对面）
        float cos_sun = max(abs(cos_photon_sun), abs(cos_vanilla_sun));
#else
        float cos_sun = max(cos_photon_sun, cos_vanilla_sun);
#endif
        if (cos_sun > SDBF_SKY_OBJECT_EXCLUDE) {
            discard;
        }

        vec4 sky_object = texture(gtexture, new_uv) * sdbf_vertex_color;
#ifdef SDBF_SKY_OBJECT_FADE
        // 真空里太阳周围没有光晕：太阳附近的天体逐渐隐去（被太阳的眩光淹没）
        sky_object.a *= 1.0
            - smoothstep(SDBF_SKY_OBJECT_FADE, SDBF_SKY_OBJECT_EXCLUDE, cos_sun);
#endif
#ifdef SDBF_SKY_GLOW_FADE
        // Ad Astra 用光晕颜色作为顶点色画太阳和行星的背光（贴图本身是白色）：
        // 这类带颜色的绘制在更大的范围内渐隐，太阳的光晕整片去掉，行星本体不受影响
        if (any(lessThan(sdbf_vertex_color.rgb, vec3(0.98)))) {
            sky_object.a *= 1.0
                - smoothstep(SDBF_SKY_GLOW_FADE, SDBF_SKY_GLOW_EXCLUDE, cos_sun);
        }
#endif
        if (sky_object.a < 0.004) {
            discard;
        }

        frag_color = srgb_eotf_inv(sky_object.rgb) * rec709_to_working_color;
        frag_color *= sky_object.a * SDBF_SKY_OBJECT_BRIGHTNESS;
        return;
    }
#endif

    if (renderStage == MC_RENDER_STAGE_CUSTOM_SKY) {
#ifdef CUSTOM_SKY
        frag_color = texture(gtexture, new_uv).rgb;
        frag_color = srgb_eotf_inv(frag_color) * rec709_to_working_color;
        frag_color *= CUSTOM_SKY_BRIGHTNESS;
#else
        frag_color = vec3(0.0);
#endif
    } else if (dot(view_pos, view_sun_dir) > 0.0) {
        // Sun

        // NB: not using renderStage to distinguish sun and moon because it's
        // broken in Iris for Minecraft 1.21.4

        // Cut out the sun itself (discard the halo around it)
        if (max_of(abs(offset)) > 0.25) {
            discard;
        }
        offset = uv * 2.0 - 1.0;

#ifdef VANILLA_SUN
        frag_color = texture(gtexture, new_uv).rgb;
        frag_color = srgb_eotf_inv(frag_color) * rec709_to_working_color;
        frag_color *= dot(frag_color, luminance_weights)
            * (sunlight_color * vanilla_sun_luminance) * sun_color;
#else
        frag_color = vec3(0.0);
#endif
    } else {
        // Moon
#ifdef VANILLA_MOON
        frag_color
            = texture(gtexture, new_uv).rgb * vec3(MOON_R, MOON_G, MOON_B);

        frag_color = srgb_eotf_inv(frag_color) * rec709_to_working_color;
        frag_color *= sunlight_color * moon_luminance;
#else
        frag_color = vec3(0.0);
#endif
    }
}
