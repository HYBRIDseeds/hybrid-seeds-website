"""Rule-based Spanish -> English-reader respelling (Latin American seseo/yeísmo). Stressed syllable in CAPS."""
import re
V='aeiouáéíóúü'; STRONG='aeoáéíóú'; ACC='áéíóú'
INSEP={'bl','br','cl','cr','dr','fl','fr','gl','gr','kl','pl','pr','tr','tl'}
def tokens(w):
    # split into letters with digraphs as single units
    out=[];i=0
    while i<len(w):
        two=w[i:i+2]
        if two in('ch','ll','rr','qu') : out.append(two);i+=2;continue
        if two in('gu',) and i+2<len(w) and w[i+2] in 'eiéí': out.append('gu');i+=2;continue
        out.append(w[i]);i+=1
    return out
def isv(t): return t in V or t=='y' and False
def syllabify(w):
    t=tokens(w)
    # treat final y as vowel 'i' sound
    vow=[x in V for x in t]
    if t and t[-1]=='y' and len(t)>1 and vow[-2]: vow[-1]=True
    # group nuclei
    sy=[];cur=[];i=0;n=len(t)
    # find vowel groups
    groups=[];i=0
    while i<n:
        if vow[i]:
            j=i+1
            while j<n and vow[j]:
                a,b=t[j-1],t[j]
                # hiatus if both strong or accented weak
                if (a in STRONG and b in STRONG) or b in 'íú' or a in 'íú': break
                j+=1
            groups.append((i,j));i=j
        else: i+=1
    if not groups: return [w]
    bounds=[0]
    for k in range(len(groups)-1):
        e=groups[k][1]; s=groups[k+1][0]; cons=t[e:s]
        if len(cons)==0: cut=e
        elif len(cons)==1: cut=e
        elif len(cons)==2: cut=e if (''.join(cons) in INSEP) else e+1
        elif len(cons)==3: cut=e+1 if ''.join(cons[1:]) in INSEP else e+2
        else: cut=e+2
        bounds.append(cut)
    bounds.append(n)
    return [''.join(t[bounds[k]:bounds[k+1]]) for k in range(len(bounds)-1)]
def stress_index(sy,w):
    for i,s in enumerate(sy):
        if any(c in ACC for c in s): return i
    if len(sy)==1: return 0
    if w[-1] in 'aeiouns': return len(sy)-2
    return len(sy)-1
def snd(s,word_initial,prev):
    out='';t=tokens(s);i=0
    while i<len(t):
        x=t[i]; nx=t[i+1] if i+1<len(t) else ''
        if x in 'aeoáéó' and nx in ('i','u') or (x in 'aeoáéó' and nx=='y' and i+2==len(t)):
            d={'a':{'i':'ai','y':'ai','u':'ow'},'e':{'i':'ay','y':'ay','u':'eh-oo'},'o':{'i':'oy','y':'oy','u':'oh-oo'}}
            base='aeo'['aeoáéó'.index(x)%3]
            out+=d[base][nx]; i+=2; continue
        if x in 'aá': out+='ah'
        elif x in 'eé': out+='eh'
        elif x in 'ií':
            # glide before/after vowel
            if (nx and nx in V and x=='i') : out+='y'
            elif i>0 and t[i-1] in V and x=='i': out+='ee'
            else: out+='ee'
        elif x in 'oó': out+='oh'
        elif x in 'uúü':
            if nx and nx in V and x!='ú': out+='w'
            else: out+='oo'
        elif x=='b' or x=='v': out+='b'
        elif x=='c': out+='s' if nx and nx[0] in 'eiéí' else 'k'
        elif x=='ch': out+='ch'
        elif x=='d': out+='d'
        elif x=='f': out+='f'
        elif x=='g': out+='h' if nx and nx[0] in 'eiéí' else 'g'
        elif x=='gu': out+='g'
        elif x=='h': pass
        elif x=='j': out+='h'
        elif x=='k': out+='k'
        elif x=='l': out+='l'
        elif x=='ll': out+='y'
        elif x=='m': out+='m'
        elif x=='n': out+='n'
        elif x=='ñ': out+='ny'
        elif x=='p': out+='p'
        elif x=='qu': out+='k'
        elif x=='r': out+='rr' if (word_initial and i==0) or (i==0 and prev and prev[-1] in 'nls') else 'r'
        elif x=='rr': out+='rr'
        elif x=='s': out+='s'
        elif x=='t': out+='t'
        elif x=='w': out+='w'
        elif x=='x': out+='ks'
        elif x=='y': out+=('ee' if not nx and i>0 else 'y')
        elif x=='z': out+='s'
        else: out+=x
        i+=1
    return out
SPECIAL={'muy':'mwee','méxico':'MEH-hee-koh','mexicano':'meh-hee-KAH-noh','el':'ehl','la':'lah','los':'lohs','las':'lahs','y':'ee','de':'deh','un':'oon','hot':'haht','dog':'dahg','short':'shohrt','pizza':'PEET-sah','sushi':'SOO-shee','mouse':'MAH-oos','laptop':'LAHP-tohp','internet':'een-tehr-NEHT','piercing':'PEER-seeng','golf':'gohlf','rugby':'RRUG-bee','pilates':'pee-LAH-tehs','club':'kloob','primer':'PRAI-mehr','clips':'kleeps','kiwi':'KEE-wee','koala':'koh-AH-lah','hámster':'HAHMS-tehr','yoga':'YOH-gah','karate':'kah-RAH-teh','cómics':'KOH-meeks','sándwich':'SAHN-gweech','tráiler':'TRAI-lehr','espray':'ehs-PRAI','video':'BEE-deh-oh'}
def respell(w):
    lw=w.lower()
    if lw in SPECIAL: return SPECIAL[lw]
    sy=syllabify(lw)
    si=stress_index(sy,lw)
    parts=[]
    for i,s in enumerate(sy):
        r=snd(s,i==0,sy[i-1] if i else '')
        parts.append(r.upper() if i==si and len(sy)>1 else r)
    return '-'.join(parts)
def respell_phrase(p):
    p=re.sub(r'[¡!¿?.,]','',p)
    ws=p.split()
    return ' '.join(respell(w) for w in ws)
if __name__=='__main__':
    for w in ['el perro','la ciudad','el águila','la cigüeña','guitarra','pequeño','el queso','gente','el hielo','hoy','la lluvia','cuidado','Israel','el aeropuerto','la radio','computadora','Estados Unidos','el champiñón','el refrigerador','el murciélago','el búho','el caballito de mar','enrojecer','el país','reír','la oruga','el pingüino','el maíz','ciruela','el ajo','el yoga','la xenofobia']:
        print(w,'->',respell_phrase(w))
