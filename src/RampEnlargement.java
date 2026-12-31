package hmgapi.mods.projection.carplay;
/** Factory SetCaseExpExit: right17/selector90, left18/selector270; no invented road arms. */
final class RampEnlargement {
 static boolean entryFork(int type,int exit,int roads,double selected){
  double angle=StockMapJunction.angle(selected);
  int side=type==52?-1:type==53?1:Integer.signum(exit);
  if(side==0||side*angle<12||side*angle>67.5||Integer.bitCount(roads)!=2)return false;
  int other=roads&~PhoneJunction.roadBit((int)Math.round(angle));
  double continuation=StockMapJunction.angle(PhoneJunction.displayAngle(other));
  return Math.abs(continuation)<=22.5 && side*(angle-continuation)>=22;
 }
 static float[] draw(int type,int junction,boolean hasExit,int exit,float meters,int threshold){
  if(junction!=0||threshold<=0||Float.isNaN(meters)||Float.isInfinite(meters)||meters<0||meters>threshold)return null;
  boolean left=type==22||(type==8&&hasExit&&exit<0),right=type==23||(type==8&&hasExit&&exit>0);
  if(left==right)return null;
  return new float[]{left?18:17,0,left?270:90,meters,0,0,0,PhoneJunction.barLevel(meters,threshold),0};
 }
}
