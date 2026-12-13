package hmgapi.mods.projection.carplay;
/** Cover actual maneuver selection, not just the standalone angle helper. */
public final class CpRoundaboutCoverageTest {
 static int checks;
 static void ok(boolean b,String label){checks++;if(!b)throw new AssertionError(label);}
 public static void main(String[] args){
  int[] types={0,1,2,3,4,6,7,8,9,13,14,18,19,20,21,22,23,26,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,47,48,49,50,51,52,53};
  CpTurns.Maneuver m=new CpTurns.Maneuver(0,5,null);m.clear();m.side=0;m.junction=1;m.hasExit=true;
  for(int type:types)for(int angle=-180;angle<=180;angle++){
   m.type=type;m.exit=angle;int icon=CpTurns.maneuverIcon(m,1);
   ok(icon>=96&&icon<=107,"missing rotary icon type="+type+" angle="+angle+" got="+icon);
  }
  for(int type:types){m.type=type;m.hasExit=false;ok(CpTurns.maneuverIcon(m,1)==64,"missing angle must not imply straight type="+type);m.hasExit=true;}
  m.type=13;m.exit=-45;ok(CpTurns.maneuverIcon(m,1)!=0,"keep-left rotary");
  m.type=21;m.exit=45;ok(CpTurns.maneuverIcon(m,1)!=0,"end-of-road right rotary");
  m.type=999;ok(CpTurns.maneuverIcon(m,1)==0,"unknown instruction remains unsupported");
  m.type=12;ok(CpTurns.maneuverIcon(m,2)==3,"arrival remains arrival");
  m.type=10;ok(CpTurns.maneuverIcon(m,2)==3,"route end remains end");
  m.type=13;m.junction=0;m.exit=-45;ok(CpTurns.maneuverIcon(m,1)==71,"ordinary keep-left unchanged");
  m.type=2;m.exit=90;ok(CpTurns.maneuverIcon(m,1)==67,"ordinary right unchanged");
  System.out.println("Roundabout maneuver coverage: "+checks+" checks passed (all signed angles, missing angle, lifecycle and ordinary-turn guards)");
 }
}
