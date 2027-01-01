"""Integrity check for unpacked release. Only standard Python used. --base verifies the project and assets, without PNG volumes."""
import sys,json,hashlib,struct,wave,csv
from pathlib import Path
root=Path(__file__).resolve().parent
def digest(p):
 m=hashlib.sha256()
 with p.open('rb')as f:
  for data in iter(lambda:f.read(1024*1024),b''):m.update(data)
 return m.hexdigest()
if not __debug__:raise SystemExit('Please run Python without -O for verification.')
master_only='--base' in sys.argv
records={}
for row in (root/'SHA256SUMS').read_text().splitlines():
 hashcode,key=row.split('  ',1)
 assert key not in records
 records[key]=hashcode
 assert not Path(key).is_absolute() and '..' not in Path(key).parts
 if not master_only or not key.startswith('04_render/'):
  assert (root/key).is_file() and digest(root/key)==hashcode,key
manifest=json.loads((root/'manifest.json').read_text('utf-8'))
assert manifest['seconds']==27 and manifest['fps']==24 and manifest['resolution']==[1920,1080]
shots=list(csv.DictReader((root/'shotlist.csv').read_text('utf-8-sig').splitlines()))
assert len(shots)==10 and len([k for k in records if k.endswith('.blend')])==1
ids=[]
for row in shots:
 shot=row['shot_id']
 for k in ['project','proxy','first_mid_last','comparison']:assert row[k] in records
 for n in range(int(row['first']),int(row['last_inclusive'])+1):
  sig=row['render']%n
  assert sig in records;ids.append(n)
  if not master_only:
   with (root/sig).open('rb')as f:hdr=f.read(26)
   assert hdr[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>IIBB',hdr[16:26])==(1920,1080,16,2)
assert ids==list(range(1,649))
with wave.open(str(root/'06_audio/PS-Foley.wav'))as w:
 assert w.getnframes()==1296000 and w.getframerate()==48000 and w.getnchannels()==2
print('PASS',len(records)-(648 if master_only else 0),'checked files;', 'project and assets, excluding PNGs'if master_only else '648 PNG 16, 10 shots, 27s, 24 fps')
