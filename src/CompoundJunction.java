package hmgapi.mods.projection.carplay;
import java.util.*;
/** Render only physical external arms of a verified connected cycle. */
final class CompoundJunction {
 static String reason;
 static String node;
 static double angle(double a){return StockMapJunction.angle(a);}
 static double bearing(long[] a,long[] b){return StockMapJunction.bearing(b[0]-a[0],b[1]-a[1],(a[1]+b[1])/720000.0);}
 static final class Arm {String id;double road,display;int bit;Arm(String i,double r,double d){id=i;road=r;display=d;bit=PhoneJunction.roadBit((int)Math.round(d));}}
 static float[] fail(String why){reason=why;return null;}
 /** A second lane reconnecting to the same fully observed approach is not another junction arm. */
 static boolean approachReturn(CompoundGeometry.Graph g,Set<String> cycle,CompoundGeometry.Edge edge,String at) {
  CompoundGeometry.Edge incoming=g.edges.get(g.incoming);
  String upstream=incoming.other(g.root);
  if(upstream==null||!upstream.equals(edge.other(at))||!g.queried.contains(upstream))return false;
  int independent=0;
  for(CompoundGeometry.Edge other:g.at(upstream)){
   if(other.id.equals(incoming.id)||other.id.equals(edge.id))continue;
   if(cycle.contains(other.id))return false;
   independent++;
  }
  return independent==1 && incoming.raw[13]==0 && incoming.raw[14]==0 && edge.raw[13]==0 && edge.raw[14]==0;
 }
 /** Follow only the unique observed right-hand-traffic ring, never an invented shortcut. */
 static double rotaryArc(CompoundGeometry.Graph g,Set<String> cycle,String target,boolean full){
  CompoundGeometry.Edge first=null;
  for(CompoundGeometry.Edge e:g.at(g.root))if(cycle.contains(e.id)){
   double turn=angle(bearing(e.point(g.root),e.near(g.root))-g.approach);
   if(turn>=0&&turn<180){if(first!=null)return Double.NaN;first=e;}
  }
  if(first==null)return Double.NaN;String at=g.root,previous=null;double length=0;
  for(int n=0;n<=cycle.size();n++){
   if(at.equals(target)&&(length>0||!full))return length;
   CompoundGeometry.Edge next=previous==null?first:null;
   if(next==null)for(CompoundGeometry.Edge e:g.at(at))if(cycle.contains(e.id)&&!e.id.equals(previous)){
    if(next!=null)return Double.NaN;next=e;
   }
   if(next==null)return Double.NaN;length+=next.raw[3];at=next.other(at);previous=next.id;
  }
  return Double.NaN;
 }
 /** A short incoming link may already be inside the verified four-node junction.
  * Accept only that one extra chord, then recover a unique observed external approach.
  * This contracts existing roads; it does not infer an island or add an arm. */
 static CompoundGeometry.Graph externalApproach(CompoundGeometry.Graph g,Set<String> ring,double heading) {
  if(g.kind!=0)return null;
  Set<String> vertices=new HashSet<String>();double total=0;
  for(String id:ring){CompoundGeometry.Edge e=g.edges.get(id);vertices.add(e.a);vertices.add(e.b);total+=e.raw[3];}
  CompoundGeometry.Edge in=g.edges.get(g.incoming);
  if(!vertices.contains(in.a)||!vertices.contains(in.b)||ring.contains(in.id)||vertices.size()>4)return null;
  if(total+in.raw[3]>200)return null;
  for(String v:vertices)if(!g.queried.contains(v))return null;
  for(CompoundGeometry.Edge e:g.edges.values())if(vertices.contains(e.a)&&vertices.contains(e.b)){
   if((!ring.contains(e.id)&&!e.id.equals(in.id))||e.raw[13]!=0||e.raw[14]!=0)return null;
  }
  CompoundGeometry.Edge approach=null;String entry=null;int arms=0;
  for(CompoundGeometry.Edge e:g.edges.values()){
   boolean a=vertices.contains(e.a),b=vertices.contains(e.b);if(a==b)continue;
   if(e.raw[13]!=0||e.raw[14]!=0)return null;
   arms++;String at=a?e.a:e.b;
   if(Math.abs(angle(bearing(e.near(at),e.point(at))-heading))<=30){
    if(approach!=null)return null;approach=e;entry=at;
   }
  }
  if(arms<3||approach==null)return null;
  // The observed chord must lead directly back to the external entry. Its length
  // is already included in the forward distance and must be removed exactly once.
  if(!entry.equals(in.other(g.root))||g.distance<in.raw[3])return null;
  CompoundGeometry.Graph out=new CompoundGeometry.Graph();
  out.edges.putAll(g.edges);out.queried.addAll(g.queried);out.kind=g.kind;out.target=g.target;
  out.root=entry;out.incoming=approach.id;long[] pt=approach.point(entry);
  out.x=pt[0];out.y=pt[1];out.approach=bearing(approach.near(entry),pt);
  out.distance=g.distance-in.raw[3];ring.add(in.id);return out;
 }
 // Only select a measured, forward-right slip link that reaches the selected
 // departure on the near side of a small island, without crossing the main road.
 static int slipBit(CompoundGeometry.Graph g,Set<String> cycle,Arm selected){
  CompoundGeometry.Edge exit=g.edges.get(selected.id);
  if(exit==null || exit.raw[13]+exit.raw[14]!=0 || selected.road<40 || selected.road>135)return 0;
  int bit=0;boolean through=false;
  for(CompoundGeometry.Edge edge:g.at(g.root)){
   if(!cycle.contains(edge.id))continue;
   double turn=angle(bearing(edge.point(g.root),edge.near(g.root))-g.approach);
   if(Math.abs(turn)<=25)through=true;
   if(turn<15 || turn>75 || turn>=selected.road-10 || edge.raw[3]>85)continue;
   String end=edge.other(g.root);
   if(exit.other(end)==null || !g.queried.contains(end))continue;
   if(bit!=0)return 0;
   bit=PhoneJunction.roadBit((int)Math.round(turn));
  }
  return through?bit:0;
 }
 static float[] draw(long[] data,int target,double lon,double lat,int type,int junction,boolean hasExit,int exit,float meters,int limit,double heading){
  reason="compound-invalid";node=null;CompoundGeometry.Graph g=CompoundGeometry.decode(data);
  if(g==null||g.target!=target)return fail("compound-target-or-format");
  boolean rotary=junction==1||type==6||type==7;
  double tolerance=Math.max(15,Math.min(40,meters*.10));
  Set<String> cycle=CompoundGeometry.cycle(g);if(cycle==null)return fail(CompoundGeometry.lastReason);
  boolean entryCorrected=false;
  if(!rotary){CompoundGeometry.Graph corrected=externalApproach(g,cycle,heading);if(corrected!=null){g=corrected;entryCorrected=true;}}
  if(!rotary&&Math.abs(g.distance-meters)>tolerance)return fail("compound-distance-mismatch");
  if(StockMapJunction.distance(lon,lat,g.x/360000.0,g.y/360000.0)>meters+40)return fail("compound-node-too-far");
  if(rotary!=(g.kind==1))return fail("compound-maneuver-kind");
  if(rotary&&!hasExit)return fail("rotary-route-exit-unknown");
  HashSet<String> vertices=new HashSet<String>();double cx=0,cy=0;
  for(String id:cycle){CompoundGeometry.Edge e=g.edges.get(id);vertices.add(e.a);vertices.add(e.b);}
  for(String key:vertices){String[] xy=key.split(":");cx+=Long.parseLong(xy[0]);cy+=Long.parseLong(xy[1]);}
  long[] centre={Math.round(cx/vertices.size()),Math.round(cy/vertices.size())};
  double axis=rotary?bearing(new long[]{g.x,g.y},centre):g.approach;
  Map<String,Integer> outlets=new HashMap<String,Integer>();
  String approachEnd=g.edges.get(g.incoming).other(g.root);
  if(rotary){
   for(CompoundGeometry.Edge e:g.edges.values()){
    boolean a=vertices.contains(e.a),b=vertices.contains(e.b);
    if(a==b)continue;
    String end=a?e.b:e.a;
    Integer count=outlets.get(end);outlets.put(end,count==null?1:count+1);
   }
   if(outlets.size()<3)return fail("rotary-too-few-independent-roads");
   if(outlets.get(approachEnd)>1){
    long[] outer=g.edges.get(g.incoming).point(approachEnd);
    axis=bearing(outer,centre);
   }
  }
  ArrayList<Arm> arms=new ArrayList<Arm>();int roads=0;
  for(CompoundGeometry.Edge e:g.edges.values()){
   if(cycle.contains(e.id))continue;
   boolean a=vertices.contains(e.a),b=vertices.contains(e.b);
   if(a==b){if(a)return fail("cycle-has-unresolved-chord");continue;}
   String at=a?e.a:e.b;
   if(!rotary&&!e.id.equals(g.incoming)&&approachReturn(g,cycle,e,at))continue;
   long[] pt=e.point(at),near=e.near(at);
   if(Arrays.equals(pt,near))return fail("compound-zero-arm-vector");
   double direction=angle(bearing(pt,near)-g.approach);
   // An immediate tangent on a splitter points along the ring. Anchor
   // single arms at their measured mouth, paired arms at the common road.
   double display=rotary?angle(bearing(centre,pt)-axis):direction;
   if(rotary){
    String end=e.other(at);
    if(end.equals(approachEnd)&&!e.id.equals(g.incoming))continue;
    if(outlets.get(end)>1){
     // A split approach and departure rejoin the same measured outside node.
     // Use that shared road bearing once, not the tangents of both slip lanes.
     display=angle(bearing(centre,e.point(end))-axis);
    }
    if(!e.id.equals(g.incoming) && Math.abs(display)>157.5)continue;
    direction=display;
   }
   Arm arm=new Arm(e.id,direction,display);arms.add(arm);
   if(!e.id.equals(g.incoming)){
    if(arm.bit==0&&Math.abs(display)<157.5)return fail("compound-unrepresentable-arm");
    roads|=arm.bit;
   }
  }
  boolean ramp=type==8||type==9||type==22||type==23||type==52||type==53;
  boolean keep=type==13||type==14;
  boolean left=type==13||type==1||type==20||type==47||type==22||type==52||(ramp&&hasExit&&exit<0);
  boolean right=type==14||type==2||type==21||type==48||type==23||type==53||(ramp&&hasExit&&exit>0);
  if(!rotary&&!left&&!right&&type!=3)return fail("compound-maneuver-type");
  double requested=hasExit?exit:keep?(left?-30:30):left?-90:right?90:0;
  double best=999,second=999;Arm selected=null;Set<Integer> choices=new HashSet<Integer>();
  for(Arm arm:arms){
   if(!rotary&&arm.id.equals(g.incoming))continue;
   if(!hasExit&&((left&&arm.road< -12&&arm.road>=-157.5)||(right&&arm.road>12&&arm.road<=157.5)))choices.add(arm.bit);
   double err=Math.abs(angle(arm.road-requested));
   if(err<best){second=best;best=err;selected=arm;}else if(err<second)second=err;
  }
  // A divided physical road may have a paired entrance/exit in the same sector.
  if(selected==null||best>(keep?22:hasExit?35:60)||(!hasExit&&(left||right)&&choices.size()!=1))return fail("compound-no-route-arm");
  if(second-best<15){
   for(Arm arm:arms)if(arm!=selected&&Math.abs(angle(arm.road-requested))-best<15
       &&arm.bit!=selected.bit)return fail("compound-ambiguous-route-arm");
  }
  if(rotary && selected.id.equals(g.incoming) && Math.abs(angle(requested))<158)
   return fail("rotary-return-conflict");
  if(rotary && !selected.id.equals(g.incoming)){
   double actual=selected.bit==0?180:PhoneJunction.displayAngle(selected.bit);
   if(Math.abs(angle(actual-requested))>25 || (actual!=0 && actual!=180
       && Math.abs(requested)>12 && angle(actual)*angle(requested)<0))
    return fail("rotary-exit-sector-conflict");
  }
  if(roads==0)return fail("compound-no-external-arms");
  boolean slip=false;
  if(!rotary && (type==2||type==21||type==48) && (!hasExit||exit>0)){
   int split=slipBit(g,cycle,selected);
   if(split!=0 && (roads&split)==0 && (roads&1)!=0){
    roads=(roads&~selected.bit)|split;
    selected.bit=split;slip=true;
   }
  }
  if(!rotary && !hasExit && !slip && type==2 && selected.road>112.5)
   return fail("island-sharp-turn-unconfirmed");
  if(!rotary && (type==9||type==52||type==53)
      && !RampEnlargement.entryFork(type,exit,roads,PhoneJunction.displayAngle(selected.bit)))
   return fail("compound-entry-fork-conflict");
  if(rotary&&Math.abs(g.distance-meters)>tolerance){
   CompoundGeometry.Edge exitEdge=g.edges.get(selected.id);
   String exitNode=vertices.contains(exitEdge.a)?exitEdge.a:exitEdge.b;
   double arc=rotaryArc(g,cycle,exitNode,selected.id.equals(g.incoming));
   if(Double.isNaN(arc)||Math.abs(g.distance+arc-meters)>tolerance)return fail("rotary-arc-distance-mismatch");
  }
  float selectedDirection;
  if(rotary&&(selected.id.equals(g.incoming)||selected.bit==0))selectedDirection=180;
  else {if(selected.bit==0)return fail("compound-route-sector");selectedDirection=PhoneJunction.displayAngle(selected.bit);}
  double radius=0;
  for(String key:vertices){String[] xy=key.split(":");radius=Math.max(radius,StockMapJunction.distance(centre[0]/360000.0,centre[1]/360000.0,Long.parseLong(xy[0])/360000.0,Long.parseLong(xy[1])/360000.0));}
  node=g.edges.get(g.incoming).raw[0]+":"+centre[0]+":"+centre[1]+":"+(int)Math.ceil(radius);
  reason=rotary?"physical-rotary-arms":slip?"physical-island-slip":entryCorrected?"physical-compound-entry-corrected":"physical-island-arms";
  return new float[]{rotary?32:13,roads,selectedDirection,meters,0,0,0,PhoneJunction.barLevel(meters,limit),0};
 }
}
