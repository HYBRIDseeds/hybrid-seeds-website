"""Merge Fluent Forever 625 + Briston 600 into one ordered learning path -> work/words.json"""
import json,re,sys,os
sys.path.insert(0,os.path.dirname(__file__))
from load import *
from respell import respell_phrase
sys.path.insert(0,ROOT)
from picmap import M as FFPIC

BR_CATS=[(1,29,'Verbos'),(30,70,'Animales'),(71,84,'Insectos'),(85,103,'Vegetales'),(104,128,'Frutas'),(129,166,'Comida y Bebida'),
(167,189,'Hogar'),(190,227,'Lugares'),(228,248,'Transporte'),(249,272,'Salud y Emergencia'),(273,293,'Sentimientos'),(294,313,'Gente y Familia'),
(314,331,'Ropa'),(332,349,'Higiene Personal'),(350,364,'Accesorios'),(365,381,'Maquillaje'),(382,402,'Pasatiempos'),(403,416,'Deportes'),
(417,430,'Ejercicios'),(431,458,'Útiles Escolares y de Oficina'),(459,483,'Tecnología'),(484,509,'Países'),(510,527,'Idiomas'),(528,541,'Clima'),
(542,545,'Estaciones'),(546,557,'Meses'),(558,575,'Tiempo'),(576,600,'Números')]
def bcat(n):
    for a,b,c in BR_CATS:
        if a<=n<=b: return c
FF_CAT={'Animal':'Animales','Transportation':'Transporte','Location':'Lugares','Clothing':'Ropa','Color':'Colores','People':'Gente y Familia',
'Job':'Trabajos','Society':'Sociedad','Art':'Arte','Beverages':'Comida y Bebida','Food':'Comida y Bebida','Home':'Hogar','Electronics':'Tecnología',
'Body':'Cuerpo','Nature':'Naturaleza','Materials':'Materiales','Math/Measurements':'Matemáticas','Misc Nouns':'Cosas','Directions':'Direcciones',
'Seasons':'Estaciones','Months':'Meses','Days of the week':'Días','Time':'Tiempo','Verbs':'Verbos','Adjectives':'Adjetivos','Pronouns':'Pronombres','Numbers':'Números'}
# usefulness order (Fluent Forever logic: core verbs/people/food/time first, niche topics last)
CAT_ORDER=['Pronombres','Verbos','Gente y Familia','Comida y Bebida','Números','Tiempo','Días','Hogar','Lugares','Cuerpo','Adjetivos',
'Sentimientos','Colores','Direcciones','Transporte','Ropa','Salud y Emergencia','Trabajos','Sociedad','Naturaleza','Clima','Estaciones','Meses',
'Animales','Frutas','Vegetales','Tecnología','Higiene Personal','Útiles Escolares y de Oficina','Cosas','Matemáticas','Materiales','Arte',
'Pasatiempos','Deportes','Ejercicios','Accesorios','Países','Idiomas','Insectos','Maquillaje']
CAT_ICON={'Pronombres':'🙋','Verbos':'🏃','Gente y Familia':'👪','Comida y Bebida':'🍽️','Números':'🔢','Tiempo':'⏰','Días':'📅','Hogar':'🏠',
'Lugares':'🏙️','Cuerpo':'🖐️','Adjetivos':'✨','Sentimientos':'😊','Colores':'🎨','Direcciones':'🧭','Transporte':'🚗','Ropa':'👕',
'Salud y Emergencia':'🚑','Trabajos':'💼','Sociedad':'🏛️','Naturaleza':'🌲','Clima':'⛅','Estaciones':'🍂','Meses':'🗓️','Animales':'🐾',
'Frutas':'🍎','Vegetales':'🥕','Tecnología':'💻','Higiene Personal':'🧼','Útiles Escolares y de Oficina':'✏️','Cosas':'📦','Matemáticas':'📐',
'Materiales':'🪵','Arte':'🎭','Pasatiempos':'🎲','Deportes':'⚽','Ejercicios':'🏋️','Accesorios':'⌚','Países':'🌎','Idiomas':'🗣️','Insectos':'🐞','Maquillaje':'💄'}
# Briston -> FF merges (same meaning). (b, [ff nums])
MERGE={7:[483],10:[506],12:[486],13:[507],17:[546],19:[488],20:[489],21:[479],22:[478],24:[499],27:[477],28:[535],29:[541],
30:[1],31:[2],32:[3],33:[5],35:[185],37:[7],44:[8],49:[4],59:[6],104:[188],107:[189],117:[190],129:[172],131:[173],137:[182],138:[178],139:[177],
141:[186],144:[176],151:[205],152:[184],154:[204],163:[197],164:[198],165:[196],169:[216],171:[37,214],177:[215],183:[209],184:[210],187:[254],189:[208],
190:[35],192:[46],193:[32],197:[42],199:[31],200:[36],204:[28],205:[48],209:[312],210:[289],211:[54],214:[29],215:[51],217:[30],221:[43],222:[306],
223:[26],225:[24],226:[33],228:[13],230:[15],231:[16],232:[11],233:[12],238:[18],247:[27],249:[47],254:[581],256:[356],262:[355],268:[119],269:[114],
273:[584],282:[580],293:[585],294:[84],295:[83],296:[90],297:[89],301:[93],302:[92],303:[91],306:[111],311:[105],314:[60],315:[62],319:[63],321:[56],
326:[65],328:[59],332:[220],338:[531],342:[610],361:[242],363:[238],383:[169],390:[40],393:[151],424:[343],430:[520],431:[217],432:[218],435:[221],
459:[247],463:[249],464:[251],470:[245],532:[291],533:[292],537:[315],542:[381],543:[380],544:[383],545:[382],
546:[445],547:[446],548:[447],549:[448],550:[449],551:[450],552:[451],553:[452],554:[453],555:[454],556:[455],557:[456],
558:[471],560:[474],561:[467],566:[472],567:[469],568:[468],569:[470],570:[244],573:[466],574:[465],575:[464],
576:[385],577:[386],578:[387],579:[388],580:[389],581:[390],582:[391],583:[392],584:[393],585:[394],586:[395],587:[396],588:[397],589:[398],590:[399],
591:[400],592:[401],593:[402],594:[403],595:[404],596:[413],598:[428],599:[433],600:[437]}
# Briston repeats of the same word+meaning in a later category -> merge into earlier Briston card
BDUP={386:29,388:26,391:28}
FREQ={}
for i,l in enumerate(open(ROOT+'/es_50k.txt',encoding='utf-8')):
    w=l.split()[0]; FREQ.setdefault(w,i+1)
def freq(es):
    ws=[w for w in re.findall(r"[a-záéíóúüñ]+",strip_art(es.split('/')[0].lower())) if w not in('de','a','la','el','los','las','y','del')]
    return max([FREQ.get(w,99999) for w in ws] or [99999])
NONPHOTO_FF={'Pronombres','Colores','Direcciones','Días'}
def split_alts(es):
    parts=[p.strip() for p in es.split(' / ')]
    return parts
def main():
    B=load_briston(); F=load_ff(); Fb={f['f']:f for f in F}
    used=set(); cards=[]; byb={}
    for b in B:
        if b['b'] in BDUP:
            byb[BDUP[b['b']]]['b'].append(b['b']); continue
        ffs=[Fb[x] for x in MERGE.get(b['b'],[])]
        for f in ffs: used.add(f['f'])
        es_list=split_alts(b['es'])
        for f in ffs:
            for a in split_alts(f['es']):
                if norm(a) not in [norm(x) for x in es_list]: es_list.append(a)
        cat=bcat(b['b'])
        c=dict(id=f"b{b['b']}",b=[b['b']],f=[f['f'] for f in ffs],cat=cat,es=es_list[0],alt=es_list[1:],g=b['g'],pos=b['pos'],
               en=b['en'],q=b['q'] or b['en'],ex=b['ex'] or (ffs[0]['ex'] if ffs else ''),kind='photo')
        if cat=='Números': c['kind']='num'; c['val']={576:1,577:2,578:3,579:4,580:5,581:6,582:7,583:8,584:9,585:10,586:11,587:12,588:13,589:14,590:15,591:16,592:17,593:18,594:19,595:20,596:50,597:75,598:100,599:1000,600:1000000}[b['b']]
        if cat=='Meses': c['kind']='month'; c['val']=b['b']-546
        if cat=='Países': c['kind']='photo'
        byb[b['b']]=c; cards.append(c)
    for f in F:
        if f['f'] in used: continue
        cat=FF_CAT[f['theme']]
        if f['f']==487: f=dict(f,es='hablar',en='speak',pr='ah-BLAHR')
        es_list=split_alts(f['es'])
        if f['f']==626: continue  # "it" has no Spanish word
        c=dict(id=f"f{f['f']}",b=[],f=[f['f']],cat=cat,es=es_list[0],alt=es_list[1:],g=f['g'],pos=f['pos'],en=f['en'],q=f['en'],ex=f['ex'],kind='photo',pr=f['pr'])
        v=FFPIC.get(f['f'],'')
        if cat=='Colores' and v.startswith('#'): c['kind']='color'; c['val']=v
        elif cat=='Números': c['kind']='num'; c['val']=f['en']
        elif cat=='Días': c['kind']='day'; c['val']=f['f']-457
        elif cat=='Meses': c['kind']='month'; c['val']=f['f']-445
        elif cat in NONPHOTO_FF or f['en'] in ('consonant','vowel','noun','verb','adjective','yes','no','dot','God','sex (act)','sex (gender)','race (ethnicity)'):
            c['kind']='emoji'; c['val']=v
        cards.append(c)
    # fix missing gender/POS tags + unify respelling across FF and Briston
    for c in cards:
        if c['id']=='f80': c['g']='m'; c['pos']='noun'
        elif c['id']=='f444': c['g']='m'
        elif c['id']=='b491': c['g']='m'
        elif c['id']=='b497': c['g']='f'
        c['pr']=' / '.join(respell_phrase(x) for x in [c['es']]+c['alt'])
        c['fq']=freq(c['es'])
    # order
    def key(c):
        ci=CAT_ORDER.index(c['cat'])
        if c['kind'] in('num',):
            v=c['val']; 
            try: v=float(str(v).replace('st','').replace('nd','').replace('rd','').replace('th','').replace('million','1000000').replace('billion','1e9'))
            except: v=9e9
            return (ci,0,v,0)
        if c['kind'] in('month','day'): return (ci,0,c['val'],0)
        if c['b']: return (ci,0,c['b'][0],0)
        return (ci,1,c['fq'],c['f'][0])
    cards.sort(key=key)
    for i,c in enumerate(cards): c['ord']=i+1
    os.makedirs(U+'/work',exist_ok=True)
    PRON_FIX={'f622':'🙋','f623':'🫵 🧑','f627':'🙋 👥','f628':'🫵 👥'}  # clearer pronoun icons
    for c in cards:
        if c['id'] in PRON_FIX: c['val']=PRON_FIX[c['id']]
    json.dump(dict(cards=cards,cats=[dict(name=k,icon=CAT_ICON[k],n=sum(1 for c in cards if c['cat']==k)) for k in CAT_ORDER]),
              open(U+'/work/words.json','w'),ensure_ascii=False,indent=0)
    print(len(cards),'cards;',sum(1 for c in cards if c['b']),'with Briston;',sum(1 for c in cards if c['f']),'with FF')
    import collections; print(collections.Counter(c['kind'] for c in cards))
if __name__=='__main__': main()
