import jdk.jfr.consumer.*;
import java.nio.file.*;
import java.io.*;
public class ReadSamples {
 public static void main(String[] args) throws Exception {
  try(var r=new RecordingFile(Path.of(args[0]));var w=new PrintWriter(Files.newBufferedWriter(Path.of(args[1])))) {
    while(r.hasMoreEvents()){
      RecordedEvent e=r.readEvent();
      if(!e.getEventType().getName().equals("jdk.ObjectAllocationSample"))continue;
      var t=e.getThread();
      var trace=e.getStackTrace();
      String caller="-", recognizer="-";
      if(trace!=null)for(var f:trace.getFrames()){
        var m=f.getMethod(); if(m==null)continue;
        String c=m.getType().getName();
        if(c.startsWith("java.") || c.startsWith("jdk.") || c.startsWith("sun.") || c.startsWith("com.sun.") || c.startsWith("["))continue;
        if(caller.equals("-"))caller=c+"."+m.getName();
        if(c.startsWith("dev.streamsreflowing.")||c.startsWith("streamsreflowing.")){recognizer="Streams";break;}
        if(c.contains("ultraterraforged")){recognizer="UTF";break;}
        if(c.startsWith("mezz.jei.")){recognizer="JEI";break;}
        if(c.contains("latvian.mods.")){recognizer="KubeJS/Rhino";break;}
        if(c.startsWith("se.mickelus.tetra.")){recognizer="Tetra";break;}
        if(c.contains("tonywww.")){recognizer="SenDims";break;}
        if(c.startsWith("net.minecraft.world.level.levelgen."))recognizer="levelgen";
      }
      w.println(e.getStartTime().toEpochMilli()+"\t"+e.getLong("weight")+"\t"+(t==null?"?":t.getJavaName())+"\t"+e.getClass("objectClass").getName()+"\t"+caller+"\t"+recognizer);
    }
  }
 }
}
