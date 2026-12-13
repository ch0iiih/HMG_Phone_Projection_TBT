"""Assert recipe bytes, branch target and generated Java layout agree before packaging."""
from pathlib import Path
import re,hashlib,sys,zipfile
r=Path(__file__).resolve().parents[1]
s=(r/'recipes/lane-notify-guard.recipe').read_text();layout=(r/'src/LaneGuardLayout.java').read_text()
code=bytes.fromhex(re.search(r'^segment \S+ (\w+)',s,re.M)[1])
branch=int(re.search(r'^branch 0x22cd0 (\S+)',s,re.M)[1],0)
value=int(re.search(r'GROUP_OFFSET=(\S+);',layout)[1],0)
assert branch==value,(hex(branch),hex(value))
assert len(code)==int(re.search(r'CODE_SIZE=(\d+)',layout)[1])
assert hashlib.sha256(code).hexdigest()==re.search(r'CODE_SHA256="(\w+)"',layout)[1]
java=(r/'src/LaneDispatchPatch.java').read_text();assert 'guard + LaneGuardLayout.GROUP_OFFSET' in java
assert 'guard + 0x2c2' not in java
if len(sys.argv)>1:
 with zipfile.ZipFile(sys.argv[1]) as z:assert z.read('recipes/lane-notify-guard.recipe')==s.encode()
print('Lane layout synchronized:',hex(branch),len(code),'bytes; SHA256 and runtime generated constant agree')
