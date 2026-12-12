import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import java.util.concurrent.*;
import java.util.jar.JarFile;
import org.objectweb.asm.*;
import org.objectweb.asm.commons.*;
import org.objectweb.asm.tree.*;
import org.objectweb.asm.tree.analysis.*;
import org.badiff.imp.MemoryDiff;
import org.badiff.io.DefaultSerialization;
import youyihj.hotai.transformers.BytecodeTransformer;
import youyihj.hotai.transformers.DiffTransformer;

/** Build against the exact Forge input, preserving the canonical constructor and its RETURN. */
public final class PatchStructure extends ClassLoader implements Opcodes {
    static final String OWNER="net/minecraft/world/level/levelgen/structure/templatesystem/StructureTemplate$StructureBlockInfo";
    static final String BLOCK="net/minecraft/core/BlockPos";
    static final String STATE="net/minecraft/world/level/block/state/BlockState";
    static final String NBT="net/minecraft/nbt/CompoundTag";
    static final String SHA="f5dae3db76aac1d5ccef6bc9b7b6b71004ed6197acc34ab2b15cdb19c080d345";
    static void require(boolean ok,String reason){if(!ok) throw new AssertionError(reason);}
    static ClassNode node(byte[] data){ClassNode n=new ClassNode();new ClassReader(data).accept(n,0);return n;}
    static byte[] bytes(ClassNode n){var w=new ClassWriter(0);n.accept(w);return w.toByteArray();}
    static String sha(byte[] b)throws Exception{
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));
    }
    static byte[] patch(byte[] original,Path build)throws Exception{
        require(sha(original).equals(SHA),"Require Forge 47.4.28 client record");
        var n=node(original);
        require(n.name.equals(OWNER) && (n.access&ACC_RECORD)!=0 &&
            n.methods.stream().noneMatch(m->m.name.equals("<clinit>")), "Unexpected structure record");
        var template=new ClassNode();
        var mapper=new SimpleRemapper(Map.of("TemplatePool",OWNER,"TemplatePool$Pos",BLOCK));
        new ClassReader(Files.readAllBytes(build.resolve("builder/TemplatePool.class")))
            .accept(new ClassRemapper(template,mapper),0);
        n.fields.addAll(template.fields.stream().filter(f->f.name.equals("sdbf$positions")).toList());
        n.methods.addAll(template.methods.stream().filter(m->m.name.equals("<clinit>") ||
            m.name.equals("sdbf$canonicalPosition")).toList());
        var ctor=n.methods.stream().filter(m->m.name.equals("<init>") &&
            m.desc.equals("(L"+BLOCK+";L"+STATE+";L"+NBT+";)V")).findFirst().orElseThrow();
        int writes=0;
        for(var i:ctor.instructions.toArray()){
            if(i instanceof FieldInsnNode f && f.getOpcode()==PUTFIELD && f.owner.equals(OWNER) &&
                    f.name.equals("f_74675_") && f.desc.equals("L"+BLOCK+";")){
                require(i.getPrevious() instanceof VarInsnNode p && p.getOpcode()==ALOAD && p.var==1,"position assignment");
                // Keep all three constructor arguments intact for other mods' RETURN hooks.
                ctor.instructions.insertBefore(i,new MethodInsnNode(INVOKESTATIC,OWNER,"sdbf$canonicalPosition",
                    "(L"+BLOCK+";)L"+BLOCK+";",false));
                writes++;
            }
        }
        require(writes==1,"one coordinate field");
        for(var m:n.methods)new Analyzer<>(new BasicVerifier()).analyze(OWNER,m);
        return bytes(n);
    }
    static void checkRuntime(byte[] output)throws Exception{
        var remap=new SimpleRemapper(Map.of(BLOCK,"TemplatePool$Pos",STATE,"TemplatePool$State",NBT,"TemplatePool$Nbt"));
        var writer=new ClassWriter(0);
        new ClassReader(output).accept(new ClassRemapper(writer,remap),0);
        byte[] body=writer.toByteArray();
        var t=new PatchStructure().defineClass(OWNER.replace('/','.'),body,0,body.length);
        var ctor=t.getConstructor(TemplatePool.Pos.class,TemplatePool.State.class,TemplatePool.Nbt.class);
        var read=t.getMethod("f_74675_");
        var state=new TemplatePool.State();var tag=new TemplatePool.Nbt();
        var pool=t.getDeclaredField("sdbf$positions");pool.setAccessible(true);
        var cache=(java.util.concurrent.atomic.AtomicReferenceArray<?>)pool.get(null);
        require(cache.length()==262144,"bounded table");
        var tasks=Executors.newFixedThreadPool(8);
        try {
            var start=new CountDownLatch(1);
            List<Future<Object>> futures=new ArrayList<>();
            for(int i=0;i<8;i++)futures.add(tasks.submit(()->{
                start.await();var p=new TemplatePool.Pos(49,30,17);return read.invoke(ctor.newInstance(p,state,tag));
            }));
            start.countDown();var ref=futures.get(0).get();
            for(var future:futures)require(future.get()==ref,"concurrent insertion");
        }finally{tasks.shutdownNow();}
        for(int i=0;i<262144;i++){
            var pos=new TemplatePool.Pos(i>>12,(i>>6)&63,i&63);
            var a=ctor.newInstance(pos,state,tag);var b=ctor.newInstance(pos,state,tag);
            var shared=read.invoke(a);
            require(shared==read.invoke(b) && shared.equals(pos) && shared!=pos,"pool position "+i);
            require(cache.get(i)==shared,"collision "+i);
            if(i%1024==0){
                require(a!=b && a.equals(b) && a.hashCode()==b.hashCode(),"fresh value records");
                require(t.getMethod("f_74676_").invoke(a)==state && t.getMethod("f_74677_").invoke(a)==tag,
                        "state and NBT unchanged");
            }
        }
        for(var p:new TemplatePool.Pos[]{null,new TemplatePool.Mutable(0,0,0),
            new TemplatePool.Pos(-1,0,0),new TemplatePool.Pos(0,-2,0),new TemplatePool.Pos(0,0,-3),
            new TemplatePool.Pos(64,0,0),new TemplatePool.Pos(0,64,0),new TemplatePool.Pos(0,0,64),
            new TemplatePool.Pos(Integer.MIN_VALUE,0,Integer.MAX_VALUE)}) {
            require(read.invoke(ctor.newInstance(p,state,null))==p,"out of range or subclass");
        }
    }
    public static void main(String[] args)throws Exception{
        Path forge=Path.of(args[0]),build=Path.of(args[1]);byte[] original;
        try(var z=new JarFile(forge.toFile())){
            original=z.getInputStream(z.getJarEntry(OWNER+".class")).readAllBytes();
        }
        var patched=patch(original,build);
        var scratch=Files.createTempDirectory(build,"hotai-record-");
        var file=scratch.resolve(OWNER+".class");
        Files.createDirectories(file.getParent());Files.write(file,patched);
        var first=bytes(new BytecodeTransformer(scratch,Map.of(OWNER,patched)).transform(node(original),null));
        var diffFile=scratch.resolve(OWNER+".badiff");
        var diff=new MemoryDiff();
        try(var input=Files.newInputStream(diffFile)){diff.deserialize(DefaultSerialization.newInstance(),input);}
        var reload=bytes(new DiffTransformer(Map.of(OWNER,diff)).transform(node(original),null));
        require(Arrays.equals(first,patched)&&Arrays.equals(reload,patched),"HotAI round trip");
        checkRuntime(reload);
        var artifact=build.resolve("release/hotai/"+OWNER+".badiff");
        Files.createDirectories(artifact.getParent());Files.copy(diffFile,artifact,StandardCopyOption.REPLACE_EXISTING);
        System.out.println("PASS HotAI restart, constructor, identity, 262144 coordinates, overflow, subclass, concurrency.");
        System.out.println(SHA+" -> "+sha(patched));
    }
}