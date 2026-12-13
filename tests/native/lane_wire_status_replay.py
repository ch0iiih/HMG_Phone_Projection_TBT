"""Execute the exact shipped ARM lane TLV converter with each possible status byte."""
from pathlib import Path
import os
import re,struct,sys,collections
# Optional existing local analysis dependencies, no package installation.
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_THUMB,UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,UC_ARM_REG_SP,UC_ARM_REG_LR,UC_CPU_ARM_CORTEX_A7,UC_ARM_REG_C1_C0_2,UC_ARM_REG_FPEXC,UC_ARM_REG_PC
root=Path(__file__).resolve().parents[2]
recipe=(root/'recipes/lane-notify-guard.recipe').read_text()
code=bytes.fromhex(re.search(r'^segment \S+ (\w+)',recipe,re.M)[1])
CODE=0x10000;DATA=0x20000;STACK=0x40000;STOP=0x18000

def tlv(i,b):return struct.pack('>HH',4+len(b),i)+b

with (root/'native/iap2/lane-guard.elf').open('rb') as f:
 from elftools.elf.elffile import ELFFile
 append_address=next(s['st_value'] for s in ELFFile(f).get_section_by_name('.symtab').iter_symbols() if s.name=='lane_append_group')
def run(status,angles,highlight,extra=b'',capacity=4092):
 wire=tlv(0,struct.pack('>H',3))+tlv(1,bytes([status]))
 for i,values in [(2,angles),(3,highlight)]:
  if values is not None:wire+=tlv(i,b''.join(struct.pack('>h',v) for v in values))
 wire+=extra
 u=Uc(UC_ARCH_ARM,UC_MODE_THUMB)
 u.ctl_set_cpu_model(UC_CPU_ARM_CORTEX_A7)
 u.reg_write(UC_ARM_REG_C1_C0_2,0x00f00000)
 u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
 u.mem_map(CODE,0x10000);u.mem_write(CODE,code)
 u.mem_map(DATA,0x10000);u.mem_map(STACK,0x10000)
 packet=DATA;dest=DATA+0x1000;src=DATA+0x2000;sp=STACK+0x8000
 # Existing root group header and the stock-written subgroup item header.
 prefix=struct.pack('<II',10,1)+bytes([2,13])+struct.pack('<I',1)
 u.mem_write(dest,prefix);u.mem_write(src,wire)
 u.mem_write(packet,struct.pack('<IIII',0,capacity,len(prefix),dest))
 u.mem_write(sp,struct.pack('<I',len(wire)))
 for reg,value in [(UC_ARM_REG_R0,0),(UC_ARM_REG_R1,packet),(UC_ARM_REG_R2,0),(UC_ARM_REG_R3,src),(UC_ARM_REG_SP,sp),(UC_ARM_REG_LR,STOP|1)]:u.reg_write(reg,value)
 u.emu_start((CODE+append_address)|1,STOP,count=10000)
 written=struct.unpack('<I',u.mem_read(packet+8,4))[0]
 out=bytes(u.mem_read(dest,written));assert out[10:14]==struct.pack('<I',1)
 size,count=struct.unpack_from('<II',out,14);at=22;fields={}
 for _ in range(count):
  i,t,n=struct.unpack_from('<BBI',out,at);at+=6
  fields[i]=(t,list(struct.unpack_from('<'+'i'*n,out,at)));at+=4*n
 assert at==written
 return fields

checks=0
for status in range(256):
 for angles,highlight in [(None,[0]),([90],[0]),([0,90],[90]),([-90],None),([-180,-90],[-180])]:
  fields=run(status,angles,highlight)
  assert fields[1]==(8,[status]),(status,fields)
  if angles is not None:assert fields[2]==(5,angles)
  if highlight is not None:assert fields[3]==(5,highlight)
  checks+=1
print(f'Exact shipped ARM converter: {checks} cases passed; all 256 wire status bytes preserved, angles/highlights unchanged. No 1-to-2 conversion.')

# The next stock stage serializes subgroup scalars to Android Parcel.
# Execute its actual ARM body, replacing only Parcel::writeInt32 and diagnostic logging.
from elftools.elf.elffile import ELFFile
stock_fixture=os.environ.get('TBT_IAP2ACC_FIXTURE')
if not stock_fixture:
 raise SystemExit('Set TBT_IAP2ACC_FIXTURE to your private libIap2Acc.so fixture; it is never distributed.')
with Path(stock_fixture).open('rb') as f:
 elf=ELFFile(f);segments=[(seg['p_vaddr'],seg.data()) for seg in elf.iter_segments() if seg['p_type']=='PT_LOAD']
def parcel_status(value):
 lib=0x100000;u=Uc(UC_ARCH_ARM,UC_MODE_THUMB);u.ctl_set_cpu_model(UC_CPU_ARM_CORTEX_A7)
 u.reg_write(UC_ARM_REG_C1_C0_2,0x00f00000);u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
 u.mem_map(lib,0x20000)
 for address,data in segments:u.mem_write(lib+address,data)
 u.mem_map(DATA,0x10000);u.mem_map(STACK,0x10000);u.mem_map(CODE,0x10000)
 obj=DATA;payload=DATA+0x1000;writes=[]
 u.mem_write(payload,struct.pack('<BBII',1,8,1,value))
 u.mem_write(obj,struct.pack('<IIIII',0,payload,10,DATA+0x2000,0))
 def external(uc,address,size,user):
  if address==lib+0x54ac:
   writes.append(uc.reg_read(UC_ARM_REG_R1));uc.reg_write(UC_ARM_REG_R0,0);uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
  elif address==lib+0x5980:
   uc.reg_write(UC_ARM_REG_R0,0);uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
 u.hook_add(UC_HOOK_CODE,external)
 for reg,val in [(UC_ARM_REG_R0,obj),(UC_ARM_REG_R1,1),(UC_ARM_REG_SP,STACK+0x8000),(UC_ARM_REG_LR,STOP|1)]:u.reg_write(reg,val)
 u.emu_start((lib+0x849c)|1,STOP,count=10000)
 assert writes==[1,1,8,1,value],writes
 return writes[-1]
for value in range(256):assert parcel_status(value)==value
print('Stock libIap2Acc convertSubGroup: all 256 type-8 scalar values preserved into Parcel; no status normalization.')

# Diagnostic fields never occupy the display packet, even with unknown wire TLVs.
for status in range(256):
 extra=tlv(9,b'\x01\x02\xff\x00')+tlv(65535,b'\x00\x80\xff')
 fields=run(status,[0,90],[90],extra)
 assert fields[1]==(8,[status]) and 253 not in fields and 254 not in fields
limited=run(1,[0,90],[90],capacity=80)
assert limited[1]==(8,[1]) and 253 not in limited and 254 not in limited
print('Display fields survive all256 statuses/unknown16-bit TLV IDs without in-packet diagnostics.')

# The shipped wrapper deliberately supports a missing diagnostic logger.
u=Uc(UC_ARCH_ARM,UC_MODE_THUMB);u.ctl_set_cpu_model(UC_CPU_ARM_CORTEX_A7)
u.mem_map(CODE,0x10000);u.mem_write(CODE,code);u.mem_map(STACK,0x10000)
original=CODE+0x9000;seen=[]
u.mem_write(CODE+0x88,struct.pack('<I',0))
u.mem_write(CODE+0x8c,struct.pack('<I',(original+1-(CODE+0x8c))&0xffffffff))
def original_hook(uc,address,size,user):
 if address==original:
  seen.append(tuple(uc.reg_read(v) for v in [UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3]))
  uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
u.hook_add(UC_HOOK_CODE,original_hook)
for reg,value in [(UC_ARM_REG_R0,122),(UC_ARM_REG_R1,5),(UC_ARM_REG_R2,0),(UC_ARM_REG_R3,0x23456),(UC_ARM_REG_SP,STACK+0x8000),(UC_ARM_REG_LR,STOP|1)]:u.reg_write(reg,value)
u.emu_start((CODE+0x90)|1,STOP,count=1000)
assert seen==[(122,5,0,0x23456)],seen
print('Exact ARM lane callback: missing logger still calls original receiver with all arguments preserved.')
