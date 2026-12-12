import java.util.*;
import java.nio.file.*;
import jdk.jfr.consumer.*;

/** Count C2ME worker execution samples for specific Confluence structures, once per event. */
public final class CaveSamples {
    static final String PREFIX="org.confluence.mod.common.worldgen.structure.";
    static final Set<String> NAMES=Set.of("MarbleCaveStructure","GraniteCaveStructure",
        "ShimmerLakeStructure","CrimsonCaveStructure");
    record Window(String label, long a, long b) {
        static Window of(String line) {
            String[] parts=line.split(",");
            return new Window(parts[0],Long.parseLong(parts[1]),Long.parseLong(parts[2]));
        }
    }
    static final class Counts {
        int total, structures, helpers, ball, targetBall, otherBall, unknownBall;
        final Map<String,Integer> counts=new TreeMap<>();
        void add(RecordedStackTrace stack) {
            total++;
            boolean hit=false, patched=false, unrelated=false;
            String first=null;
            for (var frame : stack.getFrames()) {
                var m=frame.getMethod();
                if (m==null) continue;
                String owner=m.getType().getName();
                if (owner.equals("org.confluence.lib.util.LibStructureUtils") && m.getName().equals("ball8")) hit=true;
                if (!owner.startsWith(PREFIX)) continue;
                String name=owner.substring(PREFIX.length());
                if (NAMES.contains(name)) {
                    if (first==null) first=name;
                    if (m.getName().startsWith("sdbf$")) patched=true;
                } else if (name.endsWith("Structure")) unrelated=true;
            }
            if (first!=null) {
                structures++;
                counts.merge(first,1,Integer::sum);
            }
            if (patched) helpers++;
            if (hit) {
                ball++;
                if (first!=null) targetBall++;
                else if (unrelated) otherBall++;
                else unknownBall++;
            }
        }
        String csv(String tag) {
            String row=tag+","+total+","+structures+","+helpers+","+ball+","+targetBall+","+otherBall+","+unknownBall;
            for (String name : new TreeSet<>(NAMES)) row+=","+counts.getOrDefault(name,0);
            return row;
        }
    }
    public static void main(String[] args) throws Exception {
        var windows=Files.readAllLines(Path.of(args[1])).stream().map(Window::of).toList();
        var stats=new LinkedHashMap<String,Counts>();
        for (var w : windows) stats.put(w.label,new Counts());
        Counts all=new Counts();
        try(var recording=new RecordingFile(Path.of(args[0]))) {
            while(recording.hasMoreEvents()) {
                var e=recording.readEvent();
                if(!e.getEventType().getName().equals("jdk.ExecutionSample") || e.getStackTrace()==null) continue;
                RecordedThread t=e.getThread("sampledThread");
                if(t==null || t.getJavaName()==null || !t.getJavaName().startsWith("C2ME worker")) continue;
                long time=e.getStartTime().toEpochMilli();
                for(var w : windows) {
                    if (time<w.a || time>=w.b) continue;
                    stats.get(w.label).add(e.getStackTrace());
                    all.add(e.getStackTrace());
                    break;
                }
            }
        }
        if (all.total==0) throw new IllegalStateException("No C2ME samples in windows");
        System.out.println("phase,workers,structures,helpers,ball8,target_ball8,other_ball8,unattributed_ball8,"
            +String.join(",",new TreeSet<>(NAMES)));
        for(var row : stats.entrySet()) System.out.println(row.getValue().csv(row.getKey()));
        System.out.println(all.csv("all"));
    }
}
