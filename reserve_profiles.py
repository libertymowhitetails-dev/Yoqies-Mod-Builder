"""Persistent reserve presets. Rarity presets activate globally; population is per reserve."""
import json
from detection import settings, remember
DEFAULT=(1,0,0)
def load_profiles():
 try:
  raw=json.loads(settings().get('reserve_profiles','{}'))
  return {str(k):tuple(v) for k,v in raw.items() if len(v)==3 and all(isinstance(x,(int,float)) for x in v) and .1<=v[0]<=8 and 0<=v[1]<=100 and 0<=v[2]<=.5}
 except (ValueError,TypeError,AttributeError):return {}
def save_profiles(profiles):remember('reserve_profiles',json.dumps(profiles))
def population_for(profiles,reserve_id):return profiles.get(str(reserve_id),DEFAULT)[0]
