package hmgapi.mods.projection.carplay;
/** Actual matched-map renderer: ordinary phone right/left must still select the factory exit. */
public final class MapExitAttributesTest {
 static final long X=127*360000L,Y=37*360000L;
 static int checks;
 static void ok(boolean b){checks++;if(!b)throw new AssertionError("check "+checks+" "+StockMapJunction.diagnostic());}
 static long[] road(int id,long ax,long ay,long bx,long by,int car,int conn){return new long[]{1,id,0,100,2,ax,ay,bx,by,ax,ay,bx,by,0,0,car,conn};}
 static String data(long[]... rows){StringBuilder b=new StringBuilder("1000,8,0,").append(rows.length).append(',').append(rows.length).append(",1,56,77");for(long[] r:rows)for(long v:r)b.append(',').append(v);return b.toString();}
 static float[] draw(String s,int type,int exit,int target,long now){return StockMapJunction.drawTarget(s,now,127,37-.0005,0,"NAVER",type,0,true,exit,56,400,target);}
 static float[] draw(long[] in,long[] main,long[] ramp,int type,int exit){return draw(data(in,main,ramp),type,exit,77,1100);}
 public static void main(String[] args){
  long[] in=road(1,X,Y-324,X,Y,1,0),main=road(2,X,Y,X,Y+324,1,0),right=road(3,X,Y,X+405,Y+324,1,1),left=road(4,X,Y,X-405,Y+324,1,1);
  float[] entry=draw(in,main,right,53,45);
  ok(entry!=null&&entry[0]==13&&entry[2]==45);
  ok(draw(in,main,right,52,-45)==null);
  float[] f=draw(in,main,right,2,45);ok(f!=null&&f[0]==17&&f[2]==90&&f[1]==0);
  f=draw(in,main,left,1,-45);ok(f!=null&&f[0]==18&&f[2]==270&&f[1]==0);
  right[16]=0;f=draw(in,main,right,2,45);ok(f!=null&&f[0]==13);right[16]=1;
  in[15]=0;f=draw(in,main,right,2,45);ok(f!=null&&f[0]==13);in[15]=1;
  in[16]=1;f=draw(in,main,right,2,45);ok(f!=null&&f[0]==13);in[16]=0;
  main[15]=0;f=draw(in,main,right,2,45);ok(f!=null&&f[0]==13);main[15]=1;
  main[16]=2;f=draw(in,main,right,2,45);ok(f!=null&&f[0]==13);main[16]=0;
  f=draw(in,main,right,3,0);ok(f!=null&&f[0]==13); // staying on mainline is not an exit
  ok(draw(data(in,main,right),2,45,78,1100)==null);
  ok(draw(data(in,main,right),2,45,77,4000)==null);
  long[] old=MapRoadAttributes.legacy(new long[]{7,0,0,0,1});ok(old!=null&&old[0]==4&&old.length==5);
  String legacy=data(in,main,right);String[] words=legacy.split(",");long[] raw=new long[words.length-1];for(int i=0;i<raw.length;i++)raw[i]=Long.parseLong(words[i+1]);raw=MapRoadAttributes.legacy(raw);
  StringBuilder b=new StringBuilder("1000");for(long v:raw)b.append(',').append(v);
  f=draw(b.toString(),2,45,77,1100);ok(f!=null&&f[0]==13); // old helper format still renders existing geometry
  System.out.println("Map exit attributes: "+checks+" checks passed; generic phone turn, both sides, mainline/entrance/non-highway/invalid/stale/target/legacy guards");
 }
}
