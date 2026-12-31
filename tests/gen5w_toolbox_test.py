"""Replay export with observed Gen5W missing applets and cmp limitations."""
from pathlib import Path
import os, subprocess, tempfile, sys
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp)
    for name in ['dirname', 'tail', 'stat']:
        f=p/name; f.write_text('#!/bin/sh\necho "FORBIDDEN_APPLET '+name+'" >&2\nexit 127\n'); f.chmod(0o755)
    f=p/'cmp'; f.write_text('#!/bin/sh\nif [ "$1" = -s ]; then echo FORBIDDEN_CMP_FLAG >&2; exit 2; fi\nexec /usr/bin/cmp "$@"\n'); f.chmod(0o755)
    env={**os.environ, 'PATH':str(p)+':'+os.environ['PATH']}
    for test in ['export_refresh_test.py','api_result_export_test.py','api_export_recovery_test.py','publisher_fallback_test.py','livepatch_snapshot_test.py','recovery_export_test.py']:
        q=subprocess.run([sys.executable,str(root/'tests'/test)],env=env,capture_output=True,text=True,timeout=30)
        assert q.returncode==0, (test,q.stdout,q.stderr)
        assert 'FORBIDDEN_' not in q.stdout+q.stderr,(test,q.stdout,q.stderr)
        print(test+': passed with restricted toolbox')
    for name in ['export-logs.sh','export-api-result.sh','export-recovery.sh']:
        s=(root/name).read_text()
        assert '$(dirname' not in s and 'tail -c' not in s and 'cmp -s' not in s and '$(stat ' not in s
print('Gen5W toolbox compatibility checks passed')
