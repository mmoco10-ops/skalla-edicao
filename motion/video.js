// node video.js <h|v> <cfg.json> <saida> <paralelo> [frames] [inicio fim]  — legendas repetidas são ligadas (hardlink) em vez de recapturadas
const {chromium}=require("playwright"),fs=require("fs"),path=require("path");
(async()=>{const [,,fmt,cf,out,par,fr]=process.argv,H=fmt==="h",cfg=JSON.parse(fs.readFileSync(cf)),N=Math.round(cfg.dur*30);fs.mkdirSync(out,{recursive:true});
let L=!fr?[...Array(N).keys()]:fr.includes("-")?(([a,b])=>[...Array(b-a).keys()].map(i=>i+a))(fr.split("-").map(Number)):fr.split(",").map(Number);const n=+par,nm=(c,f)=>`${out}/${c}${String(f).padStart(4,"0")}.png`;
if(!fr||fr.includes("-"))L=L.filter(f=>!fs.existsSync(nm("frente",f)));
const b=await chromium.launch({args:["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"]}),feito={};
const chave=f=>{const t=f/30,i=cfg.legendas.findIndex(l=>t>=l.a&&t<l.b);return i<0?"vazio":i+"_"+Math.min(5,Math.floor((t-cfg.legendas[i].a)*30))};
const T=Math.ceil(L.length/n);await Promise.all([...Array(n).keys()].map(async i=>{const p=await b.newPage({viewport:{width:H?1920:1080,height:H?1080:1920}});p.on("pageerror",e=>console.log("ERRO",e.message));p.on("console",m=>{if(m.type()=="error")console.log(m.text())});
await p.addInitScript(c=>{window.__CFG=c},{fmt,...cfg});await p.goto("file://"+path.join(__dirname,"video.html"));await p.waitForFunction(()=>window.ready,null,{timeout:90000});
const tirar=async(c,f)=>{await p.evaluate(([t,c])=>window.seek(t,c),[f/30,c]);await p.screenshot({path:nm(c,f),omitBackground:true})};
for(const f of L.slice(i*T,(i+1)*T)){await tirar("tras",f);const k=chave(f);if(feito[k]){fs.rmSync(nm("frente",f),{force:true});fs.linkSync(feito[k],nm("frente",f))}else{await tirar("frente",f);feito[k]=nm("frente",f)}}}));
await b.close();console.log("ok",fmt,L.length)})();
