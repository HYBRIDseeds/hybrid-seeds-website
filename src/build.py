"""Build the app.  python3 build.py            -> app/index.html + app/media/  (folder / website version)
                    python3 build.py --single   -> Fotos-y-Palabras-ULTIMATE.html (everything embedded)
                    python3 build.py --phone    -> Fotos-y-Palabras-PHONE.html (same app, smaller media, under 24 MB)"""
import json,os,sys,base64,io,re,csv,html,hashlib,datetime
sys.path.insert(0,os.path.dirname(__file__))
from PIL import Image
import pron,verbs
sys.path.append("/workspace/spanish")
from make_audio import key as akey, load_sentences, VF,VM,VES
U='/workspace/spanish/ultimate'; W=U+'/work'; SRC=U+'/src'
SINGLE='--single' in sys.argv or '--phone' in sys.argv
PHONE='--phone' in sys.argv
OUT=U+('' if SINGLE else '/app'); MED=U+'/app/media'
os.makedirs(MED,exist_ok=True)
media={}   # key -> bytes (single) or written file
def put(name,data):
    if SINGLE:
        if name.endswith('.mp3'): mime='audio/mpeg'
        elif name.endswith(('.ogg','.opus')): mime='audio/ogg;codecs=opus'
        elif name.endswith('.webm'): mime='audio/webm;codecs=opus'
        elif name.endswith('.webp'): mime='image/webp'
        else: mime='image/png'
        media[name]='data:%s;base64,%s'%(mime,base64.b64encode(data).decode())
    else:
        p=f'{MED}/{name}'
        if not os.path.exists(p) or os.path.getsize(p)!=len(data): open(p,'wb').write(data)
        media[name]=1
    return name
def audio(text,voice=VF,rate='-10%'):
    k=akey(voice,rate,text)
    if PHONE:
        p=f'{W}/audio_phone/{k}.ogg'
        if not os.path.exists(p):
            mp=f'{W}/audio/{k}.mp3'
            if not os.path.exists(mp): MISSING_AUDIO.append(text); return None
            import subprocess
            r=subprocess.run(['ffmpeg','-y','-i',mp,'-ac','1','-ar','16000','-c:a','libopus','-b:a','12k','-vbr','on','-compression_level','10','-application','voip','-frame_duration','60',p],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            if r.returncode or not os.path.exists(p): MISSING_AUDIO.append(text); return None
        return put(f'a{k}.ogg',open(p,'rb').read())
    p=f'{W}/audio/{k}.mp3'
    if not os.path.exists(p): MISSING_AUDIO.append(text); return None
    return put(f'a{k}.mp3',open(p,'rb').read())
MISSING_AUDIO=[];NOPHOTO=[]
if PHONE: IMG_PX,IMG_Q=320,43
elif SINGLE: IMG_PX,IMG_Q=360,62
else: IMG_PX,IMG_Q=480,72
def webp(path_or_im,px=IMG_PX,q=IMG_Q,square=True):
    im=Image.open(path_or_im) if isinstance(path_or_im,str) else path_or_im
    im=im.convert('RGB')
    if square:
        w,h=im.size;s=min(w,h);l=(w-s)//2;t=max(0,(h-s)//2 - (h-s)//8)  # slight upward bias keeps heads/tops
        im=im.crop((l,t,l+s,t+s))
    im.thumbnail((px,px),Image.LANCZOS); b=io.BytesIO(); im.save(b,'WEBP',quality=q,method=6); return b.getvalue()
def main():
    WD=json.load(open(W+'/words.json')); cards=WD['cards']
    sents=load_sentences()
    picks=json.load(open(W+'/picks.json')) if os.path.exists(W+'/picks.json') else {}
    om=json.load(open(W+'/openmoji_imgs.json'))
    from picmap import M as FFPIC
    ICONS={}
    for l in open(U+'/data/icons.txt',encoding='utf-8'):
        if l.strip() and not l.startswith('#'): a,b_=l.rstrip('\n').split('|',1); ICONS[a]=b_.strip()
    def emo_keys(v):
        out=[]
        for tok in v.split():
            cps=[f"{ord(c):X}".zfill(4) for c in tok]
            cands=['-'.join(cps),'-'.join(c for c in cps if c!='FE0F')]
            hit=next((c for c in cands if c in om),None)
            if not hit: hit=fetch_om(cands,om)
            if hit: out.append(hit)
            else: print('NO ICON',tok,cands)
        return out
    lic_rows=[]; out=[]; nphoto=0
    for c in cards:
        o=dict(id=c['id'],cat=c['cat'],es=c['es'],alt=c['alt'],g=c['g'],pos=c['pos'],pr=c['pr'],kind=c['kind'],b=c['b'],f=c['f'])
        if 'val' in c: o['val']=c['val']
        o['a']=audio(', '.join([c['es']]+c['alt']))
        o['s']=[dict(t=s,a=audio(s,VF if i!=1 else VM,'-5%')) for i,s in enumerate(sents.get(c['id'],[]))]
        if c['kind']=='photo':
            p=picks.get(c['id'])
            if c['id'] not in ICONS and p and p.get('file') and os.path.exists(p['file']):
                o['img']=put(f"i{c['id']}.webp",webp(p['file'])); nphoto+=1
                o['credit']=f"{p.get('title','')[:80]} · {p.get('creator','') or 'unknown'} · {p.get('license','')} · {p.get('page','')}"
                lic_rows.append([' '.join(str(v).split()) for v in [c['id'],c['es'],p.get('src',''),p.get('title',''),p.get('creator',''),p.get('license',''),p.get('license_url',''),p.get('page','')]])
            else:
                # fallback to an OpenMoji icon from the old app (only if no usable photo)
                v=ICONS.get(c['id']) or (FFPIC.get(c['f'][0],'') if c['f'] else '')
                ks=emo_keys(v) if v and not v.startswith('#') else []
                if ks: o['kind']='emoji'; o['emo']=[putom(k,om) for k in ks]; NOPHOTO.append(c['id'])
        if c['kind']=='emoji':
            ks=emo_keys(c.get('val') or '')
            o['emo']=[putom(k,om) for k in ks]
        out.append(o)
    # pronunciation
    def excard(w):
        lw=w.lower()
        for c in out:
            forms=[c['es']]+c['alt']
            if c['kind'] in('photo',) and c.get('img') and any(f.lower()==lw or re.sub(r'^(el|la|los|las) ','',f.lower())==lw for f in forms): return c['id']
        return None
    P=[]
    for p in pron.S:
        q=dict(p); q['exw']=[dict(t=e,card=excard(e),a=audio(e,VF,'-15%')) for e in p['ex']]
        if p.get('drill'): q['drill_a']=audio(p['drill'].replace(' — ',', '),VF,'-25%')
        if p.get('spain'): q['spain_a']=[audio(e,VES,'-15%') for e in p['spain']]
        P.append(q)
    pairs=[dict(name=g,desc=d,pairs=[dict(w=[dict(t=a,a=audio(a,VF,'-15%')),dict(t=b,a=audio(b,VF,'-15%'))]) for a,b in ps]) for g,d,ps in pron.PAIRS]
    same=[[dict(t=a,a=audio(a,VF,'-15%')),dict(t=b,a=audio(b,VF,'-15%'))] for a,b in pron.SAME]
    vd=verbs.data()
    for v in vd['verbs']:
        v['audio']={t['id']:[audio(f"{vd['pronsay'][i]} {f}",VF,'-10%') for i,f in enumerate(v['forms'][t['id']])] for t in vd['tenses']}
        v['exa']={t['id']:audio(v['ex'][t['id']],VM,'-5%') for t in vd['tenses']}
    ver=datetime.datetime.now().strftime('%Y.%m.%d-%H%M')
    data=dict(version=ver,words=out,cats=WD['cats'],pron=dict(sounds=P,pairs=pairs,same=same),verbs=vd)
    shell=open(SRC+'/shell.html').read()
    js=open(SRC+'/app.js').read(); css=open(SRC+'/app.css').read()
    page=shell.replace('/*CSS*/',css).replace('/*DATA*/','window.APPDATA='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';')
    page=page.replace('/*MEDIA*/','window.MEDIA='+json.dumps(media,separators=(',',':'))+';' if SINGLE else '').replace('/*JS*/',js)
    fn=OUT+('/Fotos-y-Palabras-PHONE.html' if PHONE else '/Fotos-y-Palabras-ULTIMATE.html' if SINGLE else '/index.html')
    open(fn,'w',encoding='utf-8').write(page)
    # licenses + per-card image source list (for easy swaps)
    with open(U+'/app/image_sources.csv','w',newline='',encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(['card_id','spanish','source','title','creator','license','license_url','page']); w.writerows(lic_rows)
    L=["Fotos y Palabras · Ultimate — credits and licenses","",
       "PHOTOS: from Wikimedia Commons and Openverse, each under CC0 / Public Domain / CC BY / CC BY-SA (see list below; images were cropped, resized and converted to WebP).",
       "ICONS (a few abstract words): OpenMoji, https://openmoji.org, CC BY-SA 4.0.",
       "AUDIO: synthesized with Microsoft Edge neural text-to-speech voices es-MX-DaliaNeural, es-MX-JorgeNeural, es-ES-AlvaroNeural (via edge-tts), for personal study.",
       "WORD LISTS: Fluent Forever 625 Base Word List (Gabriel Wyner, fluent-forever.com) and the Briston 600 Vocabulary Cards Spanish Edition card order/words (owner's own physical card set). Example sentences and pronunciation guides are original.",
       "","PHOTO ATTRIBUTION (card id | word | title | creator | license | source page)",""]
    for r in lic_rows: L.append(f"{r[0]} | {r[1]} | {r[3]} | {r[4] or 'unknown'} | {r[5]} {r[6]} | {r[7]}")
    open(U+'/app/LICENSES.txt','w',encoding='utf-8').write('\n'.join(L))
    print('written',fn,round(os.path.getsize(fn)/1e6,1),'MB; cards',len(out),'photos',nphoto,'media',len(media),'missing audio',len(MISSING_AUDIO))
    print('photo cards using icon fallback:',len(NOPHOTO),NOPHOTO[:20])
    if MISSING_AUDIO: print('missing sample',MISSING_AUDIO[:5])
OMS={}
def fetch_om(cands,om):
    import requests
    for k in cands:
        try:
            r=requests.get(f'https://raw.githubusercontent.com/hfg-gmuend/openmoji/master/color/618x618/{k}.png',timeout=30)
            if r.status_code!=200: continue
            im=Image.open(io.BytesIO(r.content)); im.thumbnail((240,240)); b=io.BytesIO(); im.save(b,'PNG',optimize=True)
            om[k]='data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
            json.dump(om,open(W+'/openmoji_imgs.json','w')); return k
        except Exception as e: print('om err',k,e)
    return None
def putom(k,om):
    data=base64.b64decode(om[k].split(',',1)[1])
    if PHONE:
        im=Image.open(io.BytesIO(data)).convert('RGBA'); im.thumbnail((160,160),Image.LANCZOS)
        b=io.BytesIO(); im.save(b,'WEBP',quality=70,method=6)
        return put(f'o{k}.webp',b.getvalue())
    ext='webp' if om[k].startswith('data:image/webp') else 'png'
    return put(f'o{k}.{ext}',data)
if __name__=='__main__': main()
