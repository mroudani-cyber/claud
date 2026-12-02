const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1920,height:1080}});
p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>{if(m.type()==='error')console.log('CERR',m.text().slice(0,200))});
await p.goto('file://'+process.argv[2]);await p.waitForFunction(()=>window.READY,null,{timeout:30000});
let i=0;for(const t of process.argv[3].split(',').map(Number)){await p.evaluate(t=>seek(t),t);await p.screenshot({path:`${process.argv[4]}/s_${String(i++).padStart(2,'0')}.jpg`,type:'jpeg',quality:80})}
await b.close()})();
