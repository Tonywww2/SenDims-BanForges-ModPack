import java.lang.invoke.MethodHandles;
import java.nio.*;
import java.nio.file.*;
import java.util.*;
import net.irisshaders.iris.vertices.NormalHelper;
import net.irisshaders.iris.vertices.views.*;
import org.joml.Vector3f;
import org.objectweb.asm.*;
import org.objectweb.asm.commons.*;
import org.objectweb.asm.tree.*;
import static org.objectweb.asm.Opcodes.*;

/** Run the original and recovered finishPolygon bodies without starting OpenGL. */
public final class TestTriangleTangents {
    private static final String PREFIX = "net/irisshaders/iris/vertices/";
    private static int calls;

    public static int counted(float x, float y, float z, TriView polygon) {
        calls++;
        return NormalHelper.computeTangentSmooth(x, y, z, polygon);
    }

    public static final class Layout {
        public int vertexSize, normalOffset, midTextureOffset, tangentOffset;
        Layout(int size, int normal, int mid, int tangent) {
            vertexSize = size;
            normalOffset = normal;
            midTextureOffset = mid;
            tangentOffset = tangent;
        }
    }

    // Same vertex offsets as BufferBuilderPolygonView, using checked reads for the test.
    public static final class View implements QuadView {
        private ByteBuffer data;
        private int base, stride;
        public void setup(ByteBuffer buf, int end, int step, int count) {
            data = buf;
            stride = step;
            base = end - step * count;
        }
        public float x(int i) { return data.getFloat(base + i*stride); }
        public float y(int i) { return data.getFloat(base + i*stride + 4); }
        public float z(int i) { return data.getFloat(base + i*stride + 8); }
        public float u(int i) { return data.getFloat(base + i*stride + 16); }
        public float v(int i) { return data.getFloat(base + i*stride + 20); }
    }

    public abstract static class Runner {
        public final View polygon = new View();
        public final Vector3f normal = new Vector3f();
        public abstract void finish(ByteBuffer data, int end, Layout layout, int count);
    }

    static Runner runner(byte[] bytes, String name) throws Exception {
        var method = PatchTriangleTangents.polygon(PatchPipelineRelease.read(bytes));
        // Switch only the environment types, leaving all arithmetic and branching intact.
        var map = new SimpleRemapper(Map.of(
                PatchTriangleTangents.MIXIN, name,
                PREFIX + "ExtendedVertexLayout", Type.getInternalName(Layout.class),
                PREFIX + "BufferBuilderPolygonView", Type.getInternalName(View.class)));
        var w = new ClassWriter(ClassWriter.COMPUTE_FRAMES);
        String parent = Type.getInternalName(Runner.class);
        w.visit(V17, ACC_PUBLIC, name, null, parent, null);
        var init = w.visitMethod(ACC_PUBLIC, "<init>", "()V", null, null);
        init.visitCode();
        init.visitVarInsn(ALOAD, 0);
        init.visitMethodInsn(INVOKESPECIAL, parent, "<init>", "()V", false);
        init.visitInsn(RETURN);
        init.visitMaxs(1, 1);
        init.visitEnd();
        for (var insn : method.instructions) {
            if (insn instanceof MethodInsnNode call && call.name.equals("computeTangentSmooth")) {
                call.owner = Type.getInternalName(TestTriangleTangents.class);
                call.name = "counted";
            }
        }
        var body = w.visitMethod(ACC_PUBLIC, "finish", map.mapMethodDesc(method.desc), null, null);
        method.accept(new MethodRemapper(body, map));
        w.visitEnd();
        var type = MethodHandles.lookup().defineClass(w.toByteArray());
        return (Runner) type.getConstructor().newInstance();
    }

    public static void main(String[] args) throws Exception {
        var original = runner(PatchTriangleTangents.source(Path.of(args[0])), "OriginalFinish");
        var file = Path.of(args[1], "verified", PatchTriangleTangents.MIXIN + ".class");
        var candidate = runner(Files.readAllBytes(file), "CandidateFinish");
        var random = new Random(0x73646266);
        Layout[] layouts = {new Layout(56, 32, 42, 50), new Layout(52, 28, 40, 48), new Layout(64, 32, 44, 52)};
        byte[] seed = new byte[384];
        var input = ByteBuffer.wrap(seed).order(ByteOrder.nativeOrder());
        var a = ByteBuffer.allocateDirect(seed.length).order(ByteOrder.nativeOrder());
        var b = ByteBuffer.allocateDirect(seed.length).order(ByteOrder.nativeOrder());
        int full = 0, reduced = 0;
        for (int test = 0; test < 72000; test++) {
            random.nextBytes(seed);
            var layout = layouts[test % layouts.length];
            int count = test % 9 == 8 ? 4 : 3;
            int start = 4 * (test % 12);
            int end = start + layout.vertexSize * count;
            int nx = random.nextInt(), ny = random.nextInt();
            int previous = -1, expected = 0;
            for (int i = 0; i < count; i++) {
                int pos = start + i * layout.vertexSize;
                int normal = switch (test % 9) {
                    case 0 -> nx;
                    case 1 -> (nx & 0xffffff) | (random.nextInt() << 24);
                    case 2 -> i == 2 ? ny : nx;
                    case 3 -> i == 0 ? ny : nx;
                    case 4 -> i == 1 ? ny : nx;
                    case 5 -> -1;
                    case 6 -> 0;
                    default -> random.nextInt();
                };
                input.putInt(pos + layout.normalOffset, normal);
                for (int j = 0; j < 3; j++) input.putFloat(pos + 4*j, test % 13 == 0 ? 1 : random.nextFloat()*80 - 40);
                input.putFloat(pos + 16, test % 7 == 0 ? 0 : random.nextFloat());
                input.putFloat(pos + 20, test % 7 == 0 ? 0 : random.nextFloat());
                if (count == 3 && (normal & 0xffffff) != previous) expected++;
                previous = normal & 0xffffff;
            }
            a.clear().put(seed).flip();
            b.clear().put(seed).flip();
            calls = 0;
            original.finish(a, end, layout, count);
            if (calls != (count == 3 ? 3 : 0)) throw new AssertionError("Reference calls at " + test);
            full += calls;
            calls = 0;
            candidate.finish(b, end, layout, count);
            if (calls != expected) throw new AssertionError("Candidate calls at " + test);
            reduced += calls;
            int diff = a.mismatch(b);
            if (diff != -1) throw new AssertionError("Sample " + test + ", mismatch at byte " + diff);
        }
        System.out.println("72000 polygon buffers identical, smooth tangent calls " + full + " -> " + reduced);
    }
}
