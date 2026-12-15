const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const posts=require(path.resolve(process.argv[2]||'posts.js'));const only=process.argv[3];
const root=__dirname;
const ui=(i,p)=>`<div class="ui${i==1?' dark':''}" style="left:${i*1080}px"><div class="top"><div class="tag"><i></i>${p.tag}</div><div>0${i+1} / 03</div></div>
${i==0?`<div class="kick">${p.kick}</div><h1 style="font-size:${p.fs}px">${p.hook}</h1>`:''}
<div class="bot"><span>@binarumahimpian</span><span class="sw">${i<2?'SWIPE →':'BINA IMPIAN EMPIRE'}</span></div></div>`;
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:3240,height:1350}});
for(const p of posts){if(only&&p.dir!==only)continue;const out=path.join(root,p.dir);fs.mkdirSync(out,{recursive:true});
 const html=`<!DOCTYPE html><html><head><meta charset="utf-8"><link rel="stylesheet" href="../style.css"></head><body><div class="wrap"><div class="bg2"></div><div class="grain"></div>
<svg class="art" viewBox="0 0 3240 1350" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">${p.svg.replace(/href="unit.svg"/g,'href="../unit.svg"')}</svg>${[0,1,2].map(i=>ui(i,p)).join('')}</div></body></html>`;
 fs.writeFileSync(path.join(out,'poster.html'),html);
 await pg.goto('file://'+path.join(out,'poster.html'),{waitUntil:'networkidle'});await pg.evaluate(()=>document.fonts.ready);
 await pg.screenshot({path:path.join(out,'preview-penuh.jpg'),type:'jpeg',quality:85});
 for(const n of [0,1,2])await pg.screenshot({path:path.join(out,`slide-${n+1}.jpg`),type:'jpeg',quality:92,clip:{x:n*1080,y:0,width:1080,height:1350}});
 console.log('ok',p.dir)}
await b.close()})();
