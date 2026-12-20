import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import java.util.zip.ZipFile;
import org.badiff.imp.MemoryDiff;
import org.badiff.io.DefaultSerialization;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;
import org.objectweb.asm.tree.analysis.Analyzer;
import org.objectweb.asm.tree.analysis.BasicVerifier;
import youyihj.hotai.transformers.BytecodeTransformer;
import youyihj.hotai.transformers.DiffTransformer;
import static org.objectweb.asm.Opcodes.*;

/**
 * DE Render Patcher 1.3.0 stores a bound method as the value for its own weak key.
 * Release that specific callback on pipeline destruction, without invalidating other
 * live pipelines or invoking GL deletion a second time.
 */
public final class PatchPipelineRelease {
    static final String COMPAT = "com/derenderpatcher/compat/ShaderCompat";
    static final String MIXIN = "com/derenderpatcher/mixins/MixinIrisRenderingPipeline";
    static final String IRIS = "net/irisshaders/iris/pipeline/IrisRenderingPipeline";
    static final String EMBERLENS = "emberlens-mc1.20.1-1.8.14.jar";
    static final String BINDERS = "PIPELINE_WRITE_TARGET_BINDERS";
    static final String RELEASE = "sdbf$releasePipelineWriteTarget";
    static final String HOOK = "sdbf$onPipelineDestroy";
    static final String CALLBACK = "org/spongepowered/asm/mixin/injection/callback/CallbackInfo";

    public static void main(String[] args) throws Exception {
        if (args.length != 2) throw new IllegalArgumentException("Usage: PatchPipelineRelease <minecraft root> <staging directory>");
        Path mods = Path.of(args[0]).resolve("mods"), output = Path.of(args[1]);
        Path patcher = mods.resolve("derenderpatcher-1.20.1-1.3.0-forge.jar");
        byte[] originalCompat = checked(patcher, COMPAT, "48fa6544747ea82f0094eaadea89ed5494989d486a8c374968753bd6f0ded69b");
        byte[] originalMixin = checked(patcher, MIXIN, "2dfd3862da62a415f46590f346d4c953af99faad047a10d3e95c919fc9a6c24f");
        ClassNode iris = read(checked(mods.resolve(EMBERLENS), IRIS,
            "d8adc4df53f2c1500e7bff30aea848b32219c781e4fb4213ae25a0205e77791b"));
        require(iris.methods.stream().anyMatch(m -> m.name.equals("destroy") && m.desc.equals("()V")
            && (m.access & (ACC_PUBLIC | ACC_STATIC)) == ACC_PUBLIC), "Missing pipeline destructor");

        ClassNode compat = read(originalCompat), mixin = read(originalMixin);
        require(compat.fields.stream().anyMatch(f -> f.name.equals(BINDERS) && f.desc.equals("Ljava/util/Map;")
            && (f.access & ACC_STATIC) != 0), "Missing pipeline callback map");
        MethodNode release = new MethodNode(ACC_PUBLIC | ACC_STATIC, RELEASE, "(Ljava/lang/Object;)V", null, null);
        release.visitCode();
        release.visitFieldInsn(GETSTATIC, COMPAT, BINDERS, "Ljava/util/Map;");
        release.visitVarInsn(ALOAD, 0);
        release.visitMethodInsn(INVOKEINTERFACE, "java/util/Map", "remove", "(Ljava/lang/Object;)Ljava/lang/Object;", true);
        release.visitInsn(POP);
        release.visitInsn(RETURN);
        release.visitMaxs(2, 1);
        release.visitEnd();

        MethodNode hook = new MethodNode(ACC_PRIVATE, HOOK, "(L" + CALLBACK + ";)V", null, null);
        AnnotationVisitor inject = hook.visitAnnotation("Lorg/spongepowered/asm/mixin/injection/Inject;", true);
        AnnotationVisitor method = inject.visitArray("method");
        method.visit(null, "destroy()V");
        method.visitEnd();
        AnnotationVisitor at = inject.visitArray("at");
        AnnotationVisitor head = at.visitAnnotation(null, "Lorg/spongepowered/asm/mixin/injection/At;");
        head.visit("value", "HEAD");
        head.visitEnd();
        at.visitEnd();
        inject.visit("remap", false);
        inject.visit("require", 1);
        inject.visitEnd();
        hook.visitCode();
        hook.visitVarInsn(ALOAD, 0);
        hook.visitMethodInsn(INVOKESTATIC, COMPAT, RELEASE, release.desc, false);
        hook.visitInsn(RETURN);
        hook.visitMaxs(1, 2);
        hook.visitEnd();
        stage(output, originalCompat, compat, release);
        stage(output, originalMixin, mixin, hook);
        System.out.println("PASS DE Render Patcher release hook, bytecode and HotAI restart");
    }

    static void stage(Path output, byte[] original, ClassNode type, MethodNode added) throws Exception {
        require(type.methods.stream().noneMatch(m -> m.name.equals(added.name)), "Name collision: " + added.name);
        require(Arrays.equals(write(read(original)), write(type)), "Unexpected change outside " + added.name);
        type.methods.add(added);
        stagePatched(output, original, type);
    }

    static void stagePatched(Path output, byte[] original, ClassNode type) throws Exception {
        byte[] patched = write(type);
        for (MethodNode m : read(patched).methods) new Analyzer<>(new BasicVerifier()).analyze(type.name, m);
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
        Path verified = output.resolve("verified").resolve(type.name + ".class");
        Files.createDirectories(verified.getParent());
        Files.write(verified, restarted);
    }

    static byte[] checked(Path jar, String name, String hash) throws Exception {
        try (ZipFile z = new ZipFile(jar.toFile()); var stream = z.getInputStream(z.getEntry(name + ".class"))) {
            byte[] bytes = stream.readAllBytes();
            require(hash.equals(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes))),
                "Unsupported class " + name);
            return bytes;
        }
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
