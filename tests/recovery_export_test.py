"""The independent exporter reports normal-service errors without any native helper."""
from pathlib import Path
import tempfile,subprocess,os
r=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);data=p/'data';usb=p/'storage/usb0/TBT-RECOVERY-LOGS';usb.mkdir(parents=True)
 state=data/'hmgapi/run/services.status';state.parent.mkdir(parents=True);state.write_text('wired-carplay-tbt-lx2pe usb-log-export stopped 0 127\n')
 error=data/'hmgapi/logs/wired-carplay-tbt-lx2pe/usb-log-export.log';error.parent.mkdir(parents=True);error.write_text('tbt-log-copy: Exec format error\n')
 manifest=data/'hmgapi/mods/wired-carplay-tbt-lx2pe/mod.json';manifest.parent.mkdir(parents=True);manifest.write_text('{"version":"1.0.19"}\n')
 raw=data/'hmgapi/logs/phone-projection-tbt-capture/lane-wire/wire.log';raw.parent.mkdir(parents=True);raw.write_text('TBT lane wire bytes=5 hex=0005000102\n')
 cp=data/'data/com.daudio.app.dipo/files/hmgapi-carplay-input.log';cp.parent.mkdir(parents=True);cp.write_text('1.0.19\t123\t456\tCarPlay: lane detail inputStatus=2\n')
 bin=p/'bin';bin.mkdir();sleep=bin/'sleep';sleep.write_text('#!/bin/sh\nkill -TERM "$PPID"\n');sleep.chmod(0o755)
 script=(r/'export-recovery.sh').read_text().replace('/data/',str(data)+'/').replace('/storage/',str(p/'storage')+'/')
 f=p/'export.sh';f.write_text(script)
 (p/'log-tools.sh').write_text((Path(__file__).resolve().parents[1]/'log-tools.sh').read_text().replace('/data/',str(p/'data')+'/'))
 q=subprocess.run(['/bin/sh',str(f)],env={**os.environ,'PATH':str(bin)+':'+os.environ['PATH']},capture_output=True,text=True,timeout=10)
 text=(usb/'recovery-status.txt').read_text()
 assert 'Exec format error' in text and 'stopped 0 127' in text and '"version":"1.0.19"' in text
 assert text.endswith('finished=1\n')
 assert (usb/'lane-wire.log').read_bytes()==raw.read_bytes()
 assert (usb/'carplay-input.log').read_bytes()==cp.read_bytes()
 assert not list(usb.glob('*.part.*'))
 print('Independent recovery: installed version, service exit/error, raw lane and Java records exported with no native helper')
