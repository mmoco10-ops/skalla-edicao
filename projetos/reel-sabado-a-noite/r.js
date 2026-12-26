const{chromium}=require('playwright'),fs=require('fs');const [,,mode,...a]=process.argv;(async()=>{const b=await chromium.launch();fs.mkdirSync('fr',{recursive:true});
const N=mode=='all'?4:1;const n=954;const fr=mode=='all'?[...Array(n).keys()]:a.map(x=>Math.round(x*30));
await Promise.all([...Array(N).keys()].map(async i=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERRO',e.message));await p.goto('file://'+__dirname+'/r.html');await p.evaluate(()=>document.fonts.ready);await p.evaluate(()=>Promise.all([document.fonts.load('40px O'),document.fonts.load('italic 40px S')]));
if(i==0)fs.writeFileSync('ev.json',JSON.stringify(await p.evaluate(()=>EV)));
for(let k=i;k<fr.length;k+=N){await p.evaluate(t=>seek(t),fr[k]/30);await p.screenshot({path:(mode=='all'?'fr/f':'chk_')+String(mode=='all'?fr[k]:k).padStart(4,'0')+'.jpg',type:'jpeg',quality:mode=='all'?96:80})}}));await b.close()})()
