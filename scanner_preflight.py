import tempfile,pathlib,sys
import gameplay_data as g,mod_fur_prediction as m
from population_monitor import Monitor
from identification import SPECIES,classify
from collections import Counter
with tempfile.TemporaryDirectory() as t:
 root=pathlib.Path(t); files=g.payload(rare=100,diamond=.5)
 for n,b in files.items():
  p=root/'dropzone'/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 assert m.configure(root) and m.active,m.status
 monitor=Monitor(); rows=monitor.read(pathlib.Path(sys.argv[1]),True)
 assert rows and all('sha256' in r for r in rows),[(r['file'],r.get('error')) for r in rows if 'sha256' not in r]
 def counts():return Counter(r for row in rows for group in row['groups'] for a in group['animals'] for f,r,medal in [classify(SPECIES.get(group['species']),a)])
 modified=counts();print('PASS modified saved populations',len(rows),modified)
 (root/'dropzone'/g.ANIMAL).unlink();assert m.configure(root) and m.active,m.status
 assert counts()==modified;print('PASS archive-only override')
 (root/'dropzone'/g.ARCHIVE).unlink();assert m.configure(root) and m.active is None
 vanilla=counts();assert vanilla!=modified;print('PASS uninstall restores default predictions',vanilla)
 assert monitor.read(pathlib.Path(sys.argv[1])) is None;print('PASS unchanged save monitoring')
