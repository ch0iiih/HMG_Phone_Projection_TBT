"""Failed USB creation is logged once and retried after the path becomes writable."""
from pathlib import Path
import os,subprocess,tempfile
r=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);usb=p/'storage/usb0/TBT-LOGS';usb.mkdir(parents=True)
 (p/'block-copy').mkdir() # reliably rejects creation, even when running as root
 (p/'boot').write_text('this-boot\n');(p/'source').write_text('boot=this-boot\nphase=complete\n')
 bin=p/'bin';bin.mkdir()
 sleep=bin/'sleep';sleep.write_text(f'''#!/bin/sh
n=$(cat "{p}/ticks" 2>/dev/null || echo 0)
n=$((n+1));echo "$n" > "{p}/ticks"
[ "$n" != 2 ] || rmdir "{p}/block-copy"
[ "$n" -lt 4 ] || kill -TERM "$PPID"
''');sleep.chmod(0o755)
 subprocess.run(['cc','-O2',str(r/'native/log-copy/log-copy.c'),'-o',str(p/'tbt-log-copy')],check=True)
 (p/'tbt-log-copy').rename(p/'copy-real')
 copy=p/'tbt-log-copy';copy.write_text(f'#!/bin/sh\nif [ -d "{p}/block-copy" ]; then echo simulated-storage-failure >&2;exit 1;fi\nexec "{p}/copy-real" "$@"\n');copy.chmod(0o755)
 script=(r/'export-api-result.sh').read_text().replace('/storage/',str(p/'storage')+'/').replace('/data/hmgapi/logs/phone-projection-tbt-capture',str(p/'runtime')).replace('/proc/sys/kernel/random/boot_id',str(p/'boot')).replace('/data/data/com.mnsoft.navi/files/hmgapi-stock-road-api.txt',str(p/'source'))
 f=p/'export.sh';f.write_text(script)
 (p/'log-tools.sh').write_text((Path(__file__).resolve().parents[1]/'log-tools.sh').read_text().replace('/data/',str(p/'data')+'/'))
 q=subprocess.run(['/bin/sh',str(f)],env={**os.environ,'PATH':str(bin)+':'+os.environ['PATH']},capture_output=True,text=True,timeout=10)
 assert (p/'runtime/publisher-exporter.txt').read_text().find('mode=stock_shell_fallback')>=0
 assert not q.stderr,q.stderr
 assert (usb/'api-result.txt').read_text()==(p/'source').read_text()
 assert not list(usb.glob('*.part'))
 print('API USB write failure: one diagnostic, no stderr flood, successful retry after recovery passed')
