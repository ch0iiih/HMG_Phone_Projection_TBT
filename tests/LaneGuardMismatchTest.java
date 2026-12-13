package hmgapi.mods.projection;
import java.io.*;import java.nio.file.*;import java.lang.reflect.*;
/** Use the recipe's actual0x2a4 target to reproduce the older Java guard rejection. */
public final class LaneGuardMismatchTest {
 public static void main(String[] args)throws Exception{
  Path p=Files.createTempFile("lane-layout-",".mem");
  try(RandomAccessFile f=new RandomAccessFile(p.toFile(),"rw")){
   LaneDispatchPatchTest.image(f);
   Method method=LaneDispatchPatch.class.getDeclaredMethod("verifiedGuard",RandomAccessFile.class,long.class);method.setAccessible(true);
   long got=(Long)method.invoke(null,f,LaneDispatchPatchTest.BASE);
   long expected=args.length==0?LaneDispatchPatchTest.GUARD:Long.decode(args[0]);
   if(got!=expected)throw new AssertionError("expected "+expected+" got "+got);
   System.out.println("Current recipe guard accepted="+(got!=0));
  }finally{Files.delete(p);}
 }
}
