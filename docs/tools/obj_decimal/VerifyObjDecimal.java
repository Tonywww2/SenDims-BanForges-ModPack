import com.tonywww.slashblade_sendims.startup.ObjMeshData;
import com.sun.management.ThreadMXBean;
import java.io.*;
import java.lang.management.ManagementFactory;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.jar.JarFile;

public final class VerifyObjDecimal {
    static final ThreadMXBean MEM=ManagementFactory.getPlatformMXBean(ThreadMXBean.class);
    static long allocated() { return MEM.getThreadAllocatedBytes(Thread.currentThread().getId()); }
    static void check(boolean cond,String label) { if(!cond)throw new AssertionError(label); }
    static ObjMeshData parse(String text)throws Exception {return ObjMeshData.parse(new StringReader(text));}
    static void boundaries()throws Exception {
        // Negatives, signed zero, halfway ties, candidate lengths, exponents rejected by the original grammar.
        var samples=new ArrayList<>(List.of("0","-0","-0.000000","0.0","16777215","16777216","16777217","16777219",
            "0.0000000000001","-999999999999999","000000123456.70","-125.0","65536.00390625","65536.00390624",
            "65536.00390626","1.000000059604644775390625","9".repeat(400),"0."+"0".repeat(400)+"1"));
        Random rng=new Random(0x5dbf);
        for(int j=0;j<100_000;j++){
            int n=1+rng.nextInt(22), point=1+rng.nextInt(n);
            var b=new StringBuilder();
            if(rng.nextBoolean())b.append('-');
            for(int i=0;i<n;i++){ if(i==point)b.append('.'); b.append(rng.nextInt(10)); }
            samples.add(b.toString());
        }
        var obj=new StringBuilder();
        for(var s:samples)obj.append("v ").append(s).append(" 0 -1\n");
        ObjMeshData mesh=parse(obj.toString()); mesh.validate();
        check(mesh.vertexCount()==samples.size(),"vertex count");
        for(int i=0;i<samples.size();i++){
            var s=samples.get(i);
            check(Float.floatToRawIntBits(Float.parseFloat(s))==Float.floatToRawIntBits(mesh.vertexComponent(3*i)),s);
        }
        for(var s:List.of("1e10","NaN","+2",".7","1.","--6","0.0.0")){
            try{parse("v "+s+" 0 0\n");throw new AssertionError(s);}
            catch(ObjMeshData.UnsupportedSyntax expected){}
        }
        System.out.println("Verified "+samples.size()+" decimal tokens and 7 original fallback cases");
    }
    static void digest(DataOutputStream out,ObjMeshData m)throws Exception {
        out.writeInt(m.vertexCount()); out.writeInt(m.normalCount()); out.writeInt(m.textureCount());
        for(int i=0;i<m.vertexCount()*3;i++)out.writeInt(Float.floatToRawIntBits(m.vertexComponent(i)));
        for(int i=0;i<m.normalCount()*3;i++)out.writeInt(Float.floatToRawIntBits(m.normalComponent(i)));
        for(int i=0;i<m.textureCount()*3;i++)out.writeInt(Float.floatToRawIntBits(m.textureComponent(i)));
        out.writeInt(m.groups().size());
        for(var g:m.groups()){
            out.writeUTF(g.name()); out.writeInt(g.mode()); out.writeInt(g.begin()); out.writeInt(g.end());
            for(int i=g.begin();i<g.end();i++)out.writeInt(m.faceValue(i));
        }
    }
    public static void main(String[] args)throws Exception {
        boundaries();
        Path root=Path.of(args[0]);
        TreeMap<String,byte[]> models=new TreeMap<>();
        try(var jars=Files.list(root.resolve("mods"))){
            for(var j:jars.filter(p->p.toString().endsWith(".jar")).sorted().toList()){
                try(var jar=new JarFile(j.toFile())){
                    for(var e:jar.stream().filter(x->x.getName().endsWith(".obj")&&x.getName().matches("assets/[^/]+/model/.*")).toList()){
                        try(var in=jar.getInputStream(e)){models.put(e.getName(),in.readAllBytes());}
                    }
                }
            }
        }
        Path kube=root.resolve("kubejs");
        try(var assets=Files.walk(kube.resolve("assets"))){
            for(var p:assets.filter(x->x.toString().endsWith(".obj")).sorted().toList()){
                String key=kube.relativize(p).toString().replace('\\','/');
                if(key.matches("assets/[^/]+/model/.*"))models.put(key,Files.readAllBytes(p));
            }
        }
        check(!models.isEmpty(),"no models");
        check(MEM.isThreadAllocatedMemorySupported()&&MEM.isThreadAllocatedMemoryEnabled(),"thread allocation counters unavailable");
        long total=0,nanos=0,bytes=0;
        var hash=MessageDigest.getInstance("SHA-256");
        try(var out=new DataOutputStream(new BufferedOutputStream(new DigestOutputStream(OutputStream.nullOutputStream(),hash)))){
            for(var entry:models.entrySet()){
                byte[] data=entry.getValue();
                bytes+=data.length;
                long before=allocated(),start=System.nanoTime();
                ObjMeshData mesh;
                try(var reader=new InputStreamReader(new ByteArrayInputStream(data),StandardCharsets.UTF_8)){
                    mesh=ObjMeshData.parse(reader);
                }
                nanos+=System.nanoTime()-start;
                total+=allocated()-before;
                mesh.validate();
                out.writeUTF(entry.getKey()); digest(out,mesh);
            }
        }
        String sum=HexFormat.of().formatHex(hash.digest());
        long mib=1024L*1024;
        System.out.printf(Locale.ROOT,"cold OBJ replay: models=%d, input=%d bytes, allocated=%.2f MiB, parse=%.3f seconds, digest=%s%n",
                models.size(),bytes,total/(double)mib,nanos*1e-9,sum);
        Files.writeString(Path.of(args[1]),sum+"\n"+total+"\n"+models.size()+"\n");
    }
}
