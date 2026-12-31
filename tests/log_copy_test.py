"""A failed, interrupted or concurrent export cannot truncate the last good log."""
from pathlib import Path
import os, subprocess, tempfile, signal
r=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);tool=p/'copy'
 subprocess.run(['cc','-DTBT_COPY_TEST','-O2',str(r/'native/log-copy/log-copy.c'),'-o',str(tool)],check=True)
 src=p/'source';dst=p/'published';old=b'previous-complete\n';new=b'new-complete\n'*50000
 dst.write_bytes(old);src.write_bytes(b'')
 assert subprocess.run([str(tool),str(src),str(dst)],capture_output=True).returncode
 assert dst.read_bytes()==old
 src.write_bytes(new)
 q=subprocess.Popen([str(tool),str(src),str(dst)],env={**os.environ,'TBT_COPY_STOP':'1'},stderr=subprocess.PIPE)
 assert q.stderr.readline()==b'before_rename\n'
 q.kill();q.wait(timeout=5)
 assert dst.read_bytes()==old
 # A leftover from a killed writer cannot collide with another publisher.
 assert subprocess.run([str(tool),str(src),str(dst)],capture_output=True).returncode==0
 assert dst.read_bytes()==new
 assert subprocess.run([str(tool),str(src),str(p/'missing/dst')],capture_output=True).returncode
 inputs=[]
 for i in range(8):
  f=p/str(i);f.write_bytes(bytes([i])*65536);inputs.append(f)
 workers=[subprocess.Popen([str(tool),str(f),str(dst)],stderr=subprocess.PIPE) for f in inputs]
 assert all(q.wait(timeout=5)==0 for q in workers)
 assert dst.read_bytes() in [f.read_bytes() for f in inputs]
 print('Durable copy: empty rejected; killed pre-rename keeps old file; unique staging; concurrent complete snapshots; write failure reported')
