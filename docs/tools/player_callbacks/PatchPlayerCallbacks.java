import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import java.util.zip.*;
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
import static org.objectweb.asm.Opcodes.*;

/** Replace the sole strong registration, leaving the original reset method intact. */
public final class PatchPlayerCallbacks {
    static final String TARGET = "org/confluence/lib/api/animation/third_person/PlayerGeoAnimatable";
    static final String LIB = "META-INF/jarjar/org.confluence.lib.confluence_magic_lib-1.3.3.jar";
    static final String HASH = "4e8c0496a46d3339a07357fe1d7f758b93b63fdf3e57963349fec7e41c509303";

    public static void main(String[] args) throws Exception {
        Path mods = Path.of(args[0]).resolve("mods"), output = Path.of(args[1]);
        Path jar = mods.resolve("ConfluenceOtherworld-forge-1.2.14-1.20.1-261210.jar");
        byte[] original = source(jar);
        require(HASH.equals(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(original))),
            "Unsupported Confluence Magic Lib PlayerGeoAnimatable");
        ClassNode type = read(original);
        ClassNode template = new ClassNode();
        try (var stream = PatchPlayerCallbacks.class.getResourceAsStream("/CallbackTemplate.class")) {
            new ClassReader(stream).accept(new ClassRemapper(template,
                new SimpleRemapper("CallbackTemplate", TARGET)), 0);
        }
        MethodNode ctor = type.methods.stream().filter(m -> m.name.equals("<init>")).findFirst().orElseThrow();
        FieldInsnNode callbacks = Arrays.stream(ctor.instructions.toArray()).filter(FieldInsnNode.class::isInstance)
            .map(FieldInsnNode.class::cast).filter(f -> f.getOpcode() == GETSTATIC && f.owner.equals(TARGET)
                && f.name.equals("reloadCallbacks") && f.desc.equals("Ljava/util/List;")).findFirst().orElseThrow();
        AbstractInsnNode load = callbacks.getNext(), make = load.getNext(), add = make.getNext(), pop = add.getNext();
        require(load instanceof VarInsnNode v && v.getOpcode() == ALOAD && v.var == 0
                && make instanceof InvokeDynamicInsnNode indy && indy.name.equals("run")
                && indy.bsmArgs[1] instanceof Handle h && h.getOwner().equals(TARGET) && h.getName().equals("lambda$new$0")
                && add instanceof MethodInsnNode call && call.owner.equals("java/util/List") && call.name.equals("add")
                && pop.getOpcode() == POP, "Registration shape changed");
        ctor.instructions.remove(callbacks);
        ctor.instructions.set(make, new MethodInsnNode(INVOKESTATIC, TARGET, "sdbf$register", "(L" + TARGET + ";)V", false));
        ctor.instructions.remove(add);
        ctor.instructions.remove(pop);
        template.fields.stream().filter(f -> f.name.startsWith("sdbf$")).forEach(type.fields::add);
        template.methods.stream().filter(m -> m.name.startsWith("sdbf$")).forEach(type.methods::add);

        byte[] patched = write(type);
        for (MethodNode m : read(patched).methods) new Analyzer<>(new BasicVerifier()).analyze(type.name, m);
        ClassNode restored = read(patched);
        restored.fields.removeIf(f -> f.name.startsWith("sdbf$"));
        restored.methods.removeIf(m -> m.name.startsWith("sdbf$"));
        ClassNode baseline = read(original);
        restored.methods.set(type.methods.indexOf(ctor), baseline.methods.get(type.methods.indexOf(ctor)));
        require(Arrays.equals(write(restored), write(baseline)), "Unexpected edit outside the constructor");
        Path root = output.resolve("hotai");
        Path replacement = root.resolve(type.name + ".class"), diffPath = root.resolve(type.name + ".badiff");
        Files.createDirectories(replacement.getParent());
        Files.write(replacement, patched);
        byte[] first = write(new BytecodeTransformer(root, Map.of(type.name, patched)).transform(read(original), null));
        require(!Files.exists(replacement) && Files.isRegularFile(diffPath), "No HotAI diff");
        MemoryDiff diff = new MemoryDiff();
        try (var stream = Files.newInputStream(diffPath)) {
            diff.deserialize(DefaultSerialization.newInstance(), stream);
        }
        byte[] restarted = write(new DiffTransformer(Map.of(type.name, diff)).transform(read(original), null));
        require(Arrays.equals(first, patched) && Arrays.equals(restarted, patched), "HotAI round trip failed");
        Files.write(output.resolve("PlayerGeoAnimatable.class"), restarted);
        System.out.println("PASS hash, original methods, ASM verification and HotAI restart");
    }

    static byte[] source(Path jar) throws Exception {
        try (ZipFile z = new ZipFile(jar.toFile()); ZipInputStream inner = new ZipInputStream(z.getInputStream(z.getEntry(LIB)))) {
            for (ZipEntry e; (e = inner.getNextEntry()) != null; )
                if (e.getName().equals(TARGET + ".class")) return inner.readAllBytes();
        }
        throw new IllegalStateException("Missing " + TARGET);
    }
    static ClassNode read(byte[] bytes) {
        ClassNode type = new ClassNode();
        new ClassReader(bytes).accept(type, 0);
        return type;
    }
    static byte[] write(ClassNode type) {
        ClassWriter writer = new ClassWriter(0);
        type.accept(writer);
        return writer.toByteArray();
    }
    static void require(boolean result, String message) {
        if (!result) throw new IllegalStateException(message);
    }
}
