const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [page,od,f0,f1]=process.argv.slice(2);const fps=30,sub=2,sh=0.5;
const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1920,height:1080}});
await p.goto('file://'+page);await p.waitForFunction(()=>window.READY,null,{timeout:60000});fs.mkdirSync(od,{recursive:true});const t0=Date.now();
for(let f=+f0;f<+f1;f++)for(let k=0;k<sub;k++){const t=(f+(k/(sub-1)-0.5)*sh)/fps;await p.evaluate(t=>seek(t),Math.max(0,t));
 await p.screenshot({path:`${od}/${String(f*sub+k).padStart(6,'0')}.jpg`,type:'jpeg',quality:90});}
console.log('done',f0,f1,((Date.now()-t0)/1000|0)+'s');await b.close()})();
