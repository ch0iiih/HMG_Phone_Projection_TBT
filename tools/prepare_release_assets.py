"""Validate the signed payload and create the five public release assets without a private key."""
from pathlib import Path
import base64,hashlib,json,shutil,subprocess,tempfile,zipfile
root=Path(__file__).resolve().parents[1];version='1.0.19';stem='phone-projection-tbt-'+version
payload=root/'release'/version/(stem+'.zip');out=root/'dist';out.mkdir(exist_ok=True)
expected_key='MFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAEUHGxQlNlvjlt+j35X32movSfx1utJn6lcW8oJvgdo2+DOWEk+qTECgbktzU9c1z58OgPcefL+db6EC8ZRHlE9w=='
with zipfile.ZipFile(payload) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 manifest=z.read('META-HMGAPI/manifest.json');m=json.loads(manifest);info=json.loads(z.read('mod.json'))
 assert m['version']==info['version']==version and m['id']==info['id']=='wired-carplay-tbt-lx2pe'
 assert m['uuid']=='9c567984-70b6-83c8-a27d-10230586e0df' and m['key']==expected_key
 assert set(z.namelist())==set(m['files'])|{'META-HMGAPI/manifest.json','META-HMGAPI/signature'}
 for n,digest in m['files'].items():assert hashlib.sha256(z.read(n)).hexdigest()==digest,n
 for n in ['mod.json','settings.json','export-logs.sh','export-api-result.sh','export-recovery.sh','log-tools.sh','NOTICE.txt']:
  assert z.read(n)==(root/n).read_bytes(),n
 for n in z.namelist():
  if n.startswith('recipes/'):assert z.read(n)==(root/n).read_bytes(),n
 assert z.read('tbt-log-copy')==(root/'native/prebuilt/tbt-log-copy').read_bytes()
 assert z.read('libstockgraph.so')==(root/'native/prebuilt/libstockgraph.so').read_bytes()
 with tempfile.TemporaryDirectory(prefix='tbt-signature-') as tmp:
  p=Path(tmp);(p/'key.der').write_bytes(base64.b64decode(m['key']));(p/'manifest').write_bytes(manifest);(p/'signature').write_bytes(base64.b64decode(z.read('META-HMGAPI/signature')))
  subprocess.run(['openssl','pkey','-pubin','-inform','DER','-in',str(p/'key.der'),'-out',str(p/'key.pem')],check=True,capture_output=True)
  subprocess.run(['openssl','dgst','-sha256','-verify',str(p/'key.pem'),'-signature',str(p/'signature'),str(p/'manifest')],check=True,capture_output=True)
subprocess.run(['python3',str(root/'tests/lane_layout_test.py'),str(payload)],check=True)
shutil.copy2(payload,out/(stem+'.zip'))
subprocess.run(['python3',str(root/'tools/build_application_package.py'),str(payload),str(out/(stem+'-nemesis-package.zip'))],check=True)
subprocess.run(['python3',str(root/'tools/build_usb_installer.py'),str(out/(stem+'-nemesis-package.zip')),str(out/(stem+'-usb-install.zip'))],check=True)
# Archive only tracked public source; build outputs and private fixtures are never included.
files=subprocess.check_output(['git','ls-files','-z'],cwd=root).decode().split('\0')
with zipfile.ZipFile(out/(stem+'-source.zip'),'w',zipfile.ZIP_DEFLATED) as z:
 for name in sorted(n for n in files if n):
  if name.startswith('release/') or name.startswith('.github/'):continue
  p=root/name
  if p.is_file():z.write(p,name)
archives=sorted(out.glob(stem+'*.zip'))
assert len(archives)==4
for p in archives:
 with zipfile.ZipFile(p) as z:
  assert z.testzip() is None
  assert not any(n.endswith('.key') or 'libExSLNavi.so' in n or '/private/' in n for n in z.namelist())
(out/(stem+'-SHA256SUMS.txt')).write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name+'\n' for p in archives))
print('Validated signature and prepared',len(archives)+1,'release assets')
