package hmgapi.mods.projection.carplay;
import java.util.Arrays;
public final class LaneWireTest {
    public static void main(String[]args){
        for(int start:new int[]{0,128}){
            byte[] original=new byte[128];int[] words=new int[34];words[0]=0x31574152;words[1]=128;
            for(int i=0;i<128;i++){original[i]=(byte)(start+i);words[2+i/4]|=(original[i]&255)<<((i%4)*8);}
            if(!Arrays.equals(original,LaneWire.decode(words)))throw new AssertionError("Opaque bytes changed");
            if(LaneWire.hex(words).length()!=256)throw new AssertionError("Raw log truncated");
        }
        if(LaneWire.decode(new int[]{0x31574152,Integer.MAX_VALUE})!=null)throw new AssertionError("Unbounded length accepted");
        if(LaneWire.decode(new int[]{0x31574152,8,1})!=null)throw new AssertionError("Partial sidecar accepted");
        if(!"invalid".equals(LaneWire.hex(null)))throw new AssertionError("Absent sidecar not reported");
        System.out.println("PASS RAW1 full byte roundtrip, signed words, complete hex and invalid lengths");
    }
}
