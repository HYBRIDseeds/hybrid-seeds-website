import csv,re,glob,os,unicodedata
ROOT='/workspace/spanish'
U=ROOT+'/ultimate'
ART=('el ','la ','los ','las ','un ')
def strip_art(s):
    s=s.strip()
    for a in ART:
        if s.lower().startswith(a): return s[len(a):]
    return s
def norm(s):
    return strip_art(s.lower().strip()).strip('¡!¿? ')
def load_briston():
    out=[]
    for f in sorted(glob.glob(U+'/data/briston_*.txt')):
        for line in open(f,encoding='utf-8'):
            line=line.rstrip('\n')
            if not line.strip(): continue
            p=line.split('|')
            if len(p)==7:
                n,es,g,_,en,q,ex=p; pos='noun'
            elif len(p)==6:
                n,es,t,en,q,ex=p; g=''; pos={'v':'verb','a':'adjective','p':'phrase','x':'other'}[t]
            else: raise Exception(line)
            out.append(dict(b=int(n),es=es.strip(),g=g,pos=pos,en=en.strip(),q=q.strip(),ex=ex.strip()))
    return out
def load_ff():
    rows=list(csv.DictReader(open(ROOT+'/ff625_spanish.csv',encoding='utf-8')))
    out=[]
    for r in rows:
        gs=r['gender'].strip(); es=r['spanish'].strip()
        g=''
        if r['pos']=='noun':
            parts=[p.strip().split()[0] for p in es.split('/')]
            if len(set(parts))>1: g='mf'
            elif gs.startswith('el'): g='m'
            elif gs.startswith('la'): g='f'
            if es.startswith('los '): g='mp'
            if es.startswith('las '): g='fp'
        out.append(dict(f=int(r['num']),es=es,g=g,pos=r['pos'],en=r['english'],theme=r['theme'],ex=r['example_es'],pr=r['pronunciation']))
    return out
