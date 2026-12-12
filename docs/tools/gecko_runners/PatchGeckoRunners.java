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

import java.lang.ref.WeakReference;
import java.util.zip.*;
import static org.objectweb.asm.Opcodes.*;

public final class PatchGeckoRunners {
    static final String ROOT="org/mesdag/particlestorm/";
    static final String HELPER=ROOT+"api/geckolib/GeckoLibHelper";
    static final String MIXIN=ROOT+"mixin/integration/geckolib/AnimatableInstanceCacheMixin";
    static final String CONTROLLER=ROOT+"mixin/integration/geckolib/AnimationControllerMixin";
    static final String FIELD="sdbf$reloadCallback";
    static final String RUN="Ljava/lang/Runnable;";
    static final String SRC="META-INF/jarjar/ParticleStorm-forge-1.20.1-1.6.0.jar";

    // Only callbacks registered by the cache mixin are weak. Public registrations
    // retain their strong lifetime and their position relative to owned callbacks.
    static final class Template {
        private static List<Object> runners;
        private static int sdbf$added;
        public static void sdbf$addOwned(Runnable action) {
            synchronized(runners) {
                if(++sdbf$added>=Math.max(64,runners.size()>>>2)) sdbf$sweep(null);
                runners.add(new WeakReference<>(action));
            }
        }
        public static void addReloadCallback(Runnable action) {
            synchronized(runners){runners.add(action);}
        }
        // Stable linear compaction, called only with the registry locked.
        private static void sdbf$sweep(List<Runnable> snapshot) {
            int write=0, end=runners.size();
            for(int i=0;i<end;i++) {
                Object entry=runners.get(i);
                Runnable action;
                if(entry instanceof WeakReference<?> ref && !(entry instanceof Runnable)) {
                    action=(Runnable)ref.get();
                    if(action==null)continue;
                } else action=(Runnable)entry;
                if(snapshot!=null)snapshot.add(action);
                if(write!=i)runners.set(write,entry);
                write++;
            }
            if(write<end) runners.subList(write,end).clear();
            sdbf$added=0;
        }
        public static void afterReload() {
            List<Runnable> snapshot;
            synchronized(runners){
                snapshot=new ArrayList<>(runners.size());
                sdbf$sweep(snapshot);
            }
            for(Runnable action:snapshot) action.run();
        }
        public static void clearReloadCallbacks() {
            synchronized(runners){runners.clear();sdbf$added=0;}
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
    static void patchMixin(ClassNode target) {
        var field=new FieldNode(ACC_PRIVATE|ACC_TRANSIENT,FIELD,RUN,null,null);
        field.visitAnnotation("Lorg/spongepowered/asm/mixin/Unique;",true).visitEnd();
        target.fields.add(field);
        int rewritten=0;
        for(var m:target.methods) if(m.name.equals("addRunner")){
            for(var i:m.instructions.toArray())if(i instanceof MethodInsnNode call&&call.owner.equals(HELPER)&&call.name.equals("addReloadCallback")){
                check(call.getOpcode()==INVOKESTATIC&&call.desc.equals("("+RUN+")V"),"unexpected call");
                // [callback] -> [callback, callback, this] -> [callback, this, callback].
                var save=new InsnList();
                save.add(new InsnNode(DUP));
                save.add(new VarInsnNode(ALOAD,0));
                save.add(new InsnNode(SWAP));
                save.add(new FieldInsnNode(PUTFIELD,target.name,FIELD,RUN));
                m.instructions.insertBefore(i,save);
                m.maxStack=Math.max(m.maxStack,3);
                call.name="sdbf$addOwned";
                rewritten++;
            }
        }
        check(rewritten==1,"registration count");
    }
    static void patchHelper(ClassNode target)throws Exception{
        try(var in=Template.class.getResourceAsStream("/"+Type.getInternalName(Template.class)+".class")){
            var t=node(in.readAllBytes());
            for(var f:t.fields) if(f.name.equals("sdbf$added"))target.fields.add(f);
            int changed=0;
            for(var m:t.methods){
                if(m.name.equals("<init>"))continue;
                for(var i:m.instructions){
                    if(i instanceof FieldInsnNode f&&f.owner.equals(t.name))f.owner=HELPER;
                    if(i instanceof MethodInsnNode c&&c.owner.equals(t.name))c.owner=HELPER;
                }
                if(m.name.startsWith("sdbf$"))target.methods.add(m);
                else {
                    var original=target.methods.stream().filter(v->v.name.equals(m.name)&&v.desc.equals(m.desc)).findFirst().orElseThrow();
                    target.methods.set(target.methods.indexOf(original),m);changed++;
                }
            }
            check(changed==3,"helper API");
        }
    }
    public static void main(String[] args)throws Exception{
        Path out=Path.of(args[1]);
        Path embedded=out.resolve("ParticleStorm.jar");
        try(var outer=new JarFile(args[0]);var stream=outer.getInputStream(outer.getJarEntry(SRC))){
            Files.copy(stream,embedded,StandardCopyOption.REPLACE_EXISTING);
        }
        try(var jar=new JarFile(embedded.toFile())){
            process(HELPER,read(jar,HELPER),"a44336f6e26e2e32e7a1117e69326fb06f73838be577f5a33d40122df1d1ba80",out);
            process(CONTROLLER,read(jar,CONTROLLER),"e609668bb7318aa2aeea0191b4701e2fdda00d558c302a05906b9185af331974",out);
            process(MIXIN,read(jar,MIXIN),"c5e96369d75c69ef60f086f062ef515a6af835edce577c3ef6198891e559f707",out);
        }
    }
    static void process(String OWNER,byte[] original,String hash,Path out)throws Exception {
        check(sha(original).equals(hash),"unsupported class "+OWNER);
        var target=node(original);
        if(OWNER.equals(HELPER))patchHelper(target);else patchMixin(target);
        for(var m:target.methods)new Analyzer<>(new BasicVerifier()).analyze(OWNER,m);
        byte[] patched=emit(target);
        check(!new String(patched,java.nio.charset.StandardCharsets.ISO_8859_1).contains("PatchGeckoRunners"),"tool reference");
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
