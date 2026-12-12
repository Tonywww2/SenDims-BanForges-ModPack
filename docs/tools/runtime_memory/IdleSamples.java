import java.nio.file.Files;
import java.nio.file.Path;
import java.time.OffsetDateTime;
import java.time.format.DateTimeFormatter;
import java.util.Locale;
import java.util.regex.Pattern;
import jdk.jfr.consumer.RecordingFile;

/** Compare allocation weights during the 45s before the last histogram, with a 5s margin. */
public final class IdleSamples {
    private static final Pattern GC = Pattern.compile("^\\[(.+?)\\]\\[([\\d.]+)s\\].*Major Collection \\(Heap Inspection Initiated GC\\)$");
    private static final DateTimeFormatter DATE = DateTimeFormatter.ofPattern("uuuu-MM-dd'T'HH:mm:ss.SSSxx");

    public static void main(String[] args) throws Exception {
        System.out.println("run,start_uptime_s,end_uptime_s,samples,all_MiB,all_MiB_s,tetra_key_samples,tetra_key_MiB,tetra_key_MiB_s");
        for (String arg : args) {
            Path dir = Path.of(arg);
            long last = -1, previous = -1;
            double uptime = 0;
            try (var gc = Files.newBufferedReader(dir.resolve("gc.log"))) {
                for (String line; (line = gc.readLine()) != null;) {
                    var match = GC.matcher(line);
                    if (!match.matches()) continue;
                    previous = last;
                    last = OffsetDateTime.parse(match.group(1), DATE).toInstant().toEpochMilli();
                    uptime = Double.parseDouble(match.group(2));
                }
            }
            long start = last - 50000, end = last - 5000;
            if (previous < 0 || previous >= start) throw new IllegalArgumentException("Check idle interval in " + dir);
            long all = 0, keys = 0, samples = 0, hits = 0;
            long earliest = Long.MAX_VALUE, latest = Long.MIN_VALUE;
            try (var jfr = new RecordingFile(dir.resolve("jfrend.jfr"))) {
                while (jfr.hasMoreEvents()) {
                    var event = jfr.readEvent();
                    if (!event.getEventType().getName().equals("jdk.ObjectAllocationSample")) continue;
                    long stamp = event.getStartTime().toEpochMilli();
                    earliest = Math.min(earliest, stamp);
                    latest = Math.max(latest, stamp);
                    if (stamp < start || stamp >= end) continue;
                    long weight = event.getLong("weight");
                    all += weight;
                    samples++;
                    if (event.getStackTrace() == null) continue;
                    for (var frame : event.getStackTrace().getFrames()) {
                        var m = frame.getMethod();
                        if (m == null || !m.getType().getName().equals("se.mickelus.tetra.items.modular.IModularItem")) continue;
                        String name = m.getName();
                        if (name.equals("getDataCacheKey") || name.startsWith("lambda$getDataCacheKey$") || name.startsWith("sdbf$")) {
                            hits++;
                            keys += weight;
                            break;
                        }
                    }
                }
            }
            if (earliest > start || latest < end || samples == 0) throw new IllegalStateException("Incomplete JFR window in " + dir);
            double mib = 1048576.0;
            System.out.printf(Locale.ROOT, "%s,%.3f,%.3f,%d,%.2f,%.2f,%d,%.2f,%.2f%n",
                dir.getFileName(), uptime - 50, uptime - 5, samples, all / mib, all / mib / 45, hits, keys / mib, keys / mib / 45);
        }
    }
}
