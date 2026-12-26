const css=document.createElement('style');css.textContent=`@font-face{font-family:O;src:url(Outfit.ttf);font-weight:100 900}@font-face{font-family:S;src:url(InstrumentSerif-Italic.woff2);font-style:italic}
*{box-sizing:border-box;margin:0}body{width:1080px;height:1920px;overflow:hidden;background:#0b0a10;color:#f4f2fa;font-family:O;position:relative}
#bg{position:absolute;inset:-200px;background:radial-gradient(700px 760px at 50% 50%,rgba(139,92,246,.34),transparent 70%),radial-gradient(600px 600px at 85% 20%,rgba(60,70,190,.16),transparent 70%)}
svg{position:absolute;inset:0;font-family:O}.T{position:absolute;left:90px;width:900px;line-height:1.08;font-weight:400;letter-spacing:-.02em}.T .l{display:block;white-space:nowrap;padding:.03em 0 .1em}.w{display:inline-block;margin-right:.24em;opacity:0}
.b{font-weight:700}.k{font-family:S;font-style:italic;color:#b79cff;font-size:1.62em;line-height:.95;padding-right:.05em}.m{color:#a19bb5}.cp{position:absolute;left:0;width:1030px;top:1500px;text-align:center;opacity:0}.cp span{display:inline-block;background:rgba(11,10,16,.78);border:2px solid #2a2638;border-radius:22px;padding:12px 30px;font-size:56px;font-weight:700}.cp em{font-style:normal;border-bottom:6px solid transparent;margin:0 .1em}`;document.head.append(css);
document.body.insertAdjacentHTML('beforeend','<div id=bg></div><svg id=s viewBox="0 0 1080 1920" fill="none" stroke-linecap="round" stroke-linejoin="round"></svg><div id=t></div>');
const D=DUR,tl=gsap.timeline({paused:true}),s=document.getElementById('s'),t=document.getElementById('t'),EV=window.EV=[];
const ev=(n,at)=>EV.push([n,+at.toFixed(3)]),P='#8b5cf6',L='#c4b5fd',X='#f4f2fa',C='#15131d',B='#3a3550',G='#25d366',Q='#a19bb5';
const w=(l,i)=>W[l][i][1],a0=l=>W[l][0][1],z1=l=>W[l][W[l].length-1][2];
function txt(y,out,size,lines){const d=document.createElement('div');d.className='T';d.style.top=y+'px';d.style.fontSize=size+'px';t.append(d);
 for(const ln of lines){const l=document.createElement('span');l.className='l';d.append(l);for(const [x,at,c] of ln){const e=document.createElement('span');e.className='w '+(c||'');e.textContent=x;l.append(e);
  tl.fromTo(e,{opacity:0,y:c=='k'?46:34,rotation:c=='k'?-4:0,filter:'blur(8px)'},{opacity:1,y:0,rotation:0,filter:'blur(0px)',duration:c=='k'?.4:.26,ease:c=='k'?'back.out(1.6)':'power3.out'},at-.06);if(c=='k')ev('pop',at)}}
 tl.to(d,{opacity:0,y:-60,duration:.22,ease:'power2.in'},out-.24)}
const g=(id,h,o=0)=>{s.insertAdjacentHTML('beforeend',`<g id="${id}" opacity="${o}">${h}</g>`);return document.getElementById(id)};
const T=(x,y,z,tx,f=X,wt=500,a='start')=>`<text x="${x}" y="${y}" font-size="${z}" font-weight="${wt}" fill="${f}" text-anchor="${a}">${tx}</text>`;
const R=(x,y,w,h,r,f=C,st=B,sw=3)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${f}" stroke="${st}" stroke-width="${sw}"/>`;
const IN=(q,at,y=90)=>{tl.fromTo(q,{opacity:0,y},{opacity:1,y:0,duration:.42,ease:'power3.out'},at);ev('whoosh',at+.2)},OUT=(q,at)=>tl.to(q,{opacity:0,y:-60,duration:.24,ease:'power2.in'},at-.26);
const POP=(q,at,o,e='pop')=>{tl.fromTo(q,{opacity:0,scale:.5,...(o?{svgOrigin:o}:{transformOrigin:'50% 50%'})},{opacity:1,scale:1,duration:.34,ease:'back.out(1.7)'},at);if(e)ev(e,at+.03)};
let st='';for(let i=0;i<46;i++)st+=`<circle class=pt cx="${(i*137.5)%1080}" cy="${(i*211.3)%1920}" r="${1.2+i%3*.8}" fill="${L}" opacity="${.12+i%4*.08}"/>`;g('pts',st,1);
s.insertAdjacentHTML('afterbegin',`<defs><mask id=mk><rect x=-400 y=-400 width=800 height=800 fill=black /><circle r=250 fill=white /><circle id=mc cx=120 cy=-60 r=225 fill=black /></mask><radialGradient id=lg><stop offset=0 stop-color="${L}"/><stop offset=1 stop-color="${P}"/></radialGradient></defs>`);
// icones 100x100 centrados
const I={voz:'<rect x=-16 y=-48 width=32 height=58 rx=16 /><path d="M-32 -8a32 32 0 0 0 64 0M0 26V48M-20 48H20"/>',
guitarra:'<path d="M50 -50L4 -4M42 -56L58 -40M8 -14C-6 -26 -20 -18 -22 -6C-40 -8 -56 6 -52 26C-48 48 -22 56 -8 42C2 32 0 22 6 18C20 14 26 0 14 -10Z"/><circle cx=-22 cy=18 r=9 />',
bateria:'<ellipse cx=0 cy=-8 rx=44 ry=15 /><path d="M-44 -8V26C-44 46 44 46 44 26V-8M-44 8L-22 36L0 14L22 36L44 8M-14 -18L-50 -52M14 -18L50 -52"/>',
teclado:'<rect x=-54 y=-26 width=108 height=52 rx=8 /><path d="M-32 -26V26M-11 -26V26M11 -26V26M32 -26V26"/><path d="M-32 -26V2M-11 -26V2M11 -26V2M32 -26V2" stroke-width=12 stroke-linecap=butt />',
som:'<rect x=-32 y=-50 width=64 height=100 rx=12 /><circle cy=16 r=19 /><circle cy=-26 r=8 />',
sino:'<path d="M-40 28H40C28 14 30 2 28 -14C26 -36 14 -46 0 -46C-14 -46 -26 -36 -28 -14C-30 2 -28 14 -40 28ZM-12 40a12 12 0 0 0 24 0"/>'};
const ic=(n,x,y,k=1,c=X,sw=6)=>`<g transform="translate(${x} ${y}) scale(${k})" stroke="${c}" stroke-width="${sw}">${I[n]}</g>`;
const F=[['Voz','Ana'],['Guitarra','Rui'],['Bateria','Tiago'],['Som','Marta']];
function escala(p,FF=F){return R(130,830,770,620,44)+T(180,912,46,'Domingo, 10h',X,700)+`<path d="M130 950H900" stroke="${B}" stroke-width=3 />`+FF.map(([a,b],i)=>{const y=975+i*114;return T(180,y+64,38,a,Q,500)+`<rect x=430 y=${y} width=430 height=92 rx=24 stroke="#6b6485" stroke-width=3 stroke-dasharray="12 12"/><g id=${p}${i} opacity=0>${R(430,y,430,92,24,'#2a2146',P)}<circle cx=482 cy=${y+46} r=25 fill="${P}"/>${T(482,y+57,30,b[0],X,700,'middle')}${T(526,y+60,40,b,X,600)}</g>`}).join('')}
const botao=p=>`<g id=${p} opacity=0>${R(130,1480,770,120,40,P,'none')}<g id=${p}1>${T(515,1557,50,'Aprovar',X,700,'middle')}</g><g id=${p}2 opacity=0><path d="M372 1540l22 24l44 -50" stroke="${X}" stroke-width=9 />${T(462,1557,50,'Aprovada',X,700)}</g></g>`;
const clica=(p,at)=>{tl.to('#'+p,{scale:.94,svgOrigin:'515 1540',duration:.09,yoyo:true,repeat:1},at).to(`#${p}1`,{opacity:0,duration:.08},at+.09).to(`#${p}2`,{opacity:1,duration:.12},at+.11);ev('click',at+.05);ev('sino',at+.2)};
const enche=(p,a,b)=>[0,1,2,3].forEach(i=>{const x=a+(b-a)*i/3;tl.fromTo('#'+p+i,{opacity:0,x:120,scale:.9},{opacity:1,x:0,scale:1,duration:.34,ease:'back.out(1.5)'},x);ev('pop',x+.03)});
const zap=(id,y,n,l2)=>g(id,R(130,y,770,180,40,'#101b16',G,3)+`<circle cx=218 cy=${y+90} r=50 fill="${G}"/>`+T(218,y+108,52,n[0],'#0b0a10',700,'middle')+T(296,y+78,44,'Olá, '+n+'!',X,700)+T(296,y+134,38,l2,'#cfe9da',500)+`<path d="M778 ${y+130}l14 15l30 -33M804 ${y+140}l6 6l30 -33" stroke="${L}" stroke-width=6 />`);
const zin=(id,y,at)=>{tl.fromTo('#'+id,{opacity:0,y:140,scale:.8,svgOrigin:`515 ${y+90}`},{opacity:1,y:0,scale:1,duration:.42,ease:'back.out(1.4)'},at);ev('sino',at+.04)};
const lua=y=>`<g transform="translate(515 ${y})"><circle r=350 fill="${P}" opacity=.10 /><circle r=250 fill="url(#lg)" mask="url(#mk)"/>${[[150,-170,16],[220,20,10],[90,40,12],[-300,-190,11],[300,-240,9],[-330,150,9],[250,220,12]].map(([a,b,r])=>`<path class=es d="M${a} ${b-r*1.8}Q${a} ${b} ${a+r*1.8} ${b}Q${a} ${b} ${a} ${b+r*1.8}Q${a} ${b} ${a-r*1.8} ${b}Q${a} ${b} ${a} ${b-r*1.8}Z" fill="${X}"/>`).join('')}</g>`;
const logo=`<g id=lo>${T(515,640,150,`SKALLA<tspan fill="${P}">.</tspan>`,X,800,'middle')}<text x=521 y=712 font-size=34 font-weight=500 letter-spacing=12 fill="${Q}" text-anchor=middle>ESCALAS PARA IGREJAS</text></g>`;
window.legendas=()=>{W.forEach((ln,l)=>{const L2=ln.map(([x,a,b])=>[x.replace('Scála','Skalla'),a,b]);let c=[],G2=[];L2.forEach((q,i)=>{c.push(q);if(c.length==3||/[.,:?]$/.test(q[0])&&(c.length>1||l==0)||i==L2.length-1){G2.push(c);c=[]}});
 G2.forEach((c,j)=>{const d=document.createElement('div');d.className='cp';d.innerHTML='<span>'+c.map(q=>`<em>${q[0]}</em>`).join(' ')+'</span>';t.append(d);const a=c[0][1]-.04,b=j<G2.length-1?G2[j+1][0][1]-.04:Math.min(c[c.length-1][2]+.3,l<W.length-1?W[l+1][0][1]-.04:99);tl.set(d,{opacity:1},Math.max(0,a)).set(d,{opacity:0},b);
 d.querySelectorAll('em').forEach((e,i)=>{tl.set(e,{color:L,borderColor:P},c[i][1]-.03);if(c[i+1])tl.set(e,{color:X,borderColor:'transparent'},c[i+1][1]-.03)})})});
};
window.fim=()=>{tl.set({},{},D);window.seek=x=>{tl.seek(x,false);const p=2*Math.PI*x/D;document.querySelectorAll('.pt').forEach((e,i)=>e.setAttribute('transform',`translate(${Math.sin(p*(1+i%2)+i)*16} ${Math.cos(p+i)*22})`));document.getElementById('bg').style.transform=`translate(${Math.sin(p)*60}px,${Math.cos(p*2)*50}px)`;window.extra&&extra(x)};tl.seek(D);tl.seek(0);seek(0);window.ready=true};
