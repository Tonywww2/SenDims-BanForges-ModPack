import java.util.*;
import java.io.PrintWriter;
import java.nio.file.*;
import jdk.jfr.consumer.*;

/** Count JFR execution samples in mutually exclusive world-generation categories. */
public class SpeedCpu {
    private static String worker(String name) {
        if (name.startsWith("C2ME worker")) return "C2ME";
        if (name.startsWith("streamsreflowing-") || name.startsWith("sr-")) return "Streams";
        if (name.equals("Server thread")) return "Server";
        if (name.equals("Render thread")) return "Render";
        return null;
    }

    private static String owner(String cls) {
        if (cls.contains("DfcCompiler") || cls.contains(".worldgen.dfc.")) return "DFC";
        if (cls.startsWith("dev.streamsreflowing.")) return "Streams";
        if (cls.contains("ultraterraforged")) return "UTF";
        if (cls.startsWith("com.ishland.c2me.")) return "C2ME";
        if (cls.startsWith("net.minecraft.world.level.levelgen.")) return "MC_levelgen";
        if (cls.startsWith("net.minecraft.world.level.biome.")) return "MC_biome";
        if (cls.startsWith("net.minecraft.world.level.chunk.")) return "MC_chunk";
        if (cls.startsWith("org.confluence.")) return "Confluence";
        return null;
    }

    public static void main(String[] args) throws Exception {
        Map<String,Map<String,Integer>> profiles = new TreeMap<>();
        List<String[]> windows = Files.readAllLines(Path.of(args[1])).stream().map(line -> line.split(",")).toList();
        try (var jfr = new RecordingFile(Path.of(args[0]))) {
            while(jfr.hasMoreEvents()) {
                var e = jfr.readEvent();
                if (!e.getEventType().getName().equals("jdk.ExecutionSample") || e.getStackTrace()==null) continue;
                RecordedThread thread=e.getThread("sampledThread");
                if(thread==null || thread.getJavaName()==null) continue;
                String group=worker(thread.getJavaName());
                if(group==null) continue;
                long ms=e.getStartTime().toEpochMilli();
                for(String[] w:windows) {
                    if(ms<Long.parseLong(w[1]) || ms>=Long.parseLong(w[2])) continue;
                    String match="other";
                    for(var f:e.getStackTrace().getFrames()) {
                        var method=f.getMethod();
                        if(method==null)continue;
                        String bucket=owner(method.getType().getName());
                        if(bucket!=null) {match=bucket; break;}
                    }
                    profiles.computeIfAbsent(w[0]+","+group,k->new TreeMap<>()).merge(match,1,Integer::sum);
                    break;
                }
            }
        }
        try(var out=new PrintWriter(Files.newBufferedWriter(Path.of(args[2])))) {
            out.println("phase,thread,total_samples,first_recognized_frame,samples");
            for(var pair:profiles.entrySet()) {
                int n=pair.getValue().values().stream().mapToInt(Integer::intValue).sum();
                for(var row:pair.getValue().entrySet())
                    out.printf("%s,%d,%s,%d%n",pair.getKey(),n,row.getKey(),row.getValue());
            }
        }
    }
}
