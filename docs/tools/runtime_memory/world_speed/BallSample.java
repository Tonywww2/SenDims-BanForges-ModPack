import java.nio.file.Files;
import java.nio.file.Path;
import java.util.*;
import jdk.jfr.consumer.*;

/** Group C2ME worker samples containing Confluence's ball8 by phase, caller and leaf. */
public class BallSample {
    record Window(String name, long start, long end) {
        static Window parse(String line) {
            String[] w = line.split(",");
            return new Window(w[0], Long.parseLong(w[1]), Long.parseLong(w[2]));
        }
    }

    static void show(String heading, Map<String, Integer> counts) {
        System.out.println(heading + " " + counts.values().stream().mapToInt(Integer::intValue).sum());
        counts.entrySet().stream().sorted(Map.Entry.<String,Integer>comparingByValue().reversed()
            .thenComparing(Map.Entry.comparingByKey())).limit(12)
            .forEach(e -> System.out.println(e.getValue() + " " + e.getKey()));
    }

    public static void main(String[] args) throws Exception {
        var phases = new TreeMap<String,Integer>();
        var calls = new HashMap<String,Integer>();
        var sources = new HashMap<String,Integer>();
        var windows = Files.readAllLines(Path.of(args[1])).stream().map(Window::parse).toList();
        try (var file = new RecordingFile(Path.of(args[0]))) {
            while (file.hasMoreEvents()) {
                var e = file.readEvent();
                if (!e.getEventType().getName().equals("jdk.ExecutionSample") || e.getStackTrace() == null) continue;
                var thread = e.<RecordedThread>getValue("sampledThread");
                if (thread == null || thread.getJavaName() == null || !thread.getJavaName().startsWith("C2ME worker")) continue;
                long now = e.getStartTime().toEpochMilli();
                String phase = null;
                for (var w : windows) if (w.start <= now && now < w.end) {
                    phase = w.name;
                    break;
                }
                if (phase == null) continue;
                var frames = e.getStackTrace().getFrames();
                for (int i = 0; i < frames.size(); i++) {
                    var frame = frames.get(i);
                    var m = frame.getMethod();
                    if (m == null || !m.getName().equals("ball8")
                        || !m.getType().getName().equals("org.confluence.lib.util.LibStructureUtils")) continue;
                    phases.merge(phase, 1, Integer::sum);
                    StringJoiner path = new StringJoiner(" ");
                    for (int j = i; j < Math.min(frames.size(), i + 7); j++) {
                        var caller = frames.get(j).getMethod();
                        if (caller == null) continue;
                        String cls = caller.getType().getName();
                        if (cls.contains("$$Lambda")) cls = "lambda";
                        path.add(cls.substring(cls.lastIndexOf('.') + 1) + "." + caller.getName());
                    }
                    calls.merge(path.toString(), 1, Integer::sum);
                    var leaf = frames.get(0).getMethod();
                    String top = leaf == null ? "unknown" : leaf.getType().getName() + "." + leaf.getName();
                    sources.merge("bci=" + frame.getBytecodeIndex() + " " + top, 1, Integer::sum);
                    break;
                }
            }
        }
        show("by_phase", phases);
        show("by_call_path", calls);
        show("by_leaf", sources);
    }
}
