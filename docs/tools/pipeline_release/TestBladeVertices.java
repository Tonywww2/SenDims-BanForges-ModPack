import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import mods.flammpfeil.slashblade.client.renderer.model.obj.*;
import net.caffeinemc.mods.sodium.api.math.MatrixHelper;
import org.joml.Matrix4f;
import org.objectweb.asm.ClassWriter;
import java.io.*;
import java.lang.reflect.Method;
import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import static org.objectweb.asm.Opcodes.*;

/** Compare the installed mod's GroupObject.render with the method recovered from the HotAI diff. */
public final class TestBladeVertices extends ClassLoader implements VertexConsumer {
    private static final String WAVE = "mods/flammpfeil/slashblade/client/renderer/model/obj/WavefrontObject";
    private final int[] words = new int[14 * 20000];
    private int size, cursor, packed;

    private void value(int i) {
        if (cursor < 0) words[size++] = i;
        else if (cursor >= size || words[cursor++] != i)
            throw new AssertionError("Different value at vertex " + ((cursor-1)/14) + " component " + ((cursor-1)%14));
    }
    private void number(float f) { value(Float.floatToRawIntBits(f)); }

    public VertexConsumer m_252986_(Matrix4f m, float x, float y, float z) {
        number(MatrixHelper.transformPositionX(m,x,y,z));
        number(MatrixHelper.transformPositionY(m,x,y,z));
        number(MatrixHelper.transformPositionZ(m,x,y,z));
        return this;
    }
    public VertexConsumer m_6122_(int r,int g,int b,int a) { value(r); value(g); value(b); value(a); return this; }
    public VertexConsumer m_7421_(float u,float v) { number(u); number(v); return this; }
    public VertexConsumer m_86008_(int overlay) { value(overlay); return this; }
    public VertexConsumer m_85969_(int light) { value(light); return this; }
    public VertexConsumer m_5601_(float x,float y,float z) { number(x); number(y); number(z); return this; }
    public void m_5752_() {}
    public void m_5954_(float x,float y,float z,float r,float g,float b,float a,float u,float v,
                        int overlay,int light,float nx,float ny,float nz) {
        packed++;
        number(x); number(y); number(z);
        m_6122_((int)(r*255), (int)(g*255), (int)(b*255), (int)(a*255));
        m_7421_(u,v); m_86008_(overlay); m_85969_(light); m_5601_(nx,ny,nz);
    }

    private Method emitter(Path verified) throws Exception {
        var source = PatchPipelineRelease.read(Files.readAllBytes(verified.resolve(WAVE + ".class")));
        var writer = new ClassWriter(0);
        writer.visit(V17, ACC_PUBLIC, WAVE, null, "java/lang/Object", null);
        // Isolate the data path. TestBladeHand separately exercises the real guard.
        var allow = writer.visitMethod(ACC_PRIVATE | ACC_STATIC, "sdbf$usePacked",
                "(Lcom/mojang/blaze3d/vertex/VertexConsumer;[Ljava/lang/String;Ljava/lang/String;)Z", null, null);
        allow.visitCode(); allow.visitInsn(ICONST_1); allow.visitInsn(IRETURN); allow.visitMaxs(1,3); allow.visitEnd();
        var draw = source.methods.stream().filter(m -> m.name.equals("sdbf$drawGroup")).findFirst().orElseThrow();
        draw.access = ACC_PUBLIC | ACC_STATIC;
        draw.accept(writer);
        byte[] bytes = writer.toByteArray();
        return defineClass(null, bytes, 0, bytes.length).getMethod(draw.name,
                GroupObject.class, VertexConsumer.class, PoseStack.class, int.class, int.class, String.class, String[].class);
    }

    private static List<GroupObject> groups(Path addon) throws IOException {
        List<GroupObject> groups = new ArrayList<>();
        List<Vertex> points = new ArrayList<>(), normals = new ArrayList<>();
        List<TextureCoordinate> uv = new ArrayList<>();
        try (var zip = new ZipFile(addon.toFile());
             var reader = new BufferedReader(new InputStreamReader(zip.getInputStream(
                     zip.getEntry("assets/slashblade_sendims/model/zenith_final/zenith_final.obj")), java.nio.charset.StandardCharsets.UTF_8))) {
            GroupObject group = null;
            String line;
            while ((line = reader.readLine()) != null) {
                var s = line.trim().split("\\s+");
                switch (s[0]) {
                    case "v", "vn" -> (s[0].equals("v") ? points : normals).add(
                            new Vertex(Float.parseFloat(s[1]), Float.parseFloat(s[2]), Float.parseFloat(s[3])));
                    case "vt" -> uv.add(new TextureCoordinate(Float.parseFloat(s[1]), 1-Float.parseFloat(s[2])));
                    case "g" -> {
                        group = null;
                        if (Set.of("blade", "blade_damaged", "sheath",
                                "blade_luminous", "blade_damaged_luminous", "sheath_luminous").contains(s[1])) {
                            group = new GroupObject(s[1]);
                            groups.add(group);
                        }
                    }
                    case "f" -> {
                        if (group == null) break;
                        var f = new Face();
                        int count = s.length - 1;
                        f.vertices = new Vertex[count];
                        f.textureCoordinates = new TextureCoordinate[count];
                        f.vertexNormals = new Vertex[count];
                        for (int j = 0; j < count; j++) {
                            var a = s[j+1].split("/");
                            f.vertices[j] = points.get(Integer.parseInt(a[0])-1);
                            f.textureCoordinates[j] = uv.get(Integer.parseInt(a[1])-1);
                            f.vertexNormals[j] = normals.get(Integer.parseInt(a[2])-1);
                        }
                        f.faceNormal = f.vertexNormals[0];
                        f.initTexSigns();
                        group.faces.add(f);
                    }
                }
            }
        }
        if (groups.size() != 6 || groups.stream().anyMatch(g -> g.faces.isEmpty())) throw new AssertionError();
        return groups;
    }

    private int compare(Method draw, GroupObject group, PoseStack stack, int color, int light, boolean fast) throws Exception {
        size = 0; cursor = -1; packed = 0;
        group.render(this, stack, light, color);
        cursor = 0;
        draw.invoke(null, group, this, stack, light, color, "model", new String[]{group.name});
        if (cursor == 0 || cursor != size || packed != (fast ? size/14 : 0)) throw new AssertionError(group.name);
        return size/14;
    }

    public static void main(String[] args) throws Exception {
        var test = new TestBladeVertices();
        var draw = test.emitter(Path.of(args[0]));
        var groups = groups(Path.of(args[1]));
        var stack = new PoseStack();
        var random = new Random(94733);
        int total = 0;
        for (int i=0; i<16; i++) {
            if (i > 0) {
                var m = stack.pose.m_252922_().identity().translate(i, -0.5f, 3f).rotateXYZ(
                        random.nextFloat()*6, random.nextFloat()*6, random.nextFloat()*6).scale(0.00625f, 0.075f, -0.5f);
                m.normal(stack.pose.m_252943_());
                Face.setUvOperator(0.5f, -1f, 0.25f, random.nextFloat());
            }
            for (var group : groups)
                total += test.compare(draw, group, stack, i==0 ? -1 : random.nextInt(), random.nextInt(), true);
        }
        var group = groups.get(0);
        var f = group.faces.get(0);
        f.vertexNormals = null;
        f.textureCoordinates = null;
        f.faceNormal = new Vertex(0,0,0);
        total += test.compare(draw, group, stack, 0, 0, true);
        Face.setAlphaOverride(Face.alphaOverrideYZZ);
        int fallback = 0;
        for (var entry : groups) fallback += test.compare(draw, entry, stack, 0x80ff00ff, 0xf000f0, false);
        System.out.println("Matched " + total + " packed vertices and " + fallback + " alpha fallback vertices");
    }
}
