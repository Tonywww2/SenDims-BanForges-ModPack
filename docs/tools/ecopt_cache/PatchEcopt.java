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

/** Converts the per-chunk ECOpt client table to half capacity. No server changes. */
public final class PatchEcopt implements Opcodes {
    static final String CACHE = "first/ecopt/EcoptBlockCache";
    static final String TABLE = CACHE+"$Table", ENTRY = CACHE+"$Entry";
    static final String LEVEL = "net/minecraft/world/level/Level";
    static final String CHUNK = "net/minecraft/world/level/chunk/LevelChunk";
    static final String FACTORY = "sdbf$allocateTable";
    static final String NEW_DESC = "(L"+CHUNK+";)L"+TABLE+";";
    static final Map<String,String> SHA = Map.of(
        CACHE, "b7777ed624fcf14bf740bbd260390e950bcae191e1b587e40480083c539a2dc6",
        TABLE, "aa77b4197c3a83bd0481c27ee7873b624f3bea6ce5097f440216387a174aa207");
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
    static InsnList capacity(int local, int constant) {
        InsnList q=new InsnList();
        q.add(new VarInsnNode(ALOAD,local));
        q.add(new FieldInsnNode(GETFIELD,TABLE,"entries","[L"+ENTRY+";"));
        q.add(new InsnNode(ARRAYLENGTH));
        if (constant==1023) {q.add(new InsnNode(ICONST_1));q.add(new InsnNode(ISUB));}
        if (constant==768) {
            q.add(new InsnNode(ICONST_3));q.add(new InsnNode(IMUL));
            q.add(new InsnNode(ICONST_2));q.add(new InsnNode(IUSHR));
        }
        return q;
    }
    static void patchBounds(MethodNode m,int local,int expectedSlots,int expectedMasks,int expectedLimits,int expectedHashes) {
        int slots=0,masks=0,limits=0,hashes=0;
        for (var i:m.instructions.toArray()) {
            if (i instanceof IntInsnNode n && n.getOpcode()==SIPUSH) {
                switch(n.operand) {
                    case 1024 -> slots++;
                    case 1023 -> masks++;
                    case 768 -> limits++;
                    default -> throw new AssertionError("Unexpected bound "+n.operand);
                }
                m.instructions.insertBefore(n,capacity(local,n.operand));m.instructions.remove(n);
            }
            if(i instanceof MethodInsnNode call && call.owner.equals(CACHE) && call.name.equals("slot")) {
                require(call.desc.equals("(J)I"), "hash signature");
                InsnList mask=capacity(local,1023);mask.add(new InsnNode(IAND));
                m.instructions.insert(call,mask);hashes++;
            }
        }
        require(slots==expectedSlots && masks==expectedMasks && limits==expectedLimits && hashes==expectedHashes,
            "Unexpected capacity uses in "+m.name);
        m.maxStack+=3;
    }
    static void patchTable(ClassNode n) {
        patchBounds(method(n,"clear"),0,1,0,0,0);
        // Keep the original 1024-slot constructor. Only the client calls this additional constructor.
        var ctor=new MethodNode(0,"<init>","(Z)V",null,null);
        ctor.visitCode();
        ctor.visitVarInsn(ALOAD,0);ctor.visitMethodInsn(INVOKESPECIAL,"java/lang/Object","<init>","()V",false);
        ctor.visitVarInsn(ALOAD,0);ctor.visitIntInsn(SIPUSH,512);ctor.visitTypeInsn(ANEWARRAY,ENTRY);
        ctor.visitFieldInsn(PUTFIELD,TABLE,"entries","[L"+ENTRY+";");
        ctor.visitInsn(RETURN);ctor.visitMaxs(2,2);ctor.visitEnd();
        n.methods.add(ctor);
    }
    static void patchCache(ClassNode n) {
        var read=method(n,"getBlockState");var fill=method(n,"fill");
        patchBounds(read,2,1,1,0,1);
        patchBounds(fill,4,1,1,1,2);
        int count=0;
        for(var i:read.instructions.toArray()) {
            if (i instanceof TypeInsnNode a && a.getOpcode()==NEW && a.desc.equals(TABLE)) {
                var dup=a.getNext();var call=dup.getNext();
                require(dup.getOpcode()==DUP && call instanceof MethodInsnNode c &&
                    c.owner.equals(TABLE) && c.name.equals("<init>") && c.desc.equals("()V"),"constructor shape");
                read.instructions.set(a,new VarInsnNode(ALOAD,0));read.instructions.remove(dup);
                read.instructions.set(call,new MethodInsnNode(INVOKESTATIC,CACHE,FACTORY,NEW_DESC,false));count++;
            }
        }
        require(count==1,"one allocation site");
        // A missing companion patch must not break the original table in a partial deployment.
        var m=new MethodNode(ACC_PRIVATE|ACC_STATIC,FACTORY,NEW_DESC,null,null);
        Label begin=new Label(), end=new Label(), failed=new Label(), fallback=new Label();
        m.visitCode();m.visitTryCatchBlock(begin,end,failed,"java/lang/NoSuchMethodError");
        m.visitLabel(begin);
        m.visitVarInsn(ALOAD,0);m.visitMethodInsn(INVOKEVIRTUAL,CHUNK,"m_62953_","()L"+LEVEL+";",false);
        m.visitVarInsn(ASTORE,1);
        m.visitVarInsn(ALOAD,1);m.visitJumpInsn(IFNULL,fallback);
        m.visitVarInsn(ALOAD,1);m.visitFieldInsn(GETFIELD,LEVEL,"f_46443_","Z");m.visitJumpInsn(IFEQ,fallback);
        m.visitTypeInsn(NEW,TABLE);m.visitInsn(DUP);m.visitInsn(ICONST_1);
        m.visitMethodInsn(INVOKESPECIAL,TABLE,"<init>","(Z)V",false);m.visitLabel(end);m.visitInsn(ARETURN);
        m.visitLabel(failed);m.visitFrame(F_SAME1,0,null,1,new Object[]{"java/lang/NoSuchMethodError"});
        m.visitInsn(POP);
        m.visitLabel(fallback);m.visitFrame(F_SAME,0,null,0,null);
        m.visitTypeInsn(NEW,TABLE);m.visitInsn(DUP);m.visitMethodInsn(INVOKESPECIAL,TABLE,"<init>","()V",false);
        m.visitInsn(ARETURN);m.visitMaxs(3,2);m.visitEnd();
        n.methods.add(m);
    }
    static byte[] roundTrip(String owner,byte[] original,byte[] patched,Path build) throws Exception {
        Path fixture=Files.createTempDirectory(build,"hotai-test-");
        Path source=fixture.resolve(owner+".class");Files.createDirectories(source.getParent());Files.write(source,patched);
        byte[] first=bytes(new BytecodeTransformer(fixture,Map.of(owner,patched)).transform(node(original),null));
        Path diffPath=fixture.resolve(owner+".badiff");MemoryDiff diff=new MemoryDiff();
        try(var stream=Files.newInputStream(diffPath)){diff.deserialize(DefaultSerialization.newInstance(),stream);}
        byte[] next=bytes(new DiffTransformer(Map.of(owner,diff)).transform(node(original),null));
        require(Arrays.equals(first,patched) && Arrays.equals(next,patched),"HotAI restart differs: "+owner);
        Path artifact=build.resolve("release/hotai/"+owner+".badiff");
        Files.createDirectories(artifact.getParent());Files.copy(diffPath,artifact,StandardCopyOption.REPLACE_EXISTING);
        return next;
    }
    public static void main(String[] args)throws Exception{
        Path root=Path.of(args[0]),build=Path.of(args[1]),forge=Path.of(args[2]);
        Path ecopt=root.resolve("mods/ecopt-1.20.1.2.jar");
        try(var jar=new JarFile(forge.toFile())){
            var level=node(entry(jar,LEVEL));var chunk=node(entry(jar,CHUNK));
            require(level.fields.stream().anyMatch(f->f.name.equals("f_46443_") && f.desc.equals("Z") &&
                (f.access&ACC_PUBLIC)!=0),"Level.isClientSide");
            require(chunk.methods.stream().anyMatch(m->m.name.equals("m_62953_") &&
                m.desc.equals("()L"+LEVEL+";") && (m.access&ACC_PUBLIC)!=0),"LevelChunk.getLevel");
        }
        Map<String,byte[]> patched=new HashMap<>();
        try(var jar=new JarFile(ecopt.toFile())){
            for(String owner:List.of(TABLE,CACHE)){
                byte[] original=entry(jar,owner);require(sha(original).equals(SHA.get(owner)),"Unsupported input "+owner);
                var n=node(original);if(owner.equals(TABLE))patchTable(n);else patchCache(n);
                for(var m:n.methods)new Analyzer<>(new BasicVerifier()).analyze(owner,m);
                patched.put(owner,roundTrip(owner,original,bytes(n),build));
                System.out.println(owner+" "+sha(original)+" -> "+sha(patched.get(owner)));
            }
        }
        VerifyEcopt.check(ecopt,build,patched);
        System.out.println("PASS ECOpt 1.20.1.2. Client 512/384, server 1024/768. HotAI round trip verified.");
    }
}