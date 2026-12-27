from reserves import RESERVES
import os, json, hashlib, struct, pathlib
ROOT=pathlib.Path(__file__).resolve().parent
catalog=json.loads((ROOT/'catalog.json').read_text()); animals=catalog['animals']; variants=[v for a in animals for v in a['variants']]; edits={}; source=None

def patch(data, changes):
    if hashlib.sha256(data).hexdigest()!=catalog['sha256']: raise ValueError('Binary does not match the indexed export.')
    out=bytearray(data); allowed={v['offset']:v['weight'] for v in variants}
    for offset,value in changes.items():
        if offset not in allowed or not 0<=value<=4294967295: raise ValueError('Invalid edit')
        if struct.unpack_from('<I',data,offset)[0]!=allowed[offset]: raise ValueError('Original value mismatch')
        struct.pack_into('<I',out,offset,value)
    return bytes(out)

def validate_profile(obj):
    if obj.get('sha256') != catalog['sha256']: raise ValueError('Profile belongs to a different game binary.')
    allowed={v['offset'] for v in variants}
    changes={int(k):v for k,v in obj['edits'].items()}
    if any(k not in allowed or type(v) is not int or not 0<=v<=4294967295 for k,v in changes.items()): raise ValueError('Invalid profile edits')
    return changes



def redistribute_share(group, changes, offset, percent):
    # Keep a fixed group budget; preserve relative weights of other entries.
    if len(group)<2: return {}
    current={v['offset']:changes.get(v['offset'],v['weight']) for v in group}
    budget=sum(current.values()) or sum(v['weight'] for v in group) or 100000
    budget=min(budget,4294967295)
    target=round(budget*max(0,min(100,percent))/100)
    others=[v for v in group if v['offset']!=offset]
    weights=[current[v['offset']] for v in others]
    if not sum(weights): weights=[v['weight'] for v in others]
    if not sum(weights): weights=[1]*len(others)
    remaining=budget-target; total=sum(weights)
    parts=[remaining*w//total for w in weights]
    order=sorted(range(len(parts)),key=lambda i:remaining*weights[i]%total,reverse=True)
    for i in order[:remaining-sum(parts)]:parts[i]+=1
    return {offset:target,**{v['offset']:n for v,n in zip(others,parts)}}

def global_plan(multipliers, excluded=()):
    changes={}; protected=0
    for i,a in enumerate(animals):
        if i in excluded: continue
        groups={}
        for v in a['variants']: groups.setdefault(v['gender'],[]).append(v)
        for group in groups.values():
            values=[min(4294967295,round(v['weight']*multipliers.get(v['rarity'],1))) for v in group]
            if not any(values) and any(v['weight'] for v in group):
                values=[v['weight'] for v in group]; protected+=1
            changes.update({v['offset']:n for v,n in zip(group,values)})
    return changes,protected


def sexes(v):
    if v['gender']=='1': return {1}
    if v['gender']=='2': return {2}
    model=v['model'].lower()
    if '_female' in model: return {2}
    if '_male' in model: return {1}
    return {1,2}

def eligibility_group(variants,target):
    return [v for v in variants if v['great_one']==target['great_one'] and sexes(v)&sexes(target)]

def share_total(variants,target,changes):
    return sum(changes.get(v['offset'],v['weight']) for v in eligibility_group(variants,target))

def safe_edits(changes):
    # Preserve at least one unit for originally enabled ordinary variants.
    result=dict(changes)
    for v in variants:
        o=v['offset']
        if o in result and v['weight']>0 and not v['great_one']:
            result[o]=max(1,result[o])
    for a in animals:
        for sex in (1,2):
            group=[v for v in a['variants'] if not v['great_one'] and sex in sexes(v)]
            if any(v['weight'] for v in group) and not any(result.get(v['offset'],v['weight']) for v in group):
                raise ValueError('Empty ordinary fur pool: '+a['name'])
    return result
