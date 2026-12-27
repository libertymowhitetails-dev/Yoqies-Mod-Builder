import re,struct,json,collections,pathlib,hashlib
p=pathlib.Path(__file__).resolve().parent; b=(p/'global_animal_types.blo').read_bytes(); t=(p/'global_animal_types.blo.txt').read_text(); print(b[:16],len(b))
stack=[]; animals=[]; current=None
for block in re.split(r'^\s*node:\s*\n',t,flags=re.M)[1:]:
 lines=block.splitlines(); h=lines[0]; depth=len(h)-len(h.lstrip()); props={}
 for l in lines[1:]:
  m=re.search(r'^\s*@0x[0-9a-f]+\(\s*\d+\) (.*?) 0x[0-9a-f]+ 0x\w+ \S+\s+= @0x([0-9a-f]+)\(\s*\d+\) (.*)',l)
  if m: props[m[1].split('[')[0].strip('"')]=(int(m[2],16),m[3])
 def val(k): return props.get(k,(0,''))[1]
 def s(k): return val(k).strip().removeprefix("b'").removesuffix("'")
 while stack and stack[-1][0]>=depth: stack.pop()
 cls=s('_class'); a=None
 if cls=='CAnimalType':
  a={'name':s('name'),'variants':[]}; animals.append(a)
 elif cls=='SAnimalTypeVisualVariation':
  a=next((x[1] for x in reversed(stack) if x[1] is not None),None)
  if a is not None and '0xd8a03db0' in props:
   off,v=props['0xd8a03db0']; n=int(v.split()[0]); assert struct.unpack_from('<I',b,off)[0]==n
   a['variants'].append(dict(name=s('0xf336b29f'),model=s('0x1d9c7e9b'),gender=val('gender').split()[0],index=val('index').split()[0],rarity=val('0xc82af7b4').split()[0],offset=off,weight=n))
 stack.append((depth,a if cls=='CAnimalType' else None))
print(len(animals),sum(len(a['variants']) for a in animals),collections.Counter(v['rarity'] for a in animals for v in a['variants'])); print(animals[:1]);
q=p;q.mkdir(exist_ok=True); (q/'catalog.json').write_text(json.dumps({'sha256':hashlib.sha256(b).hexdigest(),'animals':animals},indent=2))
