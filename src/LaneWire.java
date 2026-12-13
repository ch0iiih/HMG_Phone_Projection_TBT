package hmgapi.mods.projection.carplay;

/** Opaque RAW1 sidecar; no interpretation of unknown lane TLVs. */
public final class LaneWire {
    private LaneWire() { }
    public static byte[] decode(int[] packed) {
        if(packed==null||packed.length<2||packed[0]!=0x31574152)return null;
        int length=packed[1];
        if(length<4||length>128||packed.length!=2+(length+3)/4)return null;
        byte[] bytes=new byte[length];
        for(int i=0;i<length;i++)bytes[i]=(byte)(packed[2+i/4] >>> ((i%4)*8));
        return bytes;
    }
    public static String hex(int[] packed){
        byte[] bytes=decode(packed);if(bytes==null)return "invalid";
        char[] digits="0123456789abcdef".toCharArray(),result=new char[bytes.length*2];
        for(int i=0;i<bytes.length;i++){result[2*i]=digits[(bytes[i]&255)>>>4];result[2*i+1]=digits[bytes[i]&15];}
        return new String(result);
    }
}
