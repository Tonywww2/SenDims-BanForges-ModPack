import java.io.InputStream;
import java.lang.invoke.MethodHandles;
import java.lang.ref.WeakReference;
import java.lang.reflect.InvocationTargetException;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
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

/** Pin both helper classes to JEI 15.74.0.228. Install only the two resulting diffs. */
public final class PatchJeiMenus implements Opcodes {
    static final String PREFIX = "mezz/jei/library/plugins/vanilla/";
    static final String MENU = "net/minecraft/world/inventory/";
    static final String REFS = "[Ljava/lang/ref/WeakReference;";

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

    static void build(JarFile jar, Path work, String kind, String expected) throws Exception {
        String owner = PREFIX + kind.toLowerCase(Locale.ROOT) + "/" + kind + "Helper";
        String field = kind.toUpperCase(Locale.ROOT) + "_MENU";
        String getter = "getFake" + kind + "Menu";
        String desc = "L" + MENU + kind + "Menu;";
        byte[] original;
        try (InputStream in = jar.getInputStream(jar.getJarEntry(owner + ".class"))) {
            original = in.readAllBytes();
        }
        check(sha(original).equals(expected), "Unsupported JEI helper: " + owner);
        ClassNode n = read(original);
        ClassNode template = new ClassNode();
        try (InputStream in = PatchJeiMenus.class.getResourceAsStream("/JeiMenuTemplate.class")) {
            new ClassReader(in).accept(new ClassRemapper(template, new SimpleRemapper("JeiMenuTemplate", owner)), ClassReader.SKIP_DEBUG);
        }
        FieldNode cache = n.fields.stream().filter(f -> f.name.equals(field)).findFirst().orElseThrow();
        check(cache.desc.equals(desc) && cache.access == (ACC_PRIVATE | ACC_STATIC), "Unexpected cache");
        cache.desc = REFS;
        cache.access |= ACC_VOLATILE;
        MethodNode source = template.methods.stream().filter(m -> m.name.equals(getter)).findFirst().orElseThrow();
        int changes = 0;
        for (MethodNode m : n.methods) {
            if (m.name.equals(getter)) {
                check(m.desc.equals("()" + desc) && m.desc.equals(source.desc), "Signature differs");
                m.instructions = source.instructions;
                m.tryCatchBlocks = source.tryCatchBlocks;
                m.localVariables = null;
                m.maxLocals = source.maxLocals;
                m.maxStack = source.maxStack;
                changes++;
            } else {
                for (AbstractInsnNode op : m.instructions) {
                    if (op instanceof FieldInsnNode f && f.owner.equals(owner) && f.name.equals(field)) {
                        check((m.name.equals("<clinit>") || m.name.equals("clearCache")) &&
                              f.getOpcode() == PUTSTATIC && f.desc.equals(desc) &&
                              f.getPrevious().getOpcode() == ACONST_NULL, "Unexpected cache access");
                        f.desc = REFS;
                    }
                }
            }
        }
        check(changes == 1, "Missing getter");
        byte[] patched = bytes(n);
        Path trial = Files.createTempDirectory(work, "hotai-test-");
        Path sourceClass = trial.resolve(owner + ".class");
        Files.createDirectories(sourceClass.getParent());
        Files.write(sourceClass, patched);
        byte[] first = bytes(new BytecodeTransformer(trial, Map.of(owner, patched)).transform(read(original), null));
        Path diffFile = trial.resolve(owner + ".badiff");
        MemoryDiff diff = new MemoryDiff();
        try (InputStream in = Files.newInputStream(diffFile)) {
            diff.deserialize(DefaultSerialization.newInstance(), in);
        }
        ClassNode restart = new DiffTransformer(Map.of(owner, diff)).transform(read(original), null);
        check(Arrays.equals(first, bytes(read(patched))) && Arrays.equals(first, bytes(restart)), "HotAI round trip");
        for (MethodNode m : restart.methods) new Analyzer<>(new BasicVerifier()).analyze(owner, m);
        verify(restart, kind, field, getter);
        Path target = work.resolve("release/hotai/" + owner + ".badiff");
        Files.createDirectories(target.getParent());
        Files.copy(diffFile, target, StandardCopyOption.REPLACE_EXISTING);
        System.out.println("PASS " + sha(Files.readAllBytes(target)) + "  " + target);
    }

    // Isolated stand-ins only for the getter and clearCache bytecode tests.
    public static class FakeClient {
        public static final FakeClient INSTANCE = new FakeClient();
        public FakePlayer f_91074_;
        public static FakeClient m_91087_() {return INSTANCE;}
    }
    public static class FakePlayer {}
    public static class FakeInventory {
        final FakePlayer owner;
        public FakeInventory(FakePlayer owner) {this.owner = Objects.requireNonNull(owner);}
    }
    public static class FakeMenu {
        final FakePlayer owner;
        public FakeMenu(int id, FakeInventory inv) {check(id == 0, "Wrong menu id"); owner = inv.owner;}
    }
    static void verify(ClassNode n, String kind, String field, String getter) throws Exception {
        ClassNode partial = new ClassNode();
        partial.visit(n.version, ACC_PUBLIC, n.name, null, "java/lang/Object", null);
        n.fields.stream().filter(f -> f.name.equals(field)).forEach(partial.fields::add);
        n.methods.stream().filter(m -> m.name.equals(getter) || m.name.equals("clearCache")).forEach(partial.methods::add);
        ClassWriter writer = new ClassWriter(0);
        partial.accept(new ClassRemapper(writer, new SimpleRemapper(Map.of(
                n.name, "Probe" + kind,
                "net/minecraft/client/Minecraft", Type.getInternalName(FakeClient.class),
                "net/minecraft/client/player/LocalPlayer", Type.getInternalName(FakePlayer.class),
                "net/minecraft/world/entity/player/Player", Type.getInternalName(FakePlayer.class),
                "net/minecraft/world/entity/player/Inventory", Type.getInternalName(FakeInventory.class),
                MENU + kind + "Menu", Type.getInternalName(FakeMenu.class)))));
        var type = MethodHandles.lookup().defineClass(writer.toByteArray());
        var get = type.getDeclaredMethod(getter);
        var clear = type.getDeclaredMethod("clearCache");
        var cache = type.getDeclaredField(field);
        cache.setAccessible(true);
        FakeClient mc = FakeClient.INSTANCE;
        mc.f_91074_ = new FakePlayer();
        FakeMenu old = (FakeMenu)get.invoke(null);
        check(old.owner == mc.f_91074_ && get.invoke(null) == old, "Cannot reuse active menu");
        mc.f_91074_ = new FakePlayer();
        FakeMenu current = (FakeMenu)get.invoke(null);
        check(current != old && current.owner == mc.f_91074_, "Wrong player after dimension change");
        var refs = (WeakReference<?>[]) cache.get(null);
        check(refs[0].get() == mc.f_91074_ && refs[1].get() == current, "Not weakly cached");
        refs[1].clear();
        FakeMenu rebuilt = (FakeMenu)get.invoke(null);
        check(rebuilt != current && rebuilt.owner == mc.f_91074_, "Cleared weak menu was not rebuilt");
        clear.invoke(null);
        check(cache.get(null) == null && get.invoke(null) != rebuilt, "clearCache broken");
        mc.f_91074_ = null;
        if (kind.equals("Anvil")) {
            try {get.invoke(null); throw new AssertionError("Expected no-player guard");}
            catch (InvocationTargetException e) {check(e.getCause() instanceof NullPointerException, "Wrong error");}
        } else check(get.invoke(null) == null, "Grindstone should be nullable");
    }

    public static void main(String[] args) throws Exception {
        try (JarFile jar = new JarFile(args[0])) {
            build(jar, Path.of(args[1]), "Anvil", "2ae1e740ea1ec4cbd50fb66ec991abfabfb990a2a9833b7839c7aed2b6caee53");
            build(jar, Path.of(args[1]), "Grindstone", "edee3cc7638c40a6dfaf58c88296a503d2a3387ae749c99924b0ae9ac8f09001");
        }
    }
}
