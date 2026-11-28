"""Generate all audio with edge-tts (Microsoft neural voices), cache by hash of (voice,rate,text). Re-encode to small mono MP3."""
import asyncio,hashlib,json,os,subprocess,sys,glob
sys.path.insert(0,os.path.dirname(__file__))
import edge_tts
U='/workspace/spanish/ultimate'; W=U+'/work'; A=W+'/audio'; os.makedirs(A,exist_ok=True)
VF='es-MX-DaliaNeural'; VM='es-MX-JorgeNeural'; VES='es-ES-AlvaroNeural'
def key(voice,rate,text): return hashlib.sha1(f'{voice}|{rate}|{text}'.encode()).hexdigest()[:14]
def jobs():
    import pron,verbs
    J={}
    def add(text,voice=VF,rate='-10%'):
        k=key(voice,rate,text); J[k]=(text,voice,rate); return k
    words=json.load(open(W+'/words.json'))['cards']
    sents=load_sentences()
    for c in words:
        add(', '.join([c['es']]+c['alt']))
        for i,s in enumerate(sents.get(c['id'],[])): add(s,VF if i!=1 else VM,'-5%')
    for p in pron.S:
        for e in p['ex']: add(e,VF,'-15%')
        if p.get('drill'): add(p['drill'].replace(' — ',', '),VF,'-25%')
        for e in p.get('spain',[]): add(e,VES,'-15%')
    for g,_,pairs in pron.PAIRS:
        for a,b in pairs: add(a,VF,'-15%'); add(b,VF,'-15%')
    for a,b in pron.SAME: add(a,VF,'-15%'); add(b,VF,'-15%')
    vd=verbs.data()
    for v in vd['verbs']:
        add(v['inf'])
        for t in vd['tenses']:
            for pi,f in enumerate(v['forms'][t['id']]): add(f"{vd['pronsay'][pi]} {f}",VF,'-10%')
            add(v['ex'][t['id']],VM,'-5%')
    return J
def load_sentences():
    words=json.load(open(W+'/words.json'))['cards']; byid={c['id']:c for c in words}
    out={}
    for f in sorted(glob.glob(U+'/data/sentences/*.txt')):
        for l in open(f,encoding='utf-8'):
            p=[x.strip() for x in l.rstrip('\n').split('|')]
            if len(p)<2 or p[0] not in byid: continue
            out.setdefault(p[0],[]).extend([x for x in p[1:] if x])
    res={}
    for cid,c in byid.items():
        lst=[c['ex']]+out.get(cid,[]) if c.get('ex') else out.get(cid,[])
        seen=[];[seen.append(s) for s in lst if s and s not in seen]
        res[cid]=seen
    return res
sem=asyncio.Semaphore(8)
async def one(k,text,voice,rate):
    out=f'{A}/{k}.mp3'
    if os.path.exists(out) and os.path.getsize(out)>500: return True
    raw=f'{A}/{k}.raw.mp3'
    async with sem:
        for t in range(5):
            try:
                await edge_tts.Communicate(text,voice,rate=rate).save(raw)
                if os.path.getsize(raw)<500: raise Exception('tiny')
                break
            except Exception as e:
                await asyncio.sleep(2+t*3)
        else:
            print('FAIL',k,text,flush=True); return False
    p=await asyncio.create_subprocess_exec('ffmpeg','-y','-loglevel','error','-i',raw,'-af','silenceremove=start_periods=1:start_silence=0.05:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_silence=0.1:start_threshold=-50dB,areverse','-ac','1','-ar','24000','-b:a','32k',out)
    await p.wait(); os.remove(raw); return True
async def main():
    J=jobs(); print('jobs',len(J),flush=True)
    json.dump({k:v for k,v in J.items()},open(W+'/audio_jobs.json','w'),ensure_ascii=False)
    todo=[(k,*v) for k,v in J.items() if not os.path.exists(f'{A}/{k}.mp3')]
    print('todo',len(todo),flush=True)
    n=0
    for i in range(0,len(todo),200):
        r=await asyncio.gather(*[one(*x) for x in todo[i:i+200]]); n+=sum(r)
        print('done',i+len(r),flush=True)
if __name__=='__main__': asyncio.run(main())
