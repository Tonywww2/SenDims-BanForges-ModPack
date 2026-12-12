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

/** Remove mistaken singleton registrations only from Confluence's two position-synced block entities. */
public final class PatchAltar implements Opcodes {
    static final String PREFIX="org/confluence/mod/common/block/functional/";
    static final String GEO="software/bernie/geckolib/";
    static final String ENTITY=GEO+"animatable/GeoBlockEntity";
    static final String SINGLETON=GEO+"animatable/SingletonGeoAnimatable";
    static final String PACKET=GEO+"network/packet/BlockEntityAnimTriggerPacket";
    static final Map<String,String> INPUTS=Map.of(
        PREFIX+"crafting/AltarBlock$BEntity","a3e213695cc709ef125318510428ecb60dc43e1bc0f8715aafd7e40140923721",
        PREFIX+"SafeBlock$BEntity","c57f48681289fbadebecf53c281f1bc6833fc92dc557b217ff4c75eb3f53c788");

    static void check(boolean ok,String msg){if(!ok)throw new AssertionError(msg);}
    static String sha(byte[] b)throws Exception{
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));
    }
    static byte[] read(JarFile jar,String owner)throws IOException{
        try(var stream=jar.getInputStream(jar.getJarEntry(owner+".class"))){return stream.readAllBytes();}
    }
    static ClassNode node(byte[] b){ClassNode n=new ClassNode();new ClassReader(b).accept(n,0);return n;}
    static byte[] bytes(ClassNode n){var w=new ClassWriter(0);n.accept(w);return w.toByteArray();}
    static boolean calls(ClassNode n,String in,String target,String name){
        for(var m:n.methods)if(in==null||in.equals(m.name))for(var i:m.instructions)
            if(i instanceof MethodInsnNode c && c.owner.equals(target) && c.name.equals(name))return true;
        return false;
    }
    static void verifyProtocol(JarFile geo)throws IOException{
        var entity=node(read(geo,ENTITY));var packet=node(read(geo,PACKET));
        check(calls(entity,"triggerAnim",PACKET,"<init>"),"Block animation packet absent");
        check(calls(packet,null,"net/minecraft/world/level/Level","m_7702_"),"No packet position lookup");
        check(calls(packet,null,ENTITY,"triggerAnim"),"Packet no longer dispatches to block entity");
        for(var n:List.of(entity,packet))for(String name:List.of("getSyncedAnimatable","getSyncedSingletonAnimatableId"))
            check(!calls(n,null,GEO+"network/GeckoLibNetwork",name),"Block protocol now needs singleton registry");
    }
    static byte[] patch(String owner,byte[] original)throws Exception{
        check(sha(original).equals(INPUTS.get(owner)),"Unsupported class "+owner);
        ClassNode n=node(original);
        check(n.name.equals(owner)&&n.interfaces.contains(ENTITY)&&!n.interfaces.contains(SINGLETON),"Expected GeoBlockEntity");
        check(calls(n,"<init>",GEO+"util/GeckoLibUtil","createInstanceCache"),"Missing entity animation cache");
        if(owner.contains("AltarBlock"))check(calls(n,"playAnimation",owner,"triggerAnim"),"Unexpected playAnimation");
        for(var m:n.methods)for(var i:m.instructions.toArray()){
            if(!(i instanceof MethodInsnNode c)||!c.owner.equals(SINGLETON))continue;
            check(m.name.equals("<init>") && c.getOpcode()==INVOKESTATIC &&
                c.name.equals("registerSyncedAnimatable") && c.desc.equals("(L"+GEO+"core/animatable/GeoAnimatable;)V"),
                "Unexpected singleton use");
            check(i.getPrevious() instanceof VarInsnNode a && a.getOpcode()==ALOAD && a.var==0,"Not this");
            // Consume exactly the same operand. Keep all labels, constructor frames and ordinary animation paths.
            var drop=new InsnNode(POP);m.instructions.set(i,drop);
            check(!calls(n,null,SINGLETON,"registerSyncedAnimatable"),"More than one registration");
            new Analyzer<>(new BasicVerifier()).analyze(owner,m);
            var result=bytes(n);
            m.instructions.set(drop,i);
            check(Arrays.equals(bytes(n),bytes(node(original))),"Unrelated bytecode changed");
            return result;
        }
        throw new AssertionError("No singleton registration in "+owner);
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
    public static void main(String[]args)throws Exception{
        Path mods=Path.of(args[0]).resolve("mods"),build=Path.of(args[1]);
        try(var geo=new JarFile(mods.resolve("geckolib-forge-1.20.1-4.8.6.jar").toFile());
            var con=new JarFile(mods.resolve("ConfluenceOtherworld-forge-1.2.14-1.20.1-261210.jar").toFile())){
            verifyProtocol(geo);
            for(String owner:new TreeSet<>(INPUTS.keySet()))build(owner,read(con,owner),build);
        }
    }
}
