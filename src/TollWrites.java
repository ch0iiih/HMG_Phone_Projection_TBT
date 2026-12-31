package hmgapi.mods.projection.carplay;

/** Repeated icon writes can replace the booth before displayTG is reapplied. */
public final class TollWrites {
 private long at;
 private int code,bar;
 private float meters;
 public void clear(){code=0;}
 public boolean duplicate(float[] f,long now){
  if(f==null || (f[0]!=178 && f[0]!=184)){clear();return false;}
  if(code==f[0] && bar==f[7] && meters==f[3] && now>=at && now-at<1000)return true;
  at=now;code=(int)f[0];bar=(int)f[7];meters=f[3];return false;
 }
}
