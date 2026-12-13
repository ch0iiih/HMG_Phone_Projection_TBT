"""Publish reviewed release assets using only this repository's GitHub Actions token."""
from pathlib import Path
import hashlib,json,os,urllib.request,urllib.error,urllib.parse
repo='ch0iiih/HMG_Phone_Projection_TBT';version='1.0.12';tag='v'+version
assert os.environ.get('GITHUB_REPOSITORY')==repo
assert os.environ.get('GITHUB_REF')=='refs/heads/main'
token=os.environ['GITHUB_TOKEN'];sha=os.environ['GITHUB_SHA'];root=Path(__file__).resolve().parents[1]
api='https://api.github.com/repos/'+repo

def request(url,method='GET',data=None,ctype='application/json'):
 assert url.startswith(api+'/') or url.startswith('https://uploads.github.com/repos/'+repo+'/')
 body=json.dumps(data).encode() if isinstance(data,dict) else data
 headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','Content-Type':ctype,'User-Agent':'Phone-Projection-TBT-release'}
 with urllib.request.urlopen(urllib.request.Request(url,data=body,headers=headers,method=method),timeout=90) as response:
  raw=response.read()
  return json.loads(raw) if raw else None
try:release=request(api+'/releases/tags/'+tag)
except urllib.error.HTTPError as e:
 if e.code!=404:raise
 release=request(api+'/releases','POST',{'tag_name':tag,'target_commitish':sha,'name':'Phone Projection TBT '+tag,'body':(root/('RELEASE-'+tag+'.md')).read_text(),'draft':True,'prerelease':False})
assets=sorted((root/'dist').glob('phone-projection-tbt-'+version+'*'));assert len(assets)==5
existing={a['name']:a for a in release['assets']}
for p in assets:
 data=p.read_bytes();digest='sha256:'+hashlib.sha256(data).hexdigest()
 old=existing.get(p.name)
 if old:
  if old.get('digest')==digest:continue
  if not release['draft']:raise RuntimeError('Refusing to replace an existing published asset: '+p.name)
  request(api+'/releases/assets/'+str(old['id']),'DELETE')
 url=release['upload_url'].split('{')[0]+'?name='+urllib.parse.quote(p.name,safe='')
 a=request(url,'POST',data,'application/zip' if p.suffix=='.zip' else 'text/plain')
 assert a['size']==len(data) and a.get('digest')==digest,'Upload verification failed: '+p.name
 print('Verified uploaded asset:',p.name)
request(api+'/releases/'+str(release['id']),'PATCH',{'draft':False,'prerelease':False,'make_latest':'true','body':(root/('RELEASE-'+tag+'.md')).read_text()})
print('Published https://github.com/'+repo+'/releases/tag/'+tag)
