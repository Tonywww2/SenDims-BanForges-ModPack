import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.Arrays;
import java.util.HexFormat;
import java.util.Map;
import java.util.jar.JarFile;
import org.badiff.imp.MemoryDiff;
import org.badiff.io.DefaultSerialization;
import org.objectweb.asm.*;
import org.objectweb.asm.commons.ClassRemapper;
import org.objectweb.asm.commons.SimpleRemapper;
import org.objectweb.asm.tree.*;
import org.objectweb.asm.tree.analysis.Analyzer;
import org.objectweb.asm.tree.analysis.BasicVerifier;
import youyihj.hotai.transformers.BytecodeTransformer;
import youyihj.hotai.transformers.DiffTransformer;

public final class PatchTetraDataKey implements Opcodes {
    static final String OWNER = "se/mickelus/tetra/items/modular/IModularItem";
    static final String SHA = "414bbc355de784982077f5f1a600694adc24407ac33c0365890b8c3c8b593046";
    static final String TAG = "net/minecraft/nbt/CompoundTag";
    static final String KEY = "(L" + TAG + ";)Ljava/lang/String;";
    static final String FALLBACK = "lambda$getDataCacheKey$8";
    static final String SLOT = "sdbf$tetraKeySlots";

    static void check(boolean ok, String message) {
        if (!ok) throw new AssertionError(message);
    }
    static String sha(byte[] b) throws Exception {
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));
    }
    static ClassNode read(byte[] b) {
        ClassNode n = new ClassNode();
        new ClassReader(b).accept(n, 0);
        return n;
    }
    static byte[] bytes(ClassNode n) {
        ClassWriter w = new ClassWriter(0);
        n.accept(w);
        return w.toByteArray();
    }
    static MethodNode method(ClassNode n, String name) {
        return n.methods.stream().filter(m -> m.name.equals(name)).findFirst().orElseThrow();
    }
    static void patch(ClassNode target) throws Exception {
        check(target.name.equals(OWNER) && (target.access & ACC_INTERFACE) != 0, "Unexpected Tetra target");
        check(target.fields.stream().noneMatch(f -> f.name.equals(SLOT)), "Already patched");
        ClassNode src = new ClassNode();
        try (InputStream in = PatchTetraDataKey.class.getResourceAsStream("/DataKeyTemplate.class")) {
            new ClassReader(in).accept(new ClassRemapper(src, new SimpleRemapper("DataKeyTemplate", OWNER)), ClassReader.SKIP_DEBUG);
        }
        check(src.fields.size() == 1 && src.fields.get(0).name.equals(SLOT), "Unexpected template fields");
        src.fields.get(0).access |= ACC_SYNTHETIC;
        target.fields.addAll(src.fields);
        MethodNode init = method(target, "<clinit>");
        MethodNode extra = method(src, "<clinit>");
        check(extra.instructions.getLast().getOpcode() == RETURN && extra.maxLocals == 0, "Unexpected initializer");
        extra.instructions.remove(extra.instructions.getLast());
        init.instructions.insert(extra.instructions);
        init.maxStack = Math.max(init.maxStack, extra.maxStack);
        for (MethodNode m : src.methods) {
            if (m == extra) continue;
            check(m.name.startsWith("sdbf$tetra") && (m.access & (ACC_PRIVATE | ACC_STATIC)) == (ACC_PRIVATE | ACC_STATIC),
                    "Unexpected template method " + m.name);
            m.access |= ACC_SYNTHETIC;
            target.methods.add(m);
        }
        MethodNode fallback = method(target, FALLBACK);
        int edits = 0;
        for (AbstractInsnNode op : fallback.instructions.toArray()) {
            if (op instanceof MethodInsnNode call && call.getOpcode() == INVOKEVIRTUAL &&
                    call.owner.equals(TAG) && call.name.equals("toString") && call.desc.equals("()Ljava/lang/String;")) {
                fallback.instructions.set(call, new MethodInsnNode(INVOKESTATIC, OWNER, "sdbf$tetraKey", KEY, true));
                edits++;
            }
        }
        check(edits == 1, "Expected a single CompoundTag.toString in the Tetra data fallback");
    }
    public static void main(String[] args) throws Exception {
        Path work = Path.of(args[1]);
        byte[] original;
        try (JarFile jar = new JarFile(args[0]); InputStream in = jar.getInputStream(jar.getJarEntry(OWNER + ".class"))) {
            original = in.readAllBytes();
        }
        check(sha(original).equals(SHA), "Unsupported Tetra class. Re-evaluate hooks before updating.");
        ClassNode n = read(original);
        patch(n);
        byte[] patched = bytes(n);
        ClassNode result = read(patched);
        for (MethodNode m : result.methods) new Analyzer<>(new BasicVerifier()).analyze(OWNER, m);

        Path trial = Files.createTempDirectory(work, "hotai-roundtrip-");
        Path classFile = trial.resolve(OWNER + ".class");
        Files.createDirectories(classFile.getParent());
        Files.write(classFile, patched);
        byte[] first = bytes(new BytecodeTransformer(trial, Map.of(OWNER, patched)).transform(read(original), null));
        Path diffFile = trial.resolve(OWNER + ".badiff");
        check(!Files.exists(classFile) && Files.isRegularFile(diffFile), "HotAI did not emit its diff");
        MemoryDiff diff = new MemoryDiff();
        try (InputStream in = Files.newInputStream(diffFile)) {
            diff.deserialize(DefaultSerialization.newInstance(), in);
        }
        ClassNode restart = new DiffTransformer(Map.of(OWNER, diff)).transform(read(original), null);
        check(Arrays.equals(first, bytes(result)) && Arrays.equals(first, bytes(restart)), "HotAI round-trip changed class");
        VerifyTetraDataKey.verify(restart);
        Path out = work.resolve("release/hotai/" + OWNER + ".badiff");
        Files.createDirectories(out.getParent());
        Files.copy(diffFile, out, java.nio.file.StandardCopyOption.REPLACE_EXISTING);
        System.out.println("Verified Tetra 6.9.0 + HotAI 1.0. SHA-256 " + sha(Files.readAllBytes(out)) + "  " + out);
    }
}
