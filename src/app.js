'use strict';
/* ============ data & helpers ============ */
const D=window.APPDATA; const W=D.words, CATS=D.cats, PR=D.pron, VB=D.verbs, MEDIA=window.MEDIA||{};
const byId={};W.forEach(c=>byId[c.id]=c);
const $=s=>document.querySelector(s);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const src=k=>!k?'':(MEDIA[k]||('media/'+k));
const LSK='fyp_ultimate_v1';
const MIN=6e4,HOUR=36e5,DAY=864e5;
const now=()=>Date.now()+(window.__timeOffset||0);
const ROLL=4; // new day starts at 4am local, like Anki
function dayStart(t){const d=new Date(t);d.setHours(ROLL,0,0,0);if(new Date(t).getHours()<ROLL)d.setDate(d.getDate()-1);return d.getTime()}
function dayKey(t){const d=new Date(dayStart(t));return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')}
function addDays(t,n){const d=new Date(t);d.setDate(d.getDate()+n);return d.getTime()}
const DEF={v:1,cards:{},notes:{},log:{},cfg:{newPerDay:10,maxRev:200,autoplay:true,sentAudio:true,sfx:true,audioFirst:false,showPr:true,theme:'auto',cats:null,mode:'say'},pron:{},verbs:{},pairs:{n:0,ok:0},created:0};
let S;
function load(){try{S=JSON.parse(localStorage.getItem(LSK)||'null')}catch(e){S=null}
 if(!S){S=JSON.parse(JSON.stringify(DEF));S.created=now();migrateOld()}
 S.cfg=Object.assign({},DEF.cfg,S.cfg||{});['cards','notes','log','pron','verbs'].forEach(k=>S[k]=S[k]||{});S.pairs=S.pairs||{n:0,ok:0}}
function save(){try{localStorage.setItem(LSK,JSON.stringify(S))}catch(e){toast('⚠️ Could not save progress')}}
function migrateOld(){try{const o=JSON.parse(localStorage.getItem('ff625_v1')||'null');if(!o||!o.cards)return;const DAYMS=864e5;let n=0;
 for(const k in o.cards){const c=W.find(w=>w.f.includes(+k));if(!c||S.cards[c.id])continue;const s=o.cards[k];
  const dueDay=(s.due||0)*DAYMS+new Date().getTimezoneOffset()*6e4;S.cards[c.id]={due:Math.max(dayStart(now()),dayStart(dueDay)),ivl:s.ivl||1,ease:s.ease||2.5,reps:s.reps||1,lapses:s.lapses||0,step:-1,last:now(),seen:now()};n++}
 if(n)setTimeout(()=>toast(`Imported ${n} cards from your old app`),800)}catch(e){}}
function logToday(){const k=dayKey(now());return S.log[k]=S.log[k]||{n:0,r:0,a:0,ms:0}}
/* ============ audio & sfx ============ */
let AU=new Audio(),playTok=0;
function playKey(k,btn){return new Promise(res=>{if(!k)return res();try{AU.pause();AU=new Audio(src(k));if(btn)btn.classList.add('on');
 const done=()=>{if(btn)btn.classList.remove('on');res()};AU.onended=done;AU.onerror=done;AU.play().catch(done)}catch(e){res()}})}
async function playSeq(keys){const t=++playTok;for(const k of keys){if(t!==playTok)return;await playKey(k);await new Promise(r=>setTimeout(r,350))}}
function stopAudio(){playTok++;try{AU.pause()}catch(e){}}
let AC=null;
function sfx(type){if(!S.cfg.sfx)return;try{AC=AC||new (window.AudioContext||window.webkitAudioContext)();const t=AC.currentTime;
 const tone=(f,st,d,g=.12,ty='sine')=>{const o=AC.createOscillator(),v=AC.createGain();o.type=ty;o.frequency.setValueAtTime(f,t+st);v.gain.setValueAtTime(0,t+st);v.gain.linearRampToValueAtTime(g,t+st+.015);v.gain.exponentialRampToValueAtTime(.0001,t+st+d);o.connect(v);v.connect(AC.destination);o.start(t+st);o.stop(t+st+d+.05)};
 if(type=='good'){tone(880,0,.18);tone(1320,.08,.25)}else if(type=='easy'){tone(784,0,.15);tone(1046,.07,.15);tone(1568,.14,.3)}
 else if(type=='bad'){tone(220,0,.22,.1,'triangle');tone(185,.1,.25,.08,'triangle')}else if(type=='flip'){tone(520,0,.08,.05,'triangle')}
 else if(type=='win'){[523,659,784,1046,1318].forEach((f,i)=>tone(f,i*.09,.35,.1))}}catch(e){}}
/* ============ UI bits ============ */
function toast(t){const e=$('#toast');e.textContent=t;e.classList.add('show');clearTimeout(e._t);e._t=setTimeout(()=>e.classList.remove('show'),1500)}
function confetti(){const c=$('#confetti'),x=c.getContext('2d');c.width=innerWidth;c.height=innerHeight;const cols=['#e8553d','#f39c3d','#2f6fe4','#1f9d63','#e0386b','#ffd23f'];
 const P=Array.from({length:140},()=>({x:innerWidth/2,y:innerHeight/3,vx:(Math.random()-.5)*14,vy:Math.random()*-14-4,r:Math.random()*6+4,c:cols[Math.random()*6|0],a:Math.random()*6}));let f=0;
 (function fr(){x.clearRect(0,0,c.width,c.height);P.forEach(p=>{p.vy+=.45;p.x+=p.vx;p.y+=p.vy;p.a+=.2;x.save();x.translate(p.x,p.y);x.rotate(p.a);x.fillStyle=p.c;x.fillRect(-p.r/2,-p.r/4,p.r,p.r/2);x.restore()});if(++f<130)requestAnimationFrame(fr);else x.clearRect(0,0,c.width,c.height)})()}
function applyTheme(){const t=S.cfg.theme=='auto'?(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'):S.cfg.theme;document.documentElement.dataset.theme=t;
 document.querySelector('meta[name=theme-color]').content=t=='dark'?'#12141a':'#f4f1ec'}
const MONTHS=['ene','feb','mar','abr','may','jun','jul','ago','sep','oct','nov','dic'],SEAS=['❄️','❄️','🌸','🌸','🌸','☀️','☀️','☀️','🍂','🍂','🍂','❄️'];
const DAYS=['L','M','M','J','V','S','D'];
function media(c,cls=''){let inner='';
 if(c.kind=='photo'&&c.img)inner=`<img class="ph" loading="lazy" src="${src(c.img)}" alt="">`;
 else if(c.kind=='emoji'&&c.emo&&c.emo.length)inner=c.emo.map(k=>`<img class="emo" style="width:${c.emo.length>1?100/c.emo.length*0.9:58}%" src="${src(k)}" alt="">`).join('');
 else if(c.kind=='color')inner=`<div class="swatch" style="background:${c.val}"></div>`;
 else if(c.kind=='num')inner=`<div class="bignum" style="${String(c.val).length>5?'font-size:min(17vw,84px);letter-spacing:-1px':''}">${esc(fmtNum(c.val))}</div>`;
 else if(c.kind=='day')inner=`<div class="cal" style="grid-template-columns:repeat(7,1fr)">${DAYS.map((d,i)=>`<div class="${i==c.val?'hi':''}">${i+1}</div>`).join('')}</div>`;
 else if(c.kind=='month')inner=`<div class="cal" style="grid-template-columns:repeat(4,1fr)">${SEAS.map((s,i)=>`<div class="${i==c.val?'hi':''}">${i+1}<br>${s}</div>`).join('')}</div>`;
 else inner=`<div class="bignum" style="font-size:60px">?</div>`;
 return `<div class="media ${cls}">${inner}</div>`}
function fmtNum(v){if(typeof v=='number')return v.toLocaleString('en-US');const m=String(v).match(/^(\d+)(st|nd|rd|th)$/);if(m)return m[1]+'º';if(v=='million')return'1,000,000';if(v=='billion')return'1,000,000,000';return /^\d+$/.test(v)?(+v).toLocaleString('en-US'):v}
function gcls(c){return c.g=='m'||c.g=='mp'?'gm':c.g=='f'||c.g=='fp'?'gf':c.g=='mf'?'gmf':'gn'}
function artHTML(s){return esc(s).replace(/^(el|los|un)\s/i,'<span class="art am">$1</span> ').replace(/^(la|las|una)\s/i,'<span class="art af">$1</span> ')}
function gbadge(c){if(c.g=='f'&&/^el\s/i.test(c.es))return 'EL (f.) · FEMENINO';return c.g=='m'?'EL · MASCULINO':c.g=='f'?'LA · FEMENINO':c.g=='mp'?'LOS · MASCULINO':c.g=='fp'?'LAS · FEMENINO':c.g=='mf'?'EL / LA':({verb:'VERBO',adjective:'ADJETIVO',phrase:'FRASE',pronoun:'PRONOMBRE',adverb:'ADVERBIO',number:'NÚMERO',other:'PALABRA',interjection:'EXPRESIÓN'}[c.pos]||'PALABRA')}
function clozeWord(sent,c){const ws=[c.es,...c.alt].map(x=>x.replace(/^(el|la|los|las|un)\s/i,'')).filter(Boolean);let out=esc(sent);
 for(const w of ws){const stem=w.length>5?w.slice(0,w.length-2):w.length>3?w.slice(0,w.length-1):w;const re=new RegExp('(^|[^\\p{L}])('+stem.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+'\\p{L}*)','iu');if(re.test(out))return out.replace(re,'$1<span class="cloze-blank">___</span>')}return out}
function hiWord(sent,c){const ws=[c.es,...c.alt].map(x=>x.replace(/^(el|la|los|las|un)\s/i,'')).filter(Boolean);let out=esc(sent);
 for(const w of ws){const stem=w.length>5?w.slice(0,w.length-2):w.length>3?w.slice(0,w.length-1):w;const re=new RegExp('(^|[^\\p{L}])('+stem.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+'\\p{L}*)','iu');if(re.test(out)){out=out.replace(re,'$1<mark>$2</mark>');break}}return out}
/* ============ SRS ============ */
const STEPS=[1*MIN,10*MIN],RSTEPS=[10*MIN];
function catsOn(){return S.cfg.cats&&S.cfg.cats.length?new Set(S.cfg.cats):null}
function pool(){const on=catsOn();return W.filter(c=>!on||on.has(c.cat))}
function isLearning(s){return s&&s.step>=0}
function nextIvl(s,q){// returns {ivl,ease,step,due} without mutating
 const t=now();let {ivl=0,ease=2.5,step=-1,reps=0}=s||{};const isNew=!s;
 if(isNew||step>=0){const steps=(s&&s.lapsedFrom)?RSTEPS:STEPS;if(isNew)step=0;
  if(q==1)return{ivl,ease,step:0,due:t+steps[0]};
  if(q==2)return{ivl,ease,step,due:t+(step==0&&steps.length>1?(steps[0]+steps[1])/2:steps[step])};
  if(q==3){if(step+1<steps.length)return{ivl,ease,step:step+1,due:t+steps[step+1]};const ni=s&&s.lapsedFrom?Math.max(1,Math.round(s.lapsedFrom*.5)):1;return{ivl:ni,ease,step:-1,due:addDays(dayStart(t),ni)}}
  if(q==4){const ni=s&&s.lapsedFrom?Math.max(2,Math.round(s.lapsedFrom*.7)):4;return{ivl:ni,ease:isNew?ease:ease+.15,step:-1,due:addDays(dayStart(t),ni)}}}
 // review
 const late=Math.max(0,Math.floor((dayStart(t)-s.due)/DAY));
 if(q==1)return{ivl,ease:Math.max(1.3,ease-.2),step:0,due:t+RSTEPS[0],lapse:true};
 let ni;if(q==2)ni=Math.max(ivl+1,Math.round(ivl*1.2));else if(q==3)ni=Math.max(ivl+1,Math.round((ivl+late/2)*ease));else ni=Math.max(ivl+2,Math.round((ivl+late)*ease*1.3));
 ni=Math.min(ni,3650);const ne=q==2?Math.max(1.3,ease-.15):q==4?ease+.15:ease;return{ivl:ni,ease:ne,step:-1,due:addDays(dayStart(t),ni)}}
function fmtIvl(r){const d=r.due-now();if(d<HOUR)return Math.max(1,Math.round(d/MIN))+'m';if(r.step>=0||d<DAY)return Math.round(d/HOUR)+'h';const days=r.ivl;return days<30?days+'d':days<365?Math.round(days/30)+'mo':(days/365).toFixed(1)+'y'}
function fuzz(n){if(n<3)return n;const f=Math.max(1,Math.round(n*.05));return n+Math.round((Math.random()*2-1)*f)}
function grade(c,q){const t=now();let s=S.cards[c.id];const isNew=!s;const r=nextIvl(s,q);
 if(!s)s=S.cards[c.id]={reps:0,lapses:0,seen:t};
 if(r.lapse){s.lapses++;s.lapsedFrom=s.ivl}
 if(r.step<0&&s.step>=0||r.step<0&&isNew){delete s.lapsedFrom}
 s.ease=r.ease;s.step=r.step;s.last=t;s.reps++;
 if(r.step<0){s.ivl=fuzz(r.ivl);s.due=addDays(dayStart(t),s.ivl)}else{s.ivl=r.ivl;s.due=r.due}
 const L=logToday();if(isNew)L.n++;else L.r++;if(q==1)L.a++;save();return s}
function counts(){const t=now(),ds=dayStart(t),P=pool(),L=logToday();let due=0,learn=0;
 for(const c of P){const s=S.cards[c.id];if(!s)continue;if(s.step>=0)learn++;else if(s.due<addDays(ds,1))due++}
 const newLeft=Math.max(0,S.cfg.newPerDay-L.n);const newAvail=P.filter(c=>!S.cards[c.id]).length;
 return{due:Math.min(due,Math.max(0,S.cfg.maxRev-L.r)),learn,nw:Math.min(newLeft,newAvail),done:L.n+L.r}}
function nextCard(exclude){const t=now(),ds=dayStart(t),P=pool(),L=logToday();
 const learnDue=P.filter(c=>{const s=S.cards[c.id];return s&&s.step>=0&&s.due<=t}).sort((a,b)=>S.cards[a.id].due-S.cards[b.id].due);
 if(learnDue.length&&learnDue[0].id!==exclude)return learnDue[0];
 if(L.r<S.cfg.maxRev){const rev=P.filter(c=>{const s=S.cards[c.id];return s&&s.step<0&&s.due<addDays(ds,1)&&c.id!==exclude}).sort((a,b)=>S.cards[a.id].due-S.cards[b.id].due);if(rev.length)return rev[0]}
 if(L.n<S.cfg.newPerDay){const nw=P.find(c=>!S.cards[c.id]&&c.id!==exclude);if(nw)return nw}
 if(learnDue.length)return learnDue[0];
 const ahead=P.filter(c=>{const s=S.cards[c.id];return s&&s.step>=0&&s.due<=t+20*MIN&&c.id!==exclude}).sort((a,b)=>S.cards[a.id].due-S.cards[b.id].due);
 if(ahead.length)return ahead[0];
 const any=P.filter(c=>{const s=S.cards[c.id];return s&&s.step>=0&&s.due<=t+20*MIN});return any[0]||null}
function streak(){let n=0,t=now();const today=dayKey(t);if(!(S.log[today]&&(S.log[today].n+S.log[today].r)))t=addDays(t,-1);
 for(;;){const k=dayKey(t);if(S.log[k]&&(S.log[k].n+S.log[k].r)>0){n++;t=addDays(t,-1)}else break}return n}
function learnedCount(){return Object.keys(S.cards).length}
function matureCount(){return Object.values(S.cards).filter(s=>s.ivl>=21).length}
/* ============ router ============ */
let view='home',sess=null,sheetOpen=null;const LST={n:0,ok:0};
function go(v){stopAudio();view=v;sess=v=='study'?sess:null;render();scrollTo(0,0);document.querySelectorAll('.tab').forEach(b=>b.classList.toggle('on',b.dataset.v==(v=='study'?'home':v)))}
function render(){const A=$('#main');document.body.classList.toggle('focus',view==='study');({home:renderHome,study:renderStudy,sounds:renderSounds,verbs:renderVerbs,words:renderWords,me:renderMe})[view](A)}
/* ============ HOME ============ */
function renderHome(A){const c=counts(),st=streak(),total=c.done+c.due+c.learn+c.nw,pct=total?c.done/total:1;
 const R=46,C=2*Math.PI*R;const h=new Date(now()).getHours();const greet=h<12?'¡Buenos días!':h<19?'¡Buenas tardes!':'¡Buenas noches!';
 const heat=[];for(let i=13;i>=0;i--){const k=dayKey(addDays(now(),-i)),L=S.log[k],n=L?L.n+L.r:0;heat.push(`<div title="${k}: ${n}" class="${n>=40?'l3':n>=15?'l2':n>0?'l1':''} ${i==0?'today':''}"></div>`)}
 const pronDone=Object.keys(S.pron).length,vDone=Object.keys(S.verbs).length;
 A.innerHTML=`<div class="top"><div class="logo">Fotos <span>y</span> Palabras</div><div class="pill">🔥 ${st}</div></div>
 <div class="sub" style="margin:-4px 2px 12px">${greet}</div>
 <div class="hero fade-in"><div class="row"><div class="ring"><svg width="108" height="108"><circle class="bgc" cx="54" cy="54" r="${R}"/><circle class="fg" cx="54" cy="54" r="${R}" stroke-dasharray="${C}" stroke-dashoffset="${C}" id="ringfg"/></svg><div class="lab">${c.done}<small>de ${total}</small></div></div>
 <div><h3>${c.due+c.learn+c.nw?'Tu plan de hoy':'¡Meta cumplida! 🎉'}</h3><p>${c.nw} nuevas · ${c.due} repasos${c.learn?` · ${c.learn} en aprendizaje`:''}</p><p style="margin-top:6px;opacity:.8">Racha: ${st} ${st==1?'día':'días'} · ${learnedCount()} palabras vistas</p></div></div>
 <button class="cta" id="start">${c.due+c.learn+c.nw?'▶  Empezar sesión':'Practicar más'}</button></div>
 <h2>Últimos 14 días</h2><div class="panel" style="padding:14px"><div class="heat">${heat.join('')}</div></div>
 <div class="tiles"><div class="tile"><b>${learnedCount()}</b><span>vistas</span></div><div class="tile"><b>${matureCount()}</b><span>dominadas</span></div><div class="tile"><b>${W.length}</b><span>en total</span></div></div>
 <h2>Tu camino</h2><div class="path">
 <button class="step" data-go="sounds"><div class="ic">👄</div><div style="flex:1"><div class="t">1 · Sonidos</div><div class="s">Pronunciation first: every sound, how to make it</div><div class="bar"><i style="width:${pronDone/PR.sounds.length*100}%"></i></div></div><div class="num">${pronDone}/${PR.sounds.length}</div></button>
 <button class="step" data-go="verbs"><div class="ic">⏳</div><div style="flex:1"><div class="t">2 · Los tiempos verbales</div><div class="s">Present → preterite → imperfect → future → perfect</div><div class="bar"><i style="width:${vDone/VB.tenses.length*100}%"></i></div></div><div class="num">${vDone}/${VB.tenses.length}</div></button>
 ${CATS.map((k,i)=>{const cs=W.filter(w=>w.cat==k.name),seen=cs.filter(w=>S.cards[w.id]).length;const on=catsOn();
  return `<button class="step ${!k.n?'locked':''} ${on&&!on.has(k.name)?'locked':''}" data-cat="${esc(k.name)}"><div class="ic">${k.icon}</div><div style="flex:1"><div class="t">${i+3} · ${esc(k.name)}</div><div class="s">${k.n?`${k.n} palabras`:'Próximamente'}${on&&!on.has(k.name)?' · pausado':''}</div><div class="bar"><i style="width:${k.n?seen/k.n*100:0}%"></i></div></div><div class="num">${seen}/${k.n}</div></button>`}).join('')}</div>`;
 requestAnimationFrame(()=>setTimeout(()=>{const f=$('#ringfg');if(f)f.style.strokeDashoffset=C*(1-pct)},60));
 $('#start').onclick=()=>{sess={mode:S.cfg.mode,count:0,start:now(),total:c.due+c.learn+c.nw};go('study')};
 A.querySelectorAll('[data-go]').forEach(b=>b.onclick=()=>go(b.dataset.go));
 A.querySelectorAll('[data-cat]').forEach(b=>b.onclick=()=>openCat(b.dataset.cat))}
/* ============ STUDY ============ */
let cur=null,shown=false,lastId=null,typed=null,lis=null;
function renderStudy(A){if(!sess){sess={mode:S.cfg.mode,count:0,start:now(),total:0}}
 const seg=`<div class="seg">${[['say','🗣️ Decir'],['type','⌨️ Escribir'],['cloze','🧩 Frase'],['listen','🎧 Escuchar']].map(([m,l])=>`<button class="${sess.mode==m?'on':''}" data-m="${m}">${l}</button>`).join('')}</div>`;
 if(sess.mode=='listen')return renderListen(A,seg);
 if(!cur||cur._done){cur=nextCard(lastId);shown=false;typed=null;if(cur){cur._si=pickSentence(cur);cur._unblur=false;if(S.cfg.audioFirst&&sess.mode!='cloze')setTimeout(()=>playKey(cur.a),250)}}
 const c=counts();
 if(!cur){const L=logToday();A.innerHTML=`${seg}<div class="panel fade-in" style="text-align:center;padding:34px 20px"><div style="font-size:64px">🏆</div><h1>¡Listo por hoy!</h1><p class="sub">${L.n} nuevas · ${L.r} repasos hoy · racha ${streak()} 🔥</p>
  <button class="btn brand" id="more" style="margin-top:16px">+10 palabras nuevas</button><button class="btn ghost" style="margin-top:10px" onclick="go('home')">Volver al inicio</button></div>`;
  bindSeg(A);$('#more').onclick=()=>{S.cfg.newPerDay=Math.max(S.cfg.newPerDay,L.n)+10;save();cur=null;render()};if(sess.count>0&&!sess.celebrated){sess.celebrated=1;sfx('win');confetti()}return}
 const s=S.cards[cur.id],isNew=!s,tot=sess.count+c.due+c.learn+c.nw;
 const bar=`<div class="sbar"><button class="x" onclick="go('home')">✕</button><div class="prog"><i style="width:${tot?sess.count/tot*100:0}%"></i></div><div class="counts"><span class="cn">${c.nw}</span><span class="cl">${c.learn}</span><span class="cr">${c.due}</span></div></div>`;
 const back=shown?backHTML(cur):'';
 const blurCls=(!shown&&S.cfg.audioFirst&&!cur._unblur&&sess.mode!='cloze')?'blur':'';
 let front='';
 if(sess.mode=='type'&&!shown)front=`<div style="padding:16px"><input class="inp" id="typ" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="Escribe en español…"><div class="acc">${'áéíóúñü¿¡'.split('').map(ch=>`<button data-ch="${ch}">${ch}</button>`).join('')}</div><button class="btn brand" id="chk" style="margin-top:12px">Comprobar</button></div>`;
 if(sess.mode=='cloze'&&!shown){const sent=cur._si!=null?cur.s[cur._si]:null;front=`<div class="cloze-q">${sent?clozeWord(sent.t,cur):'…'}</div>`}
 A.innerHTML=`${bar}${seg}<div class="fc ${shown?gcls(cur):''}">${media(cur,blurCls)}${shown?'<div class="gstripe"></div>':''}${front}${back}</div>
 ${shown?gradesHTML(cur):(sess.mode=='say'||sess.mode=='cloze')?`<button class="btn brand" id="show" style="margin-top:14px">Mostrar respuesta</button><p class="hint">${isNew?'🆕 Nueva · ':''}Say it out loud first <span class="kbd">space</span></p>`:''}`;
 bindSeg(A);
 if(blurCls){const md=A.querySelector('.fc .media');md.onclick=()=>{cur._unblur=true;md.classList.remove('blur');playKey(cur.a)}}
 if(!shown&&(sess.mode=='say'||sess.mode=='cloze'))$('#show').onclick=reveal;
 if(!shown&&sess.mode=='type'){const inp=$('#typ');setTimeout(()=>inp.focus(),50);A.querySelectorAll('[data-ch]').forEach(b=>b.onclick=()=>{inp.value+=b.dataset.ch;inp.focus()});
  const chk=()=>{const r=checkTyped(inp.value,cur);typed=r;if(r.ok){inp.classList.add('ok');sfx('good')}else{inp.classList.add('bad');sfx('bad')}setTimeout(reveal,r.ok?350:650)};
  $('#chk').onclick=chk;inp.onkeydown=e=>{if(e.key=='Enter')chk()}}
 if(shown){bindBack(A,cur);A.querySelectorAll('.grades button').forEach(b=>b.onclick=()=>doGrade(+b.dataset.q))}}
function bindSeg(A){A.querySelectorAll('.seg button').forEach(b=>b.onclick=()=>{sess.mode=b.dataset.m;S.cfg.mode=b.dataset.m;save();shown=false;lis=null;stopAudio();render()})}
function pickSentence(c){const ss=c.s||[];if(!ss.length)return null;const st=S.cards[c.id]||{};let opts=ss.map((x,i)=>i).filter(i=>i!==st.ls);if(!opts.length)opts=[0];const i=opts[Math.random()*opts.length|0];return i}
function backHTML(c){const si=c._si;const sent=si!=null?c.s[si]:null;
 const tmsg=typed?`<div class="sec ${typed.ok?'yes':'no'}" style="margin:0 0 12px;text-align:left"><h4>${typed.ok?(typed.note||'¡Correcto!'):'Tu respuesta'}</h4><p>${typed.ok?'':`<s>${esc(typed.v||'—')}</s>`} ${typed.note&&!typed.ok?esc(typed.note):''}</p></div>`:'';
 const prHTML=S.cfg.showPr?`<div class="pr">🗣 ${esc(c.pr)}</div>`:`<div class="pr hidden" id="prpeek">🗣 Toca para ver pronunciación</div>`;
 return `<div class="back">${tmsg}<div class="gb">${gbadge(c)}</div><div class="word">${artHTML(c.es)} <button class="play" id="pw" aria-label="play">▶</button></div>
 ${c.alt.length?`<div class="alt">también: ${c.alt.map(artHTML).join(' · ')}</div>`:''}${prHTML}
 ${sent?`<div class="sent"><button class="play sm alt2" id="ps">▶</button><div>${hiWord(sent.t,c)}</div></div>`:''}
 <input class="note-inp" id="cnote" placeholder="💡 Nota personal / mnemotecnia…" value="${esc(S.notes[c.id]||'')}">
 <div class="meta"><span>${esc(c.cat)}</span>${c.b.length?`<span>· Briston #${c.b.join(', #')}</span>`:''}<span>· ${c.id}</span></div></div>`}
function bindBack(A,c){const pw=$('#pw'),ps=$('#ps'),nt=$('#cnote'),pk=$('#prpeek');if(pw)pw.onclick=()=>{stopAudio();playKey(c.a,pw)};if(ps)ps.onclick=()=>{stopAudio();playKey(c.s[c._si].a,ps)};if(nt)nt.oninput=()=>{if(nt.value.trim())S.notes[c.id]=nt.value;else delete S.notes[c.id];save()};if(pk)pk.onclick=()=>{pk.classList.remove('hidden');pk.textContent='🗣 '+c.pr}}
function reveal(){if(shown)return;shown=true;if(cur._si==null)cur._si=pickSentence(cur);sfx('flip');render();
 if(S.cfg.autoplay){const ks=[cur.a];if(S.cfg.sentAudio&&cur._si!=null)ks.push(cur.s[cur._si].a);const t=++playTok;(async()=>{for(const [i,k] of ks.entries()){if(t!==playTok)return;await playKey(k,i==0?$('#pw'):$('#ps'));await new Promise(r=>setTimeout(r,450))}})()}}
function gradesHTML(c){const s=S.cards[c.id];const L=[['Otra vez',1],['Difícil',2],['Bien',3],['Fácil',4]];
 const sug=typed?(typed.ok?(typed.note?2:3):1):0;
 return `<div class="grades">${L.map(([l,q])=>`<button class="g${q}" data-q="${q}" style="${sug&&sug!=q?'opacity:.55':''}">${l}<small>${fmtIvl(nextIvl(s,q))}</small></button>`).join('')}</div><p class="hint"><span class="kbd">1</span> <span class="kbd">2</span> <span class="kbd">3</span> <span class="kbd">4</span></p>`}
function doGrade(q){const c=cur;const s=grade(c,q);if(c._si!=null)s.ls=c._si;save();sess.count++;sfx(q==1?'bad':q==4?'easy':'good');
 if(q>=3&&Math.random()<.35)toast(['¡Muy bien!','¡Excelente!','¡Eso es!','¡Perfecto!','¡Genial!'][Math.random()*5|0]);
 const before=counts();lastId=c.id;cur._done=true;cur=null;stopAudio();render();
 const a=counts();if(a.due+a.nw===0&&a.learn===0&&!sess.celebrated){sess.celebrated=1}}
const strip=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'');
const clean=s=>s.toLowerCase().replace(/[¡!¿?.,;:"']/g,'').replace(/\s+/g,' ').trim();
function checkTyped(v,c){const raw=clean(v);const forms=[c.es,...c.alt].map(clean);const bare=forms.map(f=>f.replace(/^(el|la|los|las|un|una) /,''));
 if(!raw)return{ok:false,v};
 if(forms.includes(raw))return{ok:true,v};
 if(bare.includes(raw))return{ok:true,v,note:c.g&&c.g!='mf'?'Bien, but add the article next time: '+c.es:''};
 const rs=strip(raw);if(forms.map(strip).includes(rs)||bare.map(strip).includes(rs))return{ok:true,v,note:'Almost! Watch the accent marks: '+c.es};
 const rb=raw.replace(/^(el|la|los|las) /,'');if(bare.includes(rb)||bare.map(strip).includes(strip(rb)))return{ok:false,v,note:'Right word, wrong article (gender): '+c.es};
 return{ok:false,v}}
/* listen mode: practice only (no scheduling) */
function renderListen(A,seg){const P=pool(),seen=P.filter(c=>S.cards[c.id]&&c.kind!=='num'),base=(seen.length>=8?seen:P.filter(c=>c.kind=='photo').slice(0,60));
 if(!lis){const c=base[Math.random()*base.length|0];const o=[c];let g=0;while(o.length<4&&g++<200){const x=base[Math.random()*base.length|0];if(!o.includes(x)&&!o.some(y=>y.es===x.es)&&x.kind==c.kind)o.push(x)}
  while(o.length<4){const x=P[Math.random()*P.length|0];if(!o.includes(x)&&!o.some(y=>y.es===x.es))o.push(x)}o.sort(()=>Math.random()-.5);lis={c,o,ans:null};setTimeout(()=>playKey(c.a,$('#lp')),250)}
 A.innerHTML=`<div class="sbar"><button class="x" onclick="go('home')">✕</button><div class="prog"><i style="width:${LST.n?LST.ok/LST.n*100:0}%"></i></div><div class="counts"><span class="cr">${LST.ok}/${LST.n}</span></div></div>${seg}
 <div class="panel" style="text-align:center"><button class="play" id="lp" style="width:76px;height:76px;font-size:30px">▶</button><p class="sub" style="margin:10px 0 0">${seen.length>=8?'Escucha y toca la foto correcta':'Preview words, learn some first for best results'}</p>
 ${lis.ans!=null?`<div class="word ${gcls(lis.c)}" style="font-size:30px;margin-top:10px">${artHTML(lis.c.es)}</div>`:''}</div>
 <div class="opts">${lis.o.map((o,i)=>`<button class="opt ${lis.ans!=null?(o==lis.c?'ok':i==lis.ans?'bad':'dim'):''}" data-i="${i}">${media(o)}</button>`).join('')}</div>
 ${lis.ans!=null?`<button class="btn brand" id="nx" style="margin-top:14px">Siguiente →</button>`:''}`;
 bindSeg(A);$('#lp').onclick=()=>playKey(lis.c.a,$('#lp'));
 A.querySelectorAll('.opt').forEach(b=>b.onclick=()=>{if(lis.ans!=null)return;lis.ans=+b.dataset.i;LST.n++;if(lis.o[lis.ans]==lis.c){LST.ok++;sfx('good')}else sfx('bad');render();playKey(lis.c.a)});
 const nx=$('#nx');if(nx)nx.onclick=()=>{lis=null;render()}}
/* ============ SOUNDS (pronunciation) ============ */
function exCard(w){const c=W.find(x=>x.es.toLowerCase()==w.toLowerCase()||x.alt.some(a=>a.toLowerCase()==w.toLowerCase())||x.es.replace(/^(el|la|los|las) /,'')==w);return c&&c.kind=='photo'?c:null}
function renderSounds(A){A.innerHTML=`<h1>Sonidos</h1><p class="sub">Learn how Spanish sounds before the words: how to shape your mouth, what to avoid, and lots of listening.</p>
 <div class="panel" style="display:flex;gap:12px;align-items:center"><div style="font-size:34px">🎧</div><div style="flex:1"><b>Minimal pairs: train your ear</b><div class="sub" style="font-size:13px">pero / perro, papa / papá… hear one, pick which. ${S.pairs.n?`Best so far: ${S.pairs.ok}/${S.pairs.n}`:''}</div></div><button class="btn sm brand" id="pairs">Jugar</button></div>
 <div class="list">${PR.sounds.map((p,i)=>`<button class="step" data-p="${i}"><div class="ic" style="font-family:var(--disp);font-weight:900;color:var(--brand);font-size:${p.sym.length>4?13:20}px">${esc(p.sym)}</div><div style="flex:1"><div class="t">${esc(p.title)}</div><div class="s">${esc(p.sound).slice(0,70)}${p.sound.length>70?'…':''}</div></div><div class="num">${S.pron[p.id]?'✅':''}</div></button>`).join('')}</div>`;
 A.querySelectorAll('[data-p]').forEach(b=>b.onclick=()=>openSound(+b.dataset.p));$('#pairs').onclick=openPairs}
function openSound(i){const p=PR.sounds[i];
 sheet(`<div class="sym" style="font-size:${p.sym.length>8?34:p.sym.length>5?44:56}px">${esc(p.sym)}${p.ipa?`<span class="ipa">${esc(p.ipa)}</span>`:''}</div><h1 style="font-size:25px;margin-top:8px">${esc(p.title)}</h1>
 <div class="sec"><h4>The sound</h4><p>${esc(p.sound)}</p></div><div class="sec yes"><h4>How to make it</h4><p>${esc(p.how)}</p></div><div class="sec no"><h4>Avoid (common English mistakes)</h4><p>${esc(p.avoid)}</p></div>
 ${p.drill?`<div class="sec" style="display:flex;gap:10px;align-items:center"><button class="play" id="dr">▶</button><div><h4>Drill: listen and repeat</h4><p style="font-weight:700">${esc(p.drill)}</p></div></div>`:''}
 ${p.spain&&p.spain.length?`<div class="sec" style="display:flex;gap:10px;align-items:center"><button class="play alt2" id="sp">▶</button><div><h4>Hear it in Spain 🇪🇸</h4><p>${p.spain.map(esc).join(' · ')}</p></div></div>`:''}
 <h2>Examples</h2><div class="exs">${p.exw.map((e,j)=>{const c=e.card?byId[e.card]:null;return `<button class="ex" data-j="${j}">${c?media(c):`<div class="noimg">${esc(e.t)}</div>`}<b>${esc(e.t)}</b></button>`}).join('')}</div>
 <button class="btn ${S.pron[p.id]?'ghost':'brand'}" id="done" style="margin-top:18px">${S.pron[p.id]?'✓ Practiced':'I practiced this sound ✓'}</button>
 <div style="display:flex;gap:10px;margin-top:10px">${i>0?`<button class="btn ghost" id="prev">← Prev</button>`:''}${i<PR.sounds.length-1?`<button class="btn ghost" id="next">Next →</button>`:''}</div>`);
 const sh=$('.sheet .in');sh.querySelectorAll('.ex').forEach(b=>b.onclick=()=>playKey(p.exw[+b.dataset.j].a));
 if(p.drill_a)$('#dr').onclick=()=>playKey(p.drill_a,$('#dr'));if(p.spain_a&&$('#sp'))$('#sp').onclick=()=>playSeq(p.spain_a);
 $('#done').onclick=()=>{S.pron[p.id]=now();save();sfx('good');closeSheet();if(i<PR.sounds.length-1)openSound(i+1);render()};
 if($('#prev'))$('#prev').onclick=()=>{closeSheet();openSound(i-1)};if($('#next'))$('#next').onclick=()=>{closeSheet();openSound(i+1)}}
let PG=null;
function openPairs(){PG={i:0,ok:0,n:0,group:null};pairRound()}
function pairRound(){const groups=PR.pairs;const g=PG.group!=null?groups[PG.group]:groups[Math.random()*groups.length|0];const pr=g.pairs[Math.random()*g.pairs.length|0];const k=Math.random()<.5?0:1;PG.cur={g,pr,k,ans:null};
 sheet(`<div class="grab"></div><h1 style="font-size:24px">🎧 Which one did you hear?</h1><p class="sub">${esc(g.name)}: ${esc(g.desc)}</p>
 <div class="chips" style="margin-top:8px"><span class="chip ${PG.group==null?'on':''}" data-g="-1">Mix</span>${groups.map((x,i)=>`<span class="chip ${PG.group==i?'on':''}" data-g="${i}">${esc(x.name)}</span>`).join('')}</div>
 <div style="text-align:center;margin-top:10px"><button class="play" id="pp" style="width:80px;height:80px;font-size:30px">▶</button></div>
 <div class="pairbtns">${pr.w.map((w,i)=>`<button data-i="${i}">${esc(w.t)}</button>`).join('')}</div>
 <p class="hint" id="pres">${PG.n?`${PG.ok}/${PG.n} correct`:'Tap ▶ to hear it again'}</p><button class="btn brand" id="pn" style="margin-top:10px;display:none">Next →</button>
 <div class="sec" style="margin-top:16px"><h4>Same sound, different spelling</h4><p>${PR.same.map(s=>`${esc(s[0].t)} = ${esc(s[1].t)}`).join(' · ')}</p></div>`);
 const play=()=>playKey(pr.w[k].a,$('#pp'));setTimeout(play,300);$('#pp').onclick=play;
 document.querySelectorAll('.pairbtns button').forEach(b=>b.onclick=()=>{if(PG.cur.ans!=null)return;const i=+b.dataset.i;PG.cur.ans=i;PG.n++;if(i==k){PG.ok++;b.classList.add('ok');sfx('good')}else{b.classList.add('bad');document.querySelector(`.pairbtns [data-i="${k}"]`).classList.add('ok');sfx('bad')}
  if(PG.n>=S.pairs.n||PG.ok/PG.n>S.pairs.ok/Math.max(1,S.pairs.n)){S.pairs={n:PG.n,ok:PG.ok};save()}
  $('#pres').textContent=`${PG.ok}/${PG.n} correct, tap each word to compare`;$('#pn').style.display='block';
  document.querySelectorAll('.pairbtns button').forEach(x=>x.onclick=()=>playKey(pr.w[+x.dataset.i].a))});
 $('#pn').onclick=()=>{closeSheet();pairRound()};
 document.querySelectorAll('.chips .chip').forEach(ch=>ch.onclick=()=>{const v=+ch.dataset.g;PG.group=v<0?null:v;closeSheet();pairRound()})}
/* ============ VERBS ============ */
function renderVerbs(A){A.innerHTML=`<h1>Tiempos verbales</h1><p class="sub">The 5 tenses you need most, in the order to learn them. Tap a tense for the explanation, endings, and full tables with audio.</p>
 <div class="list">${VB.tenses.map((t,i)=>`<button class="step" data-t="${i}"><div class="ic" style="font-family:var(--disp);font-weight:900;color:var(--brand)">${i+1}</div><div style="flex:1"><div class="t">${esc(t.es)} <span class="sub" style="font-size:13px">· ${esc(t.en)}</span></div><div class="s">${esc(t.when).slice(0,80)}…</div></div><div class="num">${S.verbs[t.id]?'✅':''}</div></button>`).join('')}</div>
 <div class="panel" style="margin-top:14px;display:flex;gap:12px;align-items:center"><div style="font-size:30px">🎯</div><div style="flex:1"><b>Conjugation drill</b><div class="sub" style="font-size:13px">Picture + person + tense → say it, then check with audio</div></div><button class="btn sm brand" id="vd">Practicar</button></div>
 <p class="sub" style="font-size:13px">Note: this app teaches Latin American Spanish, which uses <b>ustedes</b> for "you all". Spain also uses <b>vosotros</b>.</p>`;
 A.querySelectorAll('[data-t]').forEach(b=>b.onclick=()=>openTense(+b.dataset.t));$('#vd').onclick=()=>openDrill()}
function openTense(i){const t=VB.tenses[i];const end=e=>esc(e).replace(/(-\S+)/g,'<b class="end">$1</b>');
 sheet(`<div class="grab"></div><div class="gb" style="background:var(--bg);color:var(--brand)">TENSE ${i+1} OF 5</div><h1 style="font-size:27px">${esc(t.es)}</h1><p class="sub">${esc(t.en)}</p>
 <div class="sec yes"><h4>When to use it</h4><p>${esc(t.when)}</p></div><div class="sec"><h4>Signal words</h4><p><i>${esc(t.sig)}</i></p></div><div class="sec"><h4>Tip</h4><p>${esc(t.tip)}</p></div>
 <h2>Regular endings</h2><div class="panel" style="padding:10px 14px;overflow:auto"><table class="cj"><tr><td></td><td><b>-ar</b></td><td><b>-er</b></td><td><b>-ir</b></td></tr>${VB.persons.map((p,j)=>`<tr><td>${esc(p)}</td><td>${end(t.ar[j])}</td><td>${end(t.er[j])}</td><td>${end(t.ir[j])}</td></tr>`).join('')}</table></div>
 <h2>Key verbs</h2>${VB.verbs.map((v,vi)=>`<div class="panel" style="padding:12px 14px"><div style="display:flex;align-items:center;gap:10px">${v.card&&byId[v.card]&&byId[v.card].img?`<div style="width:52px;height:52px;border-radius:12px;overflow:hidden;flex:none">${media(byId[v.card])}</div>`:''}<div style="flex:1"><b style="font-family:var(--disp);font-size:20px">${esc(v.inf)}</b><div class="sub" style="font-size:13px">${esc(v.en)}</div></div><button class="play sm" data-va="${vi}">▶</button></div>
  <table class="cj">${v.forms[t.id].map((f,j)=>`<tr><td>${esc(VB.persons[j])}</td><td><b>${esc(f)}</b></td><td style="width:40px"><button class="play sm alt2" data-vf="${vi}:${j}">▶</button></td></tr>`).join('')}</table>
  <div class="sent" style="margin-top:8px;font-size:16px"><button class="play sm alt2" data-vx="${vi}">▶</button><div>${esc(v.ex[t.id])}</div></div></div>`).join('')}
 <button class="btn brand" id="tdone">${S.verbs[t.id]?'✓ Studied, drill this tense':'Mark as studied + drill it'}</button>`);
 const sh=$('.sheet .in');sh.querySelectorAll('[data-vf]').forEach(b=>b.onclick=()=>{const [vi,j]=b.dataset.vf.split(':').map(Number);playKey(VB.verbs[vi].audio[t.id][j],b)});
 sh.querySelectorAll('[data-vx]').forEach(b=>b.onclick=()=>playKey(VB.verbs[+b.dataset.vx].exa[t.id],b));
 sh.querySelectorAll('[data-va]').forEach(b=>b.onclick=()=>playSeq(VB.verbs[+b.dataset.va].audio[t.id]));
 $('#tdone').onclick=()=>{S.verbs[t.id]=now();save();closeSheet();openDrill(t.id)}}
let VD=null;
function openDrill(tid){VD={tid:tid||null,n:0,ok:0};drillRound()}
function drillRound(){const tenses=VD.tid?[VD.tid]:Object.keys(S.verbs).length?Object.keys(S.verbs):['pres'];const tid=tenses[Math.random()*tenses.length|0];const t=VB.tenses.find(x=>x.id==tid);
 const v=VB.verbs[Math.random()*VB.verbs.length|0];const j=Math.random()*5|0;VD.cur={t,v,j,shown:false};const c=v.card&&byId[v.card];
 sheet(`<div class="grab"></div><div style="display:flex;justify-content:space-between;align-items:center"><div class="gb" style="background:var(--bg);color:var(--brand);margin:0">${esc(t.es.toUpperCase())}</div><div class="pill">${VD.ok}/${VD.n}</div></div>
 <div class="fc" style="margin-top:12px">${c&&c.img?`<div style="max-height:34vh;overflow:hidden">${media(c)}</div>`:''}<div class="back"><div class="sub">${esc(v.inf)} · ${esc(t.en)}</div><div class="word" style="font-size:34px;margin-top:6px">${esc(VB.persons[j].split(' / ')[0])} … ?</div>
 <input class="inp" id="dinp" style="margin-top:12px" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="Say it, or type it"><div id="dres"></div></div></div>
 <button class="btn brand" id="dchk" style="margin-top:12px">Mostrar</button><button class="btn ghost" id="dnx" style="margin-top:10px;display:none">Siguiente →</button>`);
 const inp=$('#dinp'),ans=v.forms[t.id][j];
 const chk=()=>{if(VD.cur.shown)return;VD.cur.shown=true;const val=clean(inp.value);let ok=null;if(val){ok=val==clean(ans)||strip(val)==strip(clean(ans));VD.n++;if(ok)VD.ok++;sfx(ok?'good':'bad');inp.classList.add(ok?'ok':'bad')}
  $('#dres').innerHTML=`<div class="word" style="font-size:30px;margin-top:12px;color:var(--good)">${esc(ans)}</div><div class="sent" style="font-size:16px"><button class="play sm alt2" id="dx">▶</button><div>${esc(v.ex[t.id])}</div></div>`;
  playKey(v.audio[t.id][j]);$('#dx').onclick=()=>playKey(v.exa[t.id],$('#dx'));$('#dchk').style.display='none';$('#dnx').style.display='block'};
 $('#dchk').onclick=chk;inp.onkeydown=e=>{if(e.key=='Enter')chk()};$('#dnx').onclick=()=>{closeSheet();drillRound()}}
/* ============ WORDS (browse) ============ */
let wq='',wcat='';
function renderWords(A){const q=strip(wq.toLowerCase());const list=W.filter(c=>(!wcat||c.cat==wcat)&&(!q||strip((c.es+' '+c.alt.join(' ')).toLowerCase()).includes(q)||c.id==q||c.b.some(n=>('b'+n)==q||String(n)==q)));
 A.innerHTML=`<h1>Palabras</h1><p class="sub">${W.length} words with photos and audio. Tap one to hear it.</p>
 <input class="search" id="ws" placeholder="Buscar… (Spanish, or Briston # like 354)" value="${esc(wq)}">
 <div style="overflow-x:auto;white-space:nowrap;margin-bottom:8px"><span class="chip ${!wcat?'on':''}" data-c="">Todas</span>${CATS.filter(k=>k.n).map(k=>`<span class="chip ${wcat==k.name?'on':''}" data-c="${esc(k.name)}">${k.icon} ${esc(k.name)}</span>`).join('')}</div>
 <div class="grid3">${list.slice(0,240).map(c=>`<button class="mini ${gcls(c)}" data-id="${c.id}">${media(c)}<div class="w"><span class="art">${artHTML(c.es)}</span><small>${S.cards[c.id]?'✓ ':''}${c.b.length?'#'+c.b[0]:c.id}</small></div></button>`).join('')}</div>${list.length>240?`<p class="hint">Showing 240 of ${list.length}. Search to narrow.</p>`:''}`;
 const ws=$('#ws');ws.oninput=()=>{wq=ws.value;clearTimeout(ws._t);ws._t=setTimeout(()=>{renderWords(A);const n=$('#ws');n.focus();n.setSelectionRange(n.value.length,n.value.length)},250)};
 A.querySelectorAll('[data-c]').forEach(b=>b.onclick=()=>{wcat=b.dataset.c;renderWords(A)});A.querySelectorAll('[data-id]').forEach(b=>b.onclick=()=>openWord(b.dataset.id))}
function openWord(id){const c=byId[id];c._si=pickSentence(c);const s=S.cards[c.id];
 sheet(`<div class="grab"></div><div class="fc ${gcls(c)}">${media(c)}<div class="gstripe"></div>${backHTML(c)}</div>
 <div class="panel" style="margin-top:12px">${c.s.map((x,i)=>`<div class="sent" style="margin:6px 0;max-width:none"><button class="play sm alt2" data-s="${i}">▶</button><div>${hiWord(x.t,c)}</div></div>`).join('')}</div>
 <div class="panel sub" style="font-size:13px">${s?`Next review: ${new Date(s.due).toLocaleDateString()} · interval ${s.ivl}d · ease ${s.ease.toFixed(2)} · reviews ${s.reps}`:'Not studied yet'}${c.credit?`<div class="credit">📷 ${esc(c.credit)}</div>`:''}</div>`);
 bindBack(document,c);document.querySelectorAll('.sheet [data-s]').forEach(b=>b.onclick=()=>playKey(c.s[+b.dataset.s].a,b));playKey(c.a,$('#pw'))}
function openCat(name){wcat=name;wq='';go('words')}
/* ============ ME / settings ============ */
function renderMe(A){const total=Object.values(S.log).reduce((a,l)=>a+l.n+l.r,0),again=Object.values(S.log).reduce((a,l)=>a+l.a,0);const acc=total?Math.round((1-again/total)*100):0;
 const fut=[];for(let i=1;i<=7;i++){const ds=addDays(dayStart(now()),i);fut.push(Object.values(S.cards).filter(s=>s.step<0&&s.due>=ds&&s.due<addDays(ds,1)).length)}const mx=Math.max(1,...fut);
 A.innerHTML=`<h1>Tu progreso</h1>
 <div class="tiles"><div class="tile"><b>${streak()}🔥</b><span>racha</span></div><div class="tile"><b>${total}</b><span>repasos</span></div><div class="tile"><b>${acc}%</b><span>acierto</span></div></div>
 <h2>Próximos 7 días</h2><div class="panel"><div style="display:flex;align-items:flex-end;gap:8px;height:90px">${fut.map((n,i)=>`<div style="flex:1;text-align:center;font-size:11px;color:var(--ink2)"><div style="height:${n/mx*64}px;background:linear-gradient(var(--brand2),var(--brand));border-radius:8px 8px 3px 3px;min-height:3px"></div>${n}<br>+${i+1}d</div>`).join('')}</div></div>
 <h2>Ajustes</h2><div class="panel">
 <div class="row2"><div><b>Palabras nuevas por día</b><div class="sub" style="font-size:13px">New words per day (default 10)</div></div><input type="number" id="npd" min="0" max="100" value="${S.cfg.newPerDay}"></div>
 <div class="row2"><div><b>Máximo de repasos</b><div class="sub" style="font-size:13px">Review limit per day</div></div><input type="number" id="mrev" min="10" max="999" value="${S.cfg.maxRev}"></div>
 ${tog('autoplay','Auto-play word audio','Plays when the answer is shown')}${tog('sentAudio','Then play an example sentence','A different sentence each time')}${tog('audioFirst','Audio-first mode','Blur photo & play audio first (tap to reveal)')}${tog('showPr','Show pronunciation respelling','Turn off to rely on native audio (Fluent Forever style)')}${tog('sfx','Sound effects','Chimes and feedback sounds')}
 <div class="row2"><div><b>Tema</b></div><select id="thm">${[['auto','Automático'],['light','Claro'],['dark','Oscuro']].map(([v,l])=>`<option value="${v}" ${S.cfg.theme==v?'selected':''}>${l}</option>`).join('')}</select></div></div>
 <h2>Categorías para palabras nuevas</h2><div class="panel"><p class="sub" style="margin-top:0;font-size:13px">New words come in path order from the categories you leave on.</p>${CATS.filter(k=>k.n).map(k=>{const on=catsOn();return `<span class="chip ${!on||on.has(k.name)?'on':''}" data-k="${esc(k.name)}">${k.icon} ${esc(k.name)}</span>`}).join('')}<div style="margin-top:6px"><button class="btn sm ghost" id="call">Todas</button></div></div>
 <h2>Copia de seguridad</h2><div class="panel"><p class="sub" style="margin-top:0;font-size:13px">Progress is saved on this device (browser storage). Download a backup file now and then, and import it on another device or browser.</p>
 <button class="btn brand" id="exp">⬇️ Download backup</button><label class="btn ghost" style="margin-top:10px;text-align:center">⬆️ Import backup file<input type="file" id="impf" accept=".json,application/json" style="display:none"></label>
 <details style="margin-top:10px"><summary class="sub">Copy / paste instead</summary><textarea id="io" rows="4" style="margin-top:8px"></textarea><div style="display:flex;gap:8px;margin-top:8px"><button class="btn sm ghost" id="cp">Copy</button><button class="btn sm ghost" id="ps2">Import pasted</button></div></details>
 <button class="btn ghost" id="rst" style="margin-top:14px;color:var(--bad)">Reset all progress</button></div>
 <h2>Créditos</h2><div class="panel sub" style="font-size:13px">Photos: Wikimedia Commons and Openverse (CC0 / CC BY / CC BY-SA). Credit for each photo is shown in the word details and listed in LICENSES.txt. Fallback icons: OpenMoji (CC BY-SA 4.0). Audio: Microsoft neural voices (es-MX Dalia & Jorge, es-ES Álvaro) via edge-tts. Word lists: Fluent Forever 625 (Gabriel Wyner) + Briston 600 card set (your own cards). Version ${D.version}.</div>`;
 $('#npd').onchange=e=>{S.cfg.newPerDay=Math.max(0,+e.target.value||0);save();toast('Guardado')};$('#mrev').onchange=e=>{S.cfg.maxRev=Math.max(10,+e.target.value||200);save();toast('Guardado')};
 A.querySelectorAll('[data-tog]').forEach(i=>i.onchange=()=>{S.cfg[i.dataset.tog]=i.checked;save()});$('#thm').onchange=e=>{S.cfg.theme=e.target.value;save();applyTheme()};
 A.querySelectorAll('[data-k]').forEach(ch=>ch.onclick=()=>{let on=catsOn()||new Set(CATS.filter(k=>k.n).map(k=>k.name));const k=ch.dataset.k;on.has(k)?on.delete(k):on.add(k);S.cfg.cats=[...on];if(!on.size)S.cfg.cats=null;save();renderMe(A)});
 $('#call').onclick=()=>{S.cfg.cats=null;save();renderMe(A)};
 $('#exp').onclick=exportBackup;$('#impf').onchange=e=>{const f=e.target.files[0];if(!f)return;const r=new FileReader();r.onload=()=>importBackup(r.result);r.readAsText(f)};
 $('#cp').onclick=()=>{const t=JSON.stringify(S);$('#io').value=t;try{navigator.clipboard.writeText(t);toast('Copied')}catch(e){}};$('#ps2').onclick=()=>importBackup($('#io').value);
 $('#rst').onclick=()=>{if(confirm('Erase ALL progress on this device? (Download a backup first!)')){localStorage.removeItem(LSK);load();save();go('home')}}}
function tog(k,t,s){return `<div class="row2"><div><b>${t}</b><div class="sub" style="font-size:13px">${s}</div></div><label class="sw2"><input type="checkbox" data-tog="${k}" ${S.cfg[k]?'checked':''}><span></span></label></div>`}
function exportBackup(){const t=JSON.stringify(Object.assign({app:'fotos-y-palabras-ultimate',exported:new Date().toISOString()},S));try{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([t],{type:'application/json'}));a.download='fotos-y-palabras-backup-'+dayKey(now())+'.json';document.body.appendChild(a);a.click();a.remove();toast('Backup downloaded')}catch(e){$('#io').value=t}}
function importBackup(txt){try{const v=JSON.parse(txt);if(!v.cards||!v.cfg)throw 0;if(!confirm(`Import backup with ${Object.keys(v.cards).length} studied words? This replaces progress on this device.`))return;delete v.app;delete v.exported;S=v;S.cfg=Object.assign({},DEF.cfg,S.cfg||{});['cards','notes','log','pron','verbs'].forEach(k=>S[k]=S[k]||{});S.pairs=S.pairs||{n:0,ok:0};save();applyTheme();toast('Imported ✓');go('home')}catch(e){alert('That file is not a valid backup.')}}
/* ============ sheet ============ */
function sheet(html){closeSheet();const d=document.createElement('div');d.className='sheet';d.innerHTML=`<div class="in">${html}</div>`;d.onclick=e=>{if(e.target==d)closeSheet()};document.body.appendChild(d);sheetOpen=d}
function closeSheet(){stopAudio();if(sheetOpen){sheetOpen.remove();sheetOpen=null}}
/* ============ boot ============ */
document.addEventListener('keydown',e=>{if(sheetOpen&&e.key=='Escape')return closeSheet();if(view!='study'||sheetOpen||e.target.tagName=='INPUT')return;
 if(e.code=='Space'&&!shown&&sess&&(sess.mode=='say'||sess.mode=='cloze')){e.preventDefault();reveal()}else if(shown&&'1234'.includes(e.key)){doGrade(+e.key)}else if(shown&&e.key=='r'){playKey(cur.a,$('#pw'))}});
function boot(){load();applyTheme();matchMedia('(prefers-color-scheme: dark)').addEventListener('change',applyTheme);
 document.querySelectorAll('.tab').forEach(b=>b.onclick=()=>go(b.dataset.v));
 document.addEventListener('visibilitychange',()=>{if(!document.hidden&&view=='home')render()});go('home')}
window.APP={get S(){return S},counts,nextCard,grade,nextIvl,dayStart,dayKey,checkTyped,go,streak,W,byId,pickSentence,save,load};
boot();
