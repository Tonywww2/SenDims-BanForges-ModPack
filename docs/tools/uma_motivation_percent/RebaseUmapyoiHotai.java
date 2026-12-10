import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.zip.ZipFile;
import org.badiff.imp.MemoryDiff;
import org.badiff.io.DefaultSerialization;
import org.objectweb.asm.Opcodes;
import org.objectweb.asm.tree.MethodInsnNode;
import org.objectweb.asm.tree.MethodNode;
import org.objectweb.asm.tree.VarInsnNode;
import org.objectweb.asm.tree.analysis.Analyzer;
import org.objectweb.asm.tree.analysis.BasicVerifier;
import youyihj.hotai.transformers.BytecodeTransformer;
import youyihj.hotai.transformers.DiffTransformer;

/** Builds the four Umapyoi 1.13.1 diffs from the current JAR and compiled trade replacement. */
public final class RebaseUmapyoiHotai {
    private static final String ROOT = "net/tracen/umapyoi/";
    private static final String SUPPORT = ROOT + "item/SupportCardItem";
    private static final String SKILL_BOOKS = ROOT + "villager/itemlisting/SkillBooksItemListing";
    private static final String REGISTRY = "Lnet/minecraft/core/Registry;";
    private static final String LEVEL = "Lnet/minecraft/world/level/Level;";

    public static void main(String[] args) throws Exception {
        if (args.length != 3) throw new IllegalArgumentException("Usage: RebaseUmapyoiHotai <minecraft root> <trade classes> <output hotai directory>");
        Path root = Path.of(args[0]);
        Path tradeClasses = Path.of(args[1]);
        Path output = Path.of(args[2]);
        try (ZipFile jar = new ZipFile(root.resolve("mods/umapyoi-1.13.1-1.20.1.jar").toFile())) {
            byte[] oldSkill = original(jar, SKILL_BOOKS);
            require(PatchUmaMotivation.sha(oldSkill).equals("44dad54c0f39a96135afca542c75210aa6bfae80a35cbb7bde9da2acf02a82eb"),
                    "Unexpected upstream skill-book trade class");
            byte[] events = original(jar, PatchUmaMotivation.EVENTS);
            byte[] config = original(jar, PatchUmaMotivation.CONFIG);
            byte[] newEvents = PatchUmaMotivation.patchEvents(events);
            byte[] newConfig = PatchUmaMotivation.patchConfig(config);
            TestUmaMotivation.run(events, newEvents, newConfig);
            Map<String, byte[]> replacements = new LinkedHashMap<>();
            replacements.put(PatchUmaMotivation.EVENTS, newEvents);
            replacements.put(PatchUmaMotivation.CONFIG, newConfig);
            replacements.put(SUPPORT, patchSupport(original(jar, SUPPORT)));
            replacements.put(SKILL_BOOKS, Files.readAllBytes(tradeClasses.resolve(SKILL_BOOKS + ".class")));
            for (var replacement : replacements.entrySet()) {
                String name = replacement.getKey();
                generate(output, name, original(jar, name), replacement.getValue());
            }
        }
    }

    private static byte[] patchSupport(byte[] input) throws Exception {
        require(PatchUmaMotivation.sha(input).equals("ee03607ea4eb5cbe12365c8987eea3ad80a9076ce259b7db068900aa03eb8930"),
                "Unexpected upstream support-card class");
        var type = PatchUmaMotivation.node(input);
        var tooltip = type.methods.stream().filter(method -> method.name.equals("m_7373_")
                && method.desc.equals("(Lnet/minecraft/world/item/ItemStack;" + LEVEL
                        + "Ljava/util/List;Lnet/minecraft/world/item/TooltipFlag;)V")).findFirst().orElseThrow();
        var lookups = Arrays.stream(tooltip.instructions.toArray()).filter(MethodInsnNode.class::isInstance)
                .map(MethodInsnNode.class::cast)
                .filter(call -> call.getOpcode() == Opcodes.INVOKESTATIC && call.owner.equals(ROOT + "utils/ClientUtils")
                        && call.name.equals("getClientSupportCardRegistry") && call.desc.equals("()" + REGISTRY)).toList();
        require(lookups.size() == 1, "Expected one client registry call in the support-card tooltip");
        // The upstream empty-card check returns early when the tooltip has no world.
        MethodInsnNode lookup = lookups.get(0);
        tooltip.instructions.insertBefore(lookup, new VarInsnNode(Opcodes.ALOAD, 2));
        lookup.owner = ROOT + "api/UmapyoiAPI";
        lookup.name = "getSupportCardRegistry";
        lookup.desc = "(" + LEVEL + ")" + REGISTRY;
        return PatchUmaMotivation.bytes(type);
    }

    private static byte[] original(ZipFile jar, String name) throws Exception {
        try (var stream = jar.getInputStream(jar.getEntry(name + ".class"))) {
            return stream.readAllBytes();
        }
    }

    private static void generate(Path output, String name, byte[] input, byte[] changed) throws Exception {
        var replacement = PatchUmaMotivation.node(changed);
        require(replacement.name.equals(name), "Wrong replacement class for " + name);
        for (MethodNode method : replacement.methods) new Analyzer<>(new BasicVerifier()).analyze(name, method);
        Path replacementPath = output.resolve(name + ".class");
        Path diffPath = output.resolve(name + ".badiff");
        Files.createDirectories(replacementPath.getParent());
        Files.write(replacementPath, changed);
        byte[] first = PatchUmaMotivation.bytes(new BytecodeTransformer(output, Map.of(name, changed))
                .transform(PatchUmaMotivation.node(input), null));
        require(!Files.exists(replacementPath) && Files.isRegularFile(diffPath), "HotAI did not write " + name);
        MemoryDiff diff = new MemoryDiff();
        try (var stream = Files.newInputStream(diffPath)) {
            diff.deserialize(DefaultSerialization.newInstance(), stream);
        }
        byte[] restored = PatchUmaMotivation.bytes(new DiffTransformer(Map.of(name, diff))
                .transform(PatchUmaMotivation.node(input), null));
        require(Arrays.equals(first, restored) && Arrays.equals(first, PatchUmaMotivation.bytes(replacement)),
                "HotAI round trip differs for " + name);
        System.out.println("PASS " + name);
    }

    private static void require(boolean valid, String message) {
        if (!valid) throw new IllegalStateException(message);
    }
}
