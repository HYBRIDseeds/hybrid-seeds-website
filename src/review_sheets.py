import json,sys
from sheet import pick_sheet
W='/workspace/spanish/ultimate/work'
words={c['id']:c for c in json.load(open(W+'/words.json'))['cards']}
picks=json.load(open(W+'/picks.json'))
ids=[c['id'] for c in json.load(open(W+'/words.json'))['cards'] if c['id'] in picks]
try: done=set(json.load(open(W+'/review/done.json')))
except Exception: done=set()
todo=[i for i in ids if i not in done]
N=56
for s in range(0,len(todo),N):
    ch=todo[s:s+N]
    pick_sheet([(f"{i} {words[i]['en'][:16]}",picks[i]['file']) for i in ch],f"{W}/review/sheet_{s//N:02d}.png",T=140,cols=8)
    json.dump(ch,open(f"{W}/review/sheet_{s//N:02d}.json",'w'))
print(len(todo),'to review in',(len(todo)+N-1)//N,'sheets')
