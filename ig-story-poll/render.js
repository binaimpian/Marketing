const {chromium}=require('playwright');const polls=require('./polls.json');
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});
for(const [i,p] of polls.entries()){const n=String(i+1).padStart(2,'0');
 for(const clean of [1,0]){const qs=new URLSearchParams({...p,...(clean?{clean:1}:{})});
  await pg.goto('file://'+__dirname+'/story.html?'+qs,{waitUntil:'networkidle'});await pg.evaluate(()=>document.fonts.ready);
  await pg.screenshot({path:`png/${clean?'':'preview-'}${n}-${p.date}.png`});}}
await b.close()})();
