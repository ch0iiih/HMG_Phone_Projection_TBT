"""Read size-zero procfs and persist meaningful LivePatch state with no USB attached."""
from pathlib import Path
import os,subprocess,tempfile
r=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);bin=p/'bin';bin.mkdir();data=p/'data';lp=data/'nemesis/livepatch'
 (lp/'pkg/example').mkdir(parents=True)
 (lp/'table').write_text('LIVEPATCH_TABLE\n')
 (lp/'pkg/example/entries').write_text('LIVEPATCH_ENTRIES\n')
 mounts=p/'mounts';mounts.write_text('/data/nemesis/livepatch/output /system/lib bind ro 0 0\n')
 (p/'boot').write_text('test-boot\n')
 commands={'logcat':'exit 0','getprop':'echo TEST',
 'stat':f'''case "$*" in *"{mounts}"*) echo 0;; *) python3 -c 'import os,sys;print(os.stat(sys.argv[-1]).st_size)' "$@";; esac''',
 'sleep':f'''n=$(cat "{p}/ticks" 2>/dev/null || echo 0);n=$((n+1));echo "$n" > "{p}/ticks"
[ "$n" -lt 2 ] || kill -TERM "$PPID"'''}
 for name,text in commands.items():
  f=bin/name;f.write_text('#!/bin/sh\n'+text+'\n');f.chmod(0o755)
 subprocess.run(['cc','-O2',str(r/'native/log-copy/log-copy.c'),'-o',str(p/'tbt-log-copy')],check=True)
 script=(r/'export-logs.sh').read_text().replace('/data/',str(data)+'/').replace('/storage/',str(p/'storage')+'/').replace('/proc/mounts',str(mounts)).replace('/proc/sys/kernel/random/boot_id',str(p/'boot'))
 (p/'export.sh').write_text(script)
 (p/'log-tools.sh').write_text((Path(__file__).resolve().parents[1]/'log-tools.sh').read_text().replace('/data/',str(p/'data')+'/'))
 result=subprocess.run(['/bin/sh',str(p/'export.sh')],env={**os.environ,'PATH':str(bin)+':'+os.environ['PATH']},capture_output=True,text=True,timeout=15)
 assert result.returncode==0,result.stderr
 text=(data/'hmgapi/logs/phone-projection-tbt-capture/patch-environment.txt').read_text()
 for value in ['LIVEPATCH_TABLE','LIVEPATCH_ENTRIES','/system/lib bind ro','read_status=missing','boot=test-boot','finished=1']:
  assert value in text,(value,text)
 assert not (p/'storage').exists()
 print('LivePatch: size-zero procfs read; internal completed cache with no USB; registered entries and missing-state diagnostics retained')
