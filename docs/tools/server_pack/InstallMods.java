import java.io.*;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import java.util.regex.Pattern;

// JDK source-file launcher. All paths are relative to the extracted server root.
class InstallMods {
    static final Path META = Path.of("server-pack");
    static final Path INSTALLER = META.resolve("packwiz-installer.jar");
    static final String URL = "@PW_URL@";
    static final String SHA = "@PW_SHA@";
    static final String MAIN = "@PW_MAIN@";
    static final String JAVA = ProcessHandle.current().info().command().orElseThrow();
    static final String FORGE = "forge-@VERSION@";
    static final Path FORGE_DIR = Path.of("libraries/net/minecraftforge/forge/@VERSION@");
    static final long START = System.nanoTime();

    static void status(String message) {
        System.out.printf("[SDBF +%ds] %s%n", (System.nanoTime() - START) / 1_000_000_000L, message);
    }

    static void progress(String label, int done, int total) {
        if (done == 0 || done == total || done * 10 / total != (done - 1) * 10 / total)
            status(label + " " + done + "/" + total + " (" + (100 * done / total) + "%)");
    }

    static Timer heartbeat(java.util.function.Supplier<String> message) {
        Timer timer = new Timer("SDBF installation progress", true);
        timer.schedule(new TimerTask() {
            public void run() { status(message.get()); }
        }, 10_000, 10_000);
        return timer;
    }

    static final Pattern FILE_PAGE = Pattern.compile(
        "https://www\\.curseforge\\.com/minecraft/mc-mods/([A-Za-z0-9_-]+)/files/([1-9][0-9]*)");

    record Mod(String hash, String mode, String name, String url, String maven) {
        Path path() { return Path.of("mods", name); }
    }

    static String curseMaven(String projectId, String fileId, String page) throws IOException {
        var match = FILE_PAGE.matcher(page);
        if (!projectId.matches("[1-9][0-9]*") || !match.matches() || !match.group(2).equals(fileId))
            throw new IOException("Invalid CurseForge coordinates for " + page);
        String artifact = match.group(1) + "-" + projectId;
        return "https://www.cursemaven.com/curse/maven/" + artifact + "/" + fileId + "/"
            + artifact + "-" + fileId + ".jar";
    }

    static String digest(Path file) throws Exception {
        var hash = MessageDigest.getInstance("SHA-256");
        try (var in = Files.newInputStream(file)) {
            byte[] buf = new byte[131072];
            for (int n; (n = in.read(buf)) >= 0;) hash.update(buf, 0, n);
        }
        return HexFormat.of().formatHex(hash.digest());
    }

    static void verify(Path file, String expected) throws Exception {
        if (!Files.isRegularFile(file) || !digest(file).equals(expected))
            throw new IOException("Missing file or incorrect SHA-256: " + file + ". Move incorrect files aside and retry.");
    }

    static void waitFor(Process process) throws Exception {
        int code = process.waitFor();
        if (code != 0) throw new IOException("Process failed (" + code + "). See messages above.");
    }

    static void fetch(String url, Path target, String hash) throws Exception {
        Path part = Files.createTempFile(target.getParent(), "sdbf-", ".part");
        try {
            status("Downloading " + target.getFileName());
            waitFor(new ProcessBuilder("curl", "-q", "-fL", "--progress-bar", "--retry", "3",
                "--connect-timeout", "15", "--max-time", "300", "--proto", "=https",
                "--proto-redir", "=https", "-o", part.toString(), url).inheritIO().start());
            if (!digest(part).equals(hash))
                throw new IOException("Downloaded file has incorrect SHA-256: " + target);
            long size = Files.size(part);
            Files.move(part, target);
            status("Verified " + target.getFileName() + " (" + size + " bytes)");
        } finally {
            Files.deleteIfExists(part);
        }
    }

    static void installPackwizMods(List<Mod> needed) throws Exception {
        if (!Files.exists(INSTALLER)) {
            fetch(URL, INSTALLER, SHA);
        }
        verify(INSTALLER, SHA);
        status("packwiz: resolving CurseForge files. Download counts follow.");
        Timer timer = heartbeat(() -> "packwiz: " + needed.stream().filter(m -> Files.isRegularFile(m.path())).count()
            + "/" + needed.size() + " missing files now present. Verification follows.");
        try {
            waitFor(new ProcessBuilder(JAVA, "-Djava.awt.headless=true", "-Dfile.encoding=UTF-8", "-cp",
                INSTALLER.toString(), MAIN, "-g", "-s", "server", "server-pack/pack.toml").inheritIO().start());
        } finally {
            timer.cancel();
        }
    }

    static void installMods() throws Exception {
        var mods = new ArrayList<Mod>();
        var names = new HashSet<String>();
        Path lock = META.resolve("mods.lock");
        verify(lock, "@LOCK_SHA@");
        for (String line : Files.readAllLines(lock)) {
            String[] parts = line.split("\\|", -1);
            if (parts.length != 6 || !parts[0].matches("[0-9a-f]{64}") ||
                    !Set.of("auto", "bundled", "manual", "pending").contains(parts[1]) ||
                    !parts[2].endsWith(".jar") || parts[2].matches(".*[/\\\\:].*") ||
                    !names.add(parts[2].toLowerCase(Locale.ROOT))) throw new IOException("Bad mod list");
            String maven = parts[1].equals("manual") ? curseMaven(parts[3], parts[4], parts[5]) : null;
            mods.add(new Mod(parts[0], parts[1], parts[2], parts[5], maven));
        }
        if (mods.isEmpty()) throw new IOException("Empty mod list");
        Files.createDirectories(Path.of("mods"));
        String client = System.getenv("SDBF_CLIENT_MODS");
        var auto = new ArrayList<Mod>();
        var maven = new ArrayList<Mod>();
        int checked = 0, missing = 0;
        progress("Checking local mods", 0, mods.size());
        for (Mod mod : mods) {
            Path path = mod.path();
            if (Files.exists(path)) {
                verify(path, mod.hash);
            } else if (mod.mode.equals("auto")) {
                auto.add(mod);
            } else if (mod.mode.equals("bundled")) {
                throw new IOException("Restore " + path + " from the server ZIP.");
            } else {
                Path src = client == null || client.isBlank() ? null : Path.of(client, mod.name);
                if (src != null && Files.isRegularFile(src) && digest(src).equals(mod.hash)) {
                    Files.copy(src, path);
                    verify(path, mod.hash);
                    status("Verified and copied " + mod.name);
                } else if (mod.maven != null) {
                    maven.add(mod);
                } else {
                    System.err.println("Missing [" + mod.mode + "] " + path + " " + mod.url);
                    missing++;
                }
            }
            progress("Checking local mods", ++checked, mods.size());
        }
        status("[2/4] Mod downloads: " + maven.size() + " Curse Maven, " + auto.size() + " packwiz.");
        int current = 0;
        for (Mod mod : maven) {
            status("Curse Maven [" + (++current) + "/" + maven.size() + "] " + mod.name);
            try {
                fetch(mod.maven, mod.path(), mod.hash);
            } catch (IOException ex) {
                System.err.println("Could not install " + mod.name + ": " + ex.getMessage() + " " + mod.url);
                missing++;
            }
        }
        if (!auto.isEmpty()) {
            installPackwizMods(auto);
            var managed = mods.stream().filter(m -> m.mode.equals("auto")).toList();
            checked = 0;
            for (Mod mod : managed) {
                verify(mod.path(), mod.hash);
                progress("Verifying packwiz mods", ++checked, managed.size());
            }
        }
        if (missing > 0) throw new IOException("Missing " + missing +
            " file(s). See MANUAL-MODS.txt or set SDBF_CLIENT_MODS and retry.");
        status("Verified all " + mods.size() + " server mods.");
    }

    static boolean forgeReady(String platform) {
        return Files.isRegularFile(FORGE_DIR.resolve(platform + "_args.txt"))
            && Files.isRegularFile(FORGE_DIR.resolve(FORGE + "-server.jar"))
            && Files.isRegularFile(FORGE_DIR.resolve(FORGE + "-universal.jar"));
    }

    static void installForge(String platform) throws Exception {
        status("[3/4] Checking " + FORGE);
        if (forgeReady(platform)) {
            status("Forge is already installed.");
            return;
        }
        Path installer = Path.of(".", FORGE + "-installer.jar");
        if (Files.exists(installer)) {
            status("Verifying cached Forge installer");
            verify(installer, "@SHA256@");
        } else {
            fetch("@URL@", installer, "@SHA256@");
        }
        var stage = new java.util.concurrent.atomic.AtomicReference<>("Forge: checking Minecraft server and libraries");
        status(stage.get());
        Process process = new ProcessBuilder(JAVA, "-Dfile.encoding=UTF-8", "-jar", installer.toString(),
            "--installServer", ".").redirectInput(ProcessBuilder.Redirect.INHERIT).redirectErrorStream(true).start();
        int library = 0, step = 0;
        int steps = Integer.parseInt("@PROCESSORS@");
        boolean processing = false;
        Timer timer = heartbeat(() -> stage.get() + " (in progress)");
        try (var output = process.inputReader(java.nio.charset.StandardCharsets.UTF_8)) {
            for (String line; (line = output.readLine()) != null;) {
                if (line.startsWith("Considering library ")) {
                    stage.set("Forge library [" + (++library) + "/@LIBRARIES@] " + line.substring("Considering library ".length()));
                    status(stage.get());
                } else if (line.startsWith("Building Processors")) {
                    processing = true;
                    status("Forge: preparing server files");
                } else if (processing && line.startsWith("==========") && step < steps) {
                    // Each processor starts with a separator, even when its output is cached.
                    stage.set("Forge processor [" + (++step) + "/" + steps + "]");
                    status(stage.get());
                } else if (line.startsWith("  Downloading library from ")) {
                    status(line.trim());
                } else {
                    if (line.startsWith("  MainClass: ") || line.startsWith("Task: "))
                        stage.set("Forge processor [" + step + "/" + steps + "] " + line.trim());
                    System.out.println(line);
                }
            }
            waitFor(process);
        } finally {
            timer.cancel();
        }
        if (!forgeReady(platform)) throw new IOException("Incomplete Forge installation. Check " + FORGE_DIR);
        status("Forge installation complete.");
    }

    public static void main(String[] args) {
        try {
            installMods();
            if (args.length == 0 || args[0].equals("--mods-only")) {
                status("Mod check complete (--mods-only).");
                return;
            }
            installForge(args[0]);
        } catch (Exception ex) {
            System.err.println("Server setup failed: " + ex);
            System.exit(1);
        }
    }
}
