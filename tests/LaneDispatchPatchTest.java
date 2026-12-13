package hmgapi.mods.projection;
import java.io.*;import java.nio.file.*;import hmgapi.engine.MemRecipe;
/** Exercise the actual memory writes against a verified synthetic ARM image. */
public final class LaneDispatchPatchTest {
 static final long BASE=0x1000,ADDRESS=BASE+0x31c80,GUARD=0x60000;
 static int checks;static void ok(boolean b){checks++;if(!b)throw new AssertionError("check "+checks);}
 static void word(RandomAccessFile f,long at,long value)throws Exception{f.seek(at);f.writeInt(Integer.reverseBytes((int)value));}
 static int read(RandomAccessFile f,long at)throws Exception{f.seek(at);return Integer.reverseBytes(f.readInt());}
 static void branch(RandomAccessFile f,long from,long to)throws Exception{f.seek(from);f.write(MemRecipe.branchW(from,to));}
 static void image(RandomAccessFile f)throws Exception{
  f.setLength(0);f.setLength(GUARD+4096);word(f,GUARD,0x4c414e45);
  branch(f,BASE+0x236bc,GUARD+4);branch(f,BASE+0x22cd0,GUARD+LaneGuardLayout.GROUP_OFFSET);
  word(f,GUARD+0x7c,BASE+0x14525-(GUARD+0x7c));word(f,GUARD+0x80,BASE+0x19d81-(GUARD+0x80));
  word(f,GUARD+0x84,BASE+0x236c1-(GUARD+0x84));word(f,GUARD+0x8c,BASE+0x23639-(GUARD+0x8c));
  word(f,ADDRESS-48,0x5201);word(f,ADDRESS-24,0x5202);word(f,ADDRESS,0x5202);word(f,ADDRESS+24,0x5701);word(f,ADDRESS+12,BASE+0x23639);
 }
 public static void main(String[] args)throws Exception{
  Path p=Files.createTempFile("lane-dispatch-",".mem");
  try(RandomAccessFile f=new RandomAccessFile(p.toFile(),"rw")){
   image(f);ok(LaneDispatchPatch.install(f,BASE,ADDRESS,GUARD,0)==null);
   ok(read(f,ADDRESS)==0x5204&&read(f,ADDRESS+12)==GUARD+0x91&&read(f,GUARD+0x88)==0);
   image(f);ok(LaneDispatchPatch.install(f,BASE,ADDRESS,GUARD,0x75374)==null);ok(read(f,GUARD+0x88)==0x75374);
   image(f);word(f,GUARD,0);ok(LaneDispatchPatch.install(f,BASE,ADDRESS,GUARD,0)!=null);ok(read(f,ADDRESS)==0x5202);
   image(f);word(f,ADDRESS+12,0x1234);ok(LaneDispatchPatch.install(f,BASE,ADDRESS,GUARD,0)!=null);ok(read(f,ADDRESS)==0x5202);
   image(f);word(f,ADDRESS-24,0x9999);ok(LaneDispatchPatch.install(f,BASE,ADDRESS,GUARD,0)!=null);ok(read(f,ADDRESS)==0x5202);
   image(f);word(f,GUARD+0x8c,0);ok(LaneDispatchPatch.install(f,BASE,ADDRESS,GUARD,0)!=null);ok(read(f,ADDRESS)==0x5202);
  }finally{Files.delete(p);}
  ok(LaneDispatchPatch.loggerInMapping(0x70000,0x80000,0,"r-xp")==0x75374);
  ok(LaneDispatchPatch.loggerInMapping(0x75000,0x76000,0x5000,"r-xp")==0x75374);
  ok(LaneDispatchPatch.loggerInMapping(0x75000,0x76000,0x5000,"rwxp")==0x75374);
  ok(LaneDispatchPatch.loggerInMapping(0x75000,0x76000,0x5000,"rw-p")==0);
  ok(LaneDispatchPatch.loggerInMapping(0x75000,0x75378,0x5000,"r-xp")==0);
  ok(LaneDispatchPatch.loggerInMapping(0x76000,0x77000,0x6000,"r-xp")==0);
  System.out.println("Lane dispatch: "+checks+" checks passed; logger optional, real verified writes, bad-guard/callback/record refusal, split executable mapping");
 }
}
