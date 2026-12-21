import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.Instant;

// Short-lived observer. Minecraft owns the terminal, stdin and the original process signals.
class StartupProgress {
    static final Path LOG = Path.of("logs", "latest.log");
    static final String[] STAGES = {
        "Starting Forge", "Discovering mods", "Loading mods", "Running startup scripts",
        "Loading data and recipes", "Starting the server", "Preparing the world", "Preparing spawn"
    };

    static int stage(String line) {
        if (line.contains("Launching target 'forgeserver'")) return 1;
        if (line.contains("Forge mod loading, version") || line.contains("[Puzzles Lib/]: Loading ")) return 2;
        if (line.contains("[KubeJS Startup/]:")) return 3;
        if (line.contains("[KubeJS Server/]:")) return 4;
        if (line.contains("Starting minecraft server version ")) return 5;
        if (line.contains("Preparing level \"")) return 6;
        if (line.contains("Preparing start region for dimension ")) return 7;
        return -1;
    }

    static void watch() throws Exception {
        ProcessHandle self = ProcessHandle.current();
        var owner = self.parent().orElseThrow();
        long start = self.info().startInstant().orElse(Instant.now()).toEpochMilli();
        long next = 0;
        int phase = 0;
        boolean current = false;
        BufferedReader reader = null;
        try {
            while (owner.isAlive()) {
                long seconds = (System.currentTimeMillis() - start) / 1000;
                if (seconds >= 900 || (!current && seconds >= 60)) return;
                // Do not announce a previous session's Done line while Forge rotates its log.
                if (reader == null && Files.isRegularFile(LOG) && Files.getLastModifiedTime(LOG).toMillis() >= start)
                    reader = Files.newBufferedReader(LOG, StandardCharsets.UTF_8);
                if (reader != null) {
                    for (String line; (line = reader.readLine()) != null;) {
                        if (!current) {
                            current = line.contains("ModLauncher running:") && line.contains("forgeserver");
                            continue;
                        }
                        if (line.contains("agree to the EULA") || line.contains("Failed to start the minecraft server")
                                || line.contains("Stopping server") || line.contains("Failed to start server")) return;
                        if (line.contains("DedicatedServer/]: Done (") && line.contains("For help, type")) {
                            System.out.printf("[SDBF +%ds] Server ready.%n", seconds);
                            return;
                        }
                        int observed = stage(line);
                        if (observed > phase) {
                            phase = observed;
                            next = 0;
                        }
                    }
                }
                if (seconds >= next) {
                    System.out.printf("[SDBF +%ds] [%d/%d] %s...%n", seconds, phase + 1, STAGES.length, STAGES[phase]);
                    next = seconds + 10;
                }
                Thread.sleep(500);
            }
        } finally {
            if (reader != null) reader.close();
        }
    }

    public static void main(String[] args) {
        try {
            watch();
        } catch (Exception ex) {
            System.err.println("[SDBF] Progress unavailable. Follow the server log. " + ex.getMessage());
        }
    }
}
