package hmgapi.mods.projection.carplay;
/** Factory legacy rotary type32, confirmed on the owner's right-hand-traffic cluster.
 * Missing topology stays missing: display only the known route exit when arms are absent.
 */
final class RoundaboutEnlargement {
 static float[] draw(String app,int type,int junction,int side,boolean hasExit,int exit,
         int[] angles,float meters,int threshold) {
  if(!StockMapJunction.allowedApp(app) || (junction!=1 && type!=6 && type!=7)
      || side!=0 || !hasExit || exit< -360 || exit>360 || threshold<=0
      || Float.isNaN(meters) || Float.isInfinite(meters) || meters<=0 || meters>threshold)return null;
  if(angles!=null && angles.length>16)return null;
  int selected=PhoneJunction.roadBit(exit);
  int roads=selected;
  // Route-only fallback marks the known exit, never invents other ring arms.
  // If the phone does supply topology, include only its real, representable arms.
  if(angles!=null && angles.length>0 && angles.length<=16) {
   for(int angle:angles) {
    if(angle< -360 || angle>360)return null;
    roads|=PhoneJunction.roadBit(angle);
   }
   roads|=PhoneJunction.roadBit(exit);
  }
  if(roads==0)return null;
  // Match the factory branch sector, including 30/60/120 degree phone angles.
  return new float[]{32,roads,selected==0?180:PhoneJunction.displayAngle(selected),meters,0,0,0,
      PhoneJunction.barLevel(meters,threshold),0};
 }
}
