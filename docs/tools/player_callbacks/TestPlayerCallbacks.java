import java.lang.ref.WeakReference;
import java.lang.reflect.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.*;
import org.objectweb.asm.*;
import static org.objectweb.asm.Opcodes.*;

/** Runs the restored class and the original particle subclass with test-only game stubs. */
public final class TestPlayerCallbacks extends ClassLoader {
    static final String TARGET = PatchPlayerCallbacks.TARGET;
    static final String DIR = TARGET.substring(0, TARGET.lastIndexOf('/') + 1);
    static final String PLAYER = "net/minecraft/client/player/AbstractClientPlayer";
    static final String ENTITY = "net/minecraft/world/entity/Entity";
    static final String MODEL = "net/minecraft/client/model/PlayerModel";
    static final String GEO = "software/bernie/geckolib/core/animatable/";
    static final String CACHE = GEO + "instance/AnimatableInstanceCache";
    private Class<?> define(byte[] bytes) { return defineClass(null, bytes, 0, bytes.length); }
    private Class<?> stub(String name, String parent, String argument) {
        ClassWriter out = new ClassWriter(ClassWriter.COMPUTE_MAXS);
        out.visit(V17, ACC_PUBLIC, name, null, parent, null);
        MethodVisitor ctor = out.visitMethod(ACC_PUBLIC, "<init>", "(" + argument + ")V", null, null);
        ctor.visitCode();
        ctor.visitVarInsn(ALOAD, 0);
        ctor.visitMethodInsn(INVOKESPECIAL, parent, "<init>", "()V", false);
        ctor.visitInsn(RETURN);
        ctor.visitMaxs(0, 0);
        ctor.visitEnd();
        return define(out.toByteArray());
    }
    private Class<?> stub(String name) { return stub(name, "java/lang/Object", ""); }
    private void api(String name) {
        ClassWriter out = new ClassWriter(0);
        out.visit(V17, ACC_PUBLIC | ACC_ABSTRACT | ACC_INTERFACE, name, null, "java/lang/Object", null);
        define(out.toByteArray());
    }
    private static void check(boolean ok, String message) {
        if (!ok) throw new AssertionError(message);
    }
    public static void main(String[] args) throws Exception {
        new TestPlayerCallbacks().run(Path.of(args[0]), Path.of(args[1]));
    }
    private static byte[] particle(Path root) throws Exception {
        Path jar = root.resolve("mods/ConfluenceOtherworld-forge-1.2.14-1.20.1-261210.jar");
        try (ZipFile z = new ZipFile(jar.toFile());
             ZipInputStream inner = new ZipInputStream(z.getInputStream(z.getEntry(PatchPlayerCallbacks.LIB)))) {
            for (ZipEntry e; (e = inner.getNextEntry()) != null; )
                if (e.getName().equals(TARGET + "$WithParticle.class")) return inner.readAllBytes();
        }
        throw new IllegalStateException("Missing WithParticle");
    }
    @SuppressWarnings("unchecked")
    private void run(Path root, Path output) throws Exception {
        api(GEO + "GeoAnimatable");
        api("org/mesdag/particlestorm/api/geckolib/WithCurrentEntity");
        stub(ENTITY);
        Class<?> player = stub(PLAYER, ENTITY, "");
        Class<?> model = stub(MODEL);
        stub(DIR + "PlayerGeoModel");
        String animation = "software/bernie/geckolib/core/animation/AnimationState";
        stub(animation);
        stub(DIR + "PlayerAnimationState", animation, "L" + TARGET + ";");
        stub(DIR + "AddPlayerGeoModelEvent$Group");
        stub(CACHE);
        stub(GEO + "instance/InstancedAnimatableInstanceCache", CACHE, "L" + GEO + "GeoAnimatable;");
        Class<?> type = define(Files.readAllBytes(output.resolve("PlayerGeoAnimatable.class")));
        Class<?> particle = define(particle(root));
        var normalCtor = type.getConstructor(player);
        var particleCtor = particle.getDeclaredConstructor(player);
        particleCtor.setAccessible(true);
        Method entity = particle.getDeclaredMethod("getCurrentEntity");
        entity.setAccessible(true);
        Field vanilla = type.getDeclaredField("vanillaModel"), registry = type.getDeclaredField("sdbf$players");
        vanilla.setAccessible(true);
        registry.setAccessible(true);
        var list = (List<Runnable>)type.getField("reloadCallbacks").get(null);
        int[] other = {0};
        list.add(() -> other[0]++);
        Object normal = normalCtor.newInstance(player.getConstructor().newInstance());
        Object owner = player.getConstructor().newInstance();
        Object active = particleCtor.newInstance(owner);
        check(entity.invoke(active) == owner, "Particle owner changed");
        check(list.size() == 2, "Expected one dispatcher plus unrelated callback");
        for (int i = 0; i < 2; i++) {
            vanilla.set(active, model.getConstructor().newInstance());
            vanilla.set(normal, model.getConstructor().newInstance());
            list.forEach(Runnable::run);
            check(vanilla.get(active) == null && vanilla.get(normal) == null, "Active models not reset");
            check(other[0] == i + 1, "Unrelated callback lost");
        }
        List<WeakReference<?>> refs = (List<WeakReference<?>>)registry.get(null);
        check(refs.size() == 2 && refs.get(0).get() == normal && refs.get(1).get() == active, "Weak registration failed");
        refs.get(0).clear();
        Object marker = model.getConstructor().newInstance();
        vanilla.set(normal, marker);
        list.forEach(Runnable::run);
        check(refs.size() == 1 && vanilla.get(normal) == marker, "Dead entry not pruned on reload");
        refs.get(0).clear();
        Object live = particleCtor.newInstance(owner);
        check(refs.size() == 1 && refs.get(0).get() == live, "Dead entry not pruned during registration");
        list.clear(); // Confluence calls this on LoggingOut.
        vanilla.set(live, marker);
        Object rejoined = particleCtor.newInstance(owner);
        vanilla.set(rejoined, marker);
        list.forEach(Runnable::run);
        check(list.size() == 1 && vanilla.get(rejoined) == null && vanilla.get(live) == marker, "Session isolation failed");
        check(entity.invoke(rejoined) == owner, "Particle owner changed after rejoin");
        System.out.println("PASS base and WithParticle, repeated reload, foreign callback, pruning, logout and rejoin");
    }
}
