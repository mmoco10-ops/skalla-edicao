// node amostra.js <h|v> <legendas.json> <saida> <paralelo> [frames separados por vírgula]
const {chromium}=require("playwright"),fs=require("fs"),path=require("path");
(async()=>{const [,,fmt,leg,out,par,fr]=process.argv,H=fmt==="h",N=758;fs.mkdirSync(out,{recursive:true});
const L=fr?fr.split(",").map(Number):[...Array(N).keys()],n=+par;const b=await chromium.launch({args:["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"]});
await Promise.all([...Array(n).keys()].map(async i=>{const p=await b.newPage({viewport:{width:H?1920:1080,height:H?1080:1920}});p.on("pageerror",e=>console.log("ERRO",e.message));p.on("console",m=>{if(m.type()=="error")console.log(m.text())});
await p.addInitScript(c=>{window.__CFG=c},{fmt,legendas:JSON.parse(fs.readFileSync(leg))});await p.goto("file://"+path.join(__dirname,"amostra.html"));await p.waitForFunction(()=>window.ready,null,{timeout:60000});
for(let k=i;k<L.length;k+=n){const f=L[k];for(const c of ["tras","frente"]){await p.evaluate(([t,c])=>window.seek(t,c),[f/30,c]);await p.screenshot({path:`${out}/${c}${String(f).padStart(4,"0")}.png`,omitBackground:true})}}}));
await b.close();console.log("ok",fmt,L.length)})();
