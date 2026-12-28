"""Lossless archive of an owned superseded native revision against an unchanged native base."""
import argparse,base64,copy,difflib,hashlib,io,json,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
FIELDS=('date_time','compress_type','comment','extra','create_system','create_version','extract_version','reserved','flag_bits','volume','internal_attr','external_attr')
def sha(b):return hashlib.sha256(b).hexdigest()
def restore(archive):
 with zipfile.ZipFile(archive)as z:
  d=json.loads(z.read('descriptor.json'));base=ROOT/d['base']['path'];assert sha(base.read_bytes())==d['base']['sha256']
  with zipfile.ZipFile(base)as bz:raw=bz.read('model.json')
  out=io.BytesIO()
  with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED)as result:
   for entry in d['entries']:
    meta=entry['info'];info=zipfile.ZipInfo(entry['name'],tuple(meta['date_time']))
    for k,v in meta.items():
     if k=='date_time':continue
     setattr(info,k,base64.b64decode(v)if k in('comment','extra')else v)
    if entry['kind']=='literal':data=z.read(entry['data'])
    else:
     ops=json.loads(z.read(entry['data']));data=b''.join(raw[o[1]:o[1]+o[2]]if o[0]=='copy'else base64.b64decode(o[1])for o in ops)
    assert sha(data)==entry['sha256'];result.writestr(info,data)
  assert sha(out.getvalue())==d['original']['sha256'];return out.getvalue(),d

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--source',type=Path);parser.add_argument('--base',type=Path);parser.add_argument('--archive',required=True,type=Path);parser.add_argument('--restore-to',type=Path);args=parser.parse_args()
 if args.restore_to:
  assert not args.restore_to.exists();data,_=restore(args.archive);args.restore_to.write_bytes(data);return
 assert args.source and args.base and not args.archive.exists()
 source=args.source.resolve();base=args.base.resolve();assert source.is_relative_to(ROOT)and base.is_relative_to(ROOT)
 with zipfile.ZipFile(base)as z:base_raw=z.read('model.json')
 base_lines=base_raw.splitlines(keepends=True);offsets=[0]
 for line in base_lines:offsets.append(offsets[-1]+len(line))
 d={'owner':'Roller resume539d3482','reason':'Superseded owned candidate; full exact native file remains reconstructable and SHA256 verified. No active source consumer.','base':{'path':base.relative_to(ROOT).as_posix(),'sha256':sha(base.read_bytes())},'original':{'path':source.relative_to(ROOT).as_posix(),'sha256':sha(source.read_bytes()),'bytes':source.stat().st_size},'entries':[]}
 with zipfile.ZipFile(source)as original,zipfile.ZipFile(args.archive,'w',zipfile.ZIP_DEFLATED)as z:
  for n,info in enumerate(original.infolist()):
   data=original.read(info.filename);meta={k:getattr(info,k)for k in FIELDS};meta={k:base64.b64encode(v).decode()if isinstance(v,bytes)else v for k,v in meta.items()};name=str(n)+'.data'
   if info.filename=='model.json':
    lines=data.splitlines(keepends=True);positions={}
    for j,line in enumerate(base_lines):positions[line]=j if line not in positions else None
    ops=[];i=0;cursor=0;literal=[]
    while i<len(lines):
     k=cursor if cursor<len(base_lines)and lines[i]==base_lines[cursor]else positions.get(lines[i])
     if k is None:literal.append(lines[i]);i+=1;continue
     if literal:ops.append(['literal',base64.b64encode(b''.join(literal)).decode()]);literal=[]
     begin=i;start=k
     while i<len(lines)and k<len(base_lines)and lines[i]==base_lines[k]:i+=1;k+=1
     ops.append(['copy',offsets[start],offsets[k]-offsets[start]]);cursor=k
    if literal:ops.append(['literal',base64.b64encode(b''.join(literal)).decode()])
    z.writestr(name,json.dumps(ops,separators=(',',':')));kind='delta'
   else:z.writestr(name,data);kind='literal'
   d['entries'].append({'name':info.filename,'info':meta,'kind':kind,'data':name,'sha256':sha(data)})
  z.writestr('descriptor.json',json.dumps(d,indent=2))
 data,verified=restore(args.archive);assert data==source.read_bytes();print(json.dumps({'original':verified['original'],'archive':str(args.archive),'archive_bytes':args.archive.stat().st_size,'byte_exact_restore_verified':True}))
if __name__=='__main__':main()
