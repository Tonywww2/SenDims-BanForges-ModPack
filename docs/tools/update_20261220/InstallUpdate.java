import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.BasicFileAttributes;
import java.security.MessageDigest;
import java.text.SimpleDateFormat;
import java.util.*;

/** Incremental pack installer. Runs outside the game, without loading any mod classes. */
public final class InstallUpdate {
    private static final String NAME = "SDBF-Update-2026-12-20";
    private static final String MOD = "mods/slashblade_sendims-1.2.2.jar";
    private static final String KEY_SCRIPT = "kubejs/startup_scripts/remove_keys.js";
    private static final String EMPTY = "key.keyboard.unknown";
    private static Path root, pkg;
    private static final List<Change> changes = new ArrayList<>();
    private static final Map<String,String> defaults = new LinkedHashMap<>();
    private static final Set<String> removed = new HashSet<>();
    private static final Set<Path> known = new HashSet<>();
    private static boolean server, managed, check, mergeKeys;

    private static class Change {
        String name, before, after;
        Path dest, source, backup;
        byte[] options;
        Change(String name, Path source, byte[] options) throws Exception {
            this.name=name; this.source=source; this.options=options;
            dest=safe(root,name);
            before=hash(dest);
            after=options==null ? hash(source) : digest(options);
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
        String side=row[1], name=row[2];
        if (server && side.equals("client") || !server && side.equals("server") ||
                side.equals("managed") && !managed) return;
        boolean retire=row[0].equals("retire");
        Path source=retire ? null : safe(pkg,"files/"+name);
        Change c=new Change(name,source,null);
        if (retire) known.add(c.dest);
        require(row[3].equals(c.after),"Damaged update file: "+name);
        if (name.equals(KEY_SCRIPT)) mergeKeys=!c.before.equals(c.after);
        if (c.before.equals(c.after)) return;
        if (retire || name.startsWith("mods/") || side.equals("managed")) {
            if (c.before.equals("-")) {
                require(!name.equals(MOD),"Original SenDims jar not found: "+name);
            } else {
                require(Arrays.asList(row[4].split(",")).contains(c.before),"Unrecognized version or custom file: "+name);
            }
        }
        changes.add(c);
    }
    static void checkOldMods() throws Exception {
        Path patch=safe(root,"hotai");
        if (Files.exists(patch)) {
            Files.walkFileTree(patch,new SimpleFileVisitor<Path>() {
                public FileVisitResult visitFile(Path file,BasicFileAttributes attr) throws IOException {
                    String n=file.getFileName().toString().toLowerCase(Locale.ROOT);
                    require(attr.isRegularFile() && (!(n.endsWith(".badiff")||n.endsWith(".class")) || known.contains(file)),
                            "Check custom HotAI patch: "+file);
                    return FileVisitResult.CONTINUE;
                }
            });
        }
        try (DirectoryStream<Path> mods=Files.newDirectoryStream(safe(root,"mods"))) {
            for(Path file:mods) {
                String n=file.getFileName().toString().toLowerCase(Locale.ROOT);
                if(!n.endsWith(".jar")) continue;
                if(n.startsWith("hotai")) require(known.contains(file),"Unknown HotAI jar: "+file);
                if(n.startsWith("slashblade_sendims-")) require(n.equals("slashblade_sendims-1.2.2.jar"),"Other SenDims version: "+file);
                if(!server && n.startsWith("dropdownkeybindings-"))
                    require(n.equals("dropdownkeybindings-1.0.0.jar"),"Other Drop-Down Keybindings version: "+file);
            }
        }
    }
    static void keys() throws Exception {
        if (server || !mergeKeys) return;
        Path opts=safe(root,"options.txt");
        byte[] orig=Files.exists(opts)?Files.readAllBytes(opts):new byte[0];
        String s=new String(orig,StandardCharsets.UTF_8);
        require(Arrays.equals(orig,s.getBytes(StandardCharsets.UTF_8)),"options.txt must use UTF-8");
        StringBuilder result=new StringBuilder();
        Set<String> seen=new HashSet<>();
        int pos=0, cleared=0;
        while(pos<s.length()) {
            int end=s.indexOf('\n',pos);
            if(end<0) end=s.length();
            int cut=(end>pos && s.charAt(end-1)=='\r')?end-1:end;
            String line=s.substring(pos,cut);
            int split=line.lastIndexOf(":key.");
            if (line.startsWith("key_") && split>4) {
                String id=line.substring(4,split), value=line.substring(split+1);
                seen.add(id);
                if(!value.equals(EMPTY) && (removed.contains(id) || value.equals(defaults.get(id)))) {
                    line=line.substring(0,split+1)+EMPTY;
                    cleared++;
                }
            }
            pos=Math.min(end+1,s.length());
            result.append(line).append(s,cut,pos);
        }
        String nl=s.contains("\r\n")?"\r\n":"\n";
        for(String id:defaults.keySet()) if(!seen.contains(id) && !removed.contains(id)) {
            if(result.length()>0 && result.charAt(result.length()-1)!='\n') result.append(nl);
            result.append("key_").append(id).append(':').append(EMPTY).append(nl);
        }
        byte[] bytes=result.toString().getBytes(StandardCharsets.UTF_8);
        if(!Arrays.equals(orig,bytes)) changes.add(new Change("options.txt",null,bytes));
        System.out.println("Cleared obsolete or original bindings: "+cleared);
    }
    static void copy(Path src, Path dest, byte[] data, String expected) throws Exception {
        Files.createDirectories(dest.getParent());
        Path temp=Files.createTempFile(dest.getParent(),".sdbf-update-",".tmp");
        try {
            if (src==null) Files.write(temp,data); else Files.copy(src,temp,StandardCopyOption.REPLACE_EXISTING);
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
            else copy(c.dest,c.backup,null,c.before);
        }
        Files.write(backup.resolve("added-files.txt"),added,StandardCharsets.UTF_8);
        List<Change> done=new ArrayList<>();
        try {
            for(Change c:changes) {
                require(hash(safe(root,c.name)).equals(c.before),"Changed during install: "+c.name);
                if(c.after.equals("-")) Files.delete(c.dest); else copy(c.source,c.dest,c.options,c.after);
                done.add(c);
                require(hash(c.dest).equals(c.after),"Write verification failed: "+c.name);
            }
        } catch (Exception error) {
            Collections.reverse(done);
            for(Change c:done) try {
                if(c.before.equals("-")) Files.deleteIfExists(c.dest); else copy(c.backup,c.dest,null,c.before);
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
                    if(row[0].equals("key")) {
                        defaults.put(row[1],row[2]);
                        if(row[3].equals("remove"))removed.add(row[1]);
                    } else if(row[0].equals("verify")) {
                        if(!server)require(hash(safe(root,row[1])).equals(row[2]),"Check client dependency: "+row[1]);
                    } else if(row[0].equals("meta"))require(hash(safe(pkg,"manifest.json")).equals(row[1]),"Invalid manifest");
                    else addFile(row);
                }
            }
            checkOldMods();
            keys();
            apply();
        } catch(Exception e) {
            System.err.println("Update failed: "+e);
            System.exit(1);
        }
    }
}
