import java.io.*;
import java.lang.ref.WeakReference;
import java.lang.reflect.*;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import java.util.jar.JarFile;
import com.google.common.collect.ImmutableTable;
import org.objectweb.asm.*;
import org.objectweb.asm.commons.SimpleRemapper;
import org.objectweb.asm.commons.ClassRemapper;
import org.objectweb.asm.tree.*;
import org.objectweb.asm.tree.analysis.*;
import org.badiff.imp.MemoryDiff;
import org.badiff.io.DefaultSerialization;
import youyihj.hotai.transformers.BytecodeTransformer;
import youyihj.hotai.transformers.DiffTransformer;

public final class PatchJeiTransfer implements Opcodes {
    static final String OWNER="mezz/jei/library/recipes/RecipeTransferManager";
    static final String MENU="net/minecraft/world/inventory/AbstractContainerMenu";
    static final String TYPE="net/minecraft/world/inventory/MenuType";
    static final String MAKER="com/google/common/collect/MapMaker";
    static final String SHA="59bcb7447acf2db42f9f5180b5831ad3ab4fb114bcacec6bc6c137433fddecc3";
    static void require(boolean ok,String why){ if(!ok)throw new AssertionError(why); }
    static ClassNode node(byte[] data){ ClassNode n=new ClassNode();new ClassReader(data).accept(n,0);return n; }
    static byte[] bytes(ClassNode n){ ClassWriter w=new ClassWriter(0);n.accept(w);return w.toByteArray(); }
    static byte[] patch(byte[] data)throws Exception{
        require(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(data)).equals(SHA),"Unexpected JEI class");
        ClassNode n=node(data);
        int sites=0,reads=0;
        for(MethodNode m:n.methods){
            for(AbstractInsnNode i:m.instructions.toArray()){
                if(!(i instanceof FieldInsnNode f)||!f.owner.equals(OWNER)||!f.name.equals("unsupportedContainers"))continue;
                require(f.desc.equals("Ljava/util/Set;"),"Negative cache type");
                if(f.getOpcode()==GETFIELD){
                    require(m.name.equals("getMenuType"),"Unexpected cache read");reads++;continue;
                }
                require(m.name.equals("<init>")&&f.getOpcode()==PUTFIELD,"Unexpected cache assignment");
                AbstractInsnNode ctor=f.getPrevious(), dup=ctor.getPrevious(), alloc=dup.getPrevious();
                require(alloc instanceof TypeInsnNode a&&a.getOpcode()==NEW&&a.desc.equals("java/util/HashSet")&&dup.getOpcode()==DUP&&
                    ctor instanceof MethodInsnNode c&&c.getOpcode()==INVOKESPECIAL&&c.owner.equals("java/util/HashSet")&&
                    c.name.equals("<init>")&&c.desc.equals("()V"),"JEI constructor changed");
                ((TypeInsnNode)alloc).desc=MAKER;
                ((MethodInsnNode)ctor).owner=MAKER;
                InsnList wrap=new InsnList();
                wrap.add(new MethodInsnNode(INVOKEVIRTUAL,MAKER,"weakKeys","()L"+MAKER+";",false));
                wrap.add(new MethodInsnNode(INVOKEVIRTUAL,MAKER,"makeMap","()Ljava/util/concurrent/ConcurrentMap;",false));
                wrap.add(new MethodInsnNode(INVOKESTATIC,"java/util/Collections","newSetFromMap","(Ljava/util/Map;)Ljava/util/Set;",false));
                m.instructions.insertBefore(f,wrap);
                sites++;
            }
            new Analyzer<>(new BasicVerifier()).analyze(OWNER,m);
        }
        require(sites==1&&reads==2,"Expected exactly one write and two reads");
        return bytes(n);
    }
    // Keep the exact patched constructor and lookup method. Replace only the Minecraft parameter classes.
    public static final class Menu {
        public int calls;
        public final Object result;
        public final Object owner=new Object();
        public Menu(Object result){this.result=result;}
        public Object m_6772_(){
            calls++;
            if(result==null)throw new UnsupportedOperationException();
            if(result instanceof RuntimeException e)throw e;
            return result;
        }
        @Override public int hashCode(){return 0;}
        @Override public boolean equals(Object other){return other instanceof Menu;}
    }
    static class Loader extends ClassLoader {
        Class<?> load(byte[] b){return defineClass(null,b,0,b.length);}
    }
    static WeakReference<?> discarded(Object manager,Method method)throws Exception{
        Menu closed=new Menu(null);require(method.invoke(manager,closed)==null,"Uncached unsupported menu");
        return new WeakReference<>(closed.owner);
    }
    static void check(byte[] patched)throws Exception{
        ClassNode test=node(patched);
        test.methods.removeIf(m->!m.name.equals("<init>")&&!m.name.equals("getMenuType"));
        test.interfaces.clear();test.signature=null;
        ClassWriter w=new ClassWriter(0);
        test.accept(new ClassRemapper(w,new SimpleRemapper(ASM9,Map.of(OWNER,"TransferFixture",MENU,"PatchJeiTransfer$Menu",TYPE,"java/lang/Object"))));
        Class<?> fixture=new Loader().load(w.toByteArray());
        Object manager=fixture.getConstructor(ImmutableTable.class,List.class).newInstance(ImmutableTable.of(),List.of());
        Method lookup=fixture.getDeclaredMethod("getMenuType",Menu.class);
        lookup.setAccessible(true);
        Menu active=new Menu(null), other=new Menu(new Object());
        require(lookup.invoke(manager,active)==null&&lookup.invoke(manager,active)==null&&active.calls==1,"Live negative cache");
        require(lookup.invoke(manager,other)==other.result&&lookup.invoke(manager,other)==other.result&&other.calls==2,"Distinct equal menus");
        Menu invalid=new Menu(new IllegalStateException());
        try{lookup.invoke(manager,invalid);throw new AssertionError("Unexpected swallow");}
        catch(InvocationTargetException e){require(e.getCause()==invalid.result,"Unexpected exception change");}
        WeakReference<?> stale=discarded(manager,lookup);
        for(int i=0;i<30&&!stale.refersTo(null);i++){System.gc();Thread.sleep(20);}
        require(stale.refersTo(null),"Discarded menu still owns the player");
        require(lookup.invoke(manager,active)==null&&active.calls==1,"Active key was lost");
    }
    public static void main(String[] args)throws Exception{
        Path root=Path.of(args[0]),build=Path.of(args[1]);
        byte[] source;
        try(JarFile jar=new JarFile(root.resolve("mods/jei-1.20.1-forge-15.74.0.228.jar").toFile());
            InputStream s=jar.getInputStream(jar.getJarEntry(OWNER+".class"))){source=s.readAllBytes();}
        byte[] patched=patch(source);
        Path dir=Files.createTempDirectory(build,"hotai-test-");
        Path cl=dir.resolve(OWNER+".class");Files.createDirectories(cl.getParent());Files.write(cl,patched);
        byte[] first=bytes(new BytecodeTransformer(dir,Map.of(OWNER,patched)).transform(node(source),null));
        MemoryDiff diff=new MemoryDiff(); Path file=dir.resolve(OWNER+".badiff");
        try(InputStream s=Files.newInputStream(file)){diff.deserialize(DefaultSerialization.newInstance(),s);}
        byte[] reload=bytes(new DiffTransformer(Map.of(OWNER,diff)).transform(node(source),null));
        require(Arrays.equals(first,patched)&&Arrays.equals(reload,patched),"HotAI reload differs");
        check(reload);
        Path dest=build.resolve("release/hotai/"+OWNER+".badiff");
        Files.createDirectories(dest.getParent());Files.copy(file,dest,StandardCopyOption.REPLACE_EXISTING);
        System.out.println("PASS JEI negative cache / weak identity / active and stale menus / exception behavior / HotAI round trip. "+dest);
    }
}
