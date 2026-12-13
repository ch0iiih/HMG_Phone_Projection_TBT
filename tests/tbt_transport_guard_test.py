"""Exercise the shipped final transport hook; optional private log replay stays local."""
from pathlib import Path
import subprocess,tempfile,sys,ast,bisect,datetime
root=Path(__file__).resolve().parents[1]
sources={
'android/content/ContentResolver.java':'package android.content; public class ContentResolver {}',
'android/content/Context.java':'package android.content; public class Context {public ContentResolver getContentResolver(){return new ContentResolver();}}',
'android/os/SystemClock.java':'package android.os; public class SystemClock {public static long elapsedRealtime(){return 100;}}',
'android/provider/Settings.java':'''package android.provider; public class Settings {public static class Global {public static long lease;public static boolean fail;public static long getLong(android.content.ContentResolver r,String k,long d){if(fail)throw new SecurityException();return lease;}}}''',
'hmgapi/hook/LoadedApp.java':'package hmgapi.hook;public class LoadedApp {public String packageName;public android.content.Context context=new android.content.Context();}',
'hmgapi/hook/ModContext.java':'package hmgapi.hook;public class ModContext {public void log(String s){}public void error(String s,Throwable t){}}',
'hmgapi/hook/MethodHook.java':'''package hmgapi.hook;public abstract class MethodHook {protected void beforeHookedMethod(Param p){}protected void afterHookedMethod(Param p){}public static class Param {public Object[] args;public boolean skip;public Throwable error;public void setResult(Object v){skip=true;}public Throwable getThrowable(){return error;}}}''',
'hmgapi/mods/projection/AaInputTrace.java':'''package hmgapi.mods.projection;class AaInputTrace {static int outputs,blocked;static void output(android.content.Context c,Object[] a,Throwable t){outputs++;}static void record(android.content.Context c,String k,Object[] a){if(k.equals("stock_clear_suppressed"))blocked++;}}''',
'hmgapi/mods/projection/ProjectionBar.java':'''package hmgapi.mods.projection;class ProjectionBar {static int sends;static class Sender {}static int fromTbt(Object[] a){return 0;}static int tollFromTbt(Object[] a){return 0;}static boolean send(android.content.Context c,Sender s,int l,int t,long n){sends++;return true;}}''',
'hmgapi/mods/projection/TransportReplay.java':'''package hmgapi.mods.projection;
import hmgapi.hook.*;import android.provider.Settings;public class TransportReplay {
static int actual,checks;static void ok(boolean v){checks++;if(!v)throw new AssertionError("check "+checks);}
static TbtTransportHook hook(String pkg){LoadedApp a=new LoadedApp();a.packageName=pkg;return new TbtTransportHook(new ModContext(),a,new ProjectionBar.Sender());}
static boolean call(TbtTransportHook h,int type,long lease,boolean fail){Settings.Global.lease=lease;Settings.Global.fail=fail;MethodHook.Param p=new MethodHook.Param();p.args=new Object[]{type,0,0f,0f,0,0,0,0,-1};h.beforeHookedMethod(p);if(!p.skip)actual++;h.afterHookedMethod(p);return p.skip;}
public static void main(String[] args)throws Exception {
TbtTransportHook stock=hook("com.mnsoft.navi"),phone=hook("com.daudio.app.dipo"),aa=hook("com.google.android.projection.gearhead");long now=System.currentTimeMillis();
ok(call(stock,8,now+2000,false));ok(actual==0&&AaInputTrace.outputs==0&&AaInputTrace.blocked==1);
ok(!call(stock,70,now+2000,false)); // factory nonempty guidance stays intact
ok(!call(phone,8,now+2000,false)); // explicit phone end/arrival is never suppressed
ok(!call(aa,8,now+2000,false));
ok(!call(stock,8,0,false));ok(!call(stock,8,now-1,false));ok(!call(stock,8,now+60000,false));ok(!call(stock,8,now+2000,true));
ok(!call(stock,8,0,false)); // no sticky state after a skipped call
Object[] clear={8,0,0f,0f,0,0,0,0,-1};ok(TbtTransportHook.suppress(true,clear,12500,10000));ok(!TbtTransportHook.suppress(true,clear,12501,10000));ok(!TbtTransportHook.suppress(true,clear,10000,10000));ok(!TbtTransportHook.suppress(true,null,12000,10000));
if(args.length>0)for(String line:java.nio.file.Files.readAllLines(java.nio.file.Paths.get(args[0]))){int age=Integer.parseInt(line);int before=actual;ok(call(stock,8,System.currentTimeMillis()+2500-age,false));ok(actual==before);}
System.out.println("Final Binder hook: "+checks+" checks passed (suppression, truthful trace, stock guidance, phone arrival/end, expiry, corrupt/missing lease, permission failure)");
}}
'''
}
with tempfile.TemporaryDirectory(prefix='tbt-transport-') as tmp:
 p=Path(tmp)
 for name,code in sources.items():
  f=p/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(code)
 args=[]
 if len(sys.argv)>1:
  logs=Path(sys.argv[1]);cp=[];stock=[]
  for name,dest in [('carplay-tbt-output.log',cp),('carplay-tbt-output.log.1',cp),('stock-tbt-output.log',stock)]:
   for line in (logs/name).read_text().splitlines():
    f=line.split('\t')
    try:
     t=int(f[2]);value=ast.literal_eval(f[3]);day=datetime.datetime.fromtimestamp(t/1000,datetime.timezone(datetime.timedelta(hours=9))).strftime('%Y-%m-%d')
     if day=='2026-11-30':dest.append((t,value))
    except (ValueError,IndexError,SyntaxError):pass
  cp.sort();times=[v[0] for v in cp];ages=[]
  for t,value in stock:
   i=bisect.bisect_right(times,t)-1
   if i>=0 and 0<=t-times[i]<2500 and cp[i][1][0]!=8 and value[0]==8:ages.append(t-times[i])
  assert len(ages)==302,len(ages)
  fixture=p/'private-ages.txt';fixture.write_text('\n'.join(map(str,ages)));args=[str(fixture)]
  print('Private replay: 302 interleaved stock clear frames; assumes the existing phone turn lease is published successfully.',flush=True)
 subprocess.run(['javac','--release','8','-Xlint:-options','-d',str(p),*[str(p/n) for n in sources],str(root/'src/TbtTransportHook.java')],check=True)
 subprocess.run(['java','-cp',str(p),'hmgapi.mods.projection.TransportReplay',*args],check=True)
