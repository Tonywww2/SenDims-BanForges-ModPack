import java.util.concurrent.atomic.AtomicReferenceArray;

/** Only the static field, class initializer and sdbf$ method are copied into the record. */
final class TemplatePool {
    private static final AtomicReferenceArray<Pos> sdbf$positions=new AtomicReferenceArray<>(64*64*64);

    private static Pos sdbf$canonicalPosition(Pos pos) {
        // Never capture MutableBlockPos or a mod-provided subclass with additional state.
        if(pos==null || pos.getClass()!=Pos.class) return pos;
        int x=pos.m_123341_(), y=pos.m_123342_(), z=pos.m_123343_();
        if (((x|y|z) & ~63)!=0) return pos;
        int key=(x<<12)|(y<<6)|z;
        Pos canonical=sdbf$positions.get(key);
        if (canonical!=null) return canonical;
        // Keep an independent immutable value, never an object supplied by a caller.
        Pos created=new Pos(x,y,z);
        Pos winner=sdbf$positions.compareAndExchange(key,null,created);
        return winner==null?created:winner;
    }

    // Test boundary only. The patch remaps this type to net.minecraft.core.BlockPos.
    public static class Pos {
        int x,y,z;
        public Pos(int a,int b,int c) { x=a;y=b;z=c; }
        public int m_123341_() { return x; }
        public int m_123342_() { return y; }
        public int m_123343_() { return z; }
        @Override public boolean equals(Object o) {return o instanceof Pos p && x==p.x && y==p.y && z==p.z;}
        @Override public int hashCode() {return (x*31+y)*31+z;}
    }
    public static class Mutable extends Pos { public Mutable(int x,int y,int z){super(x,y,z);} }
    public static class State {}
    public static class Nbt {}
}