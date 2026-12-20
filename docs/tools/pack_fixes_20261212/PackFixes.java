import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.Arrays;
import java.util.HexFormat;
import java.util.Map;
import java.util.zip.ZipFile;
import org.badiff.imp.MemoryDiff;
import org.badiff.io.DefaultSerialization;
import org.objectweb.asm.ClassReader;
import org.objectweb.asm.ClassWriter;
import org.objectweb.asm.tree.*;
import org.objectweb.asm.tree.analysis.Analyzer;
import org.objectweb.asm.tree.analysis.BasicVerifier;
import youyihj.hotai.transformers.BytecodeTransformer;
import youyihj.hotai.transformers.DiffTransformer;
import static org.objectweb.asm.Opcodes.*;

public final class PackFixes {
    private record Target(String jar, String owner, String method, String hash) {}

    public static void main(String[] args) throws Exception {
        Path root = Path.of(args[0]), output = Path.of(args[1]);
        Files.createDirectories(output);
        Path stage = Files.createTempDirectory(output, "verified-");
        Path hotai = stage.resolve("hotai");
        for (String row:Files.readAllLines(Path.of(args[2]))) {
            var p=row.split("[|]");
            Target target=new Target(p[0],p[1],p[2],p[3]);
            byte[] original;
            try (var jar = new ZipFile(root.resolve("mods").resolve(target.jar).toFile())) {
                original = jar.getInputStream(jar.getEntry(target.owner + ".class")).readAllBytes();
            }
            String hash = HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(original));
            require(hash.equals(target.hash), "Unsupported class: " + target.owner + " " + hash);
            ClassNode cls = read(original);
            patch(cls,target.method);
            byte[] patched = write(cls);
            for (MethodNode m : read(patched).methods) {
                if ((m.access & (ACC_ABSTRACT | ACC_NATIVE)) == 0)
                    new Analyzer<>(new BasicVerifier()).analyze(cls.name, m);
            }

            // Generate a real .badiff from the JAR class, then replay it as on a fresh launch.
            Path file = hotai.resolve(cls.name + ".class");
            Files.createDirectories(file.getParent());
            Files.write(file, patched);
            var first = new BytecodeTransformer(hotai, Map.of(cls.name, patched));
            require(Arrays.equals(patched, write(first.transform(read(original), null))), "Initial transform");
            require(!Files.exists(file), "Hotai did not consume " + file);
            MemoryDiff diff = new MemoryDiff();
            try (var input = Files.newInputStream(hotai.resolve(cls.name + ".badiff"))) {
                diff.deserialize(DefaultSerialization.newInstance(), input);
            }
            var restart = new DiffTransformer(Map.of(cls.name, diff));
            require(Arrays.equals(patched, write(restart.transform(read(original), null))), "Diff replay");
            System.out.println("Verified " + cls.name + "." + target.method);
        }
        System.out.println("Hotai output: " + hotai);
    }


    // The manifest pins the input class, even when a mod reuses its release name.
    private static void patch(ClassNode c, String kind) {
        int hits=0, expected=1;
        if (kind.equals("sbtRegistries")) {
            // The original dist guard runs too late for Mixin's class metadata
            // lookup. Move only the two connection reads behind a common type.
            var m = c.methods.stream().filter(method -> method.name.equals("sbt$createSbtCandidate"))
                    .findFirst().orElseThrow();
            var code = m.instructions;
            for (var insn : code.toArray()) {
                if (!(insn instanceof MethodInsnNode call) ||
                        !call.owner.equals("net/minecraft/client/Minecraft") ||
                        !call.name.equals("m_91087_")) continue;
                var connection = call.getNext();
                require(connection instanceof MethodInsnNode get && get.name.equals("m_91403_"), kind);
                var use = connection.getNext();
                if (use instanceof MethodInsnNode read && read.name.equals("m_105152_")) {
                    code.remove(read);
                } else {
                    require(use.getOpcode() == IFNULL, kind);
                }
                code.remove(connection);
                code.set(call, new MethodInsnNode(INVOKESTATIC,
                        "com/tonywww/slashblade_sendims/compat/SlashBladeTetraRegistries",
                        "clientRegistries", "()Lnet/minecraft/core/RegistryAccess;", false));
                hits++;
            }
            require(hits == 2, kind);
            return;
        }
        if (kind.equals("vmd")) {
            // Old addons put a VmdAnimation into the supplier map. Never share playback state.
            require(!c.interfaces.contains("java/util/function/Supplier") && c.signature == null, kind);
            c.interfaces.add("java/util/function/Supplier");
            MethodNode get=new MethodNode(ACC_PUBLIC, "get", "()Ljava/lang/Object;", null, null);
            get.visitVarInsn(ALOAD,0);
            get.visitMethodInsn(INVOKEVIRTUAL,c.name,"getClone","()L"+c.name+";",false);
            get.visitInsn(ARETURN);
            get.visitMaxs(1,1);
            c.methods.add(get);
            return;
        }
        for (var m : c.methods) {
            var code=m.instructions;
            for (var n:code.toArray()) {
                if (kind.equals("aui") && n instanceof LdcInsnNode s && s.cst instanceof String key) {
                    expected=7;
                    String name=Map.of("getString","m_128461_","putString","m_128359_",
                            "getAllKeys","m_128431_","writeCompressed","m_128944_","readCompressed","m_128937_").get(key);
                    if (name!=null) {s.cst=name; hits++;}
                }
                if (kind.equals("thread") && m.name.equals("<init>") && n instanceof FieldInsnNode f && f.name.equals("f_46441_")) {
                    require(n.getPrevious() instanceof VarInsnNode a && a.var==2,kind);
                    ((VarInsnNode)n.getPrevious()).var=0;
                    f.owner=c.name;
                    f.name="f_19796_";
                    hits++;
                }
                if (kind.equals("dark") && m.name.equals("<clinit>") && n instanceof LdcInsnNode s &&
                    s.cst instanceof org.objectweb.asm.Type t && t.getInternalName().endsWith("/VoidSoulKnightEntity")) {
                    s.cst=org.objectweb.asm.Type.getObjectType(c.name);
                    hits++;
                }
                if (kind.equals("box") && n instanceof MethodInsnNode a && a.name.equals("setCreativeTab")) {
                    // Use Zeta's ordinary append only for this item, whose anchor is operator-only.
                    var flag=n.getPrevious();
                    var anchor=flag.getPrevious();
                    require(flag.getOpcode()==ICONST_0 && anchor instanceof FieldInsnNode b && b.name.equals("f_50085_"),kind);
                    a.desc=a.desc.replace("Lnet/minecraft/world/level/ItemLike;Z)",")");
                    code.remove(flag);
                    code.remove(anchor);
                    hits++;
                }
                if (kind.equals("skill") && m.name.equals("registerItemSubtypes") && n instanceof FieldInsnNode f && f.name.equals("SKILL_BOOK")) {
                    // The other registration in SenDims uses getTag, preserving empty stacks.
                    var start=n.getPrevious();
                    require(start.getOpcode()==ALOAD,kind);
                    while (!(start instanceof MethodInsnNode a && a.name.equals("registerSubtypeInterpreter"))) {
                        var next=start.getNext();
                        if (start.getOpcode()>=0) code.remove(start);
                        start=next;
                    }
                    code.remove(start);
                    hits++;
                }
                if (kind.equals("thermal") && n instanceof LdcInsnNode s && s.cst.equals("tree_extractor")) {
                    // BlockState JSON can include properties. Use the native serializer for just this schema.
                    var field=n.getNext();
                    while (field.getOpcode()<0) field=field.getNext();
                    var reg=field.getNext();
                    while (reg.getOpcode()<0) reg=reg.getNext();
                    require(field instanceof FieldInsnNode f && f.owner.endsWith("/TreeExtractorMappingRecipeSchema")
                         && reg instanceof MethodInsnNode r && r.name.equals("register"), kind);
                    code.remove(n);
                    code.remove(field);
                    code.remove(reg);
                    hits++;
                }
                if (kind.equals("socket") && m.name.equals("m_5874_") && n instanceof VarInsnNode a && a.getOpcode()==ASTORE && a.var==7) {
                    var guard=new InsnList();
                    var ok=new LabelNode();
                    guard.add(new VarInsnNode(ILOAD,6));
                    guard.add(new VarInsnNode(ALOAD,7));
                    guard.add(new MethodInsnNode(INVOKEINTERFACE,"java/util/List","size","()I",true));
                    guard.add(new MethodInsnNode(INVOKESTATIC,"java/lang/Integer","compareUnsigned","(II)I",false));
                    guard.add(new JumpInsnNode(IFLT,ok));
                    String stack="net/minecraft/world/item/ItemStack";
                    guard.add(new FieldInsnNode(GETSTATIC,stack,"f_41583_","L"+stack+";"));
                    guard.add(new InsnNode(ARETURN));
                    guard.add(ok);
                    guard.add(new FrameNode(F_FULL,8,new Object[]{c.name,"net/minecraft/world/Container","net/minecraft/core/RegistryAccess",
                        stack,stack,stack,INTEGER,"java/util/ArrayList"},0,null));
                    code.insert(n,guard);
                    hits++;
                }
                if (kind.equals("atl") && m.name.equals("lambda$closeDanglingJars$3") &&
                     n instanceof MethodInsnNode a && a.name.equals("getSecureJar")) {
                    // The collected HashSet is used for membership only. Don't read Jar.filesystem on a VirtualJar.
                    var guard=new InsnList();
                    var ok=new LabelNode();
                    guard.add(new InsnNode(DUP));
                    guard.add(new TypeInsnNode(INSTANCEOF,"cpw/mods/jarhandling/impl/Jar"));
                    guard.add(new JumpInsnNode(IFNE,ok));
                    guard.add(new InsnNode(POP2));
                    guard.add(new InsnNode(ACONST_NULL));
                    guard.add(new InsnNode(ARETURN));
                    guard.add(ok);
                    guard.add(new FrameNode(F_FULL,2,new Object[]{"java/lang/invoke/VarHandle","net/minecraftforge/forgespi/language/IModFileInfo"},
                          2,new Object[]{"java/lang/invoke/VarHandle","cpw/mods/jarhandling/SecureJar"}));
                    code.insert(n,guard);
                    m.maxStack=Math.max(m.maxStack,3);
                    hits++;
                }
                if (kind.equals("oc") && m.name.equals("lambda$new$7") && n instanceof LdcInsnNode l &&
                        ("true".equals(l.cst) || "false".equals(l.cst))) {
                    expected=2;
                    var eq=n.getNext().getNext();
                    require(eq instanceof MethodInsnNode a && a.name.equals("equals"),kind);
                    var more=new InsnList();
                    more.add(new LdcInsnNode("true".equals(l.cst)?"1":"0"));
                    more.add(new VarInsnNode(ALOAD,3));
                    more.add(new MethodInsnNode(INVOKEVIRTUAL,"java/lang/String","equals","(Ljava/lang/Object;)Z",false));
                    more.add(new InsnNode(IOR));
                    code.insert(eq,more);
                    m.maxStack=Math.max(m.maxStack,3);
                    hits++;
                }
                if (kind.equals("guide") && m.name.equals("getNodeResourceLocation") && n instanceof MethodInsnNode a &&
                         a.owner.equals("java/lang/String") && a.name.equals("trim")) {
                    code.insert(n,new MethodInsnNode(INVOKESTATIC,c.name,"sdbf$appendix","(Ljava/lang/String;)Ljava/lang/String;",false));
                    hits++;
                }
                if (kind.equals("ali") && m.name.equals("handleEventPost") && n instanceof MethodInsnNode a && a.name.equals("warn")) {
                    // Stack is logger, format, key. Collect just the failed key and preserve the original DEBUG trace.
                    var note=new InsnList();
                    note.add(new InsnNode(DUP));
                    note.add(new FieldInsnNode(GETSTATIC,c.name,"sdbf$early","Ljava/util/Set;"));
                    note.add(new InsnNode(SWAP));
                    note.add(new MethodInsnNode(INVOKEINTERFACE,"java/util/Set","add","(Ljava/lang/Object;)Z",true));
                    note.add(new InsnNode(POP));
                    code.insertBefore(n,note);
                    m.maxStack=Math.max(m.maxStack,5);
                    a.name="debug";
                    hits++;
                }
                if (kind.equals("jup") && m.name.equals("process") && n instanceof MethodInsnNode a && a.name.equals("processEnum")) {
                    var type=n.getPrevious();
                    require(type instanceof MethodInsnNode t && t.name.equals("getClass"),kind);
                    code.set(type,new MethodInsnNode(INVOKESTATIC,c.name,"sdbf$configType","(Ljava/lang/Object;)Ljava/lang/Class;",false));
                    var convert=new InsnList();
                    convert.add(new VarInsnNode(ALOAD,4));
                    convert.add(new VarInsnNode(ALOAD,5));
                    convert.add(new MethodInsnNode(INVOKESTATIC,c.name,"sdbf$configValue","(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;",false));
                    convert.add(new VarInsnNode(ASTORE,5));
                    code.insert(convert);
                    hits++;
                }
                if (kind.equals("mask") && m.name.equals("<init>") && n instanceof MethodInsnNode a && a.name.equals("autosave")) {
                    // BlockEntityMaskConfig immediately reloads after saving. Finish the small write first.
                    String b="com/electronwill/nightconfig/core/file/GenericBuilder";
                    var seq=new InsnList();
                    var done=new LabelNode();
                    seq.add(new LdcInsnNode("block_entity_mask.toml"));
                    seq.add(new VarInsnNode(ALOAD,1));
                    seq.add(new MethodInsnNode(INVOKEVIRTUAL,"java/lang/String","equals","(Ljava/lang/Object;)Z",false));
                    seq.add(new JumpInsnNode(IFEQ,done));
                    seq.add(new MethodInsnNode(INVOKEVIRTUAL,b,"sync","()L"+b+";",false));
                    seq.add(done);
                    seq.add(new FrameNode(F_FULL,3,new Object[]{c.name,"java/lang/String","java/io/File"},2,new Object[]{c.name,b}));
                    code.insert(n,seq);
                    m.maxStack=Math.max(m.maxStack,4);
                    hits++;
                }
                if (kind.equals("kl") && n instanceof MethodInsnNode a && a.name.equals("warn") && a.owner.endsWith("/Logger")) {
                    a.name="debug";
                    hits++;
                }
            }
        }
        if (kind.equals("guide")) importHelper(c,"appendix");
        if (kind.equals("ali")) registryDiagnostics(c);
        if (kind.equals("jup")) {importHelper(c,"configValue");importHelper(c,"configType");}
        require(hits==expected,kind+" sites "+hits);
    }

    // These methods are compiled here, then copied into the target. Only JDK types cross the boundary.
    private static Object configValue(Object def, Object stored) {
        if (def instanceof Long && stored instanceof Integer i) return Long.valueOf(i.longValue());
        if (def instanceof Enum && stored instanceof Enum<?> e) return e.name();
        return stored;
    }
    private static Class<?> configType(Object def) {
        if (def instanceof Enum<?> e) return e.getDeclaringClass();
        return def.getClass();
    }
    private static void importHelper(ClassNode c,String name) {
        try (var in=PackFixes.class.getResourceAsStream("PackFixes.class")) {
            MethodNode copy=read(in.readAllBytes()).methods.stream().filter(m->m.name.equals(name)).findFirst().orElseThrow();
            copy.name="sdbf$"+name;
            c.methods.add(copy);
        } catch (java.io.IOException ex) {throw new IllegalStateException(ex);}
    }
    private static void registryDiagnostics(ClassNode c) {
        String manager=c.name.substring(0,c.name.indexOf('$'));
        String set="Ljava/util/Set;";
        String logger="org/apache/logging/log4j/Logger";
        String multimap="com/google/common/collect/Multimap";
        require(c.methods.stream().noneMatch(m->m.name.equals("<clinit>")),c.name);
        c.fields.add(new FieldNode(ACC_PRIVATE|ACC_STATIC|ACC_FINAL,"sdbf$early",set,null,null));
        var init=new MethodNode(ACC_STATIC,"<clinit>","()V",null,null);
        init.visitTypeInsn(NEW,"java/util/LinkedHashSet");
        init.visitInsn(DUP);
        init.visitMethodInsn(INVOKESPECIAL,"java/util/LinkedHashSet","<init>","()V",false);
        init.visitFieldInsn(PUTSTATIC,c.name,"sdbf$early",set);
        init.visitInsn(RETURN);
        init.visitMaxs(2,0);
        c.methods.add(init);
        // RegisterEvent is dispatched to multiple mod buses before a registry is complete.
        // Retain the original callbacks and warn only about keys still pending after all buses ran.
        var report=new MethodNode(ACC_PUBLIC,"sdbf$afterRegistration","(Lnet/minecraftforge/fml/event/lifecycle/FMLLoadCompleteEvent;)V",null,null);
        report.visitAnnotation("Lnet/minecraftforge/eventbus/api/SubscribeEvent;",true).visitEnd();
        report.visitMethodInsn(INVOKESTATIC,c.name,"sdbf$report","()V",false);
        report.visitInsn(RETURN);
        report.visitMaxs(0,2);
        c.methods.add(report);
        var flush=new MethodNode(ACC_PRIVATE|ACC_STATIC|ACC_SYNCHRONIZED,"sdbf$report","()V",null,null);
        var end=new org.objectweb.asm.Label();
        flush.visitFieldInsn(GETSTATIC,c.name,"sdbf$early",set);
        flush.visitMethodInsn(INVOKEINTERFACE,"java/util/Set","isEmpty","()Z",true);
        flush.visitJumpInsn(IFNE,end);
        flush.visitFieldInsn(GETSTATIC,c.name,"sdbf$early",set);
        flush.visitFieldInsn(GETSTATIC,manager,"LISTENERS","L"+multimap+";");
        flush.visitMethodInsn(INVOKEINTERFACE,multimap,"keySet","()Ljava/util/Set;",true);
        flush.visitMethodInsn(INVOKEINTERFACE,"java/util/Set","retainAll","(Ljava/util/Collection;)Z",true);
        flush.visitInsn(POP);
        flush.visitFieldInsn(GETSTATIC,c.name,"sdbf$early",set);
        flush.visitMethodInsn(INVOKEINTERFACE,"java/util/Set","isEmpty","()Z",true);
        var log=new org.objectweb.asm.Label();
        flush.visitJumpInsn(IFEQ,log);
        flush.visitFieldInsn(GETSTATIC,manager,"LOGGER","L"+logger+";");
        flush.visitLdcInsn("SDBF: all deferred registry listeners resolved");
        flush.visitMethodInsn(INVOKEINTERFACE,logger,"info","(Ljava/lang/String;)V",true);
        flush.visitInsn(RETURN);
        flush.visitLabel(log);
        flush.visitFrame(F_SAME,0,null,0,null);
        flush.visitFieldInsn(GETSTATIC,manager,"LOGGER","L"+logger+";");
        flush.visitLdcInsn("Registry listeners still unresolved at load completion: {}");
        flush.visitFieldInsn(GETSTATIC,c.name,"sdbf$early",set);
        flush.visitMethodInsn(INVOKEINTERFACE,logger,"warn","(Ljava/lang/String;Ljava/lang/Object;)V",true);
        flush.visitFieldInsn(GETSTATIC,c.name,"sdbf$early",set);
        flush.visitMethodInsn(INVOKEINTERFACE,"java/util/Set","clear","()V",true);
        flush.visitLabel(end);
        flush.visitFrame(F_SAME,0,null,0,null);
        flush.visitInsn(RETURN);
        flush.visitMaxs(3,0);
        c.methods.add(flush);
    }

    private static String appendix(String id) {
        return "integrateddynamics:crafting/logic_director".equals(id) ? "sdbf:logic_director" : id;
    }
    private static ClassNode read(byte[] bytes) {
        ClassNode node = new ClassNode();
        new ClassReader(bytes).accept(node, 0);
        return node;
    }

    private static byte[] write(ClassNode node) {
        ClassWriter writer = new ClassWriter(0);
        node.accept(writer);
        return writer.toByteArray();
    }

    private static void require(boolean valid, String message) {
        if (!valid) throw new IllegalStateException(message);
    }
}
