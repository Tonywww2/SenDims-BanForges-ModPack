import java.nio.file.Path;
import org.objectweb.asm.tree.*;
import static org.objectweb.asm.Opcodes.*;
import static java.util.Objects.requireNonNull;

/** Emberlens 1.8.14. Color converter lifetime and shadow image retention share a pipeline delta. */
public final class PatchColorSpace {
    private static final String IRIS = PatchPipelineRelease.IRIS;
    private static final String BASE = "net/irisshaders/iris/pathways/colorspace/";
    private static final String TYPE = BASE + "ColorSpaceFragmentConverter";
    private static final String SPACE = BASE + "ColorSpace";
    private static final String CONVERTER = "L" + BASE + "ColorSpaceConverter;";
    private static final String REBUILD = "(IIL" + SPACE + ";)V";

    private static MethodNode method(ClassNode c, String name, String desc) {
        return c.methods.stream().filter(m -> m.name.equals(name) && m.desc.equals(desc))
                .findFirst().orElseThrow();
    }

    private static FieldInsnNode colorAssignment(MethodNode rebuild) {
        for (var n : rebuild.instructions)
            if (n instanceof FieldInsnNode f && f.getOpcode() == PUTFIELD
                    && f.owner.equals(TYPE) && f.name.equals("colorSpace")) return f;
        throw new IllegalStateException("No colorSpace assignment");
    }

    private static void patchConverter(ClassNode c) {
        MethodNode rebuild = method(c, "rebuildProgram", REBUILD);
        // At this point rebuildProgram has already destroyed the previous program,
        // FBO and swap texture, and stored the new dimensions and color space.
        // process() returns immediately for SRGB, so it needs none of the three.
        LabelNode allocate = new LabelNode();
        InsnList skip = new InsnList();
        skip.add(new VarInsnNode(ALOAD, 3));
        skip.add(new FieldInsnNode(GETSTATIC, SPACE, "SRGB", "L" + SPACE + ";"));
        skip.add(new JumpInsnNode(IF_ACMPNE, allocate));
        skip.add(new InsnNode(RETURN));
        skip.add(allocate);
        skip.add(new FrameNode(F_SAME, 0, null, 0, null));
        rebuild.instructions.insert(colorAssignment(rebuild), skip);

        // Reuse the same cleanup path for destruction and color changes.
        // Repeated close() sees a null program and never allocates a new one.
        PatchPipelineRelease.require(c.methods.stream().noneMatch(m -> m.name.equals("close")), "Existing close method");
        c.interfaces.add("java/lang/AutoCloseable");
        MethodNode close = new MethodNode(ACC_PUBLIC, "close", "()V", null, null);
        close.visitCode();
        close.visitVarInsn(ALOAD, 0);
        close.visitInsn(ICONST_0);
        close.visitInsn(ICONST_0);
        close.visitFieldInsn(GETSTATIC, SPACE, "SRGB", "L" + SPACE + ";");
        close.visitMethodInsn(INVOKEVIRTUAL, TYPE, "rebuildProgram", REBUILD, false);
        close.visitInsn(RETURN);
        close.visitMaxs(4, 1);
        close.visitEnd();
        c.methods.add(close);
    }

    private static void patchPipeline(ClassNode c) {
        MethodNode destroy = method(c, "destroy", "()V");
        MethodInsnNode finalPass = null;
        for (var n : destroy.instructions)
            if (n instanceof MethodInsnNode m && m.owner.equals("net/irisshaders/iris/pipeline/FinalPassRenderer")
                    && m.name.equals("destroy") && m.desc.equals("()V")) finalPass = m;
        // The pack-owned color-correction implementation is a no-op. An original
        // unpatched converter is also safe if the companion delta is absent.
        LabelNode done = new LabelNode();
        InsnList hook = new InsnList();
        hook.add(new VarInsnNode(ALOAD, 0));
        hook.add(new FieldInsnNode(GETFIELD, IRIS, "colorSpaceConverter", CONVERTER));
        hook.add(new TypeInsnNode(INSTANCEOF, "java/lang/AutoCloseable"));
        hook.add(new JumpInsnNode(IFEQ, done));
        hook.add(new VarInsnNode(ALOAD, 0));
        hook.add(new FieldInsnNode(GETFIELD, IRIS, "colorSpaceConverter", CONVERTER));
        hook.add(new TypeInsnNode(CHECKCAST, "java/lang/AutoCloseable"));
        hook.add(new MethodInsnNode(INVOKEINTERFACE, "java/lang/AutoCloseable", "close", "()V", true));
        hook.add(done);
        hook.add(new FrameNode(F_SAME, 0, null, 0, null));
        destroy.instructions.insert(requireNonNull(finalPass), hook);
    }

    private static void patchShadowImagePattern(ClassNode c) {
        MethodNode classify = method(c, "writtenOnlyByShadowPass",
                "(Lnet/irisshaders/iris/shaderpack/programs/ProgramSet;Ljava/lang/String;)Z");
        // The concat recipe wraps Pattern.quote(imageName) in backspaces.
        // Use regex word boundaries so a skipped shadow frame keeps its voxel map.
        int changes = 0;
        for (var n : classify.instructions) {
            if (n instanceof InvokeDynamicInsnNode concat
                    && concat.bsm.getOwner().equals("java/lang/invoke/StringConcatFactory")
                    && concat.bsm.getName().equals("makeConcatWithConstants")
                    && concat.bsmArgs.length == 1 && "\b\001\b".equals(concat.bsmArgs[0])) {
                concat.bsmArgs[0] = "\\b\001\\b";
                changes++;
            }
        }
        PatchPipelineRelease.require(changes == 1, "Unexpected shadow image pattern");
    }

    public static void main(String[] args) throws Exception {
        Path jar = Path.of(args[0], "mods", PatchPipelineRelease.EMBERLENS);
        Path output = Path.of(args[1]);
        byte[] source = PatchPipelineRelease.checked(jar, TYPE, "3741e1bc81c45685b33853ced30169ded0c274ccd535267fb627af3ef76ea7de");
        ClassNode converter = PatchPipelineRelease.read(source);
        patchConverter(converter);
        PatchPipelineRelease.stagePatched(output, source, converter);
        source = PatchPipelineRelease.checked(jar, IRIS, "d8adc4df53f2c1500e7bff30aea848b32219c781e4fb4213ae25a0205e77791b");
        ClassNode pipeline = PatchPipelineRelease.read(source);
        patchPipeline(pipeline);
        patchShadowImagePattern(pipeline);
        PatchPipelineRelease.stagePatched(output, source, pipeline);
        System.out.println("PASS Emberlens color-space cleanup, shadow image pattern, bytecode and HotAI restart");
    }
}
