import java.lang.invoke.*;
import java.lang.management.ManagementFactory;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicReferenceArray;
import net.minecraft.nbt.*;
import org.objectweb.asm.*;
import org.objectweb.asm.commons.*;
import org.objectweb.asm.tree.*;

public final class VerifyTetraDataKey implements Opcodes {
    private static MethodHandle key;
    private static AtomicReferenceArray<?> slots;
    private static volatile String sink;

    // Exercise actual HotAI output in isolation. No game registry, Forge, or item bootstrap.
    private static void load(ClassNode n) throws Exception {
        ClassNode output = new ClassNode();
        output.visit(n.version, ACC_PUBLIC | ACC_ABSTRACT | ACC_INTERFACE, n.name, null, "java/lang/Object", null);
        output.fields.add(n.fields.stream().filter(f -> f.name.equals(PatchTetraDataKey.SLOT)).findFirst().orElseThrow());
        for (MethodNode m : n.methods) if (m.name.startsWith("sdbf$tetra")) output.methods.add(m);
        MethodNode init = new MethodNode(ACC_STATIC, "<clinit>", "()V", null, null);
        for (AbstractInsnNode op : PatchTetraDataKey.method(n, "<clinit>").instructions) {
            init.instructions.add(op.clone(Map.of()));
            if (op instanceof FieldInsnNode f && f.name.equals(PatchTetraDataKey.SLOT)) break;
        }
        init.instructions.add(new InsnNode(RETURN));
        init.maxStack = 3;
        output.methods.add(init);
        ClassWriter writer = new ClassWriter(0);
        output.accept(new ClassRemapper(writer, new SimpleRemapper(n.name, "RoundTripDataKey")));
        MethodHandles.Lookup here = MethodHandles.lookup();
        Class<?> helper = here.defineClass(writer.toByteArray());
        key = MethodHandles.privateLookupIn(helper, here).findStatic(helper, "sdbf$tetraKey",
                MethodType.methodType(String.class, CompoundTag.class));
        slots = (AtomicReferenceArray<?>) helper.getField(PatchTetraDataKey.SLOT).get(null);
    }

    static String lookup(CompoundTag tag) {
        try { return (String) key.invokeExact(tag); }
        catch (Throwable t) { throw new AssertionError(t); }
    }
    static void check(boolean ok, String message) { if (!ok) throw new AssertionError(message); }
    static void compare(CompoundTag tag) {
        String expected = tag.toString();
        for (int i = 0; i < 4; i++) check(lookup(tag).equals(expected), "Wrong SNBT for " + expected);
    }
    static int slot(CompoundTag t) { return System.identityHashCode(t) & 63; }

    static CompoundTag sample() {
        CompoundTag root = new CompoundTag(), nested = new CompoundTag();
        root.m_128359_("id", "");
        root.m_128359_("double/head_left", "double/basic_hammer");
        root.m_128359_("custom", "标签 \"key\" \\ text 'Aa'");
        nested.m_128405_("level", 4);
        nested.m_128382_("bytes", new byte[] {1,2,3});
        nested.m_128385_("ints", new int[] {4,5,6});
        nested.m_128388_("longs", new long[] {7,8,9});
        root.m_128365_("data", nested);
        ListTag list = new ListTag();
        list.add(nested.m_6426_());
        list.add(new CompoundTag());
        root.m_128365_("modules", list);
        return root;
    }
    static <T extends Tag> T number(Class<T> type, Class<?> primitive, Object value) throws Exception {
        var ctor = type.getDeclaredConstructor(primitive);
        ctor.setAccessible(true);
        return ctor.newInstance(value);
    }
    static void mutations() throws Exception {
        CompoundTag t = sample(), sub = t.m_128469_("data");
        compare(t);
        check(lookup(t) == lookup(t), "No cache hit");
        t.m_128405_("Damage", 1); compare(t);
        t.m_128405_("Damage", 2); compare(t);
        t.m_128473_("Damage"); compare(t);
        t.m_128359_("hash", "Aa"); compare(t);
        int hash = t.hashCode();
        t.m_128359_("hash", "BB");
        check(t.hashCode() == hash, "Expected collision");
        compare(t);
        sub.m_128463_("bytes")[0]++; compare(t);
        sub.m_128465_("ints")[0]++; compare(t);
        sub.m_128467_("longs")[0]++; compare(t);
        ListTag list = t.m_128437_("modules", 10);
        list.m_128728_(0).m_128405_("level", 6); compare(t);
        Collections.swap(list, 0, 1); compare(t);
        sub.m_128365_("f", number(FloatTag.class, float.class, -0.0f)); compare(t);
        sub.m_128365_("f", number(FloatTag.class, float.class,  0.0f)); compare(t);
        sub.m_128365_("d", number(DoubleTag.class, double.class, -0.0)); compare(t);
        sub.m_128365_("d", number(DoubleTag.class, double.class,  0.0)); compare(t);

        CompoundTag custom = new CompoundTag() {
            @Override public String toString() { return "custom-" + m_128451_("level"); }
        };
        compare(custom);
        custom.m_128405_("level", 7); compare(custom);
        t.m_128365_("data", custom); compare(t);
        check(!(slots.get(slot(t)) instanceof Object[]), "Nested mod tag was cached");
        t.m_128359_("large", "x".repeat(6000)); compare(t);
        check(!(slots.get(slot(t)) instanceof Object[]), "Oversize tag was cached");
    }

    static long rate(CompoundTag tag, boolean hot) {
        var bean = (com.sun.management.ThreadMXBean) ManagementFactory.getThreadMXBean();
        long id = Thread.currentThread().getId();
        long start = bean.getThreadAllocatedBytes(id);
        for (int i = 0; i < 10000; i++) sink = hot ? lookup(tag) : tag.toString();
        return (bean.getThreadAllocatedBytes(id) - start) / 10000;
    }
    static void verify(ClassNode n) throws Exception {
        load(n);
        mutations();
        var workers = Executors.newFixedThreadPool(4);
        try {
            List<Future<?>> tests = new ArrayList<>();
            for (int i = 0; i < 4; i++) {
                int id = i;
                tests.add(workers.submit(() -> {
                    CompoundTag t = sample();
                    t.m_128405_("thread", id);
                    for (int j = 0; j < 300; j++) {
                        t.m_128405_("Damage", j);
                        compare(t);
                    }
                }));
            }
            for (Future<?> test : tests) test.get();
        } finally { workers.shutdownNow(); }
        CompoundTag t = sample();
        rate(t, false); rate(t, true);
        long original = rate(t, false), cached = rate(t, true);
        System.out.println("PASS: SRG NBT mutations, unsupported tags, concurrency. Sample bytes/op " + original + " -> " + cached);
        check(cached >= 0 && cached < original, "No allocation benefit in repeated lookup test");
    }
}
