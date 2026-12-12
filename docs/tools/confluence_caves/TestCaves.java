import java.lang.invoke.*;
import java.lang.management.ManagementFactory;
import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
import org.objectweb.asm.commons.*;
import org.objectweb.asm.tree.*;
import it.unimi.dsi.fastutil.objects.*;
import static org.objectweb.asm.Opcodes.*;

/** Run the original and restarted structure loops through the end of painting, without starting Forge. */
public class TestCaves {
    static final String MAP = "it/unimi/dsi/fastutil/objects/Object2IntMap";
    static final String HASHMAP = "it/unimi/dsi/fastutil/objects/Object2IntOpenHashMap";
    static final String MC = "net/minecraft/";
    static final String POS = PatchCaves.POS;
    static final String LIB = PatchCaves.LIB;
    static final String MATH = PatchCaves.MATH;
    static final String GEO = PatchCaves.GEO;
    static final String BODY = PatchCaves.BODY;

    public static class P {
        int x, y, z;
        public P(int x, int y, int z) { this.x=x; this.y=y; this.z=z; }
        public int m_123341_() { return x; }
        public int m_123342_() { return y; }
        public int m_123343_() { return z; }
        public Mutable m_122032_() { return new Mutable(x,y,z); }
        public P m_7918_(int dx,int dy,int dz) { return new P(x+dx,y+dy,z+dz); }
        public int hashCode() { return (y+31*z)*31+x; }
        public boolean equals(Object other) { return other instanceof P p && x==p.x && y==p.y && z==p.z; }
    }
    public static final class Mutable extends P {
        public Mutable(int x,int y,int z) { super(x,y,z); }
        public Mutable m_122178_(int x,int y,int z) { this.x=x; this.y=y; this.z=z; return this; }
        public P m_7949_() { return new P(x,y,z); }
    }
    public static int m_14167_(float x) { return (int)Math.ceil(x); }
    public static int m_14143_(float x) { return (int)Math.floor(x); }
    public interface Source { float m_188501_(); double m_188500_(); }
    public static final class Rand implements Source {
        final Random r;
        long count;
        Rand(long seed) { r = new Random(seed); }
        public float m_188501_() { count++; return r.nextFloat(); }
        public double m_188500_() { count++; return r.nextDouble(); }
        public int m_216339_(int a,int b) { count++; return a + r.nextInt(b-a); }
    }
    public record Ctx(Rand rand) { public Rand f_226626_() { return rand; } }
    public record Chunk(int x,int z) { public P m_151394_(int y) { return new P(x,y,z); } }
    public static class Key {
        public Object m_135782_() { return "pot"; }
    }
    public static final Key MARBLE_CAVE_POT = new Key();
    static final Map<String,String> TYPES = new HashMap<>(Map.ofEntries(
        Map.entry(POS,"TestCaves$P"), Map.entry(POS+"$MutableBlockPos","TestCaves$Mutable"),
        Map.entry(MC+"util/Mth","TestCaves"),Map.entry(MC+"util/RandomSource","TestCaves$Source"),
        Map.entry(MC+"world/level/levelgen/WorldgenRandom","TestCaves$Rand"),
        Map.entry(MC+"world/level/levelgen/structure/Structure$GenerationContext","TestCaves$Ctx"),
        Map.entry(MC+"world/level/levelgen/structure/pieces/StructurePiecesBuilder","java/lang/Object"),
        Map.entry(MC+"world/level/ChunkPos","TestCaves$Chunk"),
        Map.entry(MC+"resources/ResourceKey","TestCaves$Key"),Map.entry(MC+"resources/ResourceLocation","java/lang/Object"),
        Map.entry(LIB,"ReplayLib"), Map.entry(MATH,"ReplayMath"), Map.entry(GEO,"ReplayGeo")));
    static Class<?> define(ClassNode source, String name, List<MethodNode> methods, boolean trace) throws Exception {
        var names = new HashMap<>(TYPES);
        names.put(source.name,name);
        if (trace) names.put(HASHMAP,"TestCaves$TraceMap");
        var writer = new ClassWriter(0);
        writer.visit(V17,ACC_PUBLIC,name,null,"java/lang/Object",null);
        var remap = new ClassRemapper(writer,new SimpleRemapper(names));
        for (var m : methods) {
            m.localVariables = null;
            m.visibleLocalVariableAnnotations = m.invisibleLocalVariableAnnotations = null;
            m.signature = null;
            m.accept(remap);
        }
        writer.visitEnd();
        return MethodHandles.lookup().defineClass(writer.toByteArray());
    }
    static void libraries(Map<String,byte[]> input) throws Exception {
        for (String owner : List.of(MATH,GEO,LIB)) {
            var source=PatchCaves.read(input.get(owner));
            Set<String> keep = owner.equals(MATH) ? Set.of("fromVector3f","checkChance","invertSquare",
                "getProjectionOnLineSegment","isProjectionBetweenPoints") : owner.equals(GEO) ?
                Set.of("list8","frustumSetPos","ellipsoidPos","ballPos") : Set.of("ball8","ball","ellipsoid","lineSet");
            var methods=source.methods.stream().filter(m -> keep.contains(m.name))
                .filter(m -> !owner.equals(LIB) || m.desc.endsWith("Object2IntMap;)V") || m.desc.endsWith("Object2IntMap;I)V")
                    || m.desc.endsWith("WorldgenRandom;II)V"))
                .toList();
            define(source,TYPES.get(owner),methods,false);
        }
    }
    static AbstractInsnNode exit(MethodNode body, int which) {
        if (which == 3) {
            return Arrays.stream(body.instructions.toArray()).filter(n -> n instanceof MethodInsnNode call &&
                (call.name.equals("ball") || call.name.equals("sdbf$room")) && call.desc.startsWith("(II"))
                .skip(1).findFirst().orElseThrow().getNext();
        }
        if (which == 2) {
            return Arrays.stream(body.instructions.toArray()).filter(n -> n instanceof MethodInsnNode call &&
                (call.name.equals("lineSet") || call.name.startsWith("sdbf$lake")))
                .skip(2).findFirst().orElseThrow().getNext();
        }
        var iterator=PatchCaves.calls(body,"java/util/List","iterator").get(which==0 ? 3 : 5);
        var n=iterator.getNext();
        while (n.getOpcode()!=IFEQ) n=n.getNext();
        n=((JumpInsnNode)n).label;
        while (n.getOpcode()<0) n=n.getNext();
        return n;
    }
    static Class<?> program(byte[] bytes, int which, boolean fast, boolean trace) throws Exception {
        var c=PatchCaves.read(bytes);
        var m=PatchCaves.body(c);
        AbstractInsnNode end=exit(m,which);
        while (end!=null) {
            var next=end.getNext();
            m.instructions.remove(end);
            end=next;
        }
        for (var ins : m.instructions.toArray()) {
            if (ins instanceof FieldInsnNode field && field.name.equals("MARBLE_CAVE_POT")) field.owner="TestCaves";
        }
        m.instructions.add(new VarInsnNode(ALOAD,which==0 ? 6 : which==3 ? 24 : 5));
        m.instructions.add(new InsnNode(ARETURN));
        m.desc=m.desc.replace(")V",")L"+MAP+";");
        m.access=ACC_PUBLIC|ACC_STATIC;
        String name="Program"+which+(fast?"Fast":"Base")+(trace?"Trace":"");
        return define(c,name,c.methods.stream().filter(v -> v==m || v.name.startsWith("sdbf$")).toList(),trace);
    }
    static MethodHandle handle(Class<?> program) throws Exception {
        if (program.getName().startsWith("Program3")) {
            var code=MethodHandles.lookup().findStatic(program,BODY,MethodType.methodType(
                Object2IntMap.class,Ctx.class,Chunk.class,int.class,Object.class));
            return MethodHandles.insertArguments(code,2,57);
        }
        return MethodHandles.lookup().findStatic(program,BODY,MethodType.methodType(
            Object2IntMap.class,Ctx.class,Chunk.class,Object.class));
    }
    public static final class TraceMap extends Object2IntOpenHashMap<P> {
        long writes;
        long sequence=1;
        public int put(P p, int value) {
            writes++;
            int n=size();
            int old=super.put(p,value);
            if (size()!=n) sequence=((sequence*1000003+p.x)*1000003+p.y)*1000003+p.z;
            return old;
        }
    }
    record Result(Object2IntMap<P> map,long calls,long next,double ms,double mib) {}
    static final com.sun.management.ThreadMXBean BEAN =
        (com.sun.management.ThreadMXBean)ManagementFactory.getThreadMXBean();
    static Result run(MethodHandle code,long seed) throws Throwable {
        var rng=new Rand(seed);
        var context=new Ctx(rng);
        var chunk=new Chunk((seed%2==0?1:-1)*16392,(seed%3==0?1:-1)*4112);
        long id=Thread.currentThread().getId();
        long before=BEAN.getThreadAllocatedBytes(id), start=System.nanoTime();
        @SuppressWarnings("unchecked")
        var map=(Object2IntMap<P>)code.invokeExact(context,chunk,(Object)null);
        long ns=System.nanoTime()-start, delta=BEAN.getThreadAllocatedBytes(id)-before;
        return new Result(map,rng.count,rng.r.nextLong(),ns/1e6,delta/1048576.);
    }
    static void compare(Result a,Result b) {
        PatchCaves.check(a.calls==b.calls && a.next==b.next,"RNG changed");
        if (a.map instanceof TraceMap old && b.map instanceof TraceMap next)
            PatchCaves.check(old.sequence==next.sequence && old.writes>=next.writes,"Insertion order changed");
        PatchCaves.check(a.map.size()==b.map.size(),"Map size changed");
        var left=Object2IntMaps.fastIterator(a.map);
        var right=Object2IntMaps.fastIterator(b.map);
        while(left.hasNext()) {
            var x=left.next(); var y=right.next();
            PatchCaves.check(x.getKey().equals(y.getKey()) && x.getIntValue()==y.getIntValue(),"Key/value/order mismatch");
        }
        PatchCaves.check(!right.hasNext(),"Extra key");
    }
    static void edges(Class<?> program, int which) throws Exception {
        var paint = Arrays.stream(program.getDeclaredMethods()).filter(m -> m.getName().equals("sdbf$paint")).findFirst().orElseThrow();
        paint.setAccessible(true);
        var lib = Class.forName("ReplayLib");
        var ball = lib.getMethod("ball",float.class,P.class,int.class,int.class,boolean.class,Object2IntMap.class,int.class);
        var ellipse = lib.getMethod("ellipsoid",float.class,float.class,float.class,P.class,int.class,boolean.class,Object2IntMap.class);
        P origin=new P(-3000000, 30, 3000000);
        long[] bits=new long[32768];
        int tests=0;
        for (int radius : new int[]{0,1,2,4,6,8,9,11,14,15,16,17,18}) {
            for (int delta : new int[]{-64+radius,-3,-1,0,1,3,63-radius,90}) {
                var a=new TraceMap(); var b=new TraceMap();
                Arrays.fill(bits,0);
                P p=new P(origin.x,origin.y,origin.z+delta);
                a.put(p,7); b.put(p,7);
                float x=radius+0.5f,y=which==1 ? 2.5f:x;
                for (int step : new int[]{0,0,1,-1}) {
                    P q=new P(p.x+step,p.y,p.z);
                    boolean handled=(boolean)paint.invoke(null,x,y,x,q,1,which>=2?2:1,p.y,which>=2,b,origin,bits);
                    PatchCaves.check(handled==(delta!=90),"Incorrect clipping");
                    if (which>=2) {
                        ball.invoke(null,x,q,1,2,true,a,p.y);
                        if (!handled) ball.invoke(null,x,q,1,2,true,b,p.y);
                    } else {
                        ellipse.invoke(null,x,y,x,q,1,true,a);
                        if (!handled) ellipse.invoke(null,x,y,x,q,1,true,b);
                    }
                }
                compare(new Result(a,0,0,0,0),new Result(b,0,0,0,0));
                tests++;
            }
        }
        System.err.println("Verified " + tests + " boundary cases for " + PatchCaves.NAMES[which]);
    }
    public static void main(String[] args) throws Throwable {
        var inputs=PatchCaves.sources(Path.of(args[0]));
        int pairs = args.length>2 ? Integer.parseInt(args[2]) : 6;
        libraries(inputs);
        System.out.println("structure,mode,seed,unique,old_puts,new_puts,random_calls,old_ms,new_ms,old_MiB,new_MiB");
        for (int i=0;i<PatchCaves.NAMES.length;i++) {
            String name=PatchCaves.NAMES[i];
            var original=inputs.get(PatchCaves.DIR+name);
            var patched=Files.readAllBytes(Path.of(args[1],name+".class"));
            var base=handle(program(original,i,false,true));
            var optimized=handle(program(patched,i,true,true));
            for (int j=0; j<Math.min(pairs,5); j++) {
                long seed=31337+j;
                var a=run(base,seed); var b=run(optimized,seed);
                compare(a,b);
                System.out.printf(Locale.ROOT,"%s,trace,%d,%d,%d,%d,%d,,,,%n",name,seed,a.map.size(),
                    ((TraceMap)a.map).writes,((TraceMap)b.map).writes,a.calls);
            }
            var fastClass=program(patched,i,true,false);
            edges(fastClass,i);
            var old=handle(program(original,i,false,false));
            var fast=handle(fastClass);
            for (int j=-3; j<pairs; j++) {
                long seed=20261211+j;
                Result a,b;
                if ((j&1)==0) { a=run(old,seed); b=run(fast,seed); }
                else { b=run(fast,seed); a=run(old,seed); }
                compare(a,b);
                if(j>=0) System.out.printf(Locale.ROOT,"%s,time,%d,%d,,,%d,%.4f,%.4f,%.3f,%.3f%n",
                    name,seed,a.map.size(),a.calls,a.ms,b.ms,a.mib,b.mib);
            }
        }
    }
}
