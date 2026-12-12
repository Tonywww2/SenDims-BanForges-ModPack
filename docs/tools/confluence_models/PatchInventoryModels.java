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

/** Restore the Forge inventory lookup for Confluence custom item wrappers, not block or entity models. */
public final class PatchInventoryModels {
    static final String OWNER = "org/confluence/mod/client/event/ModClientSetups";
    static final String INPUT = "9e117c747ce681f19acfd0ae79a98313af1a0cb90d2653fa2f33f02873c212e3";
    static void check(boolean ok,String msg){if(!ok)throw new AssertionError(msg);}
    static String sha(byte[] b)throws Exception{
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));
    }
    static byte[] read(JarFile jar,String owner)throws IOException{
        try(var stream=jar.getInputStream(jar.getJarEntry(owner+".class"))){return stream.readAllBytes();}
    }
    static ClassNode node(byte[] b){ClassNode n=new ClassNode();new ClassReader(b).accept(n,0);return n;}
    static byte[] bytes(ClassNode n){var w=new ClassWriter(0);n.accept(w);return w.toByteArray();}

    static byte[] patch(String owner, byte[] original) throws Exception {
        check(INPUT.equals(sha(original)), "Unverified ModClientSetups build");
        ClassNode n = node(original);
        check(n.name.equals(owner), "Unexpected class");
        MethodNode m = n.methods.stream().filter(x -> x.name.equals("asCustomModel")).findFirst().orElseThrow();
        LdcInsnNode target = null;
        for (AbstractInsnNode i : m.instructions) {
            if (i instanceof LdcInsnNode literal && "standalone".equals(literal.cst)) {
                check(target == null, "Ambiguous model variant");
                check(i.getNext() instanceof MethodInsnNode call && call.name.equals("<init>")
                        && call.owner.equals("net/minecraft/client/resources/model/ModelResourceLocation")
                        && call.desc.equals("(Lnet/minecraft/resources/ResourceLocation;Ljava/lang/String;)V"),
                        "Model constructor changed");
                target = literal;
            }
        }
        check(target != null, "Missing standalone variant");
        target.cst = "inventory";
        new Analyzer<>(new BasicVerifier()).analyze(owner, m);
        byte[] result = bytes(n);
        target.cst = "standalone";
        check(Arrays.equals(bytes(n), bytes(node(original))), "Unexpected additional edits");
        return result;
    }
    static void build(String owner,byte[] original,Path build)throws Exception{
        var patched=patch(owner,original);
        Path fixture=Files.createTempDirectory(build,"fixture-");
        Path source=fixture.resolve(owner+".class");Files.createDirectories(source.getParent());Files.write(source,patched);
        byte[] first=bytes(new BytecodeTransformer(fixture,Map.of(owner,patched)).transform(node(original),null));
        Path diffPath=fixture.resolve(owner+".badiff");MemoryDiff diff=new MemoryDiff();
        try(var stream=Files.newInputStream(diffPath)){diff.deserialize(DefaultSerialization.newInstance(),stream);}
        byte[] next=bytes(new DiffTransformer(Map.of(owner,diff)).transform(node(original),null));
        check(Arrays.equals(first,patched)&&Arrays.equals(next,patched),"HotAI replay mismatch");
        Path dest=build.resolve("release/hotai/"+owner+".badiff");
        Files.createDirectories(dest.getParent());Files.copy(diffPath,dest,StandardCopyOption.REPLACE_EXISTING);
        System.out.println("PASS "+owner+" "+sha(original)+" -> "+sha(patched));
    }

    public static void main(String[] args) throws Exception {
        Path jar = Path.of(args[0], "mods", "ConfluenceOtherworld-forge-1.2.14-1.20.1-261210.jar");
        try (JarFile con = new JarFile(jar.toFile())) {
            build(OWNER, read(con, OWNER), Path.of(args[1]));
        }
    }
}
