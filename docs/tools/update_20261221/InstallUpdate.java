import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.BasicFileAttributes;
import java.security.MessageDigest;
import java.text.SimpleDateFormat;
import java.util.*;

/** Incremental pack installer. Runs outside the game, without loading any mod classes. */
public final class InstallUpdate {
    private static final String NAME = "SDBF-Update-2026-12-21";
    private static Path root, pkg;
    private static final List<Change> changes = new ArrayList<>();
    private static boolean server, managed, check;

    private static class Change {
        String name, before, after;
        Path dest, source, backup;
        Change(String name, Path source) throws Exception {
            this.name=name; this.source=source;
            dest=safe(root,name);
            before=hash(dest);
            after=hash(source);
        }
    }

    static void require(boolean ok, String error) throws IOException {
        if (!ok) throw new IOException(error);
    }
    static Path safe(Path base, String name) throws IOException {
        Path path=base;
        for (String part : name.split("/",-1)) {
            require(!part.isEmpty() && !part.equals(".") && !part.equals("..") &&
                    part.indexOf(':')<0 && part.indexOf('\\')<0, "Invalid path: "+name);
            path=path.resolve(part);
            if (!Files.notExists(path,LinkOption.NOFOLLOW_LINKS)) {
                BasicFileAttributes attr=Files.readAttributes(path, BasicFileAttributes.class, LinkOption.NOFOLLOW_LINKS);
                require(!attr.isSymbolicLink() && !attr.isOther() && path.toRealPath().startsWith(base), "Unsafe link: "+path);
            }
        }
        return path;
    }
    static String digest(byte[] data) throws Exception {
        StringBuilder hex=new StringBuilder();
        for (byte b: MessageDigest.getInstance("SHA-256").digest(data))
            hex.append(Integer.toHexString((b&255)+256).substring(1));
        return hex.toString();
    }
    static String hash(Path path) throws Exception {
        if (path==null || Files.notExists(path)) return "-";
        require(Files.isRegularFile(path),"Expected file: "+path);
        return digest(Files.readAllBytes(path));
    }
    static String text(Path path) throws IOException {
        return new String(Files.readAllBytes(path),StandardCharsets.UTF_8);
    }

    static void addFile(String[] row) throws Exception {
        require(row.length == 5 && row[0].equals("file"), "Invalid update plan");
        String side=row[1], name=row[2];
        require(Arrays.asList("client","server","both","managed").contains(side),"Unknown file side: "+side);
        if ((server && side.equals("client")) || (!server && side.equals("server")) ||
                (!managed && side.equals("managed"))) return;
        Change c=new Change(name,safe(pkg,"files/"+name));
        require(!c.after.equals("-") && row[3].equals(c.after),"Missing or damaged file: "+name);
        if (c.before.equals(c.after)) return;
        if (name.startsWith("mods/") || side.equals("managed")) {
            require(Arrays.asList(row[4].split(",")).contains(c.before),
                    "Expected 12-20 final update. Check missing or modified file: "+name);
        }
        changes.add(c);
    }
    static void copy(Path src, Path dest, String expected) throws Exception {
        Files.createDirectories(dest.getParent());
        Path temp=Files.createTempFile(dest.getParent(),".sdbf-update-",".tmp");
        try {
            Files.copy(src,temp,StandardCopyOption.REPLACE_EXISTING);
            require(hash(temp).equals(expected),"Copy failed: "+dest);
            try { Files.move(temp,dest,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING); }
            catch (AtomicMoveNotSupportedException e) { Files.move(temp,dest,StandardCopyOption.REPLACE_EXISTING); }
        } finally { Files.deleteIfExists(temp); }
    }
    static void apply() throws Exception {
        if(changes.isEmpty()) { System.out.println("Already up to date."); return; }
        if(check) {System.out.println("Preflight OK. Planned changes: "+changes.size());return;}
        Path backup=safe(root,".sdbf-backups/"+NAME+"-"+new SimpleDateFormat("yyyyMMdd-HHmmss-SSS").format(new Date()));
        Files.createDirectories(backup.getParent());
        Files.createDirectory(backup);
        System.out.println("Backup: "+backup);
        List<String> added=new ArrayList<>();
        for(Change c:changes) {
            c.backup=safe(backup,c.name);
            if(c.before.equals("-")) added.add(c.name);
            else copy(c.dest,c.backup,c.before);
        }
        Files.write(backup.resolve("added-files.txt"),added,StandardCharsets.UTF_8);
        List<Change> done=new ArrayList<>();
        try {
            for(Change c:changes) {
                require(hash(safe(root,c.name)).equals(c.before),"Changed during install: "+c.name);
                copy(c.source,c.dest,c.after);
                done.add(c);
                require(hash(c.dest).equals(c.after),"Write verification failed: "+c.name);
            }
        } catch (Exception error) {
            Collections.reverse(done);
            for(Change c:done) try {
                if(c.before.equals("-")) Files.deleteIfExists(c.dest); else copy(c.backup,c.dest,c.before);
            } catch(Exception ex) { System.err.println("Restore manually from backup: "+c.name+" / "+ex); }
            throw error;
        }
        System.out.println("Update complete. Verified changes: "+done.size());
    }
    public static void main(String[] args) {
        try {
            pkg=Paths.get(InstallUpdate.class.getProtectionDomain().getCodeSource().getLocation().toURI()).getParent().toRealPath();
            String side="auto";
            root=pkg.getParent();
            for(int i=0;i<args.length;i++) {
                String arg=args[i].toLowerCase(Locale.ROOT);
                if (arg.equals("-side") || arg.equals("--side")) side=args[++i].toLowerCase(Locale.ROOT);
                else if(arg.equals("--check")||arg.equals("-check"))check=true;
                else if(arg.equals("-gamedir")||arg.equals("--root")) root=Paths.get(args[++i]);
                else if(!arg.startsWith("-"))root=Paths.get(args[i]);
                else throw new IOException("Unknown option: "+arg);
            }
            root=root.toRealPath();
            require(Arrays.asList("auto","client","server").contains(side),"Use -Side Client or -Side Server");
            require(Files.isDirectory(safe(root,"kubejs")) && "pr_261219".equals(text(safe(root,"config/sdbf_version.txt")).replace("\uFEFF","").trim()),
                    "Expected pr_261219. Extract the update folder inside the game or server root.");
            boolean hasPack=Files.exists(safe(root,"server-pack/pack.toml")) || Files.exists(safe(root,"server-pack/mods.lock"));
            server=side.equals("server") || side.equals("auto") && (hasPack || Files.isRegularFile(safe(root,"server.properties")));
            require(!hasPack || server,"Server pack detected. Use -Side Server.");
            managed=server && hasPack;
            System.out.println(NAME+" / "+(server?"Server":"Client")+" / "+root);
            try (BufferedReader reader=new BufferedReader(new InputStreamReader(
                    InstallUpdate.class.getResourceAsStream("/plan.tsv"), StandardCharsets.UTF_8))) {
                for(String line;(line=reader.readLine())!=null;) {
                    String[] row=line.split("\t",-1);
                    if(row[0].equals("meta"))require(hash(safe(pkg,"manifest.json")).equals(row[1]),"Invalid manifest");
                    else addFile(row);
                }
            }
            apply();
        } catch(Exception e) {
            System.err.println("Update failed: "+e);
            System.exit(1);
        }
    }
}
