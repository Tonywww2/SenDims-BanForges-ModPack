import java.nio.file.Path;
import org.objectweb.asm.ClassWriter;
import org.objectweb.asm.tree.*;
import static org.objectweb.asm.Opcodes.*;

/** Accelerate selected Zenith draws while keeping shadow geometry in its original pass. */
public final class PatchBladeHand {
    private static final String TARGET = "com/tonywww/slashblade_sendims/client/compat/ShaderPackBladeRendering";
    private static final String WRAPPER = TARGET + "$PlainVertexConsumer";
    private static final String HAND = "net/irisshaders/iris/pathways/HandRenderer";
    private static final String CORE = "com/github/argon4w/acceleratedrendering/core/CoreFeature";
    private static final String DISABLE = "sdbfDisableHandBatching";

    private static final String WORLD_OFF = "sdbfDisableWorldBatching";

    private static final String PACKED_OFF = "sdbfDisablePackedVertices";
    private static final String GROUP = "mods/flammpfeil/slashblade/client/renderer/model/obj/GroupObject";
    private static final String FACE = "mods/flammpfeil/slashblade/client/renderer/model/obj/Face";

    private static final String SHADOW_OFF = "sdbfDisableShadowPacking";

    // Emit comparisons at build time. No strings or arrays are built per draw.
    private static void matchGroup(InsnList code, String suffix, LabelNode hit) {
        for (String name : new String[]{"blade", "blade_damaged", "sheath"}) {
            code.add(new LdcInsnNode(name + suffix));
            code.add(new VarInsnNode(ALOAD, 2));
            code.add(new MethodInsnNode(INVOKEVIRTUAL, "java/lang/String", "equals", "(Ljava/lang/Object;)Z", false));
            code.add(new JumpInsnNode(IFNE, hit));
        }
    }

    // Shadow draws may pack vertices, but must never bypass the compatibility wrapper.
    private static MethodNode worldConsumer(boolean packed) {
        var m = packed
                ? new MethodNode(ACC_PUBLIC | ACC_STATIC, "sdbf$allowPacked", "(" + VC + "[Ljava/lang/String;)Z", null, null)
                : new MethodNode(ACC_PRIVATE | ACC_STATIC, "sdbf$worldConsumer", SELECT, null, null);
        String off = packed ? PACKED_OFF : WORLD_OFF;
        var code = m.instructions;
        var start = new LabelNode();
        var keep = new LabelNode();
        var missing = new LabelNode();
        code.add(new FieldInsnNode(GETSTATIC, TARGET, off, "Z"));
        code.add(new JumpInsnNode(IFNE, keep));
        if (packed) {
            code.add(new VarInsnNode(ALOAD, 0));
            code.add(new TypeInsnNode(INSTANCEOF, WRAPPER));
            code.add(new JumpInsnNode(IFEQ, keep));
        }
        // Only single, named groups submitted through tessellateOnly are eligible.
        code.add(new VarInsnNode(ALOAD, 1));
        code.add(new JumpInsnNode(IFNULL, keep));
        code.add(new VarInsnNode(ALOAD, 1));
        code.add(new InsnNode(ARRAYLENGTH));
        code.add(new InsnNode(ICONST_1));
        code.add(new JumpInsnNode(IF_ICMPNE, keep));
        code.add(new VarInsnNode(ALOAD, 1));
        code.add(new InsnNode(ICONST_0));
        code.add(new InsnNode(AALOAD));
        code.add(new VarInsnNode(ASTORE, 2));
        var base = new LabelNode();
        var glow = new LabelNode();
        if (packed) matchGroup(code, "", base);
        matchGroup(code, "_luminous", glow);
        code.add(new JumpInsnNode(GOTO, keep));
        if (packed) {
            code.add(base);
            code.add(new InsnNode(ICONST_0));
            code.add(new VarInsnNode(ISTORE, 3));
            code.add(new JumpInsnNode(GOTO, start));
        }
        code.add(glow);
        if (packed) {
            code.add(new InsnNode(ICONST_1));
            code.add(new VarInsnNode(ISTORE, 3));
        }
        code.add(start);
        code.add(new LdcInsnNode("photon_v1.4_sdbf.zip"));
        code.add(new MethodInsnNode(INVOKESTATIC, "net/irisshaders/iris/Iris", "getCurrentPackName", "()Ljava/lang/String;", false));
        code.add(new MethodInsnNode(INVOKEVIRTUAL, "java/lang/String", "equals", "(Ljava/lang/Object;)Z", false));
        code.add(new JumpInsnNode(IFEQ, keep));
        code.add(new MethodInsnNode(INVOKESTATIC, CORE, "isRenderingHand", "()Z", false));
        code.add(new JumpInsnNode(IFNE, keep));
        code.add(new FieldInsnNode(GETSTATIC, HAND, "INSTANCE", "L" + HAND + ";"));
        code.add(new MethodInsnNode(INVOKEVIRTUAL, HAND, "isActive", "()Z", false));
        code.add(new JumpInsnNode(IFNE, keep));
        code.add(new MethodInsnNode(INVOKESTATIC, "net/irisshaders/iris/shadows/ShadowRenderingState",
                "areShadowsCurrentlyBeingRendered", "()Z", false));
        if (packed) {
            var shadow = new LabelNode();
            var allow = new LabelNode();
            code.add(new JumpInsnNode(IFNE, shadow));
            // Outside shadows retain the original base-only fast path.
            code.add(new VarInsnNode(ILOAD, 3));
            code.add(new JumpInsnNode(IFNE, keep));
            code.add(new JumpInsnNode(GOTO, allow));
            code.add(shadow);
            code.add(new FieldInsnNode(GETSTATIC, TARGET, SHADOW_OFF, "Z"));
            code.add(new JumpInsnNode(IFNE, keep));
            code.add(allow);
            code.add(new InsnNode(ICONST_1));
            code.add(new InsnNode(IRETURN));
        } else {
            code.add(new JumpInsnNode(IFNE, keep));
            code.add(new VarInsnNode(ALOAD, 0));
            code.add(new TypeInsnNode(CHECKCAST, WRAPPER));
            code.add(new FieldInsnNode(GETFIELD, WRAPPER, "delegate", VC));
            code.add(new InsnNode(ARETURN));
        }
        code.add(missing);
        code.add(new InsnNode(POP));
        code.add(new InsnNode(ICONST_1));
        code.add(new FieldInsnNode(PUTSTATIC, TARGET, off, "Z"));
        code.add(keep);
        if (packed) {
            code.add(new InsnNode(ICONST_0));
            code.add(new InsnNode(IRETURN));
        } else {
            code.add(new VarInsnNode(ALOAD, 0));
            code.add(new InsnNode(ARETURN));
        }
        m.tryCatchBlocks.add(new TryCatchBlockNode(start, missing, missing, "java/lang/LinkageError"));
        return m;
    }

    private static MethodNode shouldBatch() {
        var m = new MethodNode(ACC_PRIVATE | ACC_STATIC, "sdbf$batchSolidHand", "()Z", null, null);
        var start = new LabelNode();
        var skip = new LabelNode();
        var missing = new LabelNode();
        var code = m.instructions;
        code.add(new FieldInsnNode(GETSTATIC, TARGET, DISABLE, "Z"));
        code.add(new JumpInsnNode(IFNE, skip));
        code.add(start);
        code.add(new LdcInsnNode("photon_v1.4_sdbf.zip"));
        code.add(new MethodInsnNode(INVOKESTATIC, "net/irisshaders/iris/Iris", "getCurrentPackName", "()Ljava/lang/String;", false));
        code.add(new MethodInsnNode(INVOKEVIRTUAL, "java/lang/String", "equals", "(Ljava/lang/Object;)Z", false));
        code.add(new JumpInsnNode(IFEQ, skip));
        code.add(new MethodInsnNode(INVOKESTATIC, CORE, "isRenderingHand", "()Z", false));
        code.add(new JumpInsnNode(IFEQ, skip));
        code.add(new FieldInsnNode(GETSTATIC, HAND, "INSTANCE", "L" + HAND + ";"));
        code.add(new MethodInsnNode(INVOKEVIRTUAL, HAND, "isActive", "()Z", false));
        code.add(new JumpInsnNode(IFEQ, skip));
        code.add(new FieldInsnNode(GETSTATIC, HAND, "INSTANCE", "L" + HAND + ";"));
        code.add(new MethodInsnNode(INVOKEVIRTUAL, HAND, "isRenderingSolid", "()Z", false));
        code.add(new InsnNode(IRETURN));
        code.add(skip);
        code.add(new InsnNode(ICONST_0));
        code.add(new InsnNode(IRETURN));
        // Optional mods may be missing or may have changed their APIs.
        code.add(missing);
        code.add(new InsnNode(POP));
        code.add(new InsnNode(ICONST_1));
        code.add(new FieldInsnNode(PUTSTATIC, TARGET, DISABLE, "Z"));
        code.add(new InsnNode(ICONST_0));
        code.add(new InsnNode(IRETURN));
        m.tryCatchBlocks.add(new TryCatchBlockNode(start, skip, missing, "java/lang/LinkageError"));
        return m;
    }

    private static final String WAVE = "mods/flammpfeil/slashblade/client/renderer/model/obj/WavefrontObject";
    private static final String MODEL = "slashblade_sendims:model/zenith_final/zenith_final.obj";
    private static final String VC = "Lcom/mojang/blaze3d/vertex/VertexConsumer;";
    private static final String SELECT = "(" + VC + "[Ljava/lang/String;)" + VC;

    // Only this class has nestmate access to PlainVertexConsumer.delegate.
    private static MethodNode selectConsumer() {
        var m = new MethodNode(ACC_PUBLIC | ACC_STATIC, "sdbf$solidHandConsumer", SELECT, null, null);
        var keep = new LabelNode();
        var code = m.instructions;
        code.add(new VarInsnNode(ALOAD, 0));
        code.add(new TypeInsnNode(INSTANCEOF, WRAPPER));
        code.add(new JumpInsnNode(IFEQ, keep));
        code.add(new MethodInsnNode(INVOKESTATIC, TARGET, "sdbf$batchSolidHand", "()Z", false));
        var hand = new LabelNode();
        code.add(new JumpInsnNode(IFNE, hand));
        code.add(new VarInsnNode(ALOAD, 0));
        code.add(new VarInsnNode(ALOAD, 1));
        code.add(new MethodInsnNode(INVOKESTATIC, TARGET, "sdbf$worldConsumer", SELECT, false));
        code.add(new InsnNode(ARETURN));
        code.add(hand);
        code.add(new VarInsnNode(ALOAD, 0));
        code.add(new TypeInsnNode(CHECKCAST, WRAPPER));
        code.add(new FieldInsnNode(GETFIELD, WRAPPER, "delegate", VC));
        code.add(new InsnNode(ARETURN));
        code.add(keep);
        code.add(new VarInsnNode(ALOAD, 0));
        code.add(new InsnNode(ARETURN));
        return m;
    }

    private static MethodNode modelGate() {
        var m = new MethodNode(ACC_PRIVATE, "sdbf$zenithHand", SELECT, null, null);
        var keep = new LabelNode();
        var optional = new LabelNode();
        var missing = new LabelNode();
        var code = m.instructions;
        code.add(new LdcInsnNode(MODEL));
        code.add(new VarInsnNode(ALOAD, 0));
        code.add(new FieldInsnNode(GETFIELD, WAVE, "fileName", "Ljava/lang/String;"));
        code.add(new MethodInsnNode(INVOKEVIRTUAL, "java/lang/String", "equals", "(Ljava/lang/Object;)Z", false));
        code.add(new JumpInsnNode(IFEQ, keep));
        code.add(optional);
        code.add(new VarInsnNode(ALOAD, 1));
        code.add(new VarInsnNode(ALOAD, 2));
        code.add(new MethodInsnNode(INVOKESTATIC, TARGET, "sdbf$solidHandConsumer", SELECT, false));
        code.add(new InsnNode(ARETURN));
        code.add(missing);
        code.add(new InsnNode(POP));
        code.add(keep);
        code.add(new VarInsnNode(ALOAD, 1));
        code.add(new InsnNode(ARETURN));
        m.tryCatchBlocks.add(new TryCatchBlockNode(optional, missing, missing, "java/lang/LinkageError"));
        return m;
    }

    private static void stage(Path output, byte[] original, ClassNode type) throws Exception {
        var writer = new ClassWriter(ClassWriter.COMPUTE_FRAMES);
        type.accept(writer);
        PatchPipelineRelease.stagePatched(output, original, PatchPipelineRelease.read(writer.toByteArray()));
    }

    private static void injectPackedGroup(ClassNode obj) throws Exception {
        String drawDesc = "(L" + GROUP + ";" + VC + "Lcom/mojang/blaze3d/vertex/PoseStack;IILjava/lang/String;[Ljava/lang/String;)V";
        int hooks = 0;
        for (MethodNode m : obj.methods) {
            if (!m.name.equals("tessellateOnly") || !m.desc.endsWith("II[Ljava/lang/String;)V")) continue;
            for (var insn : m.instructions.toArray()) {
                if (!(insn instanceof MethodInsnNode call) || !call.owner.equals(GROUP) || !call.name.equals("render")) continue;
                var extra = new InsnList();
                extra.add(new VarInsnNode(ALOAD, 0));
                extra.add(new FieldInsnNode(GETFIELD, WAVE, "fileName", "Ljava/lang/String;"));
                extra.add(new VarInsnNode(ALOAD, 5));
                m.instructions.insertBefore(call, extra);
                m.instructions.set(call, new MethodInsnNode(INVOKESTATIC, WAVE, "sdbf$drawGroup", drawDesc, false));
                hooks++;
            }
        }
        int methods = 0, guards = 0;
        try (var input = PatchBladeHand.class.getResourceAsStream("/BladeVertex.class")) {
            var template = PatchPipelineRelease.read(input.readAllBytes());
            for (MethodNode m : template.methods) {
                if (!m.name.startsWith("sdbf$")) continue;
                if (m.name.equals("sdbf$drawGroup") && !m.desc.equals(drawDesc)) throw new IllegalStateException(m.desc);
                m.access = ACC_PRIVATE | ACC_STATIC;
                for (var insn : m.instructions) {
                    if (!(insn instanceof MethodInsnNode call) || !call.owner.equals(template.name)) continue;
                    if (call.name.equals("checkWrapper")) {
                        call.owner = TARGET;
                        call.name = "sdbf$allowPacked";
                        guards++;
                    } else if (call.name.equals("sdbf$usePacked")) call.owner = WAVE;
                    else throw new IllegalStateException(call.name);
                }
                obj.methods.add(m);
                methods++;
            }
        }
        if (hooks != 1 || guards != 1 || methods != 2) throw new IllegalStateException("Unexpected packed vertex hooks");
    }

    public static void main(String[] args) throws Exception {
        var mods = Path.of(args[0], "mods");
        var output = Path.of(args[1]);
        var addon = mods.resolve("slashblade_sendims-1.1.10.jar");
        var compat = PatchPipelineRelease.checked(addon, TARGET,
                "0cb64856dda45265bf77095f52277edc973ad407d1fda9afd63914b5808c7df7");
        PatchPipelineRelease.checked(addon, WRAPPER,
                "9e68612b9bd29e913b2acfa61da3f071164243074e65a2691c0b6888db863eba");
        var wave = PatchPipelineRelease.checked(mods.resolve("SlashBladeResharped-1.20.1-1.9.67.jar"), WAVE,
                "1424eaaddee8a6aa2e6f6b1d80febc9cb80da2161e48cccdb02b721081c6c48a");

        var blade = mods.resolve("SlashBladeResharped-1.20.1-1.9.67.jar");
        PatchPipelineRelease.checked(blade, GROUP, "b84bbfc83febab64c03cfdcb5880f41c8b16dbccf1a7d451f1ffb05a38f017b5");
        PatchPipelineRelease.checked(blade, FACE, "ed489511d5ef1b72567bd7d8608390f929a84ecb77429b89e2f16e70f7a66cbb");

        var type = PatchPipelineRelease.read(compat);
        type.fields.add(new FieldNode(ACC_PUBLIC | ACC_STATIC | ACC_VOLATILE, DISABLE, "Z", null, null));
        type.fields.add(new FieldNode(ACC_PUBLIC | ACC_STATIC | ACC_VOLATILE, WORLD_OFF, "Z", null, null));
        type.fields.add(new FieldNode(ACC_PUBLIC | ACC_STATIC | ACC_VOLATILE, PACKED_OFF, "Z", null, null));
        type.fields.add(new FieldNode(ACC_PUBLIC | ACC_STATIC | ACC_VOLATILE, SHADOW_OFF, "Z", null, null));
        type.methods.add(worldConsumer(false));
        type.methods.add(worldConsumer(true));
        type.methods.add(shouldBatch());
        type.methods.add(selectConsumer());
        stage(output, compat, type);

        // The addon's @ModifyVariable at HEAD runs before these original instructions.
        // Decide once per tessellation, not per triangle. Use the actual OBJ, not the held item.
        var obj = PatchPipelineRelease.read(wave);
        var gate = modelGate();
        int count = 0;
        for (MethodNode m : obj.methods) {
            if (!m.name.startsWith("tessellate") || !m.desc.startsWith("(" + VC)) continue;
            var code = new InsnList();
            code.add(new VarInsnNode(ALOAD, 0));
            code.add(new VarInsnNode(ALOAD, 1));
            if (m.name.equals("tessellateOnly") && m.desc.endsWith("II[Ljava/lang/String;)V")) {
                code.add(new VarInsnNode(ALOAD, 5));
            } else {
                code.add(new InsnNode(ACONST_NULL));
            }
            code.add(new MethodInsnNode(INVOKESPECIAL, WAVE, gate.name, SELECT, false));
            code.add(new VarInsnNode(ASTORE, 1));
            m.instructions.insert(code);
            count++;
        }
        if (count != 4) throw new IllegalStateException("Unexpected tessellation methods");
        obj.methods.add(gate);
        injectPackedGroup(obj);
        stage(output, wave, obj);
    }
}
