const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});
for(const f of ['A-team-tanya','B-ini-atau-itu','C-minimal']){
 await pg.goto('file://'+__dirname+'/'+f+'.html',{waitUntil:'networkidle'});await pg.evaluate(()=>document.fonts.ready);
 await pg.screenshot({path:f+'-preview.png'});
 await pg.evaluate(()=>document.body.classList.add('clean'));await pg.screenshot({path:f+'.png'});}
await b.close()})();
