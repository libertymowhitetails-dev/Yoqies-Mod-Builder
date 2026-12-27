"""Read only decoder for embedded ADF population schemas."""
import struct, math

def decode(payload):
 d=payload[5:]; u=lambda o:struct.unpack_from('<I',d,o)[0]
 if d[:4]!=b' FDA' or u(4)!=4 or u(8)!=1: raise ValueError('Unsupported ADF header')
 no=u(36); p=no+u(32); names=[]
 for l in d[no:p]:
  names.append(d[p:p+l].decode('ascii')); p+=l+1
 types={}; o=u(20)
 for _ in range(u(16)):
  k,sz,al,h,ni,hi,fl,el,ln,count=struct.unpack_from('<10I',d,o); o+=40; fields={}
  if k==1:
   for j in range(count):
    ni,_,ty,ms,off,*rest=struct.unpack_from('<8I',d,o); o+=32; fields[names[ni]]=(ty,off)
  elif k!=3 or count: raise ValueError('Unsupported type definition')
  types[h]=(sz,el,fields)
 if o!=no: raise ValueError('Unexpected schema boundary')
 _,root,base,size=struct.unpack_from('<4I',d,u(12)); end=base+size
 if end>u(12): raise ValueError('Invalid instance bounds')
 def field(h,b,n):
  ty,off=types[h][2][n]; return ty,b+off
 def arr(h,b,n):
  ty,off=field(h,b,n); start,_,count=struct.unpack_from('<III',d,off); start+=base; elem=types[ty][1]; stride=types[elem][0]
  if count and (start<base or start+count*stride>end): raise ValueError(f'Array outside instance {n} {start} {count} {stride} {base} {end}')
  return elem,range(start,start+count*stride,stride)
 def val(h,b,n,fmt='I'): return struct.unpack_from('<'+fmt,d,field(h,b,n)[1])[0]
 result=[]
 ph,ps=arr(root,base,'Populations')
 for pb in ps:
  species=val(ph,pb,'NameHashId'); gh,gs=arr(ph,pb,'Groups'); animals=[]
  for gb in gs:
   ah,aa=arr(gh,gb,'Animals')
   for ab in aa:
    w=val(ah,ab,'Weight','f'); s=val(ah,ab,'Score','f')
    if not math.isfinite(w) or not math.isfinite(s): raise ValueError('Nonfinite animal value')
    animals.append(dict(gender=val(ah,ab,'Gender','B'),weight=w,score=s,seed=val(ah,ab,'VisualVariationSeed'),flags=val(ah,ab,'FeatureModifiers','B') if 'FeatureModifiers' in types[ah][2] else None))
  result.append(dict(species=f'{species:08x}',animals=animals))
 return result
