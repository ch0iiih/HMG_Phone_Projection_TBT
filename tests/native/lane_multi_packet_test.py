"""Run complete multi-lane ARM packet assembly in the stock-sized display buffer."""
from pathlib import Path
import sys,re,struct
from elftools.elf.elffile import ELFFile
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_THUMB,UC_HOOK_CODE
from unicorn.arm_const import *
root=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parents[2]
s=(root/'recipes/lane-notify-guard.recipe').read_text();code=bytes.fromhex(re.search(r'^segment \S+ (\w+)',s,re.M)[1])
with (root/'native/iap2/lane-guard.elf').open('rb') as f:syms={s.name:s['st_value'] for s in ELFFile(f).get_section_by_name('.symtab').iter_symbols()}
B=0x10000;D=0x20000;S=0x40000;STOP=0x18000;LOGGER=0x19000

def tlv(i,b):return struct.pack('>HH',4+len(b),i)+b

def run(count,headroom=0,logger=False,extra=False):
 u=Uc(UC_ARCH_ARM,UC_MODE_THUMB);u.ctl_set_cpu_model(UC_CPU_ARM_CORTEX_A7);u.reg_write(UC_ARM_REG_C1_C0_2,0xf00000);u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
 u.mem_map(B,0x10000);u.mem_write(B,code);u.mem_map(D,0x10000);u.mem_map(S,0x10000)
 packet=D;dest=D+0x1000;src=D+0x3000;sp=S+0x8000
 # Each lane uses8 group bytes plus four10-byte fields and a6-byte item header.
 capacity=28+54*count+headroom;written=28;raw=[];logs=[]
 u.mem_write(dest,struct.pack('<II',capacity-4,count+2)+struct.pack('<BBII',0,5,1,5)+struct.pack('<BBII',1,5,1,7));u.mem_write(dest+capacity,b'BOUNDARY')
 if logger:
  u.mem_write(B+0x88,struct.pack('<I',LOGGER|1))
  def log(uc,address,size,user):
   if address!=LOGGER:return
   length=uc.reg_read(UC_ARM_REG_R3);hexaddr=struct.unpack('<I',uc.mem_read(uc.reg_read(UC_ARM_REG_SP),4))[0]
   logs.append(bytes(uc.mem_read(hexaddr,2*length)).decode());uc.reg_write(UC_ARM_REG_R0,0);uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
  u.hook_add(UC_HOOK_CODE,log)
 for lane in range(count):
  if capacity-written<6:return False,[],logs
  u.mem_write(dest+written,bytes([2,13])+struct.pack('<I',1));written+=6
  wire=tlv(0,struct.pack('>H',lane))+tlv(1,bytes([lane%3]))+tlv(2,struct.pack('>h',0))+tlv(3,struct.pack('>h',-90))
  if extra:wire+=tlv(65535,b'\x00\x80\xff')
  raw.append(wire.hex());u.mem_write(src,wire);u.mem_write(packet,struct.pack('<IIII',0,capacity-4,written,dest));u.mem_write(sp,struct.pack('<I',len(wire)))
  for reg,val in [(UC_ARM_REG_R0,0),(UC_ARM_REG_R1,packet),(UC_ARM_REG_R2,0),(UC_ARM_REG_R3,src),(UC_ARM_REG_SP,sp),(UC_ARM_REG_LR,STOP|1)]:u.reg_write(reg,val)
  u.emu_start((B+syms['lane_append_group'])|1,STOP,count=10000)
  if struct.unpack('<I',u.mem_read(dest+written-4,4))[0]!=1:return False,[],logs
  written=struct.unpack('<I',u.mem_read(packet+8,4))[0]
 # Run the real final guard validator as well, not just subgroup return values.
 for reg,val in [(UC_ARM_REG_R0,dest),(UC_ARM_REG_R1,written),(UC_ARM_REG_R2,capacity),(UC_ARM_REG_SP,sp),(UC_ARM_REG_LR,STOP|1)]:u.reg_write(reg,val)
 try:u.emu_start((B+syms['lane_notify_check'])|1,STOP,count=10000)
 except Exception:
  print('validator',hex(syms['lane_notify_check']),'PC',hex(u.reg_read(UC_ARM_REG_PC)),'CPSR',hex(u.reg_read(UC_ARM_REG_CPSR)));raise
 if u.reg_read(UC_ARM_REG_R0)!=0:return False,[],logs
 out=bytes(u.mem_read(dest,written));at=28;statuses=[]
 for _ in range(count):
  assert out[at:at+2]==bytes([2,13]);at+=6;_,n=struct.unpack_from('<II',out,at);at+=8
  for __ in range(n):
   i,t,number=struct.unpack_from('<BBI',out,at);at+=6;values=struct.unpack_from('<'+'i'*number,out,at);at+=4*number
   if i==1:statuses.append(values[0])
 assert at==written and bytes(u.mem_read(dest+capacity,8))==b'BOUNDARY'
 if logger:assert logs==raw,(logs,raw)
 return True,statuses,logs

if len(sys.argv)>1:
 print('Previous converter, display-only minimum allocation:',[(n,run(n)[0]) for n in range(1,9)])
 assert run(1)[0] and not run(2)[0]
else:
 checks=0
 for n in range(1,9):
  for headroom in [0,1,4,8,16,32,64,128,512]:
   for logging in [False,True]:
    for extra in [False,True]:
     success,statuses,logs=run(n,headroom,logging,extra)
     assert success and statuses==[i%3 for i in range(n)],(n,headroom,logging,statuses)
     checks+=1
 print('Actual ARM full packets:',checks,'cases passed;1-8 lanes, mixed gray/white/blue, tight/generous capacity, raw log separate, logger absent, final guard and boundary canary')
