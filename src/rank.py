"""Rank photo candidates per card with CLIP, apply manual overrides, write work/picks.json.
Overrides: data/image_overrides.txt   lines:  card_id|k            (use candidate k from work/cands/<id>.json)
                                               card_id|emoji        (use the OpenMoji icon instead of a photo)
                                               card_id|URL|license|creator|source page|title   (any other licensed photo)"""
import json,os,re,sys,glob,io,requests,torch
from PIL import Image
U='/workspace/spanish/ultimate'; W=U+'/work'
cards={c['id']:c for c in json.load(open(W+'/words.json'))['cards']}
cache_p=W+'/clip_scores.json'; cache=json.load(open(cache_p)) if os.path.exists(cache_p) else {}
def clean(en): return re.sub(r'\(.*?\)','',en).replace('to ','',1 if en.startswith('to ') else 0).split(',')[0].split('/')[0].strip()
need=[]
for f in sorted(glob.glob(W+'/cands/*.json')):
    d=json.load(open(f)); cid=d['id']
    if cid not in cards or cards[cid]['kind']!='photo': continue
    for k,x in enumerate(d['cands']):
        p=f"{W}/img/{cid}_{k}.jpg"
        if os.path.exists(p) and f"{cid}_{k}" not in cache: need.append((cid,k,p))
if need:
    import open_clip
    m,_,pre=open_clip.create_model_and_transforms('ViT-B-32',pretrained='laion2b_s34b_b79k'); tok=open_clip.get_tokenizer('ViT-B-32'); m.eval()
    JUNK=['a map','a diagram','text document','a logo','a chart','a coat of arms','a blurry photo','a drawing with text','a book cover','a stamp']
    with torch.no_grad():
        jt=m.encode_text(tok(JUNK)); jt/=jt.norm(dim=-1,keepdim=True)
        tcache={}
        for i in range(0,len(need),32):
            batch=need[i:i+32]; ims=[]
            for cid,k,p in batch:
                try: ims.append(pre(Image.open(p).convert('RGB')))
                except Exception: ims.append(pre(Image.new('RGB',(224,224))))
            ie=m.encode_image(torch.stack(ims)); ie/=ie.norm(dim=-1,keepdim=True)
            for j,(cid,k,p) in enumerate(batch):
                c=cards[cid]
                if cid not in tcache:
                    pr=[f"a photo of {clean(c['en'])}",f"a photo of {c['q']}"]
                    t=m.encode_text(tok(pr)); t/=t.norm(dim=-1,keepdim=True); tcache[cid]=t
                s=(ie[j:j+1]@tcache[cid].T).squeeze(0).tolist(); jk=(ie[j:j+1]@jt.T).max().item()
                cache[f"{cid}_{k}"]=dict(s=max(s),junk=jk)
            print('clip',i,len(need),flush=True)
    json.dump(cache,open(cache_p,'w'))
ov={}
for l in open(U+'/data/image_overrides.txt',encoding='utf-8'):
    l=l.strip()
    if l and not l.startswith('#'): p=l.split('|'); ov[p[0]]=p[1:]
picks={}; low=[]
os.makedirs(W+'/img_manual',exist_ok=True)
for f in sorted(glob.glob(W+'/cands/*.json')):
    d=json.load(open(f)); cid=d['id']
    if cid not in cards: continue
    best=None
    if cid in ov:
        o=ov[cid]
        if o[0]=='emoji': continue
        if o[0].isdigit():
            k=int(o[0]); x=d['cands'][k]; best=(9,k,x)
        else:
            url,lic,cre,page,title=(o+['']*5)[:5]; p=f"{W}/img_manual/{cid}.jpg"
            if not os.path.exists(p):
                r=requests.get(url,headers={'User-Agent':'FotosYPalabras/2.0 (personal offline Spanish flashcards)'},timeout=30); r.raise_for_status()
                im=Image.open(io.BytesIO(r.content)).convert('RGB'); im.thumbnail((640,640)); im.save(p,'JPEG',quality=88)
            picks[cid]=dict(file=p,src='manual',title=title,creator=cre,license=lic,license_url='',page=page,score=9,k=-1); continue
    else:
        for k,x in enumerate(d['cands']):
            sc=cache.get(f"{cid}_{k}")
            if not sc or not os.path.exists(f"{W}/img/{cid}_{k}.jpg"): continue
            v=sc['s']-0.35*max(0,sc['junk']-0.2)+(0.02 if x.get('enwiki') else 0)
            if best is None or v>best[0]: best=(v,k,x)
    if best:
        v,k,x=best
        picks[cid]=dict(file=f"{W}/img/{cid}_{k}.jpg",src=x.get('src'),title=x.get('title',''),creator=x.get('creator',''),license=x.get('license',''),license_url=x.get('license_url',''),page=x.get('page',''),score=round(v,3),k=k)
        if v<0.22 and cid not in ov: low.append(cid)
json.dump(picks,open(W+'/picks.json','w'),ensure_ascii=False,indent=0)
json.dump(low,open(W+'/lowconf.json','w'))
print('picks',len(picks),'low confidence',len(low))
