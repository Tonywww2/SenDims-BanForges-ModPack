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

/** Only the homogeneous, unconditional paint phases in these pinned structures are eligible. */
public final class PatchCaves {
    static final String DIR = "org/confluence/mod/common/worldgen/structure/";
    static final String POS = "net/minecraft/core/BlockPos";
    static final String LIB = "org/confluence/lib/util/LibStructureUtils";
    static final String MATH = "org/confluence/lib/util/LibMathUtils";
    static final String GEO = "org/confluence/lib/util/LibGeometryUtils";
    static final String BODY = "lambda$findGenerationPoint$0";
    static final String JAR = "mods/ConfluenceOtherworld-forge-1.2.14-1.20.1-261210.jar";
    static final String EMBED = "META-INF/jarjar/org.confluence.lib.confluence_magic_lib-1.3.3.jar";
    static final String[] NAMES = {"MarbleCaveStructure","GraniteCaveStructure","ShimmerLakeStructure","CrimsonCaveStructure"};
    static final String[] HASHES = {
        "e025f7071d228189bbd45cc9b88efb1a48a31a5d1872a78ded46341b8de72d9a",
        "3a74617f6fc0d2360df71a53c40089fac1f6cb907c4165b66314a5e0aa3c90d0",
        "f468b4f6c9a182b4f65025abe6fad5fcd958ee5250d94daa6c45aa51dff7b036",
        "4c051885e7d591830f3e544a12b64c8fadf0e0d6f3d30d0c4e60bf5917fad4e1"
    };
    static final String LIB_HASH = "6bb994b8c2a16f3cadf29e43b54179f92e27ef33067d0d4ec2f67ddca8729363";

    static void check(boolean ok, String message) {
        if (!ok) throw new IllegalStateException(message);
    }
    static ClassNode read(byte[] source) {
        ClassNode c = new ClassNode();
        new ClassReader(source).accept(c, ClassReader.EXPAND_FRAMES);
        return c;
    }
    static byte[] write(ClassNode c) {
        ClassWriter w = new ClassWriter(0);
        c.accept(w);
        return w.toByteArray();
    }
    static String hash(byte[] b) throws Exception {
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));
    }
    static Map<String,byte[]> sources(Path root) throws Exception {
        var result = new HashMap<String,byte[]>();
        try (var z = new ZipFile(root.resolve(JAR).toFile())) {
            for (int i=0; i<NAMES.length; i++) {
                String name = DIR + NAMES[i];
                try (var in = z.getInputStream(z.getEntry(name + ".class"))) {
                    var bytes = in.readAllBytes();
                    check(hash(bytes).equals(HASHES[i]), "Unexpected input " + name);
                    result.put(name,bytes);
                }
            }
            try (var nested = new ZipInputStream(z.getInputStream(z.getEntry(EMBED)))) {
                for (ZipEntry e; (e=nested.getNextEntry())!=null;) {
                    for (String name : List.of(LIB, MATH, GEO)) {
                        if (e.getName().equals(name + ".class")) result.put(name,nested.readAllBytes());
                    }
                }
            }
        }
        check(hash(result.get(LIB)).equals(LIB_HASH), "Unexpected shape library");
        return result;
    }
    static MethodNode body(ClassNode c) {
        return c.methods.stream().filter(m -> m.name.equals(BODY)).findFirst().orElseThrow();
    }
    static List<MethodInsnNode> calls(MethodNode m, String owner, String name) {
        return Arrays.stream(m.instructions.toArray()).filter(MethodInsnNode.class::isInstance)
            .map(MethodInsnNode.class::cast).filter(i -> i.owner.equals(owner) && i.name.equals(name)).toList();
    }
    static AbstractInsnNode prev(AbstractInsnNode n) {
        do { n = n.getPrevious(); } while (n.getOpcode() < 0);
        return n;
    }
    static void replace(MethodNode m, MethodInsnNode call, String name, String target, int origin, int scratch) {
        check(call.getOpcode() == INVOKESTATIC && call.desc.endsWith(")V"), "unexpected method");
        m.instructions.insertBefore(call,new VarInsnNode(ALOAD,origin));
        m.instructions.insertBefore(call,new VarInsnNode(ALOAD,scratch));
        call.desc = call.desc.replace(")V","L" + POS + ";[J)V");
        call.owner = target;
        call.name = "sdbf$" + name;
    }
    static void clear(MethodNode m, AbstractInsnNode before, int scratch) {
        InsnList code = new InsnList();
        code.add(new VarInsnNode(ALOAD,scratch));
        code.add(new InsnNode(LCONST_0));
        code.add(new MethodInsnNode(INVOKESTATIC,"java/util/Arrays","fill","([JJ)V",false));
        m.instructions.insertBefore(before,code);
    }
    static List<MethodInsnNode> patchLayers(ClassNode c, MethodNode m, int which, boolean lake) {
        int anchor = which == 0 ? 5 : 4, scratch = m.maxLocals++;
        int map = anchor + 1;
        var writes = calls(m, LIB, lake ? "lineSet" : "ellipsoid");
        check(writes.size() == (which == 0 ? 2 : 3), "Wrong phase count");
        var iter = calls(m, "java/util/List", "iterator");
        AbstractInsnNode first = lake ? writes.get(0) : prev(iter.get(2));
        if (lake) for (int i = 0; i < 6; i++) first = prev(first);
        check(first instanceof VarInsnNode v && v.getOpcode() == ALOAD &&
            v.var == (lake ? 8 : which == 0 ? 12 : 11), "Wrong point list");
        // Append one reference to the existing expanded frames. Release it at the end of the last phase.
        AbstractInsnNode last = lake ? writes.get(2) : writes.get(1);
        check(first.getPrevious() != null && last.getNext() != null, "Incomplete phase");
        AbstractInsnNode after = last.getNext();
        if (!lake) {
            var branch = (JumpInsnNode)Arrays.stream(m.instructions.toArray())
                .filter(n -> n.getOpcode()==IFEQ && m.instructions.indexOf(n)>m.instructions.indexOf(iter.get(3)))
                .findFirst().orElseThrow();
            check(m.instructions.indexOf(branch.label)>m.instructions.indexOf(last)
                && prev(branch.label).getOpcode()==GOTO, "Wrong exit");
            after = branch.label;
        }
        for (AbstractInsnNode n=first; n!=after; n=n.getNext()) {
            if (n instanceof FrameNode f) {
                check(f.type == F_NEW, "Expected expanded frames");
                int size = 0;
                for (Object t : f.local) size += LONG.equals(t) || DOUBLE.equals(t) ? 2 : 1;
                check(size<=scratch, "Overlapping local");
                while (size++ < scratch) f.local.add(TOP);
                f.local.add("[J");
            }
        }
        InsnList alloc = new InsnList();
        alloc.add(new LdcInsnNode(32768));
        alloc.add(new IntInsnNode(NEWARRAY,T_LONG));
        alloc.add(new VarInsnNode(ASTORE,scratch));
        m.instructions.insertBefore(first,alloc);
        if (lake) {
            for (int i=1; i<=2; i++) {
                // Previous statement is complete, the operand stack is empty.
                clear(m,writes.get(i-1).getNext(),scratch);
            }
            replace(m,writes.get(0),"lake",c.name,anchor,scratch);
            replace(m,writes.get(1),"lakeSplit",c.name,anchor,scratch);
            replace(m,writes.get(2),"lakeSplit",c.name,anchor,scratch);
            m.instructions.insert(last,new VarInsnNode(ASTORE,scratch));
            m.instructions.insert(last,new InsnNode(ACONST_NULL));
        } else {
            AbstractInsnNode second = prev(iter.get(3));
            check(second instanceof VarInsnNode v && v.var==((VarInsnNode)first).var, "Changed layer boundary");
            clear(m,second,scratch);
            for (int i=0; i<2; i++) {
                var call = writes.get(i);
                check(prev(call) instanceof VarInsnNode v && v.var==map &&
                    prev(prev(call)).getOpcode()==ICONST_1 &&
                    prev(prev(prev(call))).getOpcode()==(i==0 ? ICONST_1 : ICONST_0), "Unsafe write phase");
                replace(m,call,"ellipsoid",c.name,anchor,scratch);
            }
        }
        m.maxStack += 3;
        return writes;
    }
    static byte[] patch(byte[] original, int which) throws Exception {
        boolean lake = which == 2, room = which == 3;
        ClassNode c = read(original);
        MethodNode m = body(c);
        List<MethodInsnNode> writes;
        if (room) {
            var rooms=calls(m,LIB,"ball").stream().filter(n -> n.desc.startsWith("(II")).toList();
            check(rooms.size()==2,"Unexpected room count");
            MethodInsnNode deep=rooms.get(1);
            check(deep.getOpcode()==INVOKESTATIC && prev(deep).getOpcode()==ICONST_0
                && prev(prev(deep)).getOpcode()==ICONST_1, "Changed room values");
            deep.owner=c.name;
            deep.name="sdbf$room";
            writes=List.of(deep);
        } else {
            writes=patchLayers(c,m,which,lake);
        }
        ClassNode template = new ClassNode();
        try (var in=PatchCaves.class.getResourceAsStream("/CaveTemplate.class")) {
            var remap = new SimpleRemapper(Map.of("CaveTemplate", c.name, "CaveTemplate$Pos", POS,
                "CaveTemplate$Geometry", MATH, "CaveTemplate$Lib", LIB,
                "CaveTemplate$Shapes", GEO, "CaveTemplate$Source", "net/minecraft/util/RandomSource",
                "CaveTemplate$Rand", "net/minecraft/world/level/levelgen/WorldgenRandom"));
            new ClassReader(in).accept(new ClassRemapper(template,remap), ClassReader.EXPAND_FRAMES);
        }
        for (var helper : template.methods) {
            if (!helper.name.startsWith("sdbf$")) continue;
            if (!room && helper.name.equals("sdbf$room")) continue;
            if ((lake || room) ? helper.name.equals("sdbf$ellipsoid") : helper.name.startsWith("sdbf$lake")) continue;
            c.methods.add(helper);
        }
        for (var call : writes) if (call.owner.equals(c.name))
            check(c.methods.stream().anyMatch(h -> h.name.equals(call.name) && h.desc.equals(call.desc)), "Helper mismatch");
        byte[] bytes = write(c);
        ClassNode restored = read(bytes);
        for (var method : restored.methods) new Analyzer<>(new BasicVerifier()).analyze(c.name,method);
        restored.methods.removeIf(h -> h.name.startsWith("sdbf$"));
        ClassNode before = read(original);
        restored.methods.set(c.methods.indexOf(m),body(before));
        check(Arrays.equals(write(restored),write(before)), "Unrelated code changed");
        return bytes;
    }
    public static void main(String[] args) throws Exception {
        var sources = sources(Path.of(args[0]));
        Path out = Path.of(args[1]), hotai = out.resolve("hotai");
        for (int i=0; i<NAMES.length; i++) {
            String name = DIR + NAMES[i];
            byte[] src = sources.get(name), patched = patch(src,i);
            Path file = hotai.resolve(name+".class"), diff = hotai.resolve(name+".badiff");
            Files.createDirectories(file.getParent());
            Files.write(file,patched,StandardOpenOption.CREATE_NEW);
            byte[] first = write(new BytecodeTransformer(hotai, Map.of(name,patched)).transform(read(src),null));
            check(!Files.exists(file) && Files.isRegularFile(diff),"Missing delta");
            MemoryDiff delta = new MemoryDiff();
            try (var in=Files.newInputStream(diff)) { delta.deserialize(DefaultSerialization.newInstance(),in); }
            byte[] second = write(new DiffTransformer(Map.of(name,delta)).transform(read(src),null));
            check(Arrays.equals(first,patched) && Arrays.equals(second,patched),"HotAI restart changed bytecode");
            ClassNode compact = new ClassNode();
            new ClassReader(src).accept(compact,0);
            var replay = write(new DiffTransformer(Map.of(name,delta)).transform(compact,null));
            check(Arrays.equals(second,replay),"Different replay with compressed frames");
            Files.write(out.resolve(NAMES[i]+".class"),second);
            System.out.println("Verified " + NAMES[i] + " through HotAI restart");
        }
    }
}
