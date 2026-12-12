import java.lang.ref.*;
import java.lang.reflect.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import it.unimi.dsi.fastutil.objects.Object2ObjectOpenHashMap;
import org.objectweb.asm.tree.*;
import static org.objectweb.asm.Opcodes.*;

/** Run the actual patched callback paths in isolation, without Forge bootstrap. */
public final class VerifyGeckoRunners extends ClassLoader {
    static Class<?> helper,owner;
    static Method add,after,clear,register;
    static Field transform,cached,hold,registry;
    static void test(boolean condition) { if(!condition)throw new AssertionError(); }
    Class<?> fixture(Path root,String name)throws Exception {
        var n=PatchGeckoRunners.node(Files.readAllBytes(root.resolve("replay/"+name+".class")));
        if(name.equals(PatchGeckoRunners.HELPER)){
            n.methods.removeIf(m->!m.name.startsWith("sdbf$")&&!Set.of("addReloadCallback","afterReload","clearReloadCallbacks","<clinit>").contains(m.name));
            n.fields.removeIf(f->!Set.of("runners","sdbf$added").contains(f.name));
            var init=n.methods.stream().filter(m->m.name.equals("<clinit>")).findFirst().orElseThrow();
            // Skip only the unrelated JOML matrix initializer.
            while(!(init.instructions.getFirst() instanceof TypeInsnNode t && t.desc.equals("java/util/ArrayList")))
                init.instructions.remove(init.instructions.getFirst());
        }else{
            n.access&=~ACC_ABSTRACT;
            n.interfaces.clear();
            n.fields.removeIf(f->!f.name.startsWith("particlestorm$")&&!f.name.startsWith("sdbf$"));
            n.methods.removeIf(m->!Set.of("<init>","addRunner","lambda$addRunner$0").contains(m.name));
            for(var m:n.methods)if(m.name.equals("addRunner"))m.desc="(Ljava/lang/Object;)V";
        }
        byte[] data=PatchGeckoRunners.emit(n);
        return defineClass(null,data,0,data.length);
    }
    static Field field(Class<?> t,String name)throws Exception{var f=t.getDeclaredField(name);f.setAccessible(true);return f;}
    static Object make()throws Exception{
        Object o=owner.getConstructor().newInstance();
        register.invoke(o,(Object)null);
        return o;
    }
    static WeakReference<?> drop()throws Exception{return new WeakReference<>(make());}
    static int count()throws Exception{return ((List<?>)registry.get(null)).size();}
    public static void main(String[] args)throws Exception{
        var loader=new VerifyGeckoRunners();
        Path root=Path.of(args[0]);
        helper=loader.fixture(root,PatchGeckoRunners.HELPER);
        owner=loader.fixture(root,PatchGeckoRunners.MIXIN);
        add=helper.getMethod("addReloadCallback",Runnable.class);
        after=helper.getMethod("afterReload");
        clear=helper.getMethod("clearReloadCallbacks");
        register=owner.getDeclaredMethod("addRunner",Object.class);register.setAccessible(true);
        transform=field(owner,"particlestorm$transform"); cached=field(owner,"particlestorm$cachedId");
        hold=field(owner,PatchGeckoRunners.FIELD);registry=field(helper,"runners");
        var controller=loader.fixture(root,PatchGeckoRunners.CONTROLLER);
        var bones=field(controller,"particlestorm$bonesWhichHasLocators");
        Object ctrl=controller.getConstructor().newInstance();
        var registerCtrl=controller.getDeclaredMethod("addRunner",Object.class);
        registerCtrl.setAccessible(true);
        registerCtrl.invoke(ctrl,(Object)null);
        bones.set(ctrl,List.of(1));
        test(field(controller,PatchGeckoRunners.FIELD).get(ctrl)!=null);
        System.gc();after.invoke(null);test(bones.get(ctrl)==null&&count()==1);
        var weak=new WeakReference<>(ctrl);ctrl=null;
        for(int i=0;i<24&&weak.get()!=null;i++){System.gc();Thread.sleep(25);}
        after.invoke(null);test(weak.get()==null&&count()==0);
        var seq=new ArrayList<Integer>();
        add.invoke(null,(Runnable)()->seq.add(1));
        Object live=make();
        var map=new HashMap<Object,Object>(); var ids=new Object2ObjectOpenHashMap<Object,Object>();
        map.put("bone",2);ids.put("id",1);transform.set(live,map);cached.set(live,ids);
        add.invoke(null,(Runnable)()->{test(map.isEmpty()&&ids.isEmpty());seq.add(2);});
        var dead=drop();
        for(int i=0;i<24&&dead.get()!=null;i++){System.gc();Thread.sleep(25);}
        test(dead.get()==null&&count()==4&&hold.get(live)!=null);
        after.invoke(null);
        test(count()==3&&seq.equals(List.of(1,2))&&ids.isEmpty()&&map.isEmpty());
        map.put("again",3);after.invoke(null);test(map.isEmpty()&&seq.equals(List.of(1,2,1,2)));
        // Explicitly simulate stale weak references, then exercise the add-time sweep.
        for(int i=0;i<320;i++){
            var reg=(List<?>)registry.get(null);
            var obj=make();((WeakReference<?>)reg.get(reg.size()-1)).clear();Reference.reachabilityFence(obj);
        }
        test(count()<68); after.invoke(null);test(count()==3);
        clear.invoke(null); test(count()==0);
        var calls=new AtomicInteger();
        Runnable extra=()->calls.incrementAndGet();
        Runnable nested=()->{try{add.invoke(null,extra);}catch(Exception e){throw new AssertionError(e);}};
        add.invoke(null,nested);after.invoke(null);test(calls.get()==0);after.invoke(null);test(calls.get()==1);
        clear.invoke(null);
        var workers=Executors.newFixedThreadPool(4);
        var keep=new ConcurrentLinkedQueue<Object>();
        try{
            var tasks=new ArrayList<Future<?>>();
            for(int j=0;j<3;j++)tasks.add(workers.submit(()->{for(int i=0;i<800;i++)keep.add(make());return null;}));
            tasks.add(workers.submit(()->{for(int i=0;i<48;i++)after.invoke(null);return null;}));
            for(var job:tasks)job.get();
        }finally{workers.shutdown();}
        test(count()==2400);after.invoke(null);test(count()==2400);
        Reference.reachabilityFence(keep);Reference.reachabilityFence(live);
        System.out.println("PASS controller, live caches, repeated reload, ordered callbacks, dead owner GC, stale sweep, logout, reentrant register and 2400 concurrent owners");
    }
}
