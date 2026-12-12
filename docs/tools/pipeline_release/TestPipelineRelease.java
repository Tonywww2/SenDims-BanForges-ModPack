import java.lang.reflect.Method;
import java.nio.file.*;
import java.util.Map;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;
import static org.objectweb.asm.Opcodes.*;

/** Executes both actual HotAI-restored methods under -Xverify:all with local graphics stubs. */
public final class TestPipelineRelease extends ClassLoader {
    private static final String I = "net/irisshaders/iris/";
    private static final String PIPELINE = I + "pipeline/WorldRenderingPipeline";
    private static final String FRAMEBUFFER = I + "gl/framebuffer/GlFramebuffer";

    private Class<?> define(byte[] bytes) {
        return defineClass(null, bytes, 0, bytes.length);
    }
    private ClassWriter stub(String name) {
        ClassWriter w = new ClassWriter(ClassWriter.COMPUTE_MAXS);
        w.visit(V17, ACC_PUBLIC, name, null, "java/lang/Object", null);
        MethodVisitor m = w.visitMethod(ACC_PUBLIC, "<init>", "()V", null, null);
        m.visitCode();
        m.visitVarInsn(ALOAD, 0);
        m.visitMethodInsn(INVOKESPECIAL, "java/lang/Object", "<init>", "()V", false);
        m.visitInsn(RETURN);
        m.visitMaxs(0, 0);
        m.visitEnd();
        return w;
    }
    private static void check(boolean ok, String message) {
        if (!ok) throw new AssertionError(message);
    }
    public static void main(String[] args) throws Exception {
        new TestPipelineRelease().run(Path.of(args[0]).resolve("verified"));
    }

    private void run(Path dir) throws Exception {
        ClassWriter api = new ClassWriter(0);
        api.visit(V17, ACC_PUBLIC | ACC_ABSTRACT | ACC_INTERFACE, PIPELINE, null, "java/lang/Object", null);
        define(api.toByteArray());
        Class<?> callback = define(stub(PatchPipelineRelease.CALLBACK).toByteArray());
        Class<?> programs = define(stub(I + "shaderpack/programs/ProgramSet").toByteArray());
        define(stub("net/minecraft/client/renderer/ShaderInstance").toByteArray());
        ClassWriter set = stub("com/google/common/collect/ImmutableSet");
        MethodVisitor m = set.visitMethod(ACC_PUBLIC, "contains", "(Ljava/lang/Object;)Z", null, null);
        m.visitCode();
        m.visitInsn(ICONST_0);
        m.visitInsn(IRETURN);
        m.visitMaxs(0, 0);
        m.visitEnd();
        Class<?> flipped = define(set.toByteArray());
        ClassWriter framebuffer = stub(FRAMEBUFFER);
        framebuffer.visitField(ACC_PUBLIC | ACC_STATIC, "binds", "I", null, null).visitEnd();
        m = framebuffer.visitMethod(ACC_PUBLIC, "bind", "()V", null, null);
        m.visitCode();
        m.visitFieldInsn(GETSTATIC, FRAMEBUFFER, "binds", "I");
        m.visitInsn(ICONST_1);
        m.visitInsn(IADD);
        m.visitFieldInsn(PUTSTATIC, FRAMEBUFFER, "binds", "I");
        m.visitInsn(RETURN);
        m.visitMaxs(0, 0);
        m.visitEnd();
        Class<?> gl = define(framebuffer.toByteArray());
        ClassWriter targets = stub(I + "targets/RenderTargets");
        for (String name : new String[]{"Main", "Alt"}) {
            m = targets.visitMethod(ACC_PUBLIC, "createFramebufferWritingTo" + name, "([I)L" + FRAMEBUFFER + ";", null, null);
            m.visitCode();
            m.visitTypeInsn(NEW, FRAMEBUFFER);
            m.visitInsn(DUP);
            m.visitMethodInsn(INVOKESPECIAL, FRAMEBUFFER, "<init>", "()V", false);
            m.visitInsn(ARETURN);
            m.visitMaxs(0, 0);
            m.visitEnd();
        }
        Class<?> renderer = define(targets.toByteArray());

        Class<?> compat = define(Files.readAllBytes(dir.resolve(PatchPipelineRelease.COMPAT + ".class")));
        ClassNode mixin = PatchPipelineRelease.read(Files.readAllBytes(dir.resolve(PatchPipelineRelease.MIXIN + ".class")));
        // A real target implements WorldRenderingPipeline. Supply just this identity to the mixin in the fixture.
        mixin.interfaces.add(PIPELINE);
        mixin.access &= ~ACC_ABSTRACT;
        Class<?> type = define(PatchPipelineRelease.write(mixin));
        var map = compat.getDeclaredField(PatchPipelineRelease.BINDERS);
        map.setAccessible(true);
        Map<?, ?> entries = (Map<?, ?>)map.get(null);
        Method create = type.getDeclaredMethod("derenderpatcher$createPipelineWriteTargets", programs, callback);
        Method release = type.getDeclaredMethod(PatchPipelineRelease.HOOK, callback);
        create.setAccessible(true);
        release.setAccessible(true);
        Object[] instances = new Object[7];
        for (int i = 0; i < instances.length; ++i) {
            Object instance = instances[i] = type.getConstructor().newInstance();
            for (String field : new String[]{"renderTargets", "flippedAfterPrepare", "flippedAfterTranslucent"}) {
                var f = type.getDeclaredField(field);
                f.setAccessible(true);
                f.set(instance, (field.startsWith("flipped") ? flipped : renderer).getConstructor().newInstance());
            }
            create.invoke(instance, null, null);
        }
        check(entries.size() == 7, "Setup did not register all seven callbacks");
        for (int i = 0; i < 6; ++i) {
            release.invoke(instances[i], new Object[]{null});
            release.invoke(instances[i], new Object[]{null});
            check(entries.size() == 6 - i && !entries.containsKey(instances[i]), "Incorrect or repeated cleanup");
        }
        Object active = instances[6];
        for (boolean before : new boolean[]{true, false}) {
            type.getField("isBeforeTranslucent").setBoolean(active, before);
            ((Runnable) entries.get(active)).run();
        }
        check(gl.getField("binds").getInt(null) == 2, "Active callback no longer binds");
        release.invoke(active, new Object[]{null});
        check(entries.isEmpty(), "Remaining pipeline retained after teardown");
        System.out.println("PASS 7 callbacks -> 1 active -> 0, duplicate removal and both live bind phases");
    }
}
