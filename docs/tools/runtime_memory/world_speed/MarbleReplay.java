import java.io.*;
import java.lang.invoke.*;
import java.lang.management.ManagementFactory;
import java.security.MessageDigest;
import java.util.*;
import java.util.jar.*;
import org.objectweb.asm.*;
import org.objectweb.asm.commons.*;
import org.objectweb.asm.tree.*;
import it.unimi.dsi.fastutil.objects.*;

/**
 * Offline experiment for the first, constant 9.5-radius pass in MarbleCaveStructure.
 * Input centers are synthetic. No world, save or live game class is changed.
 */
public class MarbleReplay {
    static final String OWNER = "org/confluence/lib/util/LibStructureUtils";
    static final String POS = "net/minecraft/core/BlockPos";
    static final String JAR = "META-INF/jarjar/org.confluence.lib.confluence_magic_lib-1.3.3.jar";
    static final int X = 16384, Y = 37, Z = -16384;
    static MethodHandle ellipse;
    static P[] offsets;
    static int rawWrites;
    static final com.sun.management.ThreadMXBean BEAN =
        (com.sun.management.ThreadMXBean)ManagementFactory.getThreadMXBean();

    // Minimal adapters for only the operations the original methods invoke.
    static class P {
        int x,y,z;
        P(int x,int y,int z){this.x=x;this.y=y;this.z=z;}
        public int m_123341_(){return x;}
        public int m_123342_(){return y;}
        public int m_123343_(){return z;}
        public M m_122032_(){return new M(x,y,z);}
        public boolean equals(Object other){return other instanceof P p && x==p.x && y==p.y && z==p.z;}
        public int hashCode(){return (y+z*31)*31+x;}
    }
    static final class M extends P {
        M(int x,int y,int z){super(x,y,z);}
        public M m_122178_(int x,int y,int z){this.x=x;this.y=y;this.z=z;return this;}
        public P m_7949_(){return new P(x,y,z);}
    }
    public static int m_14167_(float x){int i=(int)x;return x>i?i+1:i;}

    static void load(String jarPath) throws Throwable {
        ClassNode n=new ClassNode();
        try(var jar=new JarFile(jarPath); var in=new JarInputStream(jar.getInputStream(jar.getJarEntry(JAR)))){
            for(JarEntry entry;(entry=in.getNextJarEntry())!=null;) {
                if(!entry.getName().equals(OWNER+".class"))continue;
                byte[] bytes=in.readAllBytes();
                String sha=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes));
                if(!sha.equals("6bb994b8c2a16f3cadf29e43b54179f92e27ef33067d0d4ec2f67ddca8729363"))throw new IllegalStateException("Unverified library class "+sha);
                new ClassReader(bytes).accept(n,0);break;
            }
        }
        n.methods.removeIf(m->!(m.name.equals("ellipsoid") && m.desc.startsWith("(FFFL") && m.desc.endsWith("Object2IntMap;)V")
            || m.name.equals("ball8") && m.desc.contains(";ZIIIIL") && m.desc.endsWith("Object2IntMap;)V")));
        if(n.methods.size()!=2)throw new IllegalStateException("Expected 2 methods, got "+n.methods.size());
        n.fields.clear();n.innerClasses.clear();
        var w=new ClassWriter(0);
        var map=Map.of(OWNER,"ReplayLibrary",POS,"MarbleReplay$P",POS+"$MutableBlockPos","MarbleReplay$M",
                       "net/minecraft/util/Mth","MarbleReplay");
        n.accept(new ClassRemapper(w,new SimpleRemapper(map)));
        var lookup=MethodHandles.lookup();
        Class<?> loaded=lookup.defineClass(w.toByteArray());
        ellipse=lookup.findStatic(loaded,"ellipsoid",
            MethodType.methodType(void.class,float.class,float.class,float.class,P.class,int.class,boolean.class,Object2IntMap.class));
        var ordered=new LinkedHashSet<P>();
        var record=new Object2IntOpenHashMap<P>(){
            @Override public int put(P k,int v){rawWrites++;ordered.add(k);return super.put(k,v);}
        };
        fill(record,new P(0,0,0));
        offsets=ordered.toArray(P[]::new);
    }
    static void fill(Object2IntMap<P> map,P p)throws Throwable{
        ellipse.invokeExact(9.5f,9.5f,9.5f,p,1,true,map);
    }
    static P[] centers(int count, int bound, long seed) {
        var rand=new Random(seed);P[] ps=new P[count];
        for(int i=0;i<count;i++){
            ps[i]=new P(X+rand.nextInt(2*bound+1)-bound,Y+rand.nextInt(21)-10,Z+rand.nextInt(2*bound+1)-bound);
        }
        return ps;
    }
    record Run(Object2IntOpenHashMap<P> out,long writes,double ms,double mib){}
    static Run run(P[] ps,boolean optimize)throws Throwable{
        long id=Thread.currentThread().getId(),bytes=BEAN.getThreadAllocatedBytes(id),start=System.nanoTime(),puts=0;
        var out=new Object2IntOpenHashMap<P>();
        // Existing entries including a coordinate about to be overwritten.
        out.put(new P(ps[0].x,ps[0].y,ps[0].z),7);
        out.put(new P(X,Y+256,Z),9);
        if(!optimize){
            for(P p:ps)fill(out,p);
            puts=(long)rawWrites*ps.length;
        }else{
            // Local to this constant-value pass. Preserve the first traversal and insertion order.
            long[] seen=new long[1<<15];
            for(P p:ps) for(P offset:offsets){
                int x=p.x+offset.x,y=p.y+offset.y,z=p.z+offset.z;
                int dx=x-X+64,dy=y-Y+64,dz=z-Z+64;
                if(((dx|dy|dz)&~127)==0){
                    int bit=(dx<<14)|(dy<<7)|dz;
                    long mask=1L<<(bit&63);
                    if((seen[bit>>>6]&mask)!=0)continue;
                    seen[bit>>>6]|=mask;
                }
                out.put(new P(x,y,z),1);puts++;
            }
        }
        return new Run(out,puts,(System.nanoTime()-start)*1e-6,(BEAN.getThreadAllocatedBytes(id)-bytes)/1048576.);
    }
    static void check(Run a, Run b){
        if(a.out.size()!=b.out.size())throw new AssertionError("size");
        var ia=a.out.object2IntEntrySet().fastIterator();
        var ib=b.out.object2IntEntrySet().fastIterator();
        while(ia.hasNext()){
            var u=ia.next();var v=ib.next();
            if(!u.getKey().equals(v.getKey())||u.getIntValue()!=v.getIntValue())throw new AssertionError("order, key or value");
        }
        if(ib.hasNext())throw new AssertionError("extra");
    }
    static double med(double[] v){Arrays.sort(v);return v[v.length/2];}
    public static void main(String[] args)throws Throwable{
        load(args[0]);
        for(int i=0;i<4;i++){P[] ps=centers(30,16,i);check(run(ps,false),run(ps,true));}
        System.out.println("centers,xz_radius,raw_offsets,unique_offsets,old_writes,new_writes,map_size,old_ms,new_ms,old_MiB,new_MiB,pairs_verified");
        for(int b:new int[]{12,40,80}){
            P[] ps=centers(180,b,20261211);
            double[] am=new double[7],bm=new double[7],ab=new double[7],bb=new double[7];
            Run a=null,c=null;
            for(int i=0;i<7;i++){
                if(i%2==0){a=run(ps,false);c=run(ps,true);}else{c=run(ps,true);a=run(ps,false);}
                check(a,c);am[i]=a.ms;bm[i]=c.ms;ab[i]=a.mib;bb[i]=c.mib;
            }
            System.out.printf(Locale.ROOT,"180,%d,%d,%d,%d,%d,%d,%.2f,%.2f,%.2f,%.2f,7%n",
                b,rawWrites,offsets.length,a.writes,c.writes,a.out.size(),med(am),med(bm),med(ab),med(bb));
        }
    }
}
