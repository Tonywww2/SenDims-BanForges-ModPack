import java.io.*;
import java.net.*;
import java.nio.file.*;
import java.util.*;
import java.util.jar.JarFile;
import org.objectweb.asm.*;
import org.objectweb.asm.commons.*;
import first.ecopt.EcoptBlockCache;
import first.ecopt.duck.EcoptChunkCacheHolder;
import first.ecopt.duck.EcoptSectionStamp;

/** Runs the original and patched classes in isolated loaders with Minecraft boundary objects. */
public final class VerifyEcopt {
    static final String CACHE="first/ecopt/EcoptBlockCache";
    static final String TABLE=CACHE+"$Table";
    static final Map<String,String> FIXTURES=Map.of(
        "net/minecraft/core/BlockPos","VerifyEcopt$Pos",
        "net/minecraft/world/level/Level","VerifyEcopt$Level",
        "net/minecraft/world/level/chunk/LevelChunk","VerifyEcopt$Chunk",
        "net/minecraft/world/level/chunk/LevelChunkSection","VerifyEcopt$Section",
        "net/minecraft/world/level/block/Blocks","VerifyEcopt$Blocks",
        "net/minecraft/world/level/block/Block","VerifyEcopt$Block",
        "net/minecraft/world/level/block/state/BlockState","VerifyEcopt$State");
    public static final class State {}
    public static final class Block {
        final State state=new State();
        public State m_49966_(){return state;}
    }
    public static final class Blocks {public static final Block f_50016_=new Block();}
    public record Pos(int x,int y,int z) {
        public int m_123341_(){return x;}
        public int m_123342_(){return y;}
        public int m_123343_(){return z;}
        public long m_121878_(){return ((x&0x3ffffffL)<<38)|((z&0x3ffffffL)<<12)|(y&4095L);}
    }
    public static final class Level {
        public final boolean f_46443_;
        Level(boolean client){f_46443_=client;}
    }
    public static final class Chunk implements EcoptChunkCacheHolder {
        final Level level; final Section[] sections={new Section(),new Section(),null,new Section()};
        EcoptBlockCache.Table cache;
        Chunk(boolean client){level=new Level(client);}
        public Level m_62953_(){return level;}
        public int m_151564_(int y){return (y>>4)+1;}
        public Section[] m_7103_(){return sections;}
        public EcoptBlockCache.Table ecopt$cache(){return cache;}
        public void ecopt$setCache(EcoptBlockCache.Table table){cache=table;}
    }
    public static final class Section implements EcoptSectionStamp {
        final State[] states=new State[4096];int stamp,reads;
        Section(){Arrays.setAll(states,i->new State());}
        public int ecopt$sectionStamp(){return stamp;}
        public boolean ecopt$hasFluid(long k){return false;}
        public State m_62982_(int x,int y,int z){reads++;return states[x+y*16+z*256];}
    }
    static void require(boolean ok,String why){if(!ok)throw new AssertionError(why);}
    static State read(Chunk chunk,Pos pos) throws Throwable {
        return (State)GET.invokeExact(chunk,pos);
    }
    static java.lang.invoke.MethodHandle GET;
    public static void exercise(int clientSize)throws Throwable{
        GET=java.lang.invoke.MethodHandles.lookup().unreflect(
            EcoptBlockCache.class.getMethod("getBlockState",Chunk.class,Pos.class));
        var entries=EcoptBlockCache.Table.class.getDeclaredField("entries");entries.setAccessible(true);
        var size=EcoptBlockCache.Table.class.getDeclaredField("size");size.setAccessible(true);
        for(boolean client:new boolean[]{false,true}){
            int capacity=client?clientSize:1024;
            var chunk=new Chunk(client);var pos=new Pos(-16,0,64);
            State a=read(chunk,pos);require(a==read(chunk,pos)&&chunk.sections[1].reads==1,"same-coordinate hit");
            require(((Object[])entries.get(chunk.cache)).length==capacity,"table length");
            chunk.sections[1].states[0]=new State();chunk.sections[1].stamp++;
            State b=read(chunk,pos);require(a!=b && b==chunk.sections[1].states[0],"stamp invalidation");
            chunk.sections[1]=new Section();require(read(chunk,pos)==chunk.sections[1].states[0],"section replacement");
            for(int y:new int[]{-40,17,59})require(read(chunk,new Pos(1,y,3))==Blocks.f_50016_.state,"missing/outside");
            var fresh=new Chunk(client);
            int threshold=capacity*3/4;
            for(int i=0;i<=threshold;i++){
                var p=new Pos((i&15)-16,(i>>4)&15,64+(i>>8));
                require(read(fresh,p)==fresh.sections[1].states[i],"linear probe value");
                require(size.getInt(fresh.cache)==(i==threshold?1:i+1),"clear at 75%");
            }
            var rng=new Random(0x5dbf);
            for(int i=0;i<50000;i++){
                int x=rng.nextInt(16)-16,y=rng.nextInt(32)-16,z=rng.nextInt(16)+64;
                int index=(x&15)+(y&15)*16+(z&15)*256;
                var s=fresh.sections[(y>>4)+1];
                if(i%401==0){s.states[index]=new State();s.stamp++;}
                require(read(fresh,new Pos(x,y,z))==s.states[index],"random probe "+i);
            }
        }
    }
    public static void check(Path ecopt,Path build,Map<String,byte[]> updates)throws Exception{
        try(var jar=new JarFile(ecopt.toFile())){
            for(int subset=0;subset<=3;subset++){
                Path root=Files.createTempDirectory(build,"fixtures-");
                for(String owner:List.of(CACHE,TABLE,CACHE+"$Entry")){
                    byte[] b=PatchEcopt.entry(jar,owner);
                    if((owner.equals(CACHE)&&(subset&1)!=0)||(owner.equals(TABLE)&&(subset&2)!=0))b=updates.get(owner);
                    var writer=new ClassWriter(0);
                    new ClassReader(b).accept(new ClassRemapper(writer,new SimpleRemapper(FIXTURES)),0);
                    Path out=root.resolve(owner+".class");Files.createDirectories(out.getParent());Files.write(out,writer.toByteArray());
                }
                URL[] urls={root.toUri().toURL(),build.resolve("builder").toUri().toURL(),ecopt.toUri().toURL(),
                    ClassReader.class.getProtectionDomain().getCodeSource().getLocation(),
                    ClassRemapper.class.getProtectionDomain().getCodeSource().getLocation()};
                try(var loader=new URLClassLoader(urls,ClassLoader.getPlatformClassLoader())){
                    loader.loadClass("VerifyEcopt").getMethod("exercise",int.class).invoke(null,subset==3?512:1024);
                }
                System.out.println("Tests passed, cache/table patch mask "+subset);
            }
        }
    }
}