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

import java.util.concurrent.atomic.AtomicReferenceArray;
import com.elfmcys.yesstevemodel.oOoOoOOooOOO0OO0oooO00oO;
import com.elfmcys.yesstevemodel.O0o0OOO00000oO00O00oOOo0;

/** Pool only the immutable scalar class stored in the three private fields of a YSM vector. */
public final class PatchYsmConstants {
    static final String PKG="com/elfmcys/yesstevemodel/";
    static final String OWNER=PKG+"o0oO0ooOo0o0OOO0oo0Ooooo";
    static final String SCALAR=PKG+"oOoOoOOooOOO0OO0oooO00oO";
    static final String EXPR=PKG+"O0o0OOO00000oO00O00oOOo0";
    static final String TYPE="L"+EXPR+";";
    static final String ORIGINAL="45e73147172467cd47e2dabfbce2a71156276963c13a476d199cf5fe30691a50";
    static final String SCALAR_SHA="e7ff82ff27c2e45aff977947cfd129097b6b163de9b0eb8bf542bf35c0d50f1a";
    static final String EXPR_SHA="21f21ea3a714d5aa0a92760efb017a83bb7795df7d6a153cf0200c31e384e996";

    // No additional runtime class. These members are transplanted into the vector itself.
    static final class Template {
        private static final AtomicReferenceArray<oOoOoOOooOOO0OO0oooO00oO> sdbf$pool=new AtomicReferenceArray<>(32768);
        private static O0o0OOO00000oO00O00oOOo0 sdbf$constant(O0o0OOO00000oO00O00oOOo0 expression) {
            if (expression==null||expression.getClass()!=oOoOoOOooOOO0OO0oooO00oO.class) return expression;
            oOoOoOOooOOO0OO0oooO00oO scalar=(oOoOoOOooOOO0OO0oooO00oO)expression;
            float value=scalar.Oo0Oo0o00O00Oo0OOoOOoooo();
            if (!Float.isFinite(value)) return expression;
            int raw=Float.floatToRawIntBits(value);
            int h=(raw^(raw>>>16))*0x7feb352d;
            int index=(h^(h>>>15)) & 32767;
            oOoOoOOooOOO0OO0oooO00oO previous=sdbf$pool.get(index);
            if(previous!=null&&Float.floatToRawIntBits(previous.Oo0Oo0o00O00Oo0OOoOOoooo())==raw) return previous;
            // Eviction and concurrent misses can only lower the hit rate.
            sdbf$pool.set(index,scalar);
            return scalar;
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
    static void check(boolean cond,String label){if(!cond)throw new AssertionError(label);}
    public static void main(String[] args)throws Exception {
        byte[] original;
        try(var jar=new JarFile(args[0])) {
            original=read(jar,OWNER);
            check(sha(original).equals(ORIGINAL),"Unsupported vector class");
            check(sha(read(jar,SCALAR)).equals(SCALAR_SHA),"Unsupported scalar class");
            check(sha(read(jar,EXPR)).equals(EXPR_SHA),"Unsupported expression interface");
        }
        var target=node(original);
        check(target.fields.size()==3&&target.methods.size()==2,"unexpected vector layout");
        for(var f:target.fields) check(f.desc.equals(TYPE)&&f.access==(Opcodes.ACC_PRIVATE|Opcodes.ACC_FINAL),"component");
        int stores=0,loads=0;
        for(var m:target.methods){
            boolean ctor=m.name.equals("<init>")&&m.desc.equals("("+TYPE.repeat(3)+")V");
            for(var ins:m.instructions.toArray()){
                int op=ins.getOpcode();
                check(op!=Opcodes.IF_ACMPEQ&&op!=Opcodes.IF_ACMPNE,"unexpected identity use");
                if(ins instanceof FieldInsnNode f){
                    check(f.owner.equals(OWNER)&&f.desc.equals(TYPE),"component access");
                    if(ctor&&op==Opcodes.PUTFIELD){
                        m.instructions.insertBefore(f,new MethodInsnNode(Opcodes.INVOKESTATIC,OWNER,"sdbf$constant","("+TYPE+")"+TYPE,false));
                        stores++;
                    }else if(!ctor&&op==Opcodes.GETFIELD)loads++;
                    else throw new AssertionError("unexpected vector use");
                }
            }
        }
        check(stores==3&&loads==3,"expected three components");
        try(var in=Template.class.getResourceAsStream("/"+Type.getInternalName(Template.class)+".class")){
            var model=node(in.readAllBytes());
            target.fields.addAll(model.fields);
            for(var m:model.methods){
                if(m.name.equals("<init>"))continue;
                check(m.name.equals("<clinit>")||m.name.equals("sdbf$constant"),"unexpected template method");
                for(var i:m.instructions)if(i instanceof FieldInsnNode f&&f.owner.equals(model.name)) f.owner=OWNER;
                target.methods.add(m);
            }
        }
        for(var m:target.methods)new Analyzer<>(new BasicVerifier()).analyze(OWNER,m);
        byte[] patched=emit(target);
        check(!new String(patched,java.nio.charset.StandardCharsets.ISO_8859_1).contains("PatchYsmConstants"),"retained tool dependency");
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
