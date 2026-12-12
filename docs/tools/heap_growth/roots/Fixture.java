import com.sun.management.HotSpotDiagnosticMXBean;
import java.lang.management.ManagementFactory;
import java.lang.ref.*;
import java.util.*;
public class Fixture {
 static class ClientLevel { LocalPlayer player; Object world; }
 static class LocalPlayer { ClientLevel level; }
 static class IrisRenderingPipeline { LocalPlayer target; }
 static class Base { long j=2; Object ptr; int i=2; }
 static class Link extends Base { Object other; byte b=3; }
 static List<Link> retained=new ArrayList<>();
 static Reference<?> shortCut,soft,phant;
 static ClientLevel active;
 static void setup(){
    active=new ClientLevel();
    ClientLevel c = new ClientLevel();LocalPlayer p=new LocalPlayer(); IrisRenderingPipeline pipe=new IrisRenderingPipeline();
    p.level=c;c.player=p;pipe.target=p;
    Link l=new Link();l.ptr=pipe;retained.add(null);retained.add(l);
    shortCut=new WeakReference<>(c);soft=new SoftReference<>(p);phant=new PhantomReference<>(pipe,new ReferenceQueue<>());
 }
 public static void main(String[] a)throws Exception{
    setup();
    ManagementFactory.getPlatformMXBean(HotSpotDiagnosticMXBean.class).dumpHeap(a[0],true);
 }
}
