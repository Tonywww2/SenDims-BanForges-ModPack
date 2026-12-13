import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.Arrays;
import java.util.HexFormat;
import java.util.Map;
import java.util.zip.ZipFile;
import org.badiff.imp.MemoryDiff;
import org.badiff.io.DefaultSerialization;
import org.objectweb.asm.ClassReader;
import org.objectweb.asm.ClassWriter;
import org.objectweb.asm.tree.*;
import org.objectweb.asm.tree.analysis.Analyzer;
import org.objectweb.asm.tree.analysis.BasicVerifier;
import youyihj.hotai.transformers.BytecodeTransformer;
import youyihj.hotai.transformers.DiffTransformer;
import static org.objectweb.asm.Opcodes.*;

/** Hotai backports of 0999312/SlashBlade_Resharped #223 and #224 for SDBF. */
public final class PatchSlashBlade {
    private static final String SB = "mods/flammpfeil/slashblade/";
    private static final String BASE = "SlashBladeResharped-1.20.1-1.9.67.jar";
    private static final String LOADER = "net/minecraftforge/fml/ModLoader";
    private static final String STACK = "net/minecraft/world/item/ItemStack";

    private record Target(String jar, String owner, String method, String hash) {}

    private static final Target CLIENT = new Target(BASE, SB + "client/ClientHandler", "doClientStuff",
        "a0647ce4ae0d0908abf681430fd66c2744f82028b484ad239ee4e0cbda9053be");
    private static final Target REFINE = new Target(BASE, SB + "event/handler/RefineHandler", "onAnvilUpdateEvent",
        "45bc894f9fa4e745467696498b03b82a5bbcb7bbeebaf6b34bc092035301ea55");
    // SenDims cancels the base handler at HEAD and computes the output itself.
    private static final Target OVERRIDE = new Target("slashblade_sendims-1.1.10.jar",
        "com/tonywww/slashblade_sendims/mixin/slashblade/MixinRefineHandler", "modifyOnAnvilUpdateEvent",
        "4dcfbf4b94e85b80f2468f5489baa2902a05e7ec81ba1a72e2f29c2e16a2f9b3");

    public static void main(String[] args) throws Exception {
        Path root = Path.of(args[0]), output = Path.of(args[1]);
        Files.createDirectories(output);
        Path stage = Files.createTempDirectory(output, "verified-");
        Path hotai = stage.resolve("hotai");
        for (Target target : new Target[]{CLIENT, REFINE, OVERRIDE}) {
            byte[] original;
            try (var jar = new ZipFile(root.resolve("mods").resolve(target.jar).toFile())) {
                original = jar.getInputStream(jar.getEntry(target.owner + ".class")).readAllBytes();
            }
            String hash = HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(original));
            require(hash.equals(target.hash), "Unsupported class: " + target.owner + " " + hash);
            ClassNode cls = read(original);
            var methods = cls.methods.stream().filter(m -> m.name.equals(target.method)).toList();
            require(methods.size() == 1, target.method);
            MethodNode method = methods.get(0);
            if (target == CLIENT) patchClient(method.instructions);
            else patchRepair(method.instructions);
            byte[] patched = write(cls);
            for (MethodNode m : read(patched).methods) {
                if ((m.access & (ACC_ABSTRACT | ACC_NATIVE)) == 0)
                    new Analyzer<>(new BasicVerifier()).analyze(cls.name, m);
            }

            // Generate a real .badiff from the JAR class, then replay it as on a fresh launch.
            Path file = hotai.resolve(cls.name + ".class");
            Files.createDirectories(file.getParent());
            Files.write(file, patched);
            var first = new BytecodeTransformer(hotai, Map.of(cls.name, patched));
            require(Arrays.equals(patched, write(first.transform(read(original), null))), "Initial transform");
            require(!Files.exists(file), "Hotai did not consume " + file);
            MemoryDiff diff = new MemoryDiff();
            try (var input = Files.newInputStream(hotai.resolve(cls.name + ".badiff"))) {
                diff.deserialize(DefaultSerialization.newInstance(), input);
            }
            var restart = new DiffTransformer(Map.of(cls.name, diff));
            require(Arrays.equals(patched, write(restart.transform(read(original), null))), "Diff replay");
            System.out.println("Verified " + cls.name + "." + method.name);
        }
        System.out.println("Hotai output: " + hotai);
    }

    private static void patchClient(InsnList code) {
        // #223: keep both event constructors at the start of FMLClientSetup, in order.
        int count = 0;
        String[] events = {"LayerSlashBladeInitEvent", "SlashEffectRenderConsumerInitEvent"};
        for (var insn : code.toArray()) {
            if (!(insn instanceof MethodInsnNode bus && bus.owner.equals(SB + "SlashBlade")
                && bus.name.equals("getModBus"))) continue;
            var event = bus.getNext();
            require(count < events.length && event instanceof TypeInsnNode type && type.getOpcode() == NEW
                && type.desc.equals(SB + "event/client/" + events[count]), "Unexpected init event");
            var post = event.getNext().getNext().getNext();
            require(post instanceof MethodInsnNode call && call.getOpcode() == INVOKEINTERFACE
                && call.name.equals("post") && post.getNext().getOpcode() == POP, "Unexpected event bus call");
            code.set(bus, new MethodInsnNode(INVOKESTATIC, LOADER, "get", "()L" + LOADER + ";", false));
            code.remove(post.getNext());
            code.set(post, new MethodInsnNode(INVOKEVIRTUAL, LOADER, "postEvent",
                "(Lnet/minecraftforge/eventbus/api/Event;)V", false));
            count++;
        }
        require(count == 2, "Expected two client init events");
    }

    private static void patchRepair(InsnList code) {
        // #224: d - max(d, repair) -> max(0, d - repair). Leave the material/level calculation intact.
        int count = 0;
        for (var insn : code.toArray()) {
            if (!(insn instanceof MethodInsnNode setter && setter.owner.equals(STACK)
                && setter.name.equals("m_41721_") && setter.desc.equals("(I)V"))) continue;
            var sub = setter.getPrevious();
            var max = sub.getPrevious();
            require(sub.getOpcode() == ISUB && max instanceof MethodInsnNode call
                && call.owner.equals("java/lang/Math") && call.name.equals("max") && call.desc.equals("(II)I")
                && max.getPrevious().getOpcode() == IMUL, "Unexpected repair calculation");
            var second = max.getPrevious();
            while (second != null && !(second instanceof MethodInsnNode m && m.owner.equals(STACK)
                && m.name.equals("m_41773_"))) second = second.getPrevious();
            require(second != null && second.getPrevious().getOpcode() == ALOAD, "Missing second damage read");
            var first = second.getPrevious().getPrevious();
            require(first instanceof MethodInsnNode m && m.owner.equals(STACK) && m.name.equals("m_41773_")
                && first.getPrevious().getOpcode() == ALOAD, "Missing first damage read");
            code.set(first.getPrevious(), new InsnNode(ICONST_0));
            code.remove(first);
            code.remove(sub);
            code.insertBefore(max, sub);
            count++;
        }
        require(count == 1, "Expected one damage update");
    }

    private static ClassNode read(byte[] bytes) {
        ClassNode node = new ClassNode();
        new ClassReader(bytes).accept(node, 0);
        return node;
    }

    private static byte[] write(ClassNode node) {
        ClassWriter writer = new ClassWriter(0);
        node.accept(writer);
        return writer.toByteArray();
    }

    private static void require(boolean valid, String message) {
        if (!valid) throw new IllegalStateException(message);
    }
}
