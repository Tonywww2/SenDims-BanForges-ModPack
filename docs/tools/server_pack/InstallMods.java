import java.io.*;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;

// JDK source-file launcher. All paths are relative to the extracted server root.
class InstallMods {
    static final Path META = Path.of("server-pack");
    static final Path INSTALLER = META.resolve("packwiz-installer.jar");
    static final String URL = "@PW_URL@";
    static final String SHA = "@PW_SHA@";
    static final String MAIN = "@PW_MAIN@";

    record Mod(String hash, String mode, String name, String url) {
        Path path() { return Path.of("mods", name); }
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

    static void run(String... args) throws Exception {
        int status = new ProcessBuilder(args).inheritIO().start().waitFor();
        if (status != 0) throw new IOException("Installer failed (" + status + "). See messages above.");
    }

    static void download() throws Exception {
        if (!Files.exists(INSTALLER)) {
            Path part = Files.createTempFile(META, "pw-", ".part");
            try {
                run("curl", "-fLsS", "--retry", "3", "--proto", "=https", "--proto-redir", "=https",
                    "-o", part.toString(), URL);
                verify(part, SHA);
                Files.move(part, INSTALLER);
            } finally {
                Files.deleteIfExists(part);
            }
        }
        verify(INSTALLER, SHA);
        String java = ProcessHandle.current().info().command().orElseThrow();
        run(java, "-Djava.awt.headless=true", "-Dfile.encoding=UTF-8", "-cp", INSTALLER.toString(),
            MAIN, "-g", "-s", "server", "server-pack/pack.toml");
    }

    static void install() throws Exception {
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
            mods.add(new Mod(parts[0], parts[1], parts[2], parts[5]));
        }
        if (mods.isEmpty()) throw new IOException("Empty mod list");
        Files.createDirectories(Path.of("mods"));
        String client = System.getenv("SDBF_CLIENT_MODS");
        int missing = 0;
        var auto = new ArrayList<Mod>();
        for (Mod mod : mods) {
            Path path = mod.path();
            if (Files.exists(path)) {
                verify(path, mod.hash);
            } else if (mod.mode.equals("auto")) {
                auto.add(mod);
            } else if (mod.mode.equals("bundled")) {
                throw new IOException("Restore " + path + " from the server ZIP.");
            } else {
                if (client != null && !client.isBlank()) {
                    Path src = Path.of(client, mod.name);
                    if (Files.isRegularFile(src) && digest(src).equals(mod.hash)) {
                        Files.copy(src, path);
                        verify(path, mod.hash);
                        System.out.println("Verified and copied " + mod.name);
                        continue;
                    }
                }
                System.err.println("Missing [" + mod.mode + "] " + path + " " + mod.url);
                missing++;
            }
        }
        if (!auto.isEmpty()) {
            download();
            for (Mod mod : mods) if (mod.mode.equals("auto")) verify(mod.path(), mod.hash);
        }
        if (missing > 0) throw new IOException("Missing " + missing +
            " file(s). See MANUAL-MODS.txt or set SDBF_CLIENT_MODS and retry.");
        System.out.println("Verified all " + mods.size() + " server mods.");
    }

    public static void main(String[] args) {
        try {
            install();
        } catch (Exception ex) {
            System.err.println("Mod installation failed: " + ex);
            System.exit(1);
        }
    }
}
