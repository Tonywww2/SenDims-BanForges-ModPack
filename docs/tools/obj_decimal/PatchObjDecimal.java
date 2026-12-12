import java.io.*;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import java.util.jar.JarFile;
import org.badiff.imp.MemoryDiff;
import org.badiff.io.DefaultSerialization;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;
import org.objectweb.asm.tree.analysis.Analyzer;
import org.objectweb.asm.tree.analysis.BasicVerifier;
import youyihj.hotai.transformers.BytecodeTransformer;
import youyihj.hotai.transformers.DiffTransformer;

/** Generate a HotAI delta for one audited OBJ parser method. No game files are modified. */
public final class PatchObjDecimal {
    static final String OWNER="com/tonywww/slashblade_sendims/startup/ObjMeshData$Tokens";
    static final String ORIGINAL="4883a23012535079199cd8db28a4e17ad1ca6a8e79d321cad221ebeabba230a7";
    static final String CALLER="d0767a9a2c39f4aa262ec7e360486ab4593ea00ab3123730128ce71e42566294";

    // This method is copied into Tokens, whose decimal(i) check runs first.
    static final class Template {
        int[] starts, ends;
        String line;
        float floating(int token) {
            int begin=starts[token], end=ends[token];
            boolean negative=line.charAt(begin)=='-';
            int pos=negative?begin+1:begin;
            if (end-pos<=15) {
                // At most 15 digits. Both integers are exact in long and double.
                long digits=0, divisor=1;
                boolean fraction=false;
                for (int i=pos;i<end;i++) {
                    char c=line.charAt(i);
                    if (c=='.' && !fraction) { fraction=true; continue; }
                    if (c<'0' || c>'9') return Float.parseFloat(line.substring(begin,end));
                    digits=digits*10+(c-'0');
                    if (fraction) divisor*=10;
                }
                double value=(double)digits/divisor;
                // A nonzero value here is normal in binary32. The only ambiguity
                // when converting a rounded binary64 value to binary32 is if the
                // intermediate lies exactly halfway between two floats. Their
                // midpoints have a 1 followed by 28 zeros in the discarded bits.
                if ((Double.doubleToRawLongBits(value)&0x1fff_ffffL)!=0x1000_0000L)
                    return (float)(negative?-value:value); // retains negative zero
            }
            return Float.parseFloat(line.substring(begin,end));
        }
    }
    static byte[] read(JarFile jar,String name) throws Exception {
        try(var s=jar.getInputStream(jar.getJarEntry(name+".class"))){return s.readAllBytes();}
    }
    static String sha(byte[] b)throws Exception {
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));
    }
    static ClassNode node(byte[] b) {
        var c=new ClassNode();new ClassReader(b).accept(c,0);return c;
    }
    static byte[] emit(ClassNode n) {
        var w=new ClassWriter(0);n.accept(w);return w.toByteArray();
    }
    static MethodNode decimal(ClassNode n) {
        return n.methods.stream().filter(m->m.name.equals("floating")&&m.desc.equals("(I)F")).findFirst().orElseThrow();
    }
    static void check(boolean v,String msg) {
        if(!v) throw new AssertionError(msg);
    }
    public static void main(String[] args)throws Exception {
        byte[] original;
        try(var jar=new JarFile(args[0])) {
            original=read(jar,OWNER);
            check(sha(original).equals(ORIGINAL),"Unsupported Tokens class. Re-audit before use.");
            check(sha(read(jar,OWNER.substring(0,OWNER.indexOf('$')))).equals(CALLER),"Unsupported caller");
        }
        var target=node(original);
        var method=decimal(target);
        try(var in=Template.class.getResourceAsStream("/"+Type.getInternalName(Template.class)+".class")){
            var model=node(in.readAllBytes());
            var replacement=decimal(model);
            for(var i:replacement.instructions) {
                if (i instanceof FrameNode frame) {
                    if(frame.local!=null)Collections.replaceAll(frame.local,model.name,OWNER);
                    if(frame.stack!=null)Collections.replaceAll(frame.stack,model.name,OWNER);
                }
                if(i instanceof FieldInsnNode f) {
                    check(f.owner.equals(model.name)&&target.fields.stream().anyMatch(x->x.name.equals(f.name)&&x.desc.equals(f.desc)),"field mismatch");
                    f.owner=OWNER;
                }
                if(i instanceof MethodInsnNode m)check(m.owner.startsWith("java/lang/"),"unexpected dependency");
            }
            method.instructions=replacement.instructions;
            method.maxLocals=replacement.maxLocals;
            method.maxStack=replacement.maxStack;
            method.localVariables=null;
            method.tryCatchBlocks=replacement.tryCatchBlocks;
        }
        for(var m:target.methods)new Analyzer<>(new BasicVerifier()).analyze(OWNER,m);
        byte[] patched=emit(target);
        check(!new String(patched,java.nio.charset.StandardCharsets.ISO_8859_1).contains("PatchObjDecimal"),"retained tool dependency");
        Path out=Path.of(args[1]);
        var temp=Files.createTempDirectory(out,"delta-");
        var file=temp.resolve(OWNER+".class");
        Files.createDirectories(file.getParent()); Files.write(file,patched);
        byte[] first=emit(new BytecodeTransformer(temp,Map.of(OWNER,patched)).transform(node(original),null));
        check(Arrays.equals(first,patched),"HotAI bytecode roundtrip");
        var diffPath=temp.resolve(OWNER+".badiff");
        var diff=new MemoryDiff();
        try(var in=Files.newInputStream(diffPath)){diff.deserialize(DefaultSerialization.newInstance(),in);}
        byte[] second=emit(new DiffTransformer(Map.of(OWNER,diff)).transform(node(original),null));
        check(Arrays.equals(second,patched),"HotAI restart roundtrip");
        var replay=out.resolve("replay/"+OWNER+".class"); Files.createDirectories(replay.getParent()); Files.write(replay,second);
        var dest=out.resolve("candidate/hotai/"+OWNER+".badiff"); Files.createDirectories(dest.getParent());
        Files.copy(diffPath,dest,StandardCopyOption.REPLACE_EXISTING);
        System.out.println("Verified HotAI roundtrip, class "+sha(patched)+", delta "+sha(Files.readAllBytes(dest)));
    }
}
