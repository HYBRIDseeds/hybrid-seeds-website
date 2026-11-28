"""Triple-check: data integrity + headless browser tests. python3 test_ultimate.py [path-to-html]"""
import json,os,re,sys,unicodedata,datetime
from playwright.sync_api import sync_playwright
U='/workspace/spanish/ultimate'
HTML=sys.argv[1] if len(sys.argv)>1 and not sys.argv[1].startswith('-') else U+'/app/index.html'
RES=[];FAILS=[]
def ok(name,cond,detail=''):
    RES.append((name,bool(cond),detail));
    if not cond: FAILS.append(name)
    print(('PASS ' if cond else 'FAIL ')+name+(' — '+str(detail) if detail else ''),flush=True)
def media_exists(k,MEDIA):
    return bool(k) and (k in MEDIA or os.path.exists(os.path.join(os.path.dirname(HTML),'media',k)))
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':390,'height':844},accept_downloads=True)
    pg=ctx.new_page(); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text) if m.type=='error' and 'media/' not in m.text else None)
    pg.on('dialog',lambda d:d.accept())
    pg.goto('file://'+HTML); pg.wait_for_timeout(1200)
    D=pg.evaluate('window.APPDATA'); MEDIA=pg.evaluate('window.MEDIA||{}')
    W=D['words']
    # ---------- data ----------
    ok('word count >= 1000',len(W)>=1000,len(W))
    noimg=[c['id'] for c in W if not((c['kind']=='photo' and c.get('img')) or (c['kind']=='emoji' and c.get('emo')) or c['kind'] in('num','color','day','month'))]
    ok('every card has a picture',not noimg,f"{len(noimg)} missing {noimg[:8]}")
    bad=[k for c in W if c['kind'] in('photo',) and c.get('img') for k in [c['img']] if not media_exists(k,MEDIA)]+[k for c in W for k in (c.get('emo') or []) if not media_exists(k,MEDIA)]
    ok('every picture file exists',not bad,bad[:5])
    noaud=[c['id'] for c in W if not media_exists(c.get('a'),MEDIA)]
    ok('every word has audio',not noaud,f"{len(noaud)} {noaud[:8]}")
    s3=[c['id'] for c in W if len(c.get('s',[]))!=3]
    ok('every word has 3 example sentences',not s3,f"{len(s3)} {s3[:8]}")
    sa=[c['id'] for c in W for s in c.get('s',[]) if not media_exists(s.get('a'),MEDIA)]
    ok('every sentence has audio',not sa,f"{len(sa)} {sa[:8]}")
    dup=[c['id'] for c in W if len(set(x['t'] for x in c['s']))!=len(c['s'])]
    ok('the 3 sentences differ',not dup,dup[:5])
    noen=[c['id'] for c in W if c.get('en')]
    ok('no English on vocab cards (no en field shipped)',not noen,noen[:5])
    P=D['pron']
    ok('pronunciation sections >= 25',len(P['sounds'])>=25,len(P['sounds']))
    pa=[x['t'] for s in P['sounds'] for x in s['exw'] if not media_exists(x['a'],MEDIA)]+[x['t'] for g in P['pairs'] for pr in g['pairs'] for x in pr['w'] if not media_exists(x['a'],MEDIA)]
    ok('all pronunciation/pair audio exists',not pa,pa[:5])
    va=[v['inf'] for v in D['verbs']['verbs'] for t,ks in v['audio'].items() for k in ks+[v['exa'][t]] if not media_exists(k,MEDIA)]
    ok('all verb audio exists',not va,va[:5])
    # gender / article consistency
    art={'m':('el','un'),'f':('la','una'),'mp':('los','unos'),'fp':('las','unas')}
    gbad=[c['es'] for c in W if c['g'] in art and c['pos']=='noun' and c['kind'] not in('day','month') and not c['es'].split()[0].lower() in art[c['g']] and not (c['g']=='f' and c['es'].split()[0]=='el' and re.match(r'el (h?a|h?á)',c['es']))]
    ok('article matches gender on every noun',not gbad,gbad[:8])
    # ---------- UI flows ----------
    pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(800)
    for v in ['home','sounds','verbs','words','me','home']:
        pg.click(f'.tab[data-v={v}]'); pg.wait_for_timeout(300)
    ok('all tabs render with no JS errors',not errs,errs[:3])
    pg.click('#start'); pg.wait_for_timeout(400)
    front=pg.inner_text('#main')
    c0=pg.evaluate('APP.nextCard()')
    ok('front side shows no Spanish word / text',c0['es'].split()[-1] not in front,front[:80])
    pg.click('#show'); pg.wait_for_timeout(400)
    ok('back shows word + gender badge',c0['es'].split()[-1] in pg.inner_text('#main'))
    # ---------- SRS simulation over 40 days ----------
    r=pg.evaluate("""()=>{localStorage.clear();APP.load();const S=APP.S;const out={days:[],seq:{},ivls:{},errs:[]};const T0=Date.now();
      const first=APP.W[0].id; 
      for(let d=0;d<40;d++){window.__timeOffset=d*864e5+ (10-new Date().getHours())*36e5; // 10am each day
        let n=0,r=0,guard=0,seenNew=0;
        while(guard++<500){const c=APP.nextCard();if(!c)break;const s=APP.S.cards[c.id];
          // mimic UI: pick a sentence, store as last
          const si=APP.pickSentence(c);if(s&&si===s.ls&&c.s.length>1)out.errs.push('repeat sentence '+c.id);
          (out.seq[c.id]=out.seq[c.id]||[]).push(si);
          const wasNew=!s;if(wasNew)seenNew++;
          // learner: mostly good, 10% again
          const q=Math.random()<.1?1:3; window.__timeOffset+=2*6e4; const st=APP.grade(c,q); st.ls=si;
          if(wasNew)n++;else r++;
          if(c.id==first)(out.ivls[first]=out.ivls[first]||[]).push([d,q,st.ivl,st.step]);}
        out.days.push({d,newSeen:seenNew,reviews:r,streak:APP.streak(),cnt:APP.counts()});}
      window.__timeOffset=0;return out}""")
    days=r['days']
    ok('new cards per day never exceed 10',all(d['newSeen']<=10 for d in days),[d['newSeen'] for d in days][:10])
    ok('10 new cards introduced each day',all(d['newSeen']==10 for d in days))
    ok('everything due gets finished each day (queue empties)',all(d['cnt']['due']==0 and d['cnt']['nw']==0 for d in days))
    ok('reviews come back on later days',sum(d['reviews'] for d in days[5:])>0,[d['reviews'] for d in days][:12])
    ok('streak counts consecutive days',days[-1]['streak']==40,days[-1]['streak'])
    ok('no sentence repeats twice in a row',not r['errs'],r['errs'][:5])
    multi=[v for v in r['seq'].values() if len(v)>=4]
    ok('sentence rotation uses all 3 sentences',any(len(set(v))==3 for v in multi),list(r['seq'].values())[:3])
    print('   first-card history (day, grade, interval days, step):',r['ivls'])
    ivl=pg.evaluate("""()=>{localStorage.clear();APP.load();window.__timeOffset=0;const c=APP.W[5];const L=[];
      for(const q of [3,3,3,3,3,3]){const s=APP.grade(c,q);L.push([s.step,s.ivl,Math.round((s.due-Date.now()-window.__timeOffset)/6e4)]);window.__timeOffset=s.due-Date.now()+1000}
      const s=APP.grade(c,1);L.push(['lapse',s.step,s.lapses,Math.round((s.due-Date.now()-window.__timeOffset)/6e4)]);window.__timeOffset=0;return L}""")
    print('   Good x6 then Again:',ivl)
    steps=[x for x in ivl[:6]]
    ok('learning steps 1m → 10m → graduate',steps[0][0]==1 and 9<=steps[0][2]<=11 and steps[1][0]==-1,steps[:2])
    ok('intervals grow with each Good',all(steps[i+1][1]>steps[i][1] for i in range(2,5)),[s[1] for s in steps])
    ok('Again on a review = lapse, relearn in 10 min',ivl[6][0]=='lapse' and ivl[6][1]==0 and 9<=ivl[6][3]<=11,ivl[6])
    # day rollover at 4am
    roll=pg.evaluate("""()=>{const d=new Date();d.setHours(3,30,0,0);const a=APP.dayKey(d.getTime());d.setHours(4,30);const b=APP.dayKey(d.getTime());return [a,b]}""")
    ok('day rolls over at 4am',roll[0]!=roll[1],roll)
    # persistence across reload (real timestamps in localStorage)
    pg.evaluate("APP.save()"); n1=pg.evaluate("Object.keys(APP.S.cards).length"); pg.reload(); pg.wait_for_timeout(800)
    n2=pg.evaluate("Object.keys(APP.S.cards).length")
    ok('progress survives reload',n1==n2 and n1>0,(n1,n2))
    # export / import
    pg.click('.tab[data-v=me]'); pg.wait_for_timeout(300)
    with pg.expect_download() as dl: pg.click('#exp')
    path=dl.value.path(); bk=json.load(open(path))
    ok('backup export downloads JSON with progress',len(bk['cards'])==n2,len(bk['cards']))
    pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(600)
    ok('cleared state',pg.evaluate("Object.keys(APP.S.cards).length")==0)
    pg.click('.tab[data-v=me]'); pg.wait_for_timeout(300); pg.set_input_files('#impf',path); pg.wait_for_timeout(800)
    ok('backup import restores progress',pg.evaluate("Object.keys(APP.S.cards).length")==n2)
    # category picker
    pg.evaluate("APP.S.cfg.cats=['Animales'];APP.save()")
    cs=pg.evaluate("(()=>{localStorage.removeItem('x');const out=new Set();for(let i=0;i<5;i++){const c=APP.nextCard();if(!c)break;out.add(c.cat);APP.grade(c,4)}return [...out]})()")
    ok('category filter limits cards',cs in (['Animales'],[]) ,cs)
    # old-app migration
    pg.evaluate("localStorage.clear();localStorage.setItem('ff625_v1',JSON.stringify({cards:{'1':{due:20000,ivl:5,ease:2.6,reps:3},'2':{due:20001,ivl:2}}}))"); pg.reload(); pg.wait_for_timeout(1500)
    ok('imports progress from the old 625 app',pg.evaluate("Object.keys(APP.S.cards).length")==2,pg.evaluate("Object.keys(APP.S.cards)"))
    # each study mode once more, plus pairs + verb drill, for errors
    pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(600)
    pg.click('#start'); pg.wait_for_timeout(300)
    for m in ['type','cloze','listen','say']:
        pg.click(f'.seg button[data-m={m}]'); pg.wait_for_timeout(300)
    pg.click('.seg button[data-m=type]'); pg.fill('#typ',c0['es']); pg.click('#chk'); pg.wait_for_timeout(300)
    t=pg.evaluate("(()=>{const c=APP.byId['b7'];return [APP.checkTyped('ir',c),APP.checkTyped('IR ',c),APP.checkTyped('comer',c)]})()")
    n=pg.evaluate("(()=>{const c=APP.W.find(w=>w.es=='el perro');return [APP.checkTyped('el perro',c),APP.checkTyped('perro',c),APP.checkTyped('la perro',c),APP.checkTyped('gato',c)]})()")
    a=pg.evaluate("(()=>{const c=APP.W.find(w=>/á|é|í|ó|ú/.test(w.es)&&w.pos=='noun');return [c.es,APP.checkTyped(c.es,c),APP.checkTyped(c.es.normalize('NFD').replace(/[\u0300-\u036f]/g,''),c)]})()")
    print('   typed checks:',t,n,a)
    ok('typing: exact = correct, wrong = wrong',t[0]['ok'] and t[1]['ok'] and not t[2]['ok'] and n[0]['ok'] and not n[3]['ok'])
    ok('typing: missing accent or article = correct with a note (Hard)',a[2]['ok'] and a[2].get('note') and n[1]['ok'] and n[1].get('note'))
    ok('no JS errors during all tests',not errs,errs[:5])
    b.close()
# ---------- spelling vs frequency list ----------
freq={}
for i,l in enumerate(open('/workspace/spanish/es_50k.txt',encoding='utf-8')):
    w=l.split()[0] if l.strip() else ''
    if w: freq.setdefault(w,i)
tok=lambda s:re.findall(r"[a-záéíóúüñ]+",s.lower())
unk={};
for c in W:
    for w in tok(' '.join([c['es']]+c['alt'])):
        if w not in freq: unk.setdefault(w,[]).append(c['id'])
sunk={}
for c in W:
    for s in c['s']:
        for w in tok(s['t']):
            if w not in freq: sunk.setdefault(w,[]).append(c['id'])
open(U+'/spelling_report.txt','w').write("Words on cards not in es_50k (check manually):\n"+'\n'.join(f"{k}\t{v}" for k,v in sorted(unk.items()))+"\n\nWords in sentences not in es_50k:\n"+'\n'.join(f"{k}\t{v}" for k,v in sorted(sunk.items())))
print(f'spelling: {len(unk)} card words and {len(sunk)} sentence words not in es_50k -> spelling_report.txt')
print('\nSUMMARY',len(RES)-len(FAILS),'/',len(RES),'passed', 'FAILED: '+', '.join(FAILS) if FAILS else '')
