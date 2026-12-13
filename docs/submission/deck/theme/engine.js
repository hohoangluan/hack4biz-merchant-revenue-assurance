const NOTES = /*@notes*/;
const $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
const stage=$('#stage'), slides=$$('.slide'), N=slides.length;
const SECS=/*@sections*/;
const LANG=document.documentElement.lang||'vi';
const T=LANG.startsWith('vi')?{step:'bước',sec:'giây',mark:'mốc'}:{step:'step',sec:'s',mark:'target'};
const ICONS={
 users:'<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0M16 5a3.5 3.5 0 0 1 0 6.5M18 14.5a6 6 0 0 1 3.5 5.5"/>',
 shield:'<path d="M12 3 4 6v6c0 5 3.5 8 8 9 4.500-1 8-4 8-9V6z"/><path d="m9 12 2 2 4-4"/>',
 rocket:'<path d="M12 3c4 2 6 6 5 11l-2 2H9l-2-2c-1-5 1-9 5-11zM9 16l-2 5M15 16l2 5M12 16v4"/><circle cx="12" cy="9" r="2"/>',
 clock:'<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
 chart:'<path d="M4 4v16h16M8 16v-5M12 16V8M16 16v-8"/>',
 cloud:'<path d="M7 18a5 5 0 0 1-.5-10A6 6 0 0 1 18 9a4.500 4.500 0 0 1-.5 9z"/>',
 lock:'<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
 doc:'<path d="M6 3h8l4 4v14H6zM14 3v4h4M9 12h6M9 16h6"/>',
 bulb:'<path d="M9 18h6M10 21h4M12 3a6 6 0 0 1 3.500 11c-.5.500-.5 1-.5 2H9c0-1 0-1.500-.5-2A6 6 0 0 1 12 3z"/>',
 target:'<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
 user:'<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
 db:'<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
 layers:'<path d="m12 3 9 5-9 5-9-5zM3 13l9 5 9-5"/>',
 chat:'<path d="M21 12a8 8 0 0 1-11.5 7.2L3 21l1.8-6A8 8 0 1 1 21 12z"/>',
 pin:'<path d="M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 0 1 16 0z"/><circle cx="12" cy="10" r="3"/>',
 check:'<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>',
 map:'<path d="M9 4 3 6v14l6-2 6 2 6-2V4l-6 2zM9 4v14M15 6v14"/>',
 loop:'<path d="M20 12a8 8 0 0 1-14 5M4 12a8 8 0 0 1 14-5M18 3v4h-4M6 21v-4h4"/>',
 pulse:'<path d="M3 12h4l3 8 4-16 3 8h4"/>',
 code:'<path d="m8 7-5 5 5 5M16 7l5 5-5 5"/>',
 box:'<path d="m12 3 8 4.5v9L12 21l-8-4.5v-9zM4 7.5l8 4.5 8-4.5M12 12v9"/>',
 split:'<path d="M4 12h5l5-6h6M9 12l5 6h6M17 3l3 3-3 3M17 15l3 3-3 3"/>',
 spark:'<path d="m12 3 2 5.5L19.500 11 14 13l-2 6-2-6-5.500-2L10 8.500z"/>',
 bell:'<path d="M6 16V10a6 6 0 0 1 12 0v6l2 2H4zM10 21h4"/>'
};
$$('[data-ic]').forEach(e=>{e.outerHTML=`<svg class="i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[e.dataset.ic]}</svg>`});

/*@init*/

/* diagrams: connectors are computed from node boxes */
const NS='http://www.w3.org/2000/svg';
const el=(t,a)=>{const n=document.createElementNS(NS,t);for(const k in a)n.setAttribute(k,a[k]);return n};
const DIR={l:[-1,0],r:[1,0],t:[0,-1],b:[0,1]};
function anchor(n,s){const x=+n.style.getPropertyValue('--x'),y=+n.style.getPropertyValue('--y'),w=+n.style.getPropertyValue('--w'),h=+n.style.getPropertyValue('--h');
  return s==='l'?[x,y+h/2]:s==='r'?[x+w,y+h/2]:s==='t'?[x+w/2,y]:[x+w/2,y+h]}
$$('.dg').forEach(dg=>{
  const svg=el('svg',{'aria-hidden':'true'}); dg.appendChild(svg);
  $$(':scope>i[data-e]',dg).forEach(spec=>{
    const [A,B]=spec.dataset.e.split('>').map(p=>p.split(':'));
    const na=$(`[data-n="${A[0]}"]`,dg), nb=$(`[data-n="${B[0]}"]`,dg);
    const p=anchor(na,A[1]); let q=anchor(nb,B[1]);
    /* a wide target layer is entered level with the source */
    if(nb.classList.contains('zone')&&B[1]==='r') q=[q[0],Math.max(+nb.style.getPropertyValue('--y')+18,Math.min(p[1],+nb.style.getPropertyValue('--y')+ +nb.style.getPropertyValue('--h')-18))];
    const u=DIR[A[1]], v=DIR[B[1]];
    const span=Math.abs((q[0]-p[0])*(u[0]||v[0]?1:0))+0, gx=Math.abs(q[0]-p[0]), gy=Math.abs(q[1]-p[1]);
    const k1=Math.max(8,(u[0]?gx:gy)*.5), k2=Math.max(8,(v[0]?gx:gy)*.5);
    const e2=[q[0]+v[0]*5,q[1]+v[1]*5];
    const d=`M${p} C${[p[0]+u[0]*k1,p[1]+u[1]*k1]} ${[e2[0]+v[0]*k2,e2[1]+v[1]*k2]} ${e2}`;
    const g=el('g',{class:'e '+spec.className}); g.style.setProperty('--d',(spec.dataset.d||.3)+'s');
    if(spec.dataset.when) g.dataset.when=spec.dataset.when;
    if(spec.dataset.id) g.dataset.id=spec.dataset.id;
    const dash=spec.classList.contains('dash');
    const ln=el('path',{class:'ln',d}); if(!dash) ln.setAttribute('pathLength','1'); g.appendChild(ln);
    const a=Math.atan2(-v[1],-v[0])*180/Math.PI;
    g.appendChild(el('path',{class:'hd',d:'M2 0L-7 -5L-7 5Z',transform:`translate(${q}) rotate(${a})`}));
    const dot=el('circle',{class:'pt',r:3.6}); const m=el('animateMotion',{path:d,repeatCount:'indefinite',dur:Math.max(1.1,Math.hypot(gx,gy)/90)+'s'}); dot.appendChild(m); g.appendChild(dot);
    svg.appendChild(g);
    if(spec.dataset.label){const t=document.createElement('span');t.className='lbl rv';t.textContent=spec.dataset.label;t.style.setProperty('--d',(+spec.dataset.d+.4)+'s');
      const mid=ln.getPointAtLength? null:null; const tmp=el('path',{d}); const L=tmp.getTotalLength(), pt=tmp.getPointAtLength(L/2);
      t.style.left=pt.x+'px';t.style.top=pt.y+'px';dg.appendChild(t)}
    spec.remove();
  });
});

/* per-slide step behaviour */
const edge=(s,id)=>$(`g[data-id="${id}"]`,s);
const HOOK={
/*@hooks*/
};
function tween(node,to){
  const from=parseInt(node.textContent)||0, t0=performance.now(); cancelAnimationFrame(node._r);
  const f=now=>{const t=Math.max(0,Math.min(1,(now-t0)/600)),e=1-Math.pow(1-t,3);node.textContent=Math.round(from+(to-from)*e)+'%';if(t<1)node._r=requestAnimationFrame(f)};
  node._r=requestAnimationFrame(f);
}

/* engine */
let cur=-1, step=0;
function fit(){stage.style.transform=`translate(-50%,-50%) scale(${Math.min(innerWidth/1280,innerHeight/720)})`}
addEventListener('resize',fit); fit();
const dots=$('#dots'); let mark=0;
slides.forEach((s,i)=>{
  const d=document.createElement('i');d.onclick=()=>go(i);dots.appendChild(d);
  mark+=+s.dataset.dur; s.dataset.mark=mark;
  if(i){const n=+s.dataset.sec;const p=document.createElement('div');p.className='sec';p.innerHTML=`<b>${n}</b><span>${SECS[n-1]}</span><div class="segs">${SECS.map((_,j)=>`<i class="${j<n-1?'done':j===n-1?'on':''}"></i>`).join('')}</div>`;s.prepend(p)}
});
function countUp(node){
  const to=parseFloat(node.dataset.count),dec=+(node.dataset.dec||0),t0=performance.now();
  const fmt=v=>v.toLocaleString(LANG,{minimumFractionDigits:dec,maximumFractionDigits:dec});
  if(matchMedia('(prefers-reduced-motion:reduce)').matches){node.textContent=fmt(to);return}
  node.textContent=fmt(0);
  const f=now=>{const t=Math.max(0,Math.min(1,(now-t0-400)/1400)),e=1-Math.pow(1-t,3);node.textContent=fmt(to*e);if(t<1&&slides[cur].contains(node))requestAnimationFrame(f);else node.textContent=fmt(to)};
  requestAnimationFrame(f);
}
function setStep(k){
  const s=slides[cur]; step=k; s.dataset.step=k;
  const dimming=s.hasAttribute('data-focus')||s.querySelector('.nd[data-when]')!==null;
  s.classList.toggle('focus',dimming&&k>0);
  $$('[data-when]',s).forEach(e=>e.classList.toggle('on',e.dataset.when.split(',').includes(String(k))));
  HOOK[s.id]&&HOOK[s.id](s,k);
  label();
}
function label(){
  const m=+(slides[cur].dataset.steps||0);
  $('#cnt').textContent=(cur+1)+' / '+N;
  $('#pg').textContent=(m?T.step+' '+step+'/'+m+'  ':'')+(cur+1)+' / '+N;
}
function go(n,dir,atEnd){
  n=Math.max(0,Math.min(N-1,n)); if(n===cur) return;
  dir=dir||(n>cur?1:-1);
  const old=slides[cur], s=slides[n];
  slides.forEach(x=>x.style.setProperty('--tx',(dir*60)+'px'));
  if(old){clearInterval(old._t);old.classList.remove('active');old.classList.add('leaving');setTimeout(()=>{if(!old.classList.contains('active'))old.classList.remove('leaving')},700)}
  s.classList.remove('leaving'); s.classList.add('active'); cur=n;
  setStep(atEnd?+(s.dataset.steps||0):0);
  $$('svg',s).forEach(v=>v.setCurrentTime&&v.setCurrentTime(0));
  $$('[data-count]',s).forEach(countUp);
  $('#bar').style.width=((n+1)/N*100)+'%';
  $$('#dots i').forEach((d,i)=>d.classList.toggle('on',i===n));
  showNote();
  try{history.replaceState(null,'','#'+(n+1))}catch(e){}
}
const next=()=>step<+(slides[cur].dataset.steps||0)?setStep(step+1):go(cur+1,1);
const prev=()=>step>0?setStep(step-1):go(cur-1,-1,true);
function showNote(){const n=NOTES[cur];$('#notes').innerHTML=`<div class="t">${cur+1}/${N}, ${slides[cur].dataset.dur} ${T.sec}</div>`+n.say.map(p=>`<p>${p}</p>`).join('')+(n.remind.length?`<div class="remind"><b>Nhắc người nói (không đọc)</b>${n.remind.map(p=>`<p>${p}</p>`).join('')}</div>`:'')}
const fmtT=s=>Math.floor(s/60)+':'+String(s%60).padStart(2,'0');
let tick=null;
function toggleClock(){
  const c=$('#clock');
  if(c.classList.toggle('on')){const t0=Date.now();const f=()=>{const s=Math.floor((Date.now()-t0)/1000),m=+slides[cur].dataset.mark;c.textContent=fmtT(s)+'  → '+T.mark+' '+fmtT(m);c.style.color=s>m+8?'var(--red)':s>m?'#B45309':''};f();tick=setInterval(f,250)}
  else clearInterval(tick);
}
$('#next').onclick=next; $('#prev').onclick=prev;
$$('[data-go]').forEach(c=>{c.onclick=()=>setStep(+c.dataset.go);c.onkeydown=e=>{if(e.key==='Enter'){e.stopPropagation();setStep(+c.dataset.go)}}});
$$('.slot img').forEach(i=>{if(!i.closest('.uislot'))i.onclick=()=>i.classList.toggle('zoom')});
addEventListener('keydown',e=>{
  if(e.target.isContentEditable||e.ctrlKey||e.metaKey||e.altKey) return;
  if(['ArrowRight','ArrowDown','PageDown',' ','Enter'].includes(e.key)){e.preventDefault();next()}
  else if(['ArrowLeft','ArrowUp','PageUp','Backspace'].includes(e.key)){e.preventDefault();prev()}
  else if(e.key==='Home')go(0); else if(e.key==='End')go(N-1);
  else if(e.key.toLowerCase()==='n')$('#notes').classList.toggle('on');
  else if(e.key.toLowerCase()==='t')toggleClock();
  else if(e.key.toLowerCase()==='f')document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen?.();
});
let tx=null;
addEventListener('touchstart',e=>tx=e.touches[0].clientX,{passive:true});
addEventListener('touchend',e=>{if(tx===null)return;const d=e.changedTouches[0].clientX-tx;if(Math.abs(d)>50)d<0?next():prev();tx=null});
let lock=0;
addEventListener('wheel',e=>{const t=Date.now();if(e.target.closest&&e.target.closest('#notes'))return;if(t<lock||Math.abs(e.deltaY)<30)return;lock=t+700;e.deltaY>0?next():prev()},{passive:true});
{const nav=$('#nav');let t;const wake=()=>{nav.classList.remove('idle');clearTimeout(t);t=setTimeout(()=>nav.classList.add('idle'),2200)};addEventListener('mousemove',wake);wake()}
go((parseInt(location.hash.slice(1))||1)-1,1);
