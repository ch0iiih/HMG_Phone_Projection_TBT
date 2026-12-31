"""Check every installed shell file, including the signed ZIP when passed.
Policy/linter from Chunwol/gen5w-kr 414404e, GPL-3.0; see BUILD.md.
"""
from pathlib import Path
import os,importlib.util,re,sys,zipfile
r=Path(__file__).resolve().parents[1]
reference=Path(os.environ['GEN5W_TESTS'])
f=reference/'gen5w_unit_commands.py'
spec=importlib.util.spec_from_file_location('unit_policy',f);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
m.UNIT_DIR=reference/'unit'
assert m.self_test()==0
files={p.name:p.read_text() for p in r.glob('*.sh') if p.name!='build.sh'}
if len(sys.argv)>1:
 with zipfile.ZipFile(sys.argv[1]) as z: files={n:z.read(n).decode() for n in z.namelist() if n.endswith('.sh')}
functions=set()
for s in files.values():functions.update(re.findall(r'(?m)^\s*([A-Za-z_][A-Za-z0-9_-]*)\s*\(\)',s))
l=m.Linter()
for name,s in files.items():
 lexer=m.Lexer(m.drop_heredocs(s));lexer.run()
 for words in lexer.commands:l.check_command(name,words,functions)
assert not l.errors,'\n'.join(l.errors)
print('Gen5W command/option policy:',len(files),'scripts passed')
