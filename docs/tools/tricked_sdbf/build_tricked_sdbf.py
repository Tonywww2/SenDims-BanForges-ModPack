"""Build Tricked Shaders for SenDimsBanForges from the local, tag-resolved pack."""
import argparse
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
DEFAULT = HERE.parents[2] / "shaderpacks"
WORLD = {"OVERWORLD": "world0", "NETHER": "world-1", "END": "world1"}


def change(code, old, new):
    if code.count(old) != 1:
        raise ValueError(f"Expected one occurrence of {old!r}, got {code.count(old)}")
    return code.replace(old, new)


def photon_normals(code):
    # Share Photon's kernel, distance LOD, gains and fallback detection.
    code = change(code, "flat in vec4 sdbf_face_bounds;", """vec4 sdbf_albedo = vec4(0.0);
vec4 sdbf_packed_normal;
#define sdbf_face_bounds vec4(AtlasOffset, AtlasOffset + AtlasScale)""")
    code = change(code, "#ifdef NORMAL_MAPPING", "#ifdef PBR_NORMAL")
    code = code.replace("defined PROGRAM_GBUFFERS_ENTITIES || defined PROGRAM_GBUFFERS_ENTITIES_TRANSLUCENT",
                        "defined SDBF_ENTITY_PASS")
    code = code.replace("defined PROGRAM_GBUFFERS_HAND || defined PROGRAM_GBUFFERS_HAND_WATER",
                        "defined SDBF_HAND_PASS")
    code = code.replace("PROGRAM_GBUFFERS_WATER", "SDBF_WATER_PASS")
    code = change(code, "entityId == SDBF_PLAYER_ID || material_mask == MATERIAL_LIGHTNING_BOLT",
                  "entityId == 10104 || entityId == 10105")
    code = change(code, """    if (material_mask == MATERIAL_WATER || material_mask == MATERIAL_LAVA
        || material_mask == MATERIAL_END_PORTAL || material_mask == MATERIAL_NETHER_PORTAL) return;""",
                  """    // Tricked groups lava with warm emitters and portals with violet emitters.
    if (material == 10001 || material == 10007 || material == 10022 || material == 10027) return;
    if (any(lessThanEqual(AtlasScale, vec2(0.0))) || abs(Tangent.w) < 0.5) return;""")
    code = change(code, "if (material_mask >= 97u && material_mask <= 99u) return;",
                  "if (material >= 10097 && material <= 10099) return;")
    return code


def build(source, photon, dest):
    if dest.resolve() in (source.resolve(), photon.resolve()):
        raise ValueError("Output must differ from the input archives")
    with ZipFile(source) as base, ZipFile(photon) as ref:
        files = {n: base.read(n) for n in base.namelist() if not n.endswith("/")}
        def reference(name):
            return ref.read("shaders/" + name).decode("utf-8")

        def get(name):
            return files["shaders/" + name].decode("utf-8")

        def put(name, text):
            files["shaders/" + name] = text.encode("utf-8")

        def patch(name, old, new):
            put(name, change(get(name), old, new))

        blocks = get("block.properties")
        if re.search(r"(?m)^block\.\d+=.*%[\w.-]+:", blocks) or "block.10020=" not in blocks:
            raise ValueError("Use the Emberlens version with resolved block tags")
        if re.search(r"(?m)^block\.1009[789]\b", blocks):
            raise ValueError("SDBF light material ID collision")
        patch("block.properties", "block.10027=", """block.10097=tofucraft:soymilk
block.10098=twilightforest:firefly
block.10099=twilightforest:twilight_portal
block.10027=""")
        if "shaders/entity.properties" in files:
            raise ValueError("Merge the upstream entity IDs before rebuilding")
        put("entity.properties", "entity.10104=minecraft:player\nentity.10105=minecraft:lightning_bolt\n")
        for asset in sorted((HERE / "overlay").glob("*.glsl")):
            put("sdbf/" + asset.name, asset.read_text(encoding="utf-8"))
        files["LICENSE-Photon.txt"] = ref.read("LICENSE")
        put("sdbf/generated_normals.glsl", photon_normals(reference("include/sdbf/generated_normals.glsl")))
        settings = [l.strip() for l in reference("settings.glsl").splitlines()
                    if l.strip().startswith("#define GENERATED_NORMAL")]
        if len(settings) != 4:
            raise ValueError("Check the Photon generated normal options")
        put("lib/settings.glsl", get("lib/settings.glsl") + "\n" + "\n".join(settings)
            + '\n#include "/sdbf/profile.glsl"\n')
        for language in ("zh_CN", "en_US"):
            name = f"lang/{language}.lang"
            labels = [l for l in reference(name).splitlines()
                      if l.startswith(("option.GENERATED_NORMAL", "screen.generated_normals"))]
            if len(labels) != 9:
                raise ValueError(f"Missing normal translations in {name}")
            put(name, get(name).rstrip() + "\n\n" + "\n".join(labels) + "\n")

        # New folders use Tricked's own version, program flags and includes.
        dimensions = [l for l in reference("dimension.properties").splitlines() if l.startswith("dimension.")]
        if len(dimensions) != 21 or sum("*" in d for d in dimensions) != 1:
            raise ValueError("Review the dimension mapping")
        put("dimension.properties", "# SDBF profiles shared with Photon\n" + "\n".join(dimensions) + "\n")
        props = get("shaders.properties")
        extra = []
        aliases = {"gbuffers_entities_translucent": "gbuffers_entities",
                   "gbuffers_block_translucent": "gbuffers_block",
                   "gbuffers_hand_water": "gbuffers_hand"}
        for line in dimensions:
            group = line.split("=", 1)[0].strip().split(".")[1]
            entry = reference(group + "/gbuffers_terrain.fsh")
            folder = WORLD[re.search(r"#define WORLD_(\w+)", entry)[1]]
            flags = re.findall(r"(?m)^#define SDBF_.*", entry)
            if not flags:
                raise ValueError(group)
            prefix = "\n".join(flags) + "\n"
            extra.extend(l.replace("program." + folder + "/", "program." + group + "/")
                         for l in props.splitlines() if l.startswith("program." + folder + "/"))
            for path in sorted(files):
                if not path.startswith("shaders/" + folder + "/"):
                    continue
                name = path.rsplit("/", 1)[1]
                original = files[path].decode("utf-8")
                wrapper = change(original, "#define DIMENSION_", prefix + "#define DIMENSION_")
                put(group + "/" + name, wrapper)
            for draw, parent in aliases.items():
                for ext in (".vsh", ".fsh"):
                    original = get(group + "/" + parent + ext)
                    put(group + "/" + draw + ext, change(original, "#include ",
                        "#define SDBF_TRANSLUCENT\n#include "))
        props = change(props, "screen.PBR=", "screen.generated_normals=GENERATED_NORMALS GENERATED_NORMAL_ENTITIES "
                       "GENERATED_NORMAL_MULT GENERATED_NORMAL_RES\nscreen.PBR=[generated_normals] <empty> ")
        props = change(props, "sliders=", "sliders=GENERATED_NORMAL_MULT GENERATED_NORMAL_RES ")
        # Forward shading writes straight alpha. Keep the RenderType's own blend
        # for additive glows and the regular depth test for water and glass.
        put("shaders.properties", props + "\n" + "\n".join(extra) +
            "\nalphaTest.gbuffers_entities_translucent=GREATER 0.005\n"
            "alphaTest.gbuffers_block_translucent=GREATER 0.005\n"
            "alphaTest.gbuffers_hand_water=GREATER 0.005\n")

    install_lighting(get, put, patch)
    install_voxel_sources(patch)
    install_sky(patch)
    files["SDBF_CHANGES.md"] = (HERE / "README.md").read_bytes()
    dest.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(dest, "w") as out:
        for path, data in sorted(files.items()):
            out.writestr(ZipInfo(path), data, compress_type=ZIP_DEFLATED, compresslevel=9)
    print(dest, len(files), "files")


def install_voxel_sources(patch):
    # Do not derive emission hue from a moving animation frame or a different
    # face's mip. The firefly itself is a block entity with no terrain mesh.
    voxel = "global/voxelisation.glsl"
    patch(voxel, "return Id != 10020;", "return Id != 10020 && Id != 10097 && Id != 10098;")
    patch(voxel, "case 10027:", "case 10099: // Twilight portal\n        case 10027:")
    # Unmeshed lights have vanilla light levels but no LPV seed. Retain the
    # vanilla colour where no propagated energy is available. TorchPow below
    # still controls falloff and keeps unlit surfaces dark.
    patch(voxel, "Color = mix(VoxelData.rgb, Color, Fade);", """float peak = max(VoxelData.r, max(VoxelData.g, VoxelData.b));
            VoxelData += Color * max(0.35 - peak, 0.0);
            Color = mix(VoxelData.rgb, Color, Fade);""")
    # Match Emberlens' floor-based cameraPositionFract, including negative
    # coordinates. The integer uniforms do not lose cells at camera rebases.
    patch("program/begin.csh", "void main() {", """uniform ivec3 cameraPositionInt;
uniform ivec3 previousCameraPositionInt;

void main() {""")
    patch("program/begin.csh", "Pos - ivec3(previousCameraPosition) + ivec3(cameraPosition)",
          "Pos + (cameraPositionInt - previousCameraPositionInt)")
    # Emberlens can skip every other shadow pass. Only the shadow pass seeds
    # emitters, while begin.csh still replaces the other light volume each frame.
    for suffix in ("a", "b"):
        store = f"imageStore(voxelImg_{suffix}, PlayerPosAbs, vec4(Color.rgb, "
        patch("program/shadow.vsh", store + "0));", store + "1.0));")

    patch("program/begin.csh", "    Light = max(vec4(0), Light / 6.25);", """    Light = max(vec4(0), Light / 6.25);

    // Preserve a direct emitter for one extra frame at its reprojected position.
    // Never diffuse or renew the marker. Only shadow.vsh may set it again.
    if (all(lessThan(uvec3(PrevPos), uvec3(VOXEL_DISTANCE * 2)))) {
        vec4 source = (frameCounter % 2 == 0)
            ? texelFetch(voxelImgSampler_a, PrevPos, 0)
            : texelFetch(voxelImgSampler_b, PrevPos, 0);
        if (source.a > 0.5) Light.rgb = source.rgb;
    }
    Light.a = 0.0;""")


def install_lighting(get, put, patch):
    for kind, flag in (("terrain", "TERRAIN"), ("water", "WATER"),
                       ("hand", "HAND"), ("entities", "ENTITY")):
        name = f"program/gbuffers_{kind}.fsh"
        head = f"#define SDBF_{flag}_PASS\n"
        code = get(name)
        if kind == "water":
            code = change(code, "vec4 Color = vec4(glcolor.rgb, 1) * texture(gtexture, texcoord);",
                          """vec4 Color = texture(gtexture, texcoord);
    #ifdef SDBF_GENERATE_HERE
        sdbf_albedo = Color;
    #endif
    Color.rgb *= glcolor.rgb;""")
        else:
            anchor = "Color.rgb *= glcolor.rgb * glcolor.a;" if kind == "terrain" else "Color *= glcolor;"
            code = change(code, anchor, "#ifdef SDBF_GENERATE_HERE\n        sdbf_albedo = Color;\n"
                          "    #endif\n    " + anchor)
        if kind == "hand":
            code = change(code, "LightmapCoords, texcoord, ScreenPos", "LightmapCoords, Texcoord, ScreenPos")
        if kind in ("entities", "terrain"):
            if kind == "entities":
                code = change(code, "/* DRAWBUFFERS:0 */", '#include "/global/atmosphere/fog.glsl"\n\n/* DRAWBUFFERS:0 */')
            if not code.rstrip().endswith("}"):
                raise ValueError(f"Expected main() at the end of {name}")
            code = code.rstrip()[:-1] + '#include "/sdbf/entity_fog.glsl"\n}\n'
        put(name, head + code)

    anchor = '#include "/global/pbr.glsl"'
    patch("global/lighting/gbuffers.fsh", anchor, """#ifdef GENERATED_NORMALS
    #if defined SDBF_TERRAIN_PASS || defined SDBF_WATER_PASS
        #define SDBF_GENERATE_HERE
    #endif
    #ifdef GENERATED_NORMAL_ENTITIES
        #if defined SDBF_ENTITY_PASS || defined SDBF_HAND_PASS
            #define SDBF_GENERATE_HERE
        #endif
    #endif
#endif
#ifdef SDBF_GENERATE_HERE
    #include "/sdbf/generated_normals.glsl"
#endif
#include "/sdbf/player.glsl"
""" + anchor)
    patch("global/pbr.glsl", "    Normal.xy = Data.xy * 2 - 1;", """    #ifdef SDBF_GENERATE_HERE
        sdbf_packed_normal = Data;
    #endif
    Normal.xy = Data.xy * 2 - 1;""")
    lighting = "global/lighting/lighting.glsl"
    code = get(lighting)
    a = code.index("    #ifdef PBR_NORMAL", code.index("vec3 tweak_lightmap("))
    b = code.index("    #ifdef PBR_SPECULAR", a)
    code = code[:a] + """    #if defined SDBF_ENTITY_PASS && defined DIMENSION_OVERWORLD && defined IS_IRIS
        if (entityId == 10104) LightmapCoords.y = sdbf_player_skylight(LightmapCoords.y, PlayerPos);
    #endif
    #ifdef SDBF_GENERATE_HERE
        float sdbf_relief = 0.0;
    #endif
    #include "/sdbf/normal_lighting.glsl"
""" + code[b:]
    put(lighting, code)
    patch(lighting, "float NdotL = max(0, dot(TBN[2], gbufferModelView[1].xyz));", """#ifdef SDBF_SPACE
                float NdotL = max(0.0, dot(PackNormal, sunPosN));
            #else
                float NdotL = max(0.0, dot(PackNormal, gbufferModelView[1].xyz));
            #endif""")
    patch(lighting, "    LightColorFinal *= 1 - darknessLightFactor;", """    #if defined SDBF_ENTITY_PASS && defined DIMENSION_OVERWORLD && defined DYNAMIC_SHADOWS
        if (entityId == 10104) {
            float sky = pow2(pow2(LightmapCoords.y));
            vec3 shade = 1.0 - clamp(Shadow, 0.0, 1.0) * smoothstep(0.0, 0.65, NdotL);
            LightColorFinal += 0.105 * sky * dayStrength * SUN_DIRECT * shade;
        }
    #endif
    #ifdef SDBF_GENERATE_HERE
        LightColorFinal *= 1.0 + sdbf_relief;
    #endif
    LightColorFinal *= 1 - darknessLightFactor;""")


def install_sky(patch):
    patch("global/lighting/light_colors.vsh", "void init_colors() {",
          '#include "/sdbf/colors.glsl"\nvoid init_colors() {')
    patch("global/lighting/light_colors.vsh", "    get_sun_color();",
          "    get_sun_color();\n    sdbf_colors();")
    patch("global/atmosphere/sky.glsl", "    #ifdef DIMENSION_OVERWORLD\n        vec3 SkyColor",
          """    #if defined SDBF_SPACE || defined SDBF_GROVE || defined SDBF_DARK || defined SDBF_CAVE || defined SDBF_HIVE
        vec3 SkyColor = mix(SKY_TOP, SKY_GROUND, fogify(abs(PlayerPosN.y), 0.08));
    #elif defined DIMENSION_OVERWORLD
        vec3 SkyColor""")
    patch("global/atmosphere/sky.glsl", "vec3 get_sun_glare(float Dist) {",
          """vec3 get_sun_glare(float Dist) {
    #if defined SDBF_DIFFUSE || defined SDBF_MARS
        return vec3(0.0);
    #endif""")
    fog = "global/atmosphere/fog.glsl"
    patch(fog, "    Density *= fogAmount;", """    Density *= fogAmount;
    #ifdef SDBF_AIR
        if (isEyeInWater == 0) Density *= SDBF_AIR;
    #endif""")
    patch(fog, "            Color.rgb = get_border_fog(Dist, Color.rgb, SkyColor);",
          """            Color.rgb = get_border_fog(Dist, Color.rgb, SkyColor);
        #endif
        #if defined SDBF_MIST && !defined CUSTOM_SKYBOXES
            if (isEyeInWater == 0) {
                float density = SDBF_MIST * ATM_FOG_STRENGTH;
                Color.rgb = mix(SkyColor, Color.rgb, exp(-density * Dist));
            }""")
    patch("global/configurations.glsl", "#if (defined DIMENSION_OVERWORLD) || (!defined CUSTOM_SKYBOXES)",
          "#if !defined SDBF_CELESTIAL && ((defined DIMENSION_OVERWORLD) || (!defined CUSTOM_SKYBOXES))")
    patch("program/gbuffers_skytextured.vsh", "void main() {",
          "out vec3 sdbf_view_dir;\nvoid main() {\n    sdbf_view_dir = (gl_ModelViewMatrix * gl_Vertex).xyz;")
    patch("program/gbuffers_skytextured.fsh", "void main() {",
          'in vec3 sdbf_view_dir;\nvoid main() {\n    #include "/sdbf/sky_objects.glsl"')
    patch("program/gbuffers_clouds.fsh", "#if CLOUD_STYLE != 0", "#if CLOUD_STYLE != 0 || defined SDBF_NO_CLOUDS")
    deferred = "program/deferred1.fsh"
    patch(deferred, "// Sky, Clouds, etc", '#ifdef SDBF_SPACE\n#include "/sdbf/stars.glsl"\n#endif')
    patch(deferred, "            #ifndef DIMENSION_OVERWORLD", """            #if defined SDBF_CELESTIAL
            float starsVisible = clamp(1.0 - dot(Color.rgb, vec3(85.0)), 0.0, 1.0);
            #else
            const float starsVisible = 1.0;
            #endif
            #if defined SDBF_SUN_ONLY
            float radial = max(0.0, 1.0 - VdotL) * (SDBF_SUN_AU * SDBF_SUN_AU);
            float width = min(0.00095, max(0.00015, 0.04 * SDBF_SUN_AU * resolutionInv.y * 40.0));
            float disc = 1.0 - smoothstep(0.001 - width, 0.001 + width, radial);
            SkyColor += vec3(4.5, 4.2, 3.7) * disc;
            #elif defined SDBF_DIFFUSE
            Color = vec4(0, 0, 0, 1);
            #elif !defined DIMENSION_OVERWORLD && !defined SDBF_CELESTIAL""")
    patch(deferred, "            if (PlayerPos.y > 0) {", """            #ifdef SDBF_SPACE
            Color.rgb += sdbf_starfield(PlayerPosN) * starsVisible;
            #else
            if (PlayerPos.y > 0) {""")
    patch(deferred, "                #if defined DIMENSION_OVERWORLD || defined DIMENSION_END",
          """                #if defined SDBF_DARK
                Color.rgb += 0.60 * starsVisible * get_stars(PlayerPos);
                #elif defined SDBF_GROVE
                Color.rgb += 0.30 * get_stars(PlayerPos);
                #elif (defined DIMENSION_OVERWORLD || defined DIMENSION_END) && !defined SDBF_DIFFUSE && !defined SDBF_HAZE""")
    patch(deferred, "                Color.rgb += get_stars(PlayerPos);",
          "                Color.rgb += starsVisible * get_stars(PlayerPos);")
    patch(deferred, "                    Color.rgb = get_clouds(ViewPosN, PlayerPos, PlayerPosN, SunGlare, Color.rgb, Dither);",
          """                    #ifndef SDBF_NO_CLOUDS
                    Color.rgb = get_clouds(ViewPosN, PlayerPos, PlayerPosN, SunGlare, Color.rgb, Dither);
                    #endif""")
    patch(deferred, "            }\n        #endif\n    }",
          "            }\n            #endif\n        #endif\n    }")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT / "Tricked Shaders.zip")
    parser.add_argument("--photon", type=Path, default=DEFAULT / "photon_v1.4_sdbf.zip")
    parser.add_argument("--output", type=Path, default=DEFAULT / "Tricked Shaders_sdbf.zip")
    args = parser.parse_args()
    build(args.source, args.photon, args.output)
