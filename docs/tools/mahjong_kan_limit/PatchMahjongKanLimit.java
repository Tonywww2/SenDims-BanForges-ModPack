import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.Arrays;
import java.util.HexFormat;
import java.util.List;
import java.util.Map;
import java.util.zip.ZipFile;
import org.badiff.imp.MemoryDiff;
import org.badiff.io.DefaultSerialization;
import org.objectweb.asm.ClassReader;
import org.objectweb.asm.ClassWriter;
import org.objectweb.asm.Label;
import org.objectweb.asm.Opcodes;
import org.objectweb.asm.tree.AbstractInsnNode;
import org.objectweb.asm.tree.ClassNode;
import org.objectweb.asm.tree.FieldInsnNode;
import org.objectweb.asm.tree.InsnList;
import org.objectweb.asm.tree.InsnNode;
import org.objectweb.asm.tree.JumpInsnNode;
import org.objectweb.asm.tree.LabelNode;
import org.objectweb.asm.tree.MethodInsnNode;
import org.objectweb.asm.tree.MethodNode;
import org.objectweb.asm.tree.TypeInsnNode;
import org.objectweb.asm.tree.VarInsnNode;
import org.objectweb.asm.tree.analysis.Analyzer;
import org.objectweb.asm.tree.analysis.BasicVerifier;
import youyihj.hotai.transformers.BytecodeTransformer;
import youyihj.hotai.transformers.DiffTransformer;

/** Builds and verifies the HotAI patch for Riichi Mahjong Forge 0.2.0. */
public final class PatchMahjongKanLimit implements Opcodes {
    private static final String DRIVER = "com/themahjong/driver/TheMahjongDriver";
    private static final String ROUND = "com/themahjong/TheMahjongRound";
    private static final String ACTION = "com/themahjong/driver/PlayerAction";
    private static final String HAS_DORA_SLOT = "sdbf$hasKanDoraSlot";
    private static final String SLOT_DESCRIPTOR = "(L" + ROUND + ";)Z";
    private static final String ORIGINAL_SHA256 = "c07f7b12362fa8e5334714c5b28b46b1d3805f80350b10030debe5585a7e21f9";

    public static void main(String[] args) throws Exception {
        Path root = Path.of(args[0]);
        Path staging = Path.of(args[1]);
        byte[] original;
        try (ZipFile jar = new ZipFile(root.resolve("mods/riichi_mahjong_forge-0.2.0.jar").toFile());
             var stream = jar.getInputStream(jar.getEntry(DRIVER + ".class"))) {
            original = stream.readAllBytes();
        }
        String hash = HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(original));
        require(hash.equals(ORIGINAL_SHA256), "Unexpected Riichi Mahjong Forge driver hash: " + hash);
        ClassNode driver = read(original);
        gateDaiminkanOptions(method(driver, "computeClaimActions"));
        validatePolledClaim(method(driver, "advanceOnce"));
        driver.methods.add(makeDoraSlotCheck());
        byte[] patched = write(driver, ClassWriter.COMPUTE_FRAMES);
        for (MethodNode method : read(patched).methods) {
            new Analyzer<>(new BasicVerifier()).analyze(DRIVER, method);
        }

        Path hotai = staging.resolve("hotai");
        Path replacement = hotai.resolve(DRIVER + ".class");
        Path diffPath = hotai.resolve(DRIVER + ".badiff");
        Files.createDirectories(replacement.getParent());
        Files.write(replacement, patched);
        byte[] first = write(new BytecodeTransformer(hotai, Map.of(DRIVER, patched))
            .transform(read(original), null), 0);
        require(!Files.exists(replacement) && Files.isRegularFile(diffPath), "HotAI did not write the diff");
        MemoryDiff diff = new MemoryDiff();
        try (var stream = Files.newInputStream(diffPath)) {
            diff.deserialize(DefaultSerialization.newInstance(), stream);
        }
        byte[] restarted = write(new DiffTransformer(Map.of(DRIVER, diff)).transform(read(original), null), 0);
        require(Arrays.equals(first, restarted) && Arrays.equals(first, write(read(patched), 0)),
            "HotAI did not restore the patched driver");

        Path testClass = staging.resolve("verified-classes").resolve(DRIVER + ".class");
        Files.createDirectories(testClass.getParent());
        Files.write(testClass, restarted);
        System.out.println("PASS original driver hash, ASM verification and HotAI round trip");
        System.out.println(diffPath);
    }

    private static void gateDaiminkanOptions(MethodNode method) {
        MethodInsnNode combinations = calls(method, DRIVER, "sizeKSubMultisets").stream()
            .filter(call -> call.getPrevious().getOpcode() == ICONST_3).findFirst().orElseThrow();
        AbstractInsnNode load = combinations.getPrevious().getPrevious();
        require(load instanceof VarInsnNode var && var.getOpcode() == ALOAD && var.var == 8,
            "Unexpected matching-tile list");
        AbstractInsnNode preceding = load.getPrevious();
        while (preceding.getOpcode() < 0) preceding = preceding.getPrevious();
        require(preceding instanceof JumpInsnNode && preceding.getOpcode() == IF_ICMPLT,
            "Missing open-kan tile-count condition");
        JumpInsnNode tooFewTiles = (JumpInsnNode) preceding;
        InsnList check = new InsnList();
        check.add(new VarInsnNode(ALOAD, 4)); // round
        check.add(new MethodInsnNode(INVOKESTATIC, DRIVER, HAS_DORA_SLOT, SLOT_DESCRIPTOR, false));
        check.add(new JumpInsnNode(IFEQ, tooFewTiles.label));
        method.instructions.insert(tooFewTiles, check);
    }

    private static void validatePolledClaim(MethodNode method) {
        List<MethodInsnNode> polls = calls(method, DRIVER, "pollSeat");
        require(polls.size() == 3, "Expected a draw poll, a discard poll and a claim poll");
        MethodInsnNode claimPoll = polls.get(2);
        require(claimPoll.getNext() instanceof VarInsnNode store && store.getOpcode() == ASTORE && store.var == 8,
            "Missing claim action assignment");

        // Invalid choices from a player adapter follow the normal Pass path, including claim priority.
        LabelNode keepAction = new LabelNode();
        InsnList check = new InsnList();
        check.add(new InsnNode(DUP));
        check.add(new TypeInsnNode(INSTANCEOF, ACTION + "$Daiminkan"));
        check.add(new JumpInsnNode(IFEQ, keepAction));
        check.add(new VarInsnNode(ALOAD, 0));
        check.add(new MethodInsnNode(INVOKEVIRTUAL, DRIVER, "currentRound", "()L" + ROUND + ";", false));
        check.add(new MethodInsnNode(INVOKESTATIC, DRIVER, HAS_DORA_SLOT, SLOT_DESCRIPTOR, false));
        check.add(new JumpInsnNode(IFNE, keepAction));
        check.add(new InsnNode(POP));
        check.add(new FieldInsnNode(GETSTATIC, ACTION + "$Pass", "INSTANCE", "L" + ACTION + "$Pass;"));
        check.add(keepAction);
        method.instructions.insert(claimPoll, check);
    }

    private static MethodNode makeDoraSlotCheck() {
        MethodNode method = new MethodNode(ACC_PRIVATE | ACC_STATIC, HAS_DORA_SLOT, SLOT_DESCRIPTOR, null, null);
        Label full = new Label();
        method.visitVarInsn(ALOAD, 0);
        method.visitMethodInsn(INVOKEVIRTUAL, ROUND, "revealedDoraCount", "()I", false);
        method.visitVarInsn(ALOAD, 0);
        method.visitMethodInsn(INVOKEVIRTUAL, ROUND, "pendingKanDoraReveals", "()I", false);
        method.visitInsn(IADD);
        method.visitFieldInsn(GETSTATIC, ROUND, "MAX_DORA_INDICATORS", "I");
        method.visitJumpInsn(IF_ICMPGE, full);
        method.visitInsn(ICONST_1);
        method.visitInsn(IRETURN);
        method.visitLabel(full);
        method.visitInsn(ICONST_0);
        method.visitInsn(IRETURN);
        return method;
    }

    private static List<MethodInsnNode> calls(MethodNode method, String owner, String name) {
        return Arrays.stream(method.instructions.toArray()).filter(MethodInsnNode.class::isInstance)
            .map(MethodInsnNode.class::cast).filter(call -> call.owner.equals(owner) && call.name.equals(name)).toList();
    }

    private static MethodNode method(ClassNode type, String name) {
        return type.methods.stream().filter(method -> method.name.equals(name)).findFirst().orElseThrow();
    }

    private static ClassNode read(byte[] bytes) {
        ClassNode type = new ClassNode();
        new ClassReader(bytes).accept(type, 0);
        return type;
    }

    private static byte[] write(ClassNode type, int flags) {
        ClassWriter writer = new ClassWriter(flags);
        type.accept(writer);
        return writer.toByteArray();
    }

    private static void require(boolean condition, String message) {
        if (!condition) throw new IllegalStateException(message);
    }
}
