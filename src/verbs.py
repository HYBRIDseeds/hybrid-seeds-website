"""Verb tense section data. Latin American Spanish (ustedes for plural 'you'; vosotros omitted, noted in app)."""
PERSONS=['yo','tú','él / ella / usted','nosotros','ellos / ellas / ustedes']
PRON_SAY=['yo','tú','ella','nosotros','ellos']  # pronoun spoken in audio
TENSES=[
 dict(id='pres',es='Presente',en='Present',when="Things that are true now, habits, and routines. Also the near future in casual speech.",
      sig="hoy, siempre, todos los días, ahora, normalmente",
      ar=['-o','-as','-a','-amos','-an'],er=['-o','-es','-e','-emos','-en'],ir=['-o','-es','-e','-imos','-en'],
      tip="Learn this one first. Many common verbs change their stem in the present (pensar → pienso, poder → puedo, querer → quiero) except in the nosotros form."),
 dict(id='pret',es='Pretérito',en='Preterite (simple past)',when="Completed actions at a specific time in the past: what happened.",
      sig="ayer, anoche, el año pasado, una vez, de repente",
      ar=['-é','-aste','-ó','-amos','-aron'],er=['-í','-iste','-ió','-imos','-ieron'],ir=['-í','-iste','-ió','-imos','-ieron'],
      tip="The accent matters: hablo (I speak, now) vs habló (he spoke). Ser and ir share the same preterite: fui = I was / I went."),
 dict(id='imp',es='Imperfecto',en='Imperfect (used to / was doing)',when="Background, descriptions, habits in the past, and what was going on: 'I used to…', 'I was …ing'.",
      sig="antes, siempre, cuando era niño, mientras, todos los veranos",
      ar=['-aba','-abas','-aba','-ábamos','-aban'],er=['-ía','-ías','-ía','-íamos','-ían'],ir=['-ía','-ías','-ía','-íamos','-ían'],
      tip="Only three verbs are irregular here: ser (era), ir (iba), ver (veía). Preterite = the event; imperfect = the scene around it."),
 dict(id='fut',es='Futuro',en='Future',when="What will happen. In everyday speech people also say ir a + infinitive: Voy a comer = I'm going to eat.",
      sig="mañana, la próxima semana, algún día, en el futuro",
      ar=['-é','-ás','-á','-emos','-án'],er=['-é','-ás','-á','-emos','-án'],ir=['-é','-ás','-á','-emos','-án'],
      tip="Add the endings to the whole infinitive (hablaré, comeré, viviré). A few verbs use a short stem: tendr-, har-, dir-, podr-, querr-, sabr-, vendr-."),
 dict(id='perf',es='Pretérito perfecto',en='Present perfect (have done)',when="'I have …': experiences and things that happened in a period that's still going (today, this week).",
      sig="hoy, esta semana, ya, todavía no, alguna vez, nunca",
      ar=['he -ado','has -ado','ha -ado','hemos -ado','han -ado'],er=['he -ido','has -ido','ha -ido','hemos -ido','han -ido'],ir=['he -ido','has -ido','ha -ido','hemos -ido','han -ido'],
      tip="haber (he, has, ha, hemos, han) + participle. Irregular participles: hecho (hacer), dicho (decir), visto (ver), escrito (escribir), puesto (poner), vuelto (volver), abierto (abrir), roto (romper)."),
]
HAB=['he','has','ha','hemos','han']
# verb: meaning, card id (for picture), forms per tense (5 persons). Written out by hand for accuracy.
V={
'ser':('to be (what/who something is)','',dict(pres='soy eres es somos son',pret='fui fuiste fue fuimos fueron',imp='era eras era éramos eran',fut='seré serás será seremos serán',perf='sido')),
'estar':('to be (where/how something is)','',dict(pres='estoy estás está estamos están',pret='estuve estuviste estuvo estuvimos estuvieron',imp='estaba estabas estaba estábamos estaban',fut='estaré estarás estará estaremos estarán',perf='estado')),
'tener':('to have','b2',dict(pres='tengo tienes tiene tenemos tienen',pret='tuve tuviste tuvo tuvimos tuvieron',imp='tenía tenías tenía teníamos tenían',fut='tendré tendrás tendrá tendremos tendrán',perf='tenido')),
'hacer':('to do / to make','b6',dict(pres='hago haces hace hacemos hacen',pret='hice hiciste hizo hicimos hicieron',imp='hacía hacías hacía hacíamos hacían',fut='haré harás hará haremos harán',perf='hecho')),
'ir':('to go','b7',dict(pres='voy vas va vamos van',pret='fui fuiste fue fuimos fueron',imp='iba ibas iba íbamos iban',fut='iré irás irá iremos irán',perf='ido')),
'decir':('to say / to tell','b4',dict(pres='digo dices dice decimos dicen',pret='dije dijiste dijo dijimos dijeron',imp='decía decías decía decíamos decían',fut='diré dirás dirá diremos dirán',perf='dicho')),
'poder':('to be able to / can','',dict(pres='puedo puedes puede podemos pueden',pret='pude pudiste pudo pudimos pudieron',imp='podía podías podía podíamos podían',fut='podré podrás podrá podremos podrán',perf='podido')),
'querer':('to want / to love','b14',dict(pres='quiero quieres quiere queremos quieren',pret='quise quisiste quiso quisimos quisieron',imp='quería querías quería queríamos querían',fut='querré querrás querrá querremos querrán',perf='querido')),
'saber':('to know (facts, how to)','b8',dict(pres='sé sabes sabe sabemos saben',pret='supe supiste supo supimos supieron',imp='sabía sabías sabía sabíamos sabían',fut='sabré sabrás sabrá sabremos sabrán',perf='sabido')),
'ver':('to see','b10',dict(pres='veo ves ve vemos ven',pret='vi viste vio vimos vieron',imp='veía veías veía veíamos veían',fut='veré verás verá veremos verán',perf='visto')),
'dar':('to give','b15',dict(pres='doy das da damos dan',pret='di diste dio dimos dieron',imp='daba dabas daba dábamos daban',fut='daré darás dará daremos darán',perf='dado')),
'venir':('to come','b11',dict(pres='vengo vienes viene venimos vienen',pret='vine viniste vino vinimos vinieron',imp='venía venías venía veníamos venían',fut='vendré vendrás vendrá vendremos vendrán',perf='venido')),
'pensar':('to think','b12',dict(pres='pienso piensas piensa pensamos piensan',pret='pensé pensaste pensó pensamos pensaron',imp='pensaba pensabas pensaba pensábamos pensaban',fut='pensaré pensarás pensará pensaremos pensarán',perf='pensado')),
'hablar':('to speak (regular -ar model)','f487',dict(pres='hablo hablas habla hablamos hablan',pret='hablé hablaste habló hablamos hablaron',imp='hablaba hablabas hablaba hablábamos hablaban',fut='hablaré hablarás hablará hablaremos hablarán',perf='hablado')),
'comer':('to eat (regular -er model)','b19',dict(pres='como comes come comemos comen',pret='comí comiste comió comimos comieron',imp='comía comías comía comíamos comían',fut='comeré comerás comerá comeremos comerán',perf='comido')),
'vivir':('to live (regular -ir model)','b25',dict(pres='vivo vives vive vivimos viven',pret='viví viviste vivió vivimos vivieron',imp='vivía vivías vivía vivíamos vivían',fut='viviré vivirás vivirá viviremos vivirán',perf='vivido')),
}
# one model sentence per verb per tense (original)
EX={
'ser':dict(pres='Soy de Utah.',pret='Fue un día increíble.',imp='Mi abuelo era carpintero.',fut='Será una fiesta grande.',perf='Ha sido una semana larga.'),
'estar':dict(pres='Estoy cansado hoy.',pret='Estuvimos en México una semana.',imp='Estaba en casa cuando llamaste.',fut='Mañana estaré en la oficina.',perf='¿Has estado en España?'),
'tener':dict(pres='Tengo dos perros.',pret='Ayer tuve una reunión.',imp='De niño tenía un gato.',fut='Tendremos tiempo el sábado.',perf='He tenido mucho trabajo.'),
'hacer':dict(pres='Hago ejercicio en la mañana.',pret='Hicimos tacos anoche.',imp='Siempre hacía la tarea temprano.',fut='Haré la cena esta noche.',perf='¿Ya has hecho la tarea?'),
'ir':dict(pres='Voy al trabajo en carro.',pret='Fuimos al cine ayer.',imp='Iba a la playa cada verano.',fut='Iré a México en diciembre.',perf='Nunca he ido a Japón.'),
'decir':dict(pres='Siempre digo la verdad.',pret='Ella me dijo que sí.',imp='Mi mamá decía que era importante.',fut='Te diré mañana.',perf='¿Qué ha dicho el doctor?'),
'poder':dict(pres='¿Puedes ayudarme?',pret='No pude dormir anoche.',imp='Antes podía correr rápido.',fut='Podremos ir el domingo.',perf='No he podido llamar.'),
'querer':dict(pres='Quiero un café.',pret='Quise ayudar, pero no pude.',imp='De niño quería ser bombero.',fut='¿Querrás venir con nosotros?',perf='Siempre he querido viajar.'),
'saber':dict(pres='No sé la respuesta.',pret='Supe la noticia ayer.',imp='No sabía que hablabas español.',fut='Mañana sabremos el resultado.',perf='Siempre he sabido nadar.'),
'ver':dict(pres='Veo las montañas desde mi casa.',pret='Vi un oso en el bosque.',imp='Veíamos la tele todas las noches.',fut='Te veré el lunes.',perf='¿Has visto mis llaves?'),
'dar':dict(pres='Te doy mi número.',pret='Le di un regalo a mi mamá.',imp='Mi abuela me daba dulces.',fut='Te daré el dinero mañana.',perf='Me han dado una buena noticia.'),
'venir':dict(pres='¿Vienes a la fiesta?',pret='Mis primos vinieron el domingo.',imp='Siempre venía tarde.',fut='Vendré a las cinco.',perf='Hemos venido a ayudar.'),
'pensar':dict(pres='Pienso en ti.',pret='Pensé en mi familia.',imp='Pensaba que era fácil.',fut='Lo pensaré.',perf='¿Has pensado en eso?'),
'hablar':dict(pres='Hablo un poco de español.',pret='Hablé con mi jefe ayer.',imp='Hablábamos por teléfono cada día.',fut='Hablaré con ella mañana.',perf='Nunca he hablado con él.'),
'comer':dict(pres='Comemos a las dos.',pret='Comí pizza anoche.',imp='De niño comía mucho dulce.',fut='Comeremos en un restaurante.',perf='Ya he comido, gracias.'),
'vivir':dict(pres='Vivo en West Jordan.',pret='Viví en Texas dos años.',imp='Mis abuelos vivían en el campo.',fut='Algún día viviré cerca de la playa.',perf='Siempre he vivido en Utah.'),
}
def table(v):
    meaning,cid,t=V[v]
    out={}
    for te in TENSES:
        k=te['id']
        if k=='perf': out[k]=[f"{h} {t['perf']}" for h in HAB]
        else:
            f=t[k].split(); assert len(f)==5,(v,k); out[k]=f
    return out
def data():
    return dict(tenses=TENSES,persons=PERSONS,pronsay=PRON_SAY,
                verbs=[dict(inf=v,en=V[v][0],card=V[v][1],forms=table(v),ex=EX[v]) for v in V])
