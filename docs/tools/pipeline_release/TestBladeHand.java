import java.nio.file.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;
import static org.objectweb.asm.Opcodes.*;

/** Exercise the restored hand and world selectors without loading a Minecraft instance. */
public final class TestBladeHand extends ClassLoader {
    private static final String COMPAT = "com/tonywww/slashblade_sendims/client/compat/ShaderPackBladeRendering";
    private static final String OBJ = "mods/flammpfeil/slashblade/client/renderer/model/obj/WavefrontObject";
    private static final String MODEL = "slashblade_sendims:model/zenith_final/zenith_final.obj";
    private static final String PACK = "photon_v1.4_sdbf.zip";
    private static final String VC = "com/mojang/blaze3d/vertex/VertexConsumer";
    private static final String IRIS = "net/irisshaders/iris/Iris";
    private static final String HAND = "net/irisshaders/iris/pathways/HandRenderer";
    private static final String CORE = "com/github/argon4w/acceleratedrendering/core/CoreFeature";

    private static final String SHADOW = "net/irisshaders/iris/shadows/ShadowRenderingState";

    private static ClassNode stub(String name) {
        var node = new ClassNode();
        node.visit(V17, ACC_PUBLIC, name, null, "java/lang/Object", null);
        var init = node.visitMethod(ACC_PUBLIC, "<init>", "()V", null, null);
        init.visitCode();
        init.visitVarInsn(ALOAD, 0);
        init.visitMethodInsn(INVOKESPECIAL, "java/lang/Object", "<init>", "()V", false);
        init.visitInsn(RETURN);
        init.visitMaxs(1, 1);
        init.visitEnd();
        return node;
    }

    private Class<?> loadStub(ClassNode node) {
        var writer = new ClassWriter(0);
        node.accept(writer);
        byte[] bytes = writer.toByteArray();
        return defineClass(null, bytes, 0, bytes.length);
    }

    private static void copyMethods(Path verified, ClassNode node, int expected) throws Exception {
        var source = PatchPipelineRelease.read(Files.readAllBytes(verified.resolve(node.name + ".class")));
        var methods = source.methods.stream().filter(m -> m.name.startsWith("sdbf$") && !m.name.equals("sdbf$drawGroup")).toList();
        if (methods.size() != expected) throw new AssertionError(node.name);
        node.methods.addAll(methods);
    }

    private static void getter(ClassNode n, String name, boolean instance, boolean text) {
        String desc = text ? "Ljava/lang/String;" : "Z";
        n.visitField(ACC_PUBLIC | ACC_STATIC, name, desc, null, null);
        var m = n.visitMethod(ACC_PUBLIC | (instance ? 0 : ACC_STATIC), name, "()" + desc, null, null);
        m.visitCode();
        m.visitFieldInsn(GETSTATIC, n.name, name, desc);
        m.visitInsn(text ? ARETURN : IRETURN);
        m.visitMaxs(1, instance ? 1 : 0);
        m.visitEnd();
    }

    private void run(Path verified, String missing) throws Exception {
        var consumer = loadStub(stub(VC));
        var plain = stub(COMPAT + "$PlainVertexConsumer");
        plain.superName = VC;
        for (var insn : plain.methods.get(0).instructions)
            if (insn instanceof MethodInsnNode call) call.owner = VC;
        plain.visitField(ACC_PUBLIC, "delegate", "L" + VC + ";", null, null);
        var wrapper = loadStub(plain);
        Object raw = consumer.getConstructor().newInstance();
        Object wrapped = wrapper.getConstructor().newInstance();
        wrapper.getField("delegate").set(wrapped, raw);

        var iris = stub(IRIS);
        getter(iris, "getCurrentPackName", false, true);
        var api = loadStub(iris);
        var hand = stub(HAND);
        getter(hand, "isActive", true, false);
        getter(hand, "isRenderingSolid", true, false);
        hand.visitField(ACC_PUBLIC | ACC_STATIC, "INSTANCE", "L" + HAND + ";", null, null);
        var renderer = loadStub(hand);
        renderer.getField("INSTANCE").set(null, renderer.getConstructor().newInstance());
        var ar = stub(CORE);
        getter(ar, "isRenderingHand", false, false);
        var core = missing.equals(CORE) ? null : loadStub(ar);
        var shadowApi = stub(SHADOW);
        getter(shadowApi, "areShadowsCurrentlyBeingRendered", false, false);
        var shadow = missing.equals(SHADOW) ? null : loadStub(shadowApi);
        var guard = stub(COMPAT);
        guard.visitField(ACC_PUBLIC | ACC_STATIC, "sdbfDisableHandBatching", "Z", null, null);
        guard.visitField(ACC_PUBLIC | ACC_STATIC, "sdbfDisableWorldBatching", "Z", null, null);
        guard.visitField(ACC_PUBLIC | ACC_STATIC, "sdbfDisablePackedVertices", "Z", null, null);
        guard.visitField(ACC_PUBLIC | ACC_STATIC, "sdbfDisableShadowPacking", "Z", null, null);
        copyMethods(verified, guard, 4);
        var compat = missing.equals(COMPAT) ? null : loadStub(guard);
        var obj = stub(OBJ);
        obj.visitField(ACC_PUBLIC, "fileName", "Ljava/lang/String;", null, null);
        copyMethods(verified, obj, 2);
        var wave = loadStub(obj);
        var model = wave.getConstructor().newInstance();
        var select = wave.getDeclaredMethod("sdbf$zenithHand", consumer, String[].class);
        select.setAccessible(true);
        var packed = wave.getDeclaredMethod("sdbf$usePacked", consumer, String[].class, String.class);
        packed.setAccessible(true);
        String[][] groups = {
            {"blade_luminous"}, {"sheath_luminous"}, {"blade_damaged_luminous"},
            {"blade"}, {"sheath"}, {"blade_damaged"}, {"item_blade_luminous"},
            {"sheath_luminous", "sheath"}, {}, null, {null}, {"unrelated_luminous"}
        };
        for (int i = 0; i < 2048; i++) {
            wave.getField("fileName").set(model, (i & 1) == 0 ? MODEL : "slashblade:model/yamato.obj");
            api.getField("getCurrentPackName").set(null, (i & 2) == 0 ? PACK : "other.zip");
            if (core != null) core.getField("isRenderingHand").setBoolean(null, (i & 4) == 0);
            renderer.getField("isActive").setBoolean(null, (i & 8) == 0);
            renderer.getField("isRenderingSolid").setBoolean(null, (i & 16) == 0);
            if (compat != null) compat.getField("sdbfDisableHandBatching").setBoolean(null, (i & 32) != 0);
            if (shadow != null) shadow.getField("areShadowsCurrentlyBeingRendered").setBoolean(null, (i & 128) != 0);
            if (compat != null) compat.getField("sdbfDisableWorldBatching").setBoolean(null, (i & 256) != 0);
            if (compat != null) compat.getField("sdbfDisablePackedVertices").setBoolean(null, (i & 512) != 0);
            if (compat != null) compat.getField("sdbfDisableShadowPacking").setBoolean(null, (i & 1024) != 0);
            Object input = (i & 64) == 0 ? wrapped : raw;
            boolean handSelected = (i & 127) == 0 && (missing.isEmpty() || missing.equals(SHADOW));
            boolean world = (i & (1|2|4|8|64|128|256)) == (4|8) && missing.isEmpty();
            for (int j = 0; j < groups.length; j++) {
                boolean inShadow = (i & 128) != 0;
                boolean eligibleGroup = inShadow ? (i & 1024) == 0 && j <= 5 : j >= 3 && j <= 5;
                boolean fast = (i & (1|2|4|8|64|512)) == (4|8) && missing.isEmpty() && eligibleGroup;
                if ((boolean) packed.invoke(null, input, groups[j], wave.getField("fileName").get(model)) != fast)
                    throw new AssertionError(missing + " packed case " + i + " group " + j);
                Object expected = handSelected || (world && j < 3) ? raw : input;
                if (select.invoke(model, input, groups[j]) != expected)
                    throw new AssertionError(missing + " case " + i + " group " + j);
            }
        }
    }

    public static void main(String[] args) throws Exception {
        for (String missing : new String[]{"", CORE, COMPAT, SHADOW}) new TestBladeHand().run(Path.of(args[0]), missing);
        System.out.println("Blade selection: 98304 cases passed (two decisions each)");
    }
}
