"""Reference predictions using Waypoint data; not live game observations."""
import json
from pathlib import Path
from mod_fur_prediction import predict as describe
D=Path(__file__).parent/'waypoint_data'
def load(n): return json.loads((D/(n+'.json')).read_text(encoding='utf-8'))
SPECIES={k.lower():v for k,v in load('species_hashes').items() if isinstance(v,str) and not k.startswith('_')}
RESERVE={f'animal_population_{k}':v['display'] for k,v in load('reserves').items() if v.get('display')}
THRESHOLDS=load('medal_thresholds')
GO_SPECIES={name for names in load('great_one_species')['reserves'].values() for name in names}
def great_one_state(name,a):
    # Bit value 1 matched the known living Moose before harvest and vanished after.
    # Older schemas omit the field; other values have not been validated.
    if name not in GO_SPECIES: return False if name in SPECIES.values() else None
    flag=a.get('flags')
    return True if flag==1 else False if flag==0 else None

def great_one_count(name,animals):
    states=[great_one_state(name,a) for a in animals]
    return states.count(True), states.count(None)

def classify(name,a):
    if great_one_state(name,a) is True:
        return None,'great_one','Great One'

    fur,rarity=describe(name,a['seed'],a['gender'])
    t=THRESHOLDS.get(name,{})
    medal='Unknown'
    if t.get('confidence')!='SPECULATIVE' and isinstance(t.get('diamond'),(int,float)):
        medal='None' if a['score']<=0 else 'Bronze'
        for label in ('silver','gold','diamond'):
            if isinstance(t.get(label),(int,float)) and a['score']>=t[label]: medal=label.title()
    return fur,rarity,medal
