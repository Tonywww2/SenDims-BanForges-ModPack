import java.lang.invoke.*;
import java.lang.management.ManagementFactory;
import java.nio.file.*;
import java.util.*;
import it.unimi.dsi.fastutil.objects.*;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.levelgen.LegacyRandomSource;
import net.minecraft.world.level.levelgen.WorldgenRandom;

/** Second, independent run with the installed SRG client classes. No world is opened. */
public final class RealCaves {
    public record Context(WorldgenRandom random) {
        public WorldgenRandom f_226626_() { return random; }
    }
    static final class Verified extends ClassLoader {
        Verified() { super(RealCaves.class.getClassLoader()); }
        void verify(byte[] code) {
            Class<?> cl=defineClass(null,code,0,code.length);
            resolveClass(cl);
            long helpers=Arrays.stream(cl.getDeclaredMethods()).filter(m -> m.getName().startsWith("sdbf$")).count();
            PatchCaves.check(helpers>=4,"Missing helpers");
            System.err.println("Linked " + cl.getSimpleName() + ", helpers=" + helpers);
        }
    }
    static MethodHandle handle(Class<?> c,int i) throws Exception {
        var lookup=MethodHandles.lookup();
        if (i==3) {
            var code=lookup.findStatic(c,PatchCaves.BODY,MethodType.methodType(
                Object2IntMap.class,Context.class,ChunkPos.class,int.class,Object.class));
            return MethodHandles.insertArguments(code,2,57);
        }
        return lookup.findStatic(c,PatchCaves.BODY,MethodType.methodType(
            Object2IntMap.class,Context.class,ChunkPos.class,Object.class));
    }
    record Result(Object2IntMap<BlockPos> map,long next,double ms,double mib) {}
    static final com.sun.management.ThreadMXBean BEAN =
        (com.sun.management.ThreadMXBean)ManagementFactory.getThreadMXBean();
    static Result run(MethodHandle code,long seed,ChunkPos saved) throws Throwable {
        var rng=new WorldgenRandom(new LegacyRandomSource(saved==null ? seed : 0L));
        var ctx=new Context(rng);
        var chunk=saved==null ? new ChunkPos((seed%2==0?1:-1)*1024,(seed%3==0?1:-1)*256) : saved;
        if (saved!=null) rng.m_190068_(seed,chunk.f_45578_,chunk.f_45579_);
        long id=Thread.currentThread().getId(),before=BEAN.getThreadAllocatedBytes(id),start=System.nanoTime();
        @SuppressWarnings("unchecked")
        var map=(Object2IntMap<BlockPos>)code.invokeExact(ctx,chunk,(Object)null);
        long ns=System.nanoTime()-start, delta=BEAN.getThreadAllocatedBytes(id)-before;
        return new Result(map,rng.m_188505_(),ns/1e6,delta/1048576.);
    }
    static void check(Result a,Result b) {
        PatchCaves.check(a.next==b.next && a.map.size()==b.map.size(),"Random state or size changed");
        var left=Object2IntMaps.fastIterator(a.map);
        var right=Object2IntMaps.fastIterator(b.map);
        while(left.hasNext()) {
            var x=left.next(); var y=right.next();
            PatchCaves.check(x.getKey().equals(y.getKey()) && x.getIntValue()==y.getIntValue(),"State or iteration mismatch");
            PatchCaves.check(!(y.getKey() instanceof BlockPos.MutableBlockPos),"Mutable key");
        }
        PatchCaves.check(!right.hasNext(),"Extra entry");
    }
    public static void main(String[] args) throws Throwable {
        int pairs=Integer.parseInt(args[2]);
        var inputs=PatchCaves.sources(Path.of(args[0]));
        var types=TestCaves.TYPES;
        // Use the real BlockPos, MutableBlockPos, Mth, ChunkPos and world-generation RNG.
        types.keySet().removeAll(Set.of(TestCaves.POS,TestCaves.POS+"$MutableBlockPos",
            TestCaves.MC+"util/Mth",TestCaves.MC+"util/RandomSource",
            TestCaves.MC+"world/level/levelgen/WorldgenRandom",TestCaves.MC+"world/level/ChunkPos"));
        types.put(TestCaves.MC+"world/level/levelgen/structure/Structure$GenerationContext","RealCaves$Context");
        TestCaves.libraries(inputs);
        var verifier = new Verified();
        boolean fromSave=args.length>3 && args[3].equals("saved");
        long worldSeed=fromSave ? new Scanner(System.in).nextLong() : 0L;
        System.out.println(fromSave ? "structure,cx,cz,unique,occupied_columns,comparison" :
            "structure,seed,unique,old_ms,new_ms,old_MiB,new_MiB");
        for(int i=0;i<PatchCaves.NAMES.length;i++) {
            String name=PatchCaves.NAMES[i];
            var bytes=Files.readAllBytes(Path.of(args[1],name+".class"));
            verifier.verify(bytes);
            var original=handle(TestCaves.program(inputs.get(PatchCaves.DIR+name),i,false,false),i);
            var optimized=handle(TestCaves.program(bytes,i,true,false),i);
            if (fromSave) {
                if (i!=0 && i!=2) continue;
                ChunkPos start=i==0 ? new ChunkPos(1015,1016) : new ChunkPos(1010,1012);
                Result a=run(original,worldSeed,start), b=run(optimized,worldSeed,start);
                check(a,b);
                Set<ChunkPos> columns=new HashSet<>();
                for (BlockPos pos : b.map.keySet()) columns.add(new ChunkPos(pos));
                System.out.printf(Locale.ROOT,"%s,%d,%d,%d,%d,match%n",
                    name,start.f_45578_,start.f_45579_,b.map.size(),columns.size());
                continue;
            }
            for(int j=-3;j<pairs;j++) {
                long seed=604938+j;
                Result a,b;
                if ((j&1)==0) { a=run(original,seed,null); b=run(optimized,seed,null); }
                else { b=run(optimized,seed,null); a=run(original,seed,null); }
                check(a,b);
                if(j>=0) System.out.printf(Locale.ROOT,"%s,%d,%d,%.4f,%.4f,%.3f,%.3f%n",
                    name,seed,a.map.size(),a.ms,b.ms,a.mib,b.mib);
            }
        }
    }
}
