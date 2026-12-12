import java.nio.file.Path;
import org.objectweb.asm.ClassWriter;
import org.objectweb.asm.tree.*;
import static org.objectweb.asm.Opcodes.*;

/** Reuse a smooth tangent only within one call to the triangle branch of finishPolygon. */
public final class PatchTriangleTangents {
    static final String MIXIN = "net/irisshaders/iris/mixin/vertices/MixinBufferBuilder";
    static final String HELPER = "net/irisshaders/iris/vertices/NormalHelper";
    static final String METHOD = "iris$finishPolygon";

    static byte[] source(Path root) throws Exception {
        var jar = root.resolve("mods/emberlens-mc1.20.1-1.8.13.jar");
        // Reuse is valid only for the verified normal decoding, read-only view and tangent formula.
        PatchPipelineRelease.checked(jar, HELPER,
                "19ad2def2cda79b878b266b4e50c8cd250bb98a5338fdeb66f8c42dbe4a598da");
        PatchPipelineRelease.checked(jar, "net/irisshaders/iris/vertices/NormI8",
                "d865bfd0c3bbc096007e708dbee6549d4bd3c46280485df37cc3207ea931b8ed");
        PatchPipelineRelease.checked(jar, "net/irisshaders/iris/vertices/BufferBuilderPolygonView",
                "bbc5dcc1d32f8a929219982595cca42a39c0eba5e8aaa7f5fa996b575773b7a5");
        return PatchPipelineRelease.checked(jar, MIXIN,
                "57c622589563899df3c4453e57f13066b565e7642cb802430ff499c486e1c225");
    }

    static MethodNode polygon(ClassNode owner) {
        return owner.methods.stream().filter(m -> m.name.equals(METHOD)
                && m.desc.equals("(Ljava/nio/ByteBuffer;ILnet/irisshaders/iris/vertices/ExtendedVertexLayout;I)V"))
                .findFirst().orElseThrow();
    }

    private static VarInsnNode store(MethodNode method, int index) {
        for (var insn : method.instructions)
            if (insn instanceof VarInsnNode var && var.var == index && var.getOpcode() == ISTORE) return var;
        throw new IllegalStateException("Missing local " + index);
    }

    static void patch(ClassNode owner) {
        MethodNode method = polygon(owner);
        // In this version the triangle loop uses 11 as its index, 13 as its packed
        // normal and 14 as its tangent. The subsequent quad branch reuses these slots.
        var begin = store(method, 11);
        var packed = store(method, 13);
        var result = store(method, 14);
        if (!(packed.getPrevious() instanceof MethodInsnNode read && read.name.equals("getInt"))
                || !(result.getPrevious() instanceof MethodInsnNode calc && calc.owner.equals(HELPER)
                    && calc.name.equals("computeTangentSmooth")))
            throw new IllegalStateException("Unexpected triangle loop");

        // Always miss on the first vertex. NormI8.unpackX/Y/Z only use the low 24 bits.
        int previous = method.maxLocals++;
        var init = new InsnList();
        init.add(new InsnNode(ICONST_M1));
        init.add(new VarInsnNode(ISTORE, previous));
        init.add(new InsnNode(ICONST_0));
        init.add(new VarInsnNode(ISTORE, result.var));
        method.instructions.insert(begin, init);

        // Positions and UVs do not change while finishing this triangle.
        // Reuse local 14 on a hit, leaving all existing buffer writes intact.
        var write = new LabelNode();
        var guard = new InsnList();
        guard.add(new VarInsnNode(ILOAD, packed.var));
        guard.add(new LdcInsnNode(0x00ffffff));
        guard.add(new InsnNode(IAND));
        guard.add(new VarInsnNode(ISTORE, packed.var));
        guard.add(new VarInsnNode(ILOAD, packed.var));
        guard.add(new VarInsnNode(ILOAD, previous));
        guard.add(new JumpInsnNode(IF_ICMPEQ, write));
        guard.add(new VarInsnNode(ILOAD, packed.var));
        guard.add(new VarInsnNode(ISTORE, previous));
        method.instructions.insert(packed, guard);
        method.instructions.insert(result, write);
    }

    static void stage(Path output, byte[] input, ClassNode node) throws Exception {
        var writer = new ClassWriter(ClassWriter.COMPUTE_FRAMES);
        node.accept(writer);
        PatchPipelineRelease.stagePatched(output, input, PatchPipelineRelease.read(writer.toByteArray()));
    }

    public static void main(String[] args) throws Exception {
        var input = source(Path.of(args[0]));
        var owner = PatchPipelineRelease.read(input);
        patch(owner);
        stage(Path.of(args[1]), input, owner);
    }
}
