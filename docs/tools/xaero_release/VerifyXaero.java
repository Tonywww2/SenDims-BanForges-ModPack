import java.lang.reflect.InvocationTargetException;
import java.util.Arrays;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/** Execute the injected method edges with Xaero's own prepare body and a tiny write fixture. */
public final class VerifyXaero extends ClassLoader implements Opcodes {
    static final String WRITER=PatchXaero.WRITER, CALC=PatchXaero.CALC, LEVEL=PatchXaero.LEVEL;
    static final String PROC="xaero/common/minimap/MinimapProcessor";
    static final RuntimeException INTERRUPT=new IllegalStateException("interrupted write");
    static Object read(Object o,String name)throws Exception {
        var f=o.getClass().getDeclaredField(name);f.setAccessible(true);return f.get(o);
    }
    public static void observe(Object calculator,Object level,boolean blend,int action)throws Exception {
        PatchXaero.require(read(calculator,"original")==level,"wrong level during write");
        for(String field:Arrays.asList("startI","startJ","endI","endJ")){
            int expected=blend?(field.startsWith("start")?-1:1):0;
            PatchXaero.require((int)read(calculator,field)==expected,"blend bounds "+field);
        }
        if(action<0)throw INTERRUPT;
    }
    Class<?> load(ClassNode n){
        byte[] b=PatchXaero.bytes(n);
        return defineClass(n.name.replace('/','.'),b,0,b.length);
    }
    static ClassNode plain(String name){
        var n=new ClassNode();
        n.visit(V17,ACC_PUBLIC|ACC_SUPER,name,null,"java/lang/Object",null);
        var m=n.visitMethod(ACC_PUBLIC,"<init>","()V",null,null);
        m.visitCode();m.visitVarInsn(ALOAD,0);
        m.visitMethodInsn(INVOKESPECIAL,"java/lang/Object","<init>","()V",false);
        m.visitInsn(RETURN);m.visitMaxs(1,1);m.visitEnd();return n;
    }
    static void check(byte[] calculator)throws Exception{
        var loader=new VerifyXaero();
        var level=loader.load(plain(LEVEL));var processor=loader.load(plain(PROC));
        var calc=PatchXaero.node(calculator);calc.interfaces.clear();
        calc.methods.removeIf(m->!m.name.equals("prepare")&&!m.name.equals("<init>"));
        var calcClass=loader.load(calc);var c=calcClass.getConstructor().newInstance();
        var w=plain(WRITER);
        w.visitField(ACC_PUBLIC,"biomeBlendCalculator","L"+CALC+";",null,null);
        w.visitField(ACC_PUBLIC,"loadingBiomeBlending","Z",null,null);
        var m=new MethodNode(ACC_PUBLIC,"writeChunk",PatchXaero.WRITE,null,null);
        m.visitCode();
        // A resumed tile has no interior call to prepare. A full scan updates
        // the blend option and runs the real prepare again before tinting.
        var observe=new Label();m.visitVarInsn(ILOAD,9);m.visitJumpInsn(IFLE,observe);
        m.visitVarInsn(ALOAD,0);m.visitVarInsn(ILOAD,10);m.visitFieldInsn(PUTFIELD,WRITER,"loadingBiomeBlending","Z");
        m.instructions.add(PatchXaero.prepare(true));
        m.visitLabel(observe);m.visitFrame(F_SAME,0,null,0,null);
        m.visitVarInsn(ALOAD,0);m.visitFieldInsn(GETFIELD,WRITER,"biomeBlendCalculator","L"+CALC+";");
        m.visitVarInsn(ALOAD,8);m.visitVarInsn(ALOAD,0);m.visitFieldInsn(GETFIELD,WRITER,"loadingBiomeBlending","Z");
        m.visitVarInsn(ILOAD,9);m.visitMethodInsn(INVOKESTATIC,"VerifyXaero","observe","(Ljava/lang/Object;Ljava/lang/Object;ZI)V",false);
        m.visitVarInsn(ILOAD,10);m.visitInsn(IRETURN);m.visitMaxs(4,11);m.visitEnd();
        PatchXaero.scope(m);w.methods.add(m);
        var writer=loader.load(w);var instance=writer.getConstructor().newInstance();
        writer.getField("biomeBlendCalculator").set(instance,c);
        var method=writer.getMethod("writeChunk",processor,double.class,double.class,double.class,level,int.class,boolean.class);
        for(boolean blending:new boolean[]{false,true}){
            for(int action:new int[]{1,0,0,-1,0}){
                var current=level.getConstructor().newInstance();
                boolean result=action==1?blending:!blending;
                try{
                    Object got=method.invoke(instance,null,1.,2.,3.,current,action,result);
                    PatchXaero.require(action>=0&&got.equals(result),"incorrect write return");
                } catch(InvocationTargetException e){
                    if(action>=0||e.getCause()!=INTERRUPT)throw e;
                }
                PatchXaero.require(read(c,"original")==null,"stale world");
                PatchXaero.require((boolean)read(instance,"loadingBiomeBlending")==blending,"option changed");
            }
        }
        System.out.println("PASS Xaero full/resumed/failed writes, world swaps and both blend modes.");
    }
}
