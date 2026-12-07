const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1480,height:900},deviceScaleFactor:Number(process.argv[3]||2)});
await p.goto('file://'+process.argv[2]+'/board.html');await p.waitForTimeout(300);
await p.screenshot({path:process.argv[2]+'/'+(process.argv[4]||'board.png'),fullPage:true});await b.close();})();
