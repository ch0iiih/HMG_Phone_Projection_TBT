"""Recent data survives without stat; a broken USB path is diagnosed internally."""
from pathlib import Path
import tempfile,subprocess
r=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);f=p/'large.log';f.write_bytes(b'OLD\n'*100000+b'NEWEST_RECORD\n')
 helper=(r/'log-tools.sh').read_text().replace('/data/',str(p/'data')+'/')
 h=p/'log-tools.sh';h.write_text(helper)
 q=subprocess.run(['/bin/sh','-c','. "$1"; tbt_recent "$2" 64', 'test',str(h),str(f)],capture_output=True,check=True)
 assert q.stdout.endswith(b'NEWEST_RECORD\n') and len(q.stdout)<=262144
 block=p/'block';block.write_text('not a directory')
 q=subprocess.run(['/bin/sh','-c','. "$1"; tbt_usb_ready "$2"', 'test',str(h),str(block/'TBT-LOGS')],capture_output=True)
 assert q.returncode!=0
 note=(p/'data/hmgapi/logs/phone-projection-tbt-capture/usb-exporter.txt').read_text()
 assert 'write_probe=failed' in note and 'path=' in note
 assert f.read_bytes().endswith(b'NEWEST_RECORD\n')
 print('Recent bounded read without stat and failed USB probe diagnostics passed')
