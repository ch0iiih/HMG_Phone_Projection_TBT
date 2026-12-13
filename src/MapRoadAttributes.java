package hmgapi.mods.projection.carplay;
import java.util.List;
/** Uses matched future-link attributes, never road shape alone, to select an exit diagram. */
public final class MapRoadAttributes {
 private MapRoadAttributes() {}
 public static long[] legacy(long[] a) {
  if(a==null||a.length<5||(a[0]!=7&&a[0]!=8))return a;
  int header=a[0]==7?5:7;
  if(a[2]<0||a[2]>9||a.length!=header+17*a[2])return null;
  long[] b=new long[header+15*(int)a[2]];System.arraycopy(a,0,b,0,header);b[0]=a[0]==7?4:5;
  for(int i=0;i<a[2];i++)System.arraycopy(a,header+17*i,b,header+15*i,15);
  return b;
 }
 private static boolean flags(long[] r){return r!=null&&r.length>=17&&r[15]>=0&&r[15]<=1&&r[16]>=0&&r[16]<=1;}
 static float[] exit(List<long[]> roads,long[] incoming,long[] selected,long x,long y,
         double approach,double selectedAngle,float meters,int threshold) {
  if(!flags(incoming)||!flags(selected)||incoming[15]!=1||incoming[16]!=0||selected[16]!=1)return null;
  double turn=StockMapJunction.angle(selectedAngle);
  if(Math.abs(turn)<12||Math.abs(turn)>100)return null;
  int main=0;
  for(long[] r:roads){
   if(r==incoming||r==selected)continue;
   if(!flags(r))return null;
   if(r[15]!=1||r[16]!=0)continue;
   int near=StockMapJunction.same(r[5],r[6],x,y)?7:StockMapJunction.same(r[11],r[12],x,y)?9:-1;
   if(near<0||StockMapJunction.same(r[near],r[near+1],x,y))continue;
   double angle=StockMapJunction.angle(StockMapJunction.bearing(r[near]-x,r[near+1]-y,y/360000.0)-approach);
   if(Math.abs(angle)<=22)main++;
  }
  if(main!=1)return null;
  return RampEnlargement.draw(turn<0?22:23,0,false,0,meters,threshold);
 }
}
