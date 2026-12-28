import json
from collections import defaultdict
from models import Result
OFFLINE={1:10,2:5,3:3,4:2,5:1,6:1,7:1,8:1}; FAST={1:5,2:3,3:2,4:1}
def calculate(game):
 t=defaultdict(int); p=defaultdict(int)
 for r in Result.query.filter_by(game_code=game,verified=True,published=True):
  pts=(FAST if r.event_type=='fast' else OFFLINE).get(r.placement,0)
  if pts and r.team_name:t[r.team_name]+=pts
  try: roster=json.loads(r.players_json or '[]')
  except Exception: roster=[]
  for n in roster:
   if pts and n:p[n]+=pts
 return {'teams':sorted(t.items(),key=lambda x:(-x[1],x[0].lower())),'players':sorted(p.items(),key=lambda x:(-x[1],x[0].lower()))}
