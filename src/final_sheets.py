"""Contact sheets of every photo that will actually ship. Progress: work/review/final_done.json"""
import json,os
from sheet import pick_sheet
U='/workspace/spanish/ultimate';W=U+'/work';R=W+'/review/final'
os.makedirs(R,exist_ok=True)
cards=json.load(open(W+'/words.json'))['cards']
picks=json.load(open(W+'/picks.json'))
icons={l.split('|')[0] for l in open(U+'/data/icons.txt',encoding='utf-8') if '|' in l and not l.startswith('#')}
emo={l.split('|')[0] for l in open(U+'/data/image_overrides.txt',encoding='utf-8') if l.strip().endswith('|emoji')}
ids=[c['id'] for c in cards if c['kind']=='photo' and c['id'] in picks and c['id'] not in icons and c['id'] not in emo]
done=set(json.load(open(W+'/review/final_done.json'))) if os.path.exists(W+'/review/final_done.json') else set()
todo=[i for i in ids if i not in done]
by={c['id']:c for c in cards}
for f in os.listdir(R): os.remove(os.path.join(R,f))
N=48
for s in range(0,len(todo),N):
    ch=todo[s:s+N]
    pick_sheet([(f"{i} {by[i]['en'][:15]}",picks[i]['file']) for i in ch],f"{R}/s{s//N:02d}.png",T=150,cols=8)
    json.dump(ch,open(f"{R}/s{s//N:02d}.json",'w'))
print('shipping photos',len(ids),'to review',len(todo),'sheets',(len(todo)+N-1)//N)
