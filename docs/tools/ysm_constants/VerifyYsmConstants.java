import com.elfmcys.yesstevemodel.*;
import java.lang.reflect.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicReferenceArray;

public final class VerifyYsmConstants {
    static final Class<?> K=o0oO0ooOo0o0OOO0oo0Ooooo.class;
    static final String GET="Oo0Oo0o00O00Oo0OOoOOoooo";
    static final Field[] components=Arrays.stream(K.getDeclaredFields()).filter(f->!Modifier.isStatic(f.getModifiers())).toArray(Field[]::new);
    static class Sub extends oOoOoOOooOOO0OO0oooO00oO {
        Sub(){super(1f);}
        @Override public float Oo0Oo0o00O00Oo0OOoOOoooo(){throw new AssertionError("subclass evaluated");}
    }
    static class Dynamic implements O0o0OOO00000oO00O00oOOo0 {
        int calls;
        public Object evalUnsafe(O0Oooo00oOo00O00OoOOOooO<?> context) {throw new AssertionError("wrong eval");}
        @Override public float Oo0Oo0o00O00Oo0OOoOOoooo(O0Oooo00oOo00O00OoOOOooO<?> context){return ++calls;}
    }
    static void test(boolean c){if(!c)throw new AssertionError();}
    static oOoOoOOooOOO0OO0oooO00oO num(float v){return new oOoOoOOooOOO0OO0oooO00oO(v);}
    static o0oO0ooOo0o0OOO0oo0Ooooo vec(float a,float b,float c){return new o0oO0ooOo0o0OOO0oo0Ooooo(num(a),num(b),num(c));}
    static void equal(float x,float y){test(Float.floatToRawIntBits(x)==Float.floatToRawIntBits(y));}
    static void random(long seed,int n) {
        Random r=new Random(seed);
        for(int i=0;i<n;i++) {
            float a=Float.intBitsToFloat(r.nextInt()), b=Float.intBitsToFloat(r.nextInt()), c=Float.intBitsToFloat(r.nextInt());
            var v=vec(a,b,c).Oo0Oo0o00O00Oo0OOoOOoooo(null);
            equal(v.x,Float.isNaN(a)?0:a);equal(v.y,Float.isNaN(b)?0:b);equal(v.z,Float.isNaN(c)?0:c);
        }
    }
    public static void main(String[] a)throws Exception{
        test(components.length==3);for(var f:components)f.setAccessible(true);
        var x=vec(1.5f,1.5f,1.5f);
        for(var f:components)test(f.get(x)==components[0].get(x));
        var y=vec(1.5f,1.5f,1.5f);test(components[0].get(x)==components[0].get(y));
        var z=vec(0f,-0f,Float.MIN_VALUE).Oo0Oo0o00O00Oo0OOoOOoooo(null);
        equal(z.x,0); equal(z.y,-0f);equal(z.z,Float.MIN_VALUE);
        for(var value:new O0o0OOO00000oO00O00oOOo0[]{null,new Sub(),num(Float.NEGATIVE_INFINITY),num(Float.POSITIVE_INFINITY)}){
            var v=new o0oO0ooOo0o0OOO0oo0Ooooo(value,value,value);
            var secondValue=value==null||value instanceof Sub?value:num(((oOoOoOOooOOO0OO0oooO00oO)value).Oo0Oo0o00O00Oo0OOoOOoooo());
            var w=new o0oO0ooOo0o0OOO0oo0Ooooo(secondValue,secondValue,secondValue);
            for(var f:components){test(f.get(v)==value);test(f.get(w)==secondValue);}
        }
        var dyn=new Dynamic();
        var mixed=new o0oO0ooOo0o0OOO0oo0Ooooo(num(-2),dyn,num(4f));
        test(dyn.calls==0);equal(mixed.Oo0Oo0o00O00Oo0OOoOOoooo(null).y,1);equal(mixed.Oo0Oo0o00O00Oo0OOoOOoooo(null).y,2);
        var pool=Executors.newFixedThreadPool(4);
        try{
            var jobs=new ArrayList<Future<?>>();
            for(int k=0;k<4;k++){int seed=k;jobs.add(pool.submit(()->random(seed,100000)));}
            for(var job:jobs)job.get();
        }finally{pool.shutdown();}
        var slots=K.getDeclaredField("sdbf$pool"); slots.setAccessible(true);
        var array=(AtomicReferenceArray<?>)slots.get(null);test(array.length()==32768);
        for(int i=0;i<array.length();i++)if(array.get(i)!=null){
            var v=array.get(i);test(v.getClass()==oOoOoOOooOOO0OO0oooO00oO.class);
            test(Float.isFinite(((oOoOoOOooOOO0OO0oooO00oO)v).Oo0Oo0o00O00Oo0OOoOOoooo()));
        }
        System.out.println("Verified 400000 vectors / 1200000 float values over 4 threads, interning, null, dynamic, subclass, signed zero, infinity, 32768 slots.");
    }
}
