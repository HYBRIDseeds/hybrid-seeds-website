"""Collect licensed photo candidates per card: Wikidata P18 (curated), Openverse (CC, English query), Commons search (Spanish query).
Writes work/cands/<id>.json and downloads thumbs to work/img/<id>_<k>.jpg. Idempotent / resumable."""
import json,os,re,sys,time,requests,hashlib,io,threading
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
U='/workspace/spanish/ultimate'; W=U+'/work'
os.makedirs(W+'/cands',exist_ok=True); os.makedirs(W+'/img',exist_ok=True)
S=requests.Session(); S.headers['User-Agent']='FotosYPalabras/2.0 (personal offline Spanish flashcards; contact gavin-bot@local) python-requests'
OK_LIC=re.compile(r'^(cc0|pdm|by|by-sa|public domain|cc by|cc-by|cc by-sa|cc-by-sa|cc zero|pd)',re.I)
BAD_DESC=re.compile(r'city in|town in|city of|capital of|county|river in|district|human settlement|film|album|song|band|village|surname|given name|disambiguation|journal|company|episode|novel by|video game|painting by|single by|television series|rapper|singer|footballer|municipality|commune|ship launched|asteroid|genus of|family name|magazine published',re.I)
_hl={};_hlock=threading.Lock()
def throttle(url):
    host=url.split('/')[2]
    gap={'commons.wikimedia.org':2.0,'www.wikidata.org':2.0,'en.wikipedia.org':2.0,'api.openverse.org':0.8,'live.staticflickr.com':0.4,'upload.wikimedia.org':1.0}.get(host,0)
    if not gap: return
    while True:
        with _hlock:
            now=time.time(); nxt=_hl.get(host,0)
            if now>=nxt: _hl[host]=now+gap; return
            w=nxt-now
        time.sleep(w)
def get(url,params=None,tries=4,timeout=30,sleep429=20):
    err=None
    for t in range(tries):
        throttle(url)
        try:
            r=S.get(url,params=params,timeout=timeout)
            if r.status_code in(403,429) and 'staticflickr' in url and t+1<tries:
                time.sleep(5*(t+1)); continue
            if r.status_code==429:
                print('429',url[:80],flush=True); time.sleep(sleep429*(t+1)); continue
            r.raise_for_status(); return r
        except Exception as e:
            err=e; time.sleep(2*(t+1))
    raise err
def commons_info(titles,width=480,host='commons.wikimedia.org'):
    r=get(f'https://{host}/w/api.php',dict(action='query',format='json',titles='|'.join(titles),prop='imageinfo',
        iiprop='url|extmetadata|size|mime',iiurlwidth=width))
    out=[]
    for p in r.json().get('query',{}).get('pages',{}).values():
        ii=(p.get('imageinfo') or [None])[0]
        if not ii: continue
        if ii.get('mime') not in('image/jpeg','image/png','image/webp','image/svg+xml','image/gif'): continue
        md=ii.get('extmetadata',{})
        lic=md.get('LicenseShortName',{}).get('value','')
        artist=re.sub('<[^>]+>','',md.get('Artist',{}).get('value','')).strip()
        out.append(dict(src='commons',title=p['title'],thumb=ii.get('thumburl'),page=ii.get('descriptionurl'),license=lic,
                        license_url=md.get('LicenseUrl',{}).get('value',''),creator=artist[:120],w=ii.get('width'),h=ii.get('height'),mime=ii.get('mime')))
    return out
def wikidata(term):
    r=get('https://www.wikidata.org/w/api.php',dict(action='wbsearchentities',search=term,language='en',format='json',limit=5,type='item'))
    for it in r.json().get('search',[]):
        if BAD_DESC.search(it.get('description','')): continue
        c=get('https://www.wikidata.org/w/api.php',dict(action='wbgetclaims',entity=it['id'],property='P18',format='json')).json()
        cl=c.get('claims',{}).get('P18')
        if cl:
            fn=cl[0]['mainsnak']['datavalue']['value']
            inf=commons_info(['File:'+fn])
            for x in inf: x['wd']=it['id']; x['wd_desc']=it.get('description','')
            return inf[:1]
        return []
    return []
def enwiki(title):
    r=get('https://en.wikipedia.org/w/api.php',dict(action='query',format='json',titles=title,prop='pageimages',piprop='name',redirects=1))
    for p in r.json().get('query',{}).get('pages',{}).values():
        nm=p.get('pageimage')
        if nm:
            inf=commons_info(['File:'+nm])
            for x in inf: x['enwiki']=p.get('title')
            return inf
    return []
WM={}
def prefetch_wm(cards):
    global WM
    p=W+'/wm_map.json'
    if os.path.exists(p): WM=json.load(open(p))
    titles=sorted({clean_en(c['en']) for c in cards if c['pos']=='noun' and c['cat']!='Países'} - set(WM))
    if not titles: print('wm map cached',flush=True); return
    t2img=json.load(open(W+'/t2img.json')) if os.path.exists(W+'/t2img.json') else {}
    titles=[t for t in titles if t not in t2img]
    for i in range(0,len(titles),20):
        ch=titles[i:i+20]
        r=get('https://en.wikipedia.org/w/api.php',dict(action='query',format='json',titles='|'.join(ch),prop='pageimages',piprop='name',redirects=1)).json()
        q=r.get('query',{}); m={t:t for t in ch}
        for n in q.get('normalized',[]):
            for k,v in m.items():
                if v==n['from']: m[k]=n['to']
        for n in q.get('redirects',[]):
            for k,v in m.items():
                if v==n['from']: m[k]=n['to']
        pim={p['title']:p.get('pageimage') for p in q.get('pages',{}).values()}
        for k,v in m.items(): t2img[k]=(v,pim.get(v))
        print('wm chunk',i,flush=True)
    json.dump(t2img,open(W+'/t2img.json','w'),ensure_ascii=False)
    files=sorted({f for _,f in t2img.values() if f})
    info={}
    for i in range(0,len(files),25):
        try:
            for x in commons_info(['File:'+f for f in files[i:i+25]],host='en.wikipedia.org'):
                info[x['title'][5:]]=x
        except Exception as e: print('info err',i,e,flush=True)
        print('info chunk',i,len(info),flush=True)
    for k,(page,f) in t2img.items():
        x=info.get(f.replace('_',' ')) if f else None
        if x: x=dict(x,page=(x.get('page') or '').replace('en.wikipedia.org/wiki/File:','commons.wikimedia.org/wiki/File:'))
        WM[k]=dict(x,enwiki=page) if x else None
    json.dump(WM,open(p,'w'),ensure_ascii=False,indent=0)
    print('wm prefetch done',len(WM),sum(1 for v in WM.values() if v),flush=True)
def openverse(q,n=6):
    r=get('https://api.openverse.org/v1/images/',dict(q=q,license='cc0,pdm,by,by-sa',page_size=10,mature='false',extension='jpg,png'))
    out=[]
    for x in r.json().get('results',[]):
        w,h=x.get('width') or 0,x.get('height') or 0
        if w and h and (w/h>2.2 or h/w>2.2): continue
        out.append(dict(src='openverse',title=x.get('title',''),thumb=x.get('url'),page=x.get('foreign_landing_url'),license=('CC '+x['license'].upper()+' '+(x.get('license_version') or '')).strip(),
                        license_url=x.get('license_url',''),creator=(x.get('creator') or '')[:120],provider=x.get('provider'),w=w,h=h))
        if len(out)>=n: break
    return out
def commons_search(q,n=3):
    r=get('https://commons.wikimedia.org/w/api.php',dict(action='query',format='json',list='search',srsearch=q+' filetype:bitmap',srnamespace=6,srlimit=8))
    titles=[x['title'] for x in r.json().get('query',{}).get('search',[])]
    if not titles: return []
    inf=commons_info(titles)
    order={t:i for i,t in enumerate(titles)}; inf.sort(key=lambda x:order.get(x['title'],99))
    return [x for x in inf if x['w'] and x['h'] and max(x['w']/x['h'],x['h']/x['w'])<2.2][:n]
def wm_thumb(url,w=500):
    url=url.split('?')[0]
    m=re.match(r'https://upload\.wikimedia\.org/wikipedia/commons/([0-9a-f])/([0-9a-f]{2})/([^/]+)$',url)
    if not m: return url
    fn=m.group(3); ext=fn.rsplit('.',1)[-1].lower()
    return f'https://upload.wikimedia.org/wikipedia/commons/thumb/{m.group(1)}/{m.group(2)}/{fn}/{w}px-{fn}'+('.png' if ext in('svg','tif','tiff') else '')
def download(url,path):
    if os.path.exists(path): return True
    url=wm_thumb(url)
    if 'staticflickr.com' in url:
        url=re.sub(r'_[bkhol]\.jpg$','_z.jpg',url); throttle(url)
        import subprocess
        data=subprocess.run(['curl','-sf','--max-time','20',url],capture_output=True).stdout
        if not data: raise Exception('curl failed')
    else:
        data=get(url,tries=3,timeout=20,sleep429=5).content
    im=Image.open(io.BytesIO(data)).convert('RGBA'); bg=Image.new('RGBA',im.size,(255,255,255,255)); bg.alpha_composite(im); im=bg.convert('RGB')
    im.thumbnail((640,640)); im.save(path,'JPEG',quality=85); return True
def clean_en(en): return re.sub(r'\(.*?\)','',en).split(',')[0].split('/')[0].strip()
ov_lock=threading.Lock(); last=[0]
def ov_throttled(q):
    with ov_lock:
        dt=time.time()-last[0]
        if dt<1.0: time.sleep(1.0-dt)
        last[0]=time.time()
    return openverse(q)
def process(c,force=False):
    f=f"{W}/cands/{c['id']}.json"
    if os.path.exists(f) and not force:
        d=json.load(open(f))
    else:
        d=dict(id=c['id'],es=c['es'],en=c['en'],q=c['q'],cands=[])
        if c['cat']=='Países':
            d['cands']+=commons_search('Flag of '+c['en']+' svg',2) if False else []
            fn={'United States':'Flag of the United States.svg','United Kingdom':'Flag of the United Kingdom.svg','China':"Flag of the People's Republic of China.svg",'South Korea':'Flag of South Korea.svg'}.get(c['en'],'Flag of '+c['en']+'.svg')
            d['cands']+=commons_info(['File:'+fn])
        else:
            if c['pos'] in('noun',) :
                x=WM.get(clean_en(c['en']))
                if x: d['cands'].append(x)
            try: d['cands']+=ov_throttled(c['q'])
            except Exception as e: print('ov err',c['id'],e)
        json.dump(d,open(f,'w'),ensure_ascii=False,indent=1)
    for k,x in enumerate(d['cands']):
        p=f"{W}/img/{c['id']}_{k}.jpg"
        if x.get('dlfail') and ('403' in x['dlfail'] or 'err' in x['dlfail'] or 'Connection' in x['dlfail'] or 'curl' in x['dlfail'] or '429' in x['dlfail'] or 'thumbnail sizes' in x['dlfail']): x.pop('dlfail')
        if k<6 and x.get('thumb') and not os.path.exists(p) and not x.get('dlfail'):
            try: download(x['thumb'],p)
            except Exception as e: x['dlfail']=str(e)[:80]
    json.dump(d,open(f,'w'),ensure_ascii=False,indent=1)
    return c['id'],len(d['cands'])
if __name__=='__main__':
    cards=json.load(open(W+'/words.json'))['cards']
    todo=[c for c in cards if c['kind']=='photo']
    if len(sys.argv)>1: todo=[c for c in todo if c['id'] in sys.argv[1:]]
    prefetch_wm(todo)
    with ThreadPoolExecutor(16) as ex:
        for i,(cid,n) in enumerate(ex.map(process,todo)):
            print(i,cid,n,flush=True)
