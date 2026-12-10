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
import org.objectweb.asm.Opcodes;
import org.objectweb.asm.tree.ClassNode;
import org.objectweb.asm.tree.MethodInsnNode;
import org.objectweb.asm.tree.MethodNode;
import org.objectweb.asm.tree.TypeInsnNode;
import org.objectweb.asm.tree.analysis.Analyzer;
import org.objectweb.asm.tree.analysis.BasicVerifier;
import youyihj.hotai.transformers.BytecodeTransformer;
import youyihj.hotai.transformers.DiffTransformer;

/** Unwraps Lightspeed's block renderer before Bosses'Rise reads the cinematic camera bone. */
public final class PatchCinematicRenderer {
    private static final String TARGET = "net/unusual/block_factorys_bosses/mixins/client/CinematicEntitiesMixin";
    private static final String DISPATCHER = "net/minecraft/client/renderer/blockentity/BlockEntityRenderDispatcher";
    private static final String RENDERER = "Lnet/minecraft/client/renderer/blockentity/BlockEntityRenderer;";
    private static final String BLOCK_ENTITY = "Lnet/minecraft/world/level/block/entity/BlockEntity;";
    private static final String GEO_RENDERER = "software/bernie/geckolib/renderer/GeoRenderer";
    private static final String LAZY_RENDERER = "com/ccr4ft3r/lightspeed/client/renderer/LazyBlockEntityRenderer";
    private static final String TARGET_SHA256 = "4873d3097d2dfd700ca29622a3899149ca5f28f3127a9622d1075e787f0ed047";

    public static void main(String[] args) throws Exception {
        if (args.length != 2) throw new IllegalArgumentException("Usage: PatchCinematicRenderer <minecraft root> <staging directory>");
        Path mods = Path.of(args[0]).resolve("mods");
        Path output = Path.of(args[1]);
        byte[] original = readClass(mods.resolve("block_factorys_bosses-2.1.2-forge-1.20.1.jar"), TARGET);
        require(TARGET_SHA256.equals(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(original))),
            "Unsupported original camera mixin");
        String unwrapType = "(" + RENDERER + ")" + RENDERER;
        ClassNode wrapper = read(readClass(mods.resolve("lightspeed-1.20.1-2.0.5+hotfix.jar"), LAZY_RENDERER));
        require(wrapper.methods.stream().anyMatch(method -> method.name.equals("unwrap") && method.desc.equals(unwrapType)
            && (method.access & (Opcodes.ACC_STATIC | Opcodes.ACC_PUBLIC)) == (Opcodes.ACC_STATIC | Opcodes.ACC_PUBLIC)),
            "Lightspeed is missing its renderer unwrap API");

        ClassNode mixin = read(original);
        MethodNode camera = mixin.methods.stream().filter(method -> method.name.equals("setCameraBone")
            && method.desc.equals("(Ljava/lang/String;)V")).findFirst().orElseThrow();
        var lookups = Arrays.stream(camera.instructions.toArray()).filter(MethodInsnNode.class::isInstance)
            .map(MethodInsnNode.class::cast).filter(call -> call.getOpcode() == Opcodes.INVOKEVIRTUAL
                && call.owner.equals(DISPATCHER) && call.name.equals("m_112265_")
                && call.desc.equals("(" + BLOCK_ENTITY + ")" + RENDERER)).toList();
        require(lookups.size() == 1 && lookups.get(0).getNext() instanceof TypeInsnNode cast
            && cast.getOpcode() == Opcodes.CHECKCAST && cast.desc.equals(GEO_RENDERER),
            "Unexpected block renderer lookup in setCameraBone");
        MethodInsnNode unwrap = new MethodInsnNode(Opcodes.INVOKESTATIC, LAZY_RENDERER, "unwrap", unwrapType, false);
        camera.instructions.insert(lookups.get(0), unwrap);
        byte[] patched = write(mixin);
        for (MethodNode method : read(patched).methods) {
            new Analyzer<>(new BasicVerifier()).analyze(TARGET, method);
        }
        camera.instructions.remove(unwrap);
        require(Arrays.equals(write(mixin), write(read(original))), "Unexpected change outside the unwrap call");

        Path hotai = output.resolve("hotai");
        Path replacement = hotai.resolve(TARGET + ".class");
        Path diffPath = hotai.resolve(TARGET + ".badiff");
        Files.createDirectories(replacement.getParent());
        Files.write(replacement, patched);
        byte[] first = write(new BytecodeTransformer(hotai, Map.of(TARGET, patched)).transform(read(original), null));
        require(!Files.exists(replacement) && Files.isRegularFile(diffPath), "HotAI did not create its diff");
        MemoryDiff diff = new MemoryDiff();
        try (var stream = Files.newInputStream(diffPath)) {
            diff.deserialize(DefaultSerialization.newInstance(), stream);
        }
        byte[] restarted = write(new DiffTransformer(Map.of(TARGET, diff)).transform(read(original), null));
        require(Arrays.equals(patched, first) && Arrays.equals(patched, restarted), "HotAI round trip changed the class");
        Files.write(output.resolve("CinematicEntitiesMixin-patched.class"), restarted);
        System.out.println("PASS original class, bytecode and HotAI round trip");
        System.out.println(diffPath);
    }

    private static byte[] readClass(Path jar, String name) throws Exception {
        try (ZipFile zip = new ZipFile(jar.toFile()); var input = zip.getInputStream(zip.getEntry(name + ".class"))) {
            return input.readAllBytes();
        }
    }

    private static ClassNode read(byte[] source) {
        ClassNode type = new ClassNode();
        new ClassReader(source).accept(type, 0);
        return type;
    }

    private static byte[] write(ClassNode type) {
        ClassWriter writer = new ClassWriter(0);
        type.accept(writer);
        return writer.toByteArray();
    }

    private static void require(boolean result, String message) {
        if (!result) throw new IllegalStateException(message);
    }
}
