import java.io.*;
import java.nio.*;
import java.nio.channels.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.regex.Pattern;

/** Offline HPROF 1.0.2+ root finder, for uncompressed HotSpot dumps. No process attachment. */
public class Roots {
    static long started=System.nanoTime();
    static void log(String msg) {
        Runtime r=Runtime.getRuntime();
        System.out.printf(Locale.ROOT,"[%6.1fs / %d MiB] %s%n",(System.nanoTime()-started)/1e9,(r.totalMemory()-r.freeMemory())>>20,msg);
    }
    static String hex(long id){return "0x"+Long.toHexString(id);}
    static final int[] SIZES={0,0,8,0,1,2,4,8,1,2,4,8};
    static final class Reader implements AutoCloseable {
        final FileChannel file;
        final long size;
        int w;
        final ByteBuffer b=ByteBuffer.allocateDirect(8<<20);
        long at;
        Reader(Path p)throws IOException{
            file=FileChannel.open(p);size=file.size();b.limit(0);
            StringBuilder sb=new StringBuilder();
            for(int c;(c=u1())!=0;){sb.append((char)c);if(sb.length()>60)throw new IOException("Not a plain HPROF");}
            if(!sb.toString().startsWith("JAVA PROFILE "))throw new IOException("Bad HPROF header");
            w=i4();if(w!=4&&w!=8)throw new IOException("Bad identifier size");
            SIZES[2]=w;skip(8);
        }
        long pos(){return at+b.position();}
        void refill(int n)throws IOException{
            at+=b.position();b.compact();
            while(b.position()<n)if(file.read(b)<0)throw new EOFException("at "+at);
            b.flip();
        }
        int u1()throws IOException{if(b.remaining()<1)refill(1);return b.get()&255;}
        int u2()throws IOException{if(b.remaining()<2)refill(2);return b.getShort()&65535;}
        int i4()throws IOException{if(b.remaining()<4)refill(4);return b.getInt();}
        long u4()throws IOException{return Integer.toUnsignedLong(i4());}
        long id()throws IOException{if(w==4)return u4();if(b.remaining()<8)refill(8);return b.getLong();}
        void skip(long n)throws IOException{
            if(n>=0&&n<=b.remaining()){b.position(b.position()+(int)n);return;}
            long to=pos()+n;
            if(n<0||to<0||to>size)throw new IOException("Invalid skip "+n+" at "+pos());
            b.clear();b.limit(0);at=to;file.position(to);
        }
        String text(int n)throws IOException{
            if(n>1<<22){skip(n);return "<oversized symbol>";}
            byte[] raw=new byte[n];if(b.remaining()<n)refill(n);b.get(raw);return new String(raw,StandardCharsets.UTF_8);
        }
        public void close()throws IOException{file.close();}
    }
    // 256 KiB logical pages, one bit per 8-byte-aligned object; prefix ranks fit in 16 bits.
    static final class Page {
        final long page;
        final long[] bits=new long[512];
        final short[] prefix=new short[512]; int base;
        Page(long p){page=p;}
        void put(long id){bits[(int)(id>>>9)&511]|=1L<<(id>>>3);}
        int rank(int start){
            base=start;int n=0;
            for(int i=0;i<512;i++){prefix[i]=(short)n;n+=Long.bitCount(bits[i]);}
            return n;
        }
        int find(long id){
            int j=(int)(id>>>9)&511; long bit=1L<<(id>>>3);long v=bits[j];
            if((v&bit)==0)return 0;
            return base+(prefix[j]&65535)+Long.bitCount(v&(bit-1));
        }
    }
    static final class Index {
        Page[] pages=new Page[1<<18];int used, size;
        Page recent;
        Page page(long p, boolean create){
            Page last=recent;
            if(last!=null&&last.page==p)return last;
            int slot=(int)(p^(p>>>18))&(pages.length-1);
            for(;;){
                Page found=pages[slot];
                if(found==null){
                    if(!create)return null;
                    if(++used>=pages.length*.7)throw new IllegalStateException("Too many address pages");
                    return recent=pages[slot]=new Page(p);
                }
                if(found.page==p)return recent=found;
                slot=(slot+1)&(pages.length-1);
            }
        }
        void add(long id){
            if((id&7)!=0||id==0)throw new IllegalStateException("Unaligned or null object ID "+hex(id));
            page(id>>>18,true).put(id);
        }
        void freeze(){
            size=1;
            for(Page p:pages) if(p!=null)size=Math.addExact(size,p.rank(size));
        }
        int get(long id){
            if(id==0)return 0;
            Page p=page(id>>>18,false);return p==null?0:p.find(id);
        }
    }
    // Row entries are packed consecutively. A negative final entry terminates each nonempty row.
    static final class Edges {
        static final int SHIFT=20, MASK=(1<<SHIFT)-1;
        final int[][] edges=new int[2048][];
        final int[] starts;
        int cursor=1;
        Edges(int n){starts=new int[n];edges[0]=new int[1<<SHIFT];}
        void push(int target){
            if(target==0)return;
            int k=cursor++;
            if((k&MASK)==0)edges[k>>>SHIFT]=new int[1<<SHIFT];
            edges[k>>>SHIFT][k&MASK]=target;
        }
        void closeRow(int idx,int first){
            if(cursor==first)return;
            starts[idx]=first;int k=cursor-1;
            edges[k>>>SHIFT][k&MASK]*=-1;
        }
        int get(int k){return edges[k>>>SHIFT][k&MASK];}
    }
    static final class Queue {
        static final int N=1<<18;
        ArrayDeque<int[]> blocks=new ArrayDeque<>();int[] head,tail;
        int read,write,count;
        void push(int key){
            if(tail==null||write>=N){
                tail=new int[N];blocks.addLast(tail);write=0;if(head==null)head=tail;
            }
            count++;tail[write++]=key;
        }
        int pop(){
            if(read==N){blocks.removeFirst();head=blocks.getFirst();read=0;}
            count--;return head[read++];
        }
    }
    record Field(String name,int off){}
    record Static(String name,long id){}
    static final class Type {
        final long id;
        String name;
        long parent, loader;
        int length;
        boolean ready,target;
        Field[] fields=new Field[0];
        Static[] statics=new Static[0];
        Type(long k,String s){id=k;name=s;}
    }
    static final class Types {
        Type[] table=new Type[1<<20];int n;
        static int hash(long x){return (int)(((x>>>3)*0x9e3779b97f4a7c15L)>>>44);}
        Type find(long id){
            int i=hash(id);Type t=table[i];
            while(t!=null&&t.id!=id){i=(i+1)&(table.length-1);t=table[i];}
            return t;
        }
        Type define(long id,String name){
            int i=hash(id);
            while(table[i]!=null){if(table[i].id==id)return table[i];i=(i+1)&(table.length-1);}
            if(++n>table.length*.7)throw new IllegalStateException("Too many classes");
            return table[i]=new Type(id,name);
        }
        void prepare(Type t){
            if(t.ready)return;
            if(t.parent!=0){
                Type sup=find(t.parent);
                if(sup!=null){
                    prepare(sup);
                    if(sup.fields.length>0){
                        int n=t.fields.length;t.fields=Arrays.copyOf(t.fields,n+sup.fields.length);
                        for(Field f:sup.fields)t.fields[n++]=new Field(f.name,t.length+f.off);
                    }
                    t.length+=sup.length;
                }
            }
            t.ready=true;
        }
    }
    final Path dump;
    final Pattern targets;
    final Pattern ignore;
    HashMap<Long,String> symbols=new HashMap<>();
    final Types types=new Types();
    Index idx=new Index();
    Edges graph;
    final Map<Long,String> roots=new LinkedHashMap<>();
    final Map<Long,String> threadNames=new HashMap<>();
    final Map<Integer,String> found=new LinkedHashMap<>();
    final Map<Integer,String> labels=new LinkedHashMap<>();
    final Map<Integer,Map<Integer,String>> wanted=new HashMap<>();
    final Map<Integer,String> sourceLabels=new HashMap<>();
    final Map<Integer,List<Integer>> chains=new LinkedHashMap<>();
    int pass,limit=Integer.getInteger("maxTargets",200);
    long total,arrays,instances,sections;
    Roots(Path file, String regex){
        dump=file;targets=Pattern.compile(regex);
        ignore=Pattern.compile(System.getProperty("skipField","(?!)"));
    }
    String str(long key){
        String name=symbols.get(key);return name!=null?name:"unknown_"+hex(key);
    }
    boolean excluded(String type,String field){
        if(type.equals("java.lang.ref.Reference")&&(field.equals("referent")||field.equals("discovered")))return true;
        return ignore.matcher(type+"."+field).find();
    }
    void klass(Reader in)throws IOException{
        long id=in.id();in.skip(4);
        long parent=in.id(),loader=in.id();in.skip(in.w*4+4);
        Type t=types.find(id);
        if(t==null)t=types.define(id,"class_"+hex(id));
        t.loader=loader;t.parent=parent;
        int pool=in.u2();for(int i=0;i<pool;i++){in.skip(2);in.skip(SIZES[in.u1()]);}
        int ns=in.u2();List<Static> statics=new ArrayList<>();
        for(int i=0;i<ns;i++){
            long symbol=in.id();int kind=in.u1();
            if(kind!=2){in.skip(SIZES[kind]);continue;}
            long dst=in.id();String field=str(symbol);
            if(dst!=0&&!excluded(t.name,field))statics.add(new Static(field,dst));
        }
        int nf=in.u2(),len=0;List<Field> fields=new ArrayList<>();
        for(int i=0;i<nf;i++){
            long symbol=in.id();int kind=in.u1();
            if(kind==2){
                String field=str(symbol);
                if(!excluded(t.name,field))fields.add(new Field(field,len));
            }
            len+=SIZES[kind];
        }
        t.length=len;t.fields=fields.toArray(new Field[0]);t.statics=statics.toArray(new Static[0]);
        t.target=targets.matcher(t.name).find();
        idx.add(id);
    }
    void skipKlass(Reader in)throws IOException{
        in.skip(in.w*7+8);
        int n=in.u2();for(int j=0;j<n;j++){in.skip(2);in.skip(SIZES[in.u1()]);}
        n=in.u2();for(int j=0;j<n;j++){in.skip(in.w);in.skip(SIZES[in.u1()]);}
        in.skip((long)in.u2()*(in.w+1));
    }
    void root(Reader in,int tag)throws IOException{
        long key=in.id();
        int a=0,b=0;
        switch(tag){
            case 1 -> in.skip(in.w);
            case 2,3,8 -> {a=in.i4();b=in.i4();}
            case 4,6 -> a=in.i4();
            case 5,7,255 -> {}
            default -> throw new IOException("Unknown root tag "+tag);
        }
        if(pass!=1||key==0)return;
        String reason=switch(tag){
            case 1 -> "JNI_GLOBAL";
            case 2 -> "JNI_LOCAL thread="+a+" frame="+b;
            case 3 -> "JAVA_FRAME thread="+a+" frame="+b;
            case 4 -> "NATIVE_STACK thread="+a;
            case 5 -> "STICKY_CLASS";
            case 6 -> "THREAD_BLOCK thread="+a;
            case 7 -> "MONITOR";
            case 8 -> "THREAD_OBJECT thread="+a;
            default -> "UNKNOWN_ROOT";
        };
        roots.putIfAbsent(key,reason);
    }
    int[] marked;
    boolean selected(int owner){
        return (marked[owner>>>5]&(1<<owner))!=0;
    }
    void instance(Reader in)throws IOException{
        long id=in.id();in.skip(4);long typeId=in.id();int size=in.i4();
        if(pass==1){
            instances++;
            if(size>0||types.find(typeId)!=null&&types.find(typeId).target)idx.add(id);
            in.skip(size);return;
        }
        int owner=idx.get(id);
        if(owner==0||(pass==3&&!selected(owner))){in.skip(size);return;}
        Type type=types.find(typeId);
        if(type==null||type.length!=size)throw new IOException("Bad instance layout at "+in.pos()+" class "+hex(typeId)+" "+(type==null?"missing":type.name+" "+type.length+" != "+size));
        if(pass==2){
            if(type.target&&found.size()<limit)found.put(owner,type.name+"@"+hex(id));
            int start=graph.cursor,prev=0;
            for(Field field:type.fields){
                in.skip(field.off-prev);prev=field.off+in.w;
                long dst=in.id();
                if(dst!=0)graph.push(idx.get(dst));
            }
            graph.closeRow(owner,start);in.skip(size-prev);
        }else{
            labels.put(owner,type.name+"@"+hex(id));int prev=0;
            Map<Integer,String> edges=wanted.get(owner);
            if(edges!=null)for(Field field:type.fields){
                in.skip(field.off-prev);prev=field.off+in.w;
                int dst=idx.get(in.id());
                if(edges.containsKey(dst))edges.put(dst,"."+field.name);
            }
            in.skip(size-prev);
        }
    }
    void array(Reader in)throws IOException{
        long id=in.id();in.skip(4);int n=in.i4();long typeId=in.id();
        if(n<0)throw new IOException("Invalid array size");
        if(pass==1){arrays++;if(n>0)idx.add(id);in.skip((long)n*in.w);return;}
        int owner=idx.get(id);
        if(owner==0||(pass==3&&!selected(owner))){in.skip((long)n*in.w);return;}
        if(pass==2){
            int start=graph.cursor;
            for(int i=0;i<n;i++){
                long dst=in.id();if(dst!=0)graph.push(idx.get(dst));
            }
            graph.closeRow(owner,start);
        }else{
            Type type=types.find(typeId);
            labels.put(owner,(type==null?"array":type.name)+"@"+hex(id));
            Map<Integer,String> edges=wanted.get(owner);
            if(edges==null){in.skip((long)n*in.w);return;}
            for(int i=0;i<n;i++){
                int dst=idx.get(in.id());
                if(edges.containsKey(dst))edges.put(dst,"["+i+"]");
            }
        }
    }
    void heap(Reader in,long end)throws IOException{
        while(in.pos()<end){
            int tag=in.u1();
            switch(tag){
                case 0x20 -> {if(pass==1)klass(in);else skipKlass(in);}
                case 0x21 -> instance(in);
                case 0x22 -> array(in);
                case 0x23 -> {in.skip(in.w+4);long count=in.u4();in.skip(count*SIZES[in.u1()]);}
                case 1,2,3,4,5,6,7,8,255 -> root(in,tag);
                default -> throw new IOException("Unknown heap subrecord "+tag+" at "+(in.pos()-1));
            }
        }
    }
    void scan(int mode)throws IOException{
        pass=mode;
        log("pass "+mode+" begin");
        try(Reader in=new Reader(dump)){
            long next=1L<<31;
            while(in.pos()<in.size){
                int tag=in.u1();in.skip(4);long n=in.u4();long end=in.pos()+n;
                if(tag==0x1c||tag==0xc)heap(in,end);
                else if(mode==1&&tag==1){
                    long id=in.id();symbols.put(id,in.text((int)n-in.w));
                }else if(mode==1&&tag==2){
                    in.skip(4);long id=in.id();in.skip(4);
                    types.define(id,str(in.id()).replace('/','.'));
                }else in.skip(n);
                if(in.pos()!=end)throw new IOException("Broken HPROF at "+in.pos()+" expected "+end);
                if(end>=next){log("pass "+mode+": "+(end>>20)+" MiB");next+=1L<<31;}
            }
        }
    }
    static void seed(int id,String reason,int[] parents,Queue q,Map<Integer,String> reasons){
        if(id!=0&&parents[id]==0){parents[id]=-1;q.push(id);reasons.put(id,reason);}
    }
    void buildClasses(){
        for(Type type:types.table)if(type!=null){
            int self=idx.get(type.id);if(self==0)continue;
            int start=graph.cursor;
            for(Static s:type.statics)graph.push(idx.get(s.id));
            graph.push(idx.get(type.parent));graph.push(idx.get(type.loader));
            graph.closeRow(self,start);
        }
    }
    void traverse(){
        int[] parents=new int[idx.size];
        Queue q=new Queue();
        for(var r:roots.entrySet())seed(idx.get(r.getKey()),r.getValue(),parents,q,sourceLabels);
        boolean onlyRoots=Boolean.getBoolean("realRoots");
        if(!onlyRoots)for(Type t:types.table)if(t!=null&&t.statics.length>0)
            seed(idx.get(t.id),"STATIC_FIELD_BASE (loaded class, synthetic root)",parents,q,sourceLabels);
        int steps=0;
        while(q.count>0){
            int n=q.count;
            for(int j=0;j<n;j++){
                int x=q.pop(),slot=graph.starts[x];
                if(slot==0)continue;
                int edge;
                do{
                    edge=graph.get(slot++);int y=Math.abs(edge);
                    if(parents[y]==0){parents[y]=x;q.push(y);}
                }while(edge>0);
            }
            steps++;
            boolean done=true;
            for(int x:found.keySet())if(parents[x]==0){done=false;break;}
            if(done)break;
        }
        log("BFS depth="+steps+" roots="+sourceLabels.size()+" targets="+found.size());
        marked=new int[(idx.size>>>5)+1];
        for(var target:found.entrySet()){
            int cur=target.getKey();
            if(parents[cur]==0){System.out.println("No strong path: "+target.getValue());continue;}
            ArrayList<Integer> rev=new ArrayList<>();
            while(cur!=-1){
                marked[cur>>>5]|=1<<cur;rev.add(cur);int p=parents[cur];
                if(p!=-1)wanted.computeIfAbsent(p,z->new HashMap<>()).put(cur,"<?>");
                cur=p;
            }
            Collections.reverse(rev);chains.put(target.getKey(),rev);
        }
        for(Type t:types.table)if(t!=null){
            int x=idx.get(t.id);if(x==0||!selected(x))continue;
            labels.put(x,"class "+t.name+"@"+hex(t.id));
            var m=wanted.get(x);if(m==null)continue;
            for(Static s:t.statics){int y=idx.get(s.id);if(m.containsKey(y))m.put(y,".static "+s.name);}
            int sup=idx.get(t.parent),loader=idx.get(t.loader);
            if(m.containsKey(sup))m.put(sup,".<super>");
            if(m.containsKey(loader))m.put(loader,".<classLoader>");
        }
    }
    void run()throws IOException{
        scan(1);symbols=null;idx.freeze();
        for(Type t:types.table)if(t!=null)types.prepare(t);
        log("index "+(idx.size-1)+" vertices, "+types.n+" classes, "+instances+" instances, "+arrays+" arrays, "+idx.used+" pages");
        graph=new Edges(idx.size);buildClasses();scan(2);
        log("graph "+(graph.cursor-1)+" references, "+found.size()+" target objects");
        if(found.size()>=limit)log("Target count capped at "+limit+" (-DmaxTargets=N)");
        if(found.isEmpty())return;
        traverse();graph=null;
        if(!chains.isEmpty())scan(3);
        for(var e:chains.entrySet()){
            List<Integer> path=e.getValue();int x=path.getFirst();
            System.out.println("\nTARGET "+found.get(e.getKey())+" ("+(path.size()-1)+" edges)");
            System.out.println("  ROOT "+sourceLabels.get(x)+" "+labels.get(x));
            for(int i=1;i<path.size();i++){
                int y=path.get(i);System.out.println("   "+wanted.get(x).get(y)+" -> "+labels.get(y));x=y;
            }
        }
        log("done");
    }
    public static void main(String[] args)throws Exception{
        if(args.length<1){System.out.println("Roots file.hprof [targetClassRegex]");return;}
        new Roots(Path.of(args[0]),args.length>1?args[1]:"(?:^|[.$])(ClientLevel|LocalPlayer|IrisRenderingPipeline)$").run();
    }
}

