import java.io.*;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import java.util.jar.JarFile;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;
import org.objectweb.asm.tree.analysis.*;
import org.badiff.imp.MemoryDiff;
import org.badiff.io.DefaultSerialization;
import youyihj.hotai.transformers.BytecodeTransformer;
import youyihj.hotai.transformers.DiffTransformer;

/** Limit Xaero's temporary tint-world reference to one synchronous map-writing call. */
public final class PatchXaero implements Opcodes {
    static final String WRITER = "xaero/common/minimap/write/MinimapWriter";
    static final String CALC = "xaero/common/minimap/write/biome/BiomeBlendCalculator";
    static final String LEVEL = "net/minecraft/world/level/Level";
    static final String PREPARE = "(L"+LEVEL+";Z)V";
    static final String WRITE = "(Lxaero/common/minimap/MinimapProcessor;DDDL"+LEVEL+";IZ)Z";
    static void require(boolean value, String why) {
        if (!value) throw new AssertionError(why);
    }
    static byte[] entry(JarFile jar,String owner) throws IOException {
        try (var stream=jar.getInputStream(jar.getJarEntry(owner+".class"))) {return stream.readAllBytes();}
    }
    static String sha(byte[] b) throws Exception {
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));
    }
    static ClassNode node(byte[] b) {
        var n=new ClassNode(); new ClassReader(b).accept(n,0); return n;
    }
    static byte[] bytes(ClassNode n) {
        var w=new ClassWriter(0); n.accept(w); return w.toByteArray();
    }
    static MethodNode method(ClassNode n,String name) {
        return n.methods.stream().filter(m->m.name.equals(name)).findFirst().orElseThrow();
    }
    static InsnList prepare(boolean active) {
        InsnList out = new InsnList();
        out.add(new VarInsnNode(ALOAD,0));
        out.add(new FieldInsnNode(GETFIELD, WRITER, "biomeBlendCalculator", "L"+CALC+";"));
        if (active) {
            out.add(new VarInsnNode(ALOAD,8));
            out.add(new VarInsnNode(ALOAD,0));
            out.add(new FieldInsnNode(GETFIELD, WRITER, "loadingBiomeBlending", "Z"));
        } else {
            out.add(new InsnNode(ACONST_NULL));
            out.add(new InsnNode(ICONST_0));
        }
        out.add(new MethodInsnNode(INVOKEVIRTUAL,CALC,"prepare",PREPARE,false));
        return out;
    }
    static void scope(MethodNode m) {
        require(m.name.equals("writeChunk") && m.desc.equals(WRITE) && (m.access & ACC_STATIC)==0,"writeChunk");
        AbstractInsnNode exit=null;
        for (var insn : m.instructions.toArray()) if (insn.getOpcode()==IRETURN) {
            require(exit==null,"extra return"); exit=insn;
        }
        require(exit!=null,"missing return");
        // On partial tiles the original writer jumps past its initial prepare.
        // Restore the current world even there. Keep the original call so option
        // changes at the start of a full rescan still take effect immediately.
        var start=new LabelNode(); var end=new LabelNode(); var onFailure=new LabelNode();
        var prologue=prepare(true); prologue.add(start); m.instructions.insert(prologue);
        var finish=prepare(false); finish.insert(end); m.instructions.insertBefore(exit,finish);
        // The original monitor handlers have priority. Preserve the boolean or
        // exception on the operand stack across the field reset.
        m.tryCatchBlocks.add(new TryCatchBlockNode(start,end,onFailure,null));
        m.instructions.add(onFailure);
        m.instructions.add(new FrameNode(F_FULL,1,new Object[]{WRITER},1,new Object[]{"java/lang/Throwable"}));
        m.instructions.add(prepare(false));
        m.instructions.add(new InsnNode(ATHROW));
        m.maxStack=Math.max(4,m.maxStack);
    }
    static void checkMethod(ClassNode n, int expectedPrepare, int expectedHandlers) throws Exception {
        var m=method(n,"writeChunk");
        require(m.tryCatchBlocks.size()==expectedHandlers,"handler count");
        int prepares=0, tiles=0;
        for (var insn:m.instructions.toArray()) if (insn instanceof MethodInsnNode call) {
            if(call.owner.equals(CALC) && call.name.equals("prepare") && call.desc.equals(PREPARE)) prepares++;
            if(call.owner.equals(WRITER) && call.name.equals("writeTile")) tiles++;
        }
        require(prepares==expectedPrepare && tiles==1,"prepare and writer call sites");
        new Analyzer<>(new BasicVerifier()).analyze(n.name,m);
    }
    static byte[] roundTrip(String owner,byte[] original,byte[] patched,Path build) throws Exception {
        Path fixture=Files.createTempDirectory(build,"hotai-test-");
        Path source=fixture.resolve(owner+".class");Files.createDirectories(source.getParent());Files.write(source,patched);
        byte[] first=bytes(new BytecodeTransformer(fixture,Map.of(owner,patched)).transform(node(original),null));
        Path diffPath=fixture.resolve(owner+".badiff");MemoryDiff diff=new MemoryDiff();
        try(var stream=Files.newInputStream(diffPath)){diff.deserialize(DefaultSerialization.newInstance(),stream);}
        byte[] next=bytes(new DiffTransformer(Map.of(owner,diff)).transform(node(original),null));
        require(Arrays.equals(first,patched) && Arrays.equals(next,patched),"HotAI restart differs: "+owner);
        checkMethod(node(next),4,5);
        Path artifact=build.resolve("release/hotai/"+owner+".badiff");
        Files.createDirectories(artifact.getParent());Files.copy(diffPath,artifact,StandardCopyOption.REPLACE_EXISTING);
        return next;
    }
    public static void main(String[] args)throws Exception {
        Path root=Path.of(args[0]),build=Path.of(args[1]);
        Path minimap=root.resolve("mods/xaerominimap-forge-1.20.1-26.6.0.jar");
        try(var jar=new JarFile(minimap.toFile())) {
            byte[] original=entry(jar,WRITER), calc=entry(jar,CALC);
            require(sha(original).equals("900e7623674fb261b858d4e6183f8c7eb4201810f1de95c7edd1d52e3248603a"),"Unsupported MinimapWriter");
            require(sha(calc).equals("5c1da678f2b0b5a16c8e89fbad35e0534102c03343c99cd9c0207bcb9c62a184"),"Unsupported BiomeBlendCalculator");
            VerifyXaero.check(calc);
            var n=node(original);
            checkMethod(n,1,4);
            scope(method(n,"writeChunk"));
            checkMethod(n,4,5);
            byte[] result=roundTrip(WRITER,original,bytes(n),build);
            System.out.println(WRITER+" "+sha(original)+" -> "+sha(result));
        }
        System.out.println("PASS Xaero 26.6.0. Write scope and HotAI restart verified.");
    }
}
