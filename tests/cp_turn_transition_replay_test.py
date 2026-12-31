"""Replay real Update.read and CpTurns.turn against a collecting cluster, including rest->22km toll."""
from pathlib import Path
import subprocess,tempfile,sys
r=Path(__file__).resolve().parents[1]
src={
'android/os/SystemClock.java':'package android.os;public class SystemClock {public static long now=1000;public static long elapsedRealtime(){return now;}}',
'android/os/Handler.java':'package android.os;public class Handler {public boolean postDelayed(Runnable r,long d){return true;}public void removeCallbacks(Runnable r){}}',
'android/content/ContentResolver.java':'package android.content;public class ContentResolver {}',
'android/content/Context.java':'package android.content;public class Context {public ContentResolver getContentResolver(){return new ContentResolver();}public java.io.File getFilesDir(){return new java.io.File(System.getProperty("java.io.tmpdir"));}}',
'android/provider/Settings.java':'package android.provider;public class Settings {public static class Global {public static boolean putLong(android.content.ContentResolver r,String k,long v){return true;}public static boolean putString(android.content.ContentResolver r,String k,String v){return true;}public static String getString(android.content.ContentResolver r,String k){return null;}public static long getLong(android.content.ContentResolver r,String k,long d){return d;}}}',
'hmgapi/hook/ModContext.java':'package hmgapi.hook;public class ModContext {public boolean settingBoolean(String k,boolean d){return d;}public String settingString(String k,String d){return d;}}',
'hmgapi/hook/Car.java':'package hmgapi.hook;public class Car {public static int distanceUnit(android.content.Context c){return -1;}}',
'hmgapi/hook/Cluster.java':'''package hmgapi.hook;import java.util.*;public class Cluster {
 public static class Turn {public int type,direction,traffic,no,unit;public String name,exitNumber;public float distance;}
 public List<float[]> frames=new ArrayList<>();public void tbtInfo(int a,int b,float c,float d,int e,int f,int g,int h,int i){frames.add(new float[]{a,b,c,d,g,h,i});}
 public void tbtSubInfo(float a,int b,int c,int d,int e,int f,int g,float h,int i,int j){}public void tbtSubInfo2C(int a,int b,int c,int d,int e,int f,int g,int h,int i){}
 public void turnListNew(byte[] a){}public void turnList(Turn[] a){}public void laneInfo(byte[] a){}public void destinationName(int a,String s){}public void crossroadName(String s){}
}''',
'hmgapi/mods/projection/carplay/Dipo.java':'''package hmgapi.mods.projection.carplay;public class Dipo {public static android.os.Handler turnsHandler=new android.os.Handler();public static hmgapi.hook.ModContext mod=new hmgapi.hook.ModContext();public static void log(String s){}public static void error(String s,Throwable e){}public static void resumeRouteGuidance(){}}''',
'hmgapi/mods/projection/StockNavigationApi.java':'''package hmgapi.mods.projection;public class StockNavigationApi {public static class Position {public double longitude,latitude,heading;}public static Position currentPosition(android.content.Context c){return null;}}''',
'com/tcc/iap2/Iap2NotiMsg.java':'''package com.tcc.iap2;public class Iap2NotiMsg {
 Iap2ObjGroup group;public Iap2NotiMsg(Iap2ObjItem... a){group=new Iap2ObjGroup(a);}public Iap2ObjGroup getItemGroup(){return group;}
 public class Iap2ObjGroup {Iap2ObjItem[] a;public Iap2ObjGroup(Iap2ObjItem... v){a=v;}public int getItemCnt(){return a.length;}public Iap2ObjItem getObjItem(int n){return a[n];}}
 public class Iap2ObjItem {int id,type;int[] values;String[] text;public Iap2ObjItem(int i,int t,int...v){id=i;type=t;values=v;}public Iap2ObjItem(int i,String s){id=i;type=10;text=new String[]{s};}public int getItemId(){return id;}public int getItemParamType(){return type;}public int getItemObjCount(){return text!=null?text.length:values.length;}public int[] getItemIntArray(){return values;}public String[] getItemStringArray(){return text;}public long[] getItemLongArray(){return new long[0];}public Iap2ObjGroup[] getItemGroupArray(){return new Iap2ObjGroup[0];}}
}''',
'hmgapi/mods/projection/carplay/TransitionReplay.java':'''package hmgapi.mods.projection.carplay;
import android.content.Context;import hmgapi.hook.Cluster;import com.tcc.iap2.Iap2NotiMsg;import com.tcc.iap2.Iap2NotiMsg.Iap2ObjItem;import java.util.*;
public class TransitionReplay {
static final Iap2NotiMsg OWNER=new Iap2NotiMsg();
static int checks;static void ok(boolean v){checks++;if(!v)throw new AssertionError("check "+checks);}
static Iap2ObjItem list(int n){return OWNER.new Iap2ObjItem(13,5,n);}static Iap2ObjItem number(int n){return OWNER.new Iap2ObjItem(10,6,n);}static Iap2ObjItem unit(int n){return OWNER.new Iap2ObjItem(12,8,n);}static Iap2ObjItem text(String s){return OWNER.new Iap2ObjItem(11,s);}
static CpTurns.Update old(int index){CpTurns.Update u=new CpTurns.Update(5,null);u.state=1;u.list=new int[]{index};u.nextStr="9";u.nextUnits=2;u.distNext=9;u.hasNextDistance=true;return u;}
static CpTurns.Maneuver maneuver(int index,String road,int distance,boolean has){CpTurns.Maneuver x=new CpTurns.Maneuver(index,5,null);x.type=3;x.junction=0;x.afterRoad=road;x.description=road;x.distance=distance;x.hasDistance=has;return x;}
static float[] last(Cluster c){return c.frames.get(c.frames.size()-1);}
public static void main(String[] args){
 Cluster c=new Cluster();CpTurns t=new CpTurns(new Context(),c,null);t.source="네이버지도";
 LinkedHashMap<Integer,CpTurns.Maneuver> m=new LinkedHashMap<>();m.put(48,maneuver(48,"휴게소",9,true));m.put(51,maneuver(51,"요금소",22000,true));t.maneuvers.put(5,m);
 CpTurns.Update u=old(48);t.updates.put(5,u);t.turn(5,u);ok(last(c)[0]==183);
 // Captured 09:28:25: primary index48->51 arrives before distance9m->22km.
 u.read(5,new Iap2NotiMsg(list(51)));t.turn(5,u);
 ok(last(c)[0]==178&&last(c)[3]==22000&&last(c)[5]==0&&last(c)[6]==-1);ok(u.nextStr.isEmpty()&&!u.hasNextDistance);
 u.read(5,new Iap2NotiMsg(text("22"),number(22000),unit(0)));t.turn(5,u);ok(last(c)[3]==22&&last(c)[4]==1&&last(c)[5]==0);
 // The same turn is still allowed to count down all the way to0m.
 u.read(5,new Iap2NotiMsg(text("20"),number(20),unit(2)));t.turn(5,u);ok(last(c)[5]>0);
 u.read(5,new Iap2NotiMsg(text("0"),number(0)));t.turn(5,u);ok(last(c)[3]==0&&last(c)[5]>0);
 // No own distance: keep the last valid presentation until current distance arrives.
 m.put(52,maneuver(52,"요금소",0,false));int before=c.frames.size();u.read(5,new Iap2NotiMsg(list(52)));t.turn(5,u);ok(c.frames.size()==before);
 u.read(5,new Iap2NotiMsg(number(22000),unit(0),text("22")));t.turn(5,u);ok(last(c)[3]==22&&last(c)[5]==0);
 // Same-index updates to names/count do not invalidate valid countdowns.
 u.read(5,new Iap2NotiMsg(OWNER.new Iap2ObjItem(14,5,80)));ok(u.nextStr.equals("22")&&u.hasNextDistance);
 // Numeric-only distance must not leave an old formatted9m/0m string in place.
 u.nextStr="0";u.read(5,new Iap2NotiMsg(number(1500),unit(2)));ok(u.nextStr.isEmpty()&&u.distNext==1500);t.turn(5,u);ok(last(c)[3]==1500&&last(c)[5]==0);
 // Atomic list+distance works regardless of field ordering; count/units alone do not count as distance.
 for(boolean reverse:new boolean[]{false,true}){CpTurns.Update v=old(48);v.read(5,reverse?new Iap2NotiMsg(number(22000),text("22"),unit(0),list(51)):new Iap2NotiMsg(list(51),unit(0),text("22"),number(22000)));ok(v.nextStr.equals("22")&&v.distNext==22000&&v.hasNextDistance);}
 CpTurns.Update v=old(48);v.read(5,new Iap2NotiMsg(list(51),unit(0)));ok(v.nextStr.isEmpty()&&!v.hasNextDistance);
 // Distance-before-list still cannot leave the old formatted distance attached.
 CpTurns.Update early=old(48);early.read(5,new Iap2NotiMsg(text("22"),number(22000),unit(0)));early.read(5,new Iap2NotiMsg(list(51)));ok(early.nextStr.isEmpty()&&!early.hasNextDistance);
 // No leakage across components, and clearing/reusing an index cannot reuse its old distance.
 CpTurns.Update other=old(48);v.read(5,new Iap2NotiMsg(list(52)));ok(other.nextStr.equals("9"));v.read(5,new Iap2NotiMsg(OWNER.new Iap2ObjItem(13,5)));ok(!v.hasNextDistance&&v.nextStr.isEmpty());
 // Same-maneuver text/distance deltas preserve exit and roads; a semantic type change invalidates stale geometry.
 CpTurns.Maneuver delta=maneuver(77,"rotary",100,true);delta.type=0;delta.junction=1;delta.hasExit=true;delta.exit=0;delta.angles=new int[]{0,90,-90};
 delta.read(77,5,new Iap2NotiMsg(OWNER.new Iap2ObjItem(4,"new road")));
 ok(delta.hasExit&&delta.exit==0&&delta.angles.length==3);
 delta.read(77,5,new Iap2NotiMsg(OWNER.new Iap2ObjItem(5,6,80)));
 ok(delta.hasExit&&delta.exit==0&&delta.distance==80);
 delta.read(77,5,new Iap2NotiMsg(OWNER.new Iap2ObjItem(3,8,1)));
 ok(!delta.hasExit&&delta.angles==null);
 delta.read(77,5,new Iap2NotiMsg(OWNER.new Iap2ObjItem(11,1,-90)));
 ok(delta.hasExit&&delta.exit==-90);
 // Both fields repeat the previous value in a full snapshot at a turn boundary.
 CpTurns.Update snap=old(6);snap.distNext=2;snap.nextStr="2";
 CpTurns.Maneuver ring=maneuver(9,"IC",612,true);ring.type=30;ring.junction=1;ring.hasExit=true;ring.exit=-120;
 m.put(9,ring);snap.read(5,new Iap2NotiMsg(list(9),number(2),text("2"),unit(2)));t.turn(5,snap);
 ok(last(c)[0]==103 && last(c)[3]==612);t.turn(5,snap);ok(last(c)[3]==612);
 snap.read(5,new Iap2NotiMsg(number(592),text("592")));t.turn(5,snap);ok(last(c)[3]==592);
 snap.read(5,new Iap2NotiMsg(number(320),text("320")));t.turn(5,snap);
 ok(last(c)[0]==32 && last(c)[1]==1024 && last(c)[2]==247.5f);
 CpTurns.Update stale=old(48);stale.read(5,new Iap2NotiMsg(number(9),text("9"),list(51),unit(2)));t.turn(5,stale);
 ok(last(c)[0]==178&&last(c)[3]==22000&&last(c)[5]==0);
 CpTurns.Maneuver over=maneuver(56,"왼쪽 고가차도로 진입",238,true);over.type=49;m.put(56,over);
 stale.read(5,new Iap2NotiMsg(list(56),number(238),text("238"),unit(2)));t.turn(5,stale);
 ok(last(c)[0]==44&&last(c)[2]==270&&CpTurns.aheadIcon(over)==88);
 delta.clear();ok(!delta.hasExit&&delta.angles==null);
 System.out.println("Real CarPlay transition output: "+checks+" checks passed; rest9m->toll22km has no false enlargement, late/atomic distance, field order, numeric-only and legitimate0m");
}}
'''
}
with tempfile.TemporaryDirectory(prefix='tbt-transition-') as tmp:
 p=Path(tmp)
 for name,code in src.items():
  f=p/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(code)
 cp=':'.join([sys.argv[1] if len(sys.argv)>1 else str(r/'build-119/classes'),*[str(r/x) for x in ['android.jar','runtime','stubs']]])
 subprocess.run(['javac','--release','8','-Xlint:-options','-cp',cp,'-d',str(p),*[str(p/n) for n in src if not n.endswith('TransitionReplay.java')]],check=True)
 subprocess.run(['javac','--release','8','-Xlint:-options','-cp',str(p)+':'+cp,'-d',str(p),str(p/'hmgapi/mods/projection/carplay/TransitionReplay.java')],check=True)
 subprocess.run(['java','-Djava.io.tmpdir='+str(p),'-cp',str(p)+':'+cp,'hmgapi.mods.projection.carplay.TransitionReplay'],check=True)
