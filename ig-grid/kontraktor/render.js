// Render grid.html ke grid-penuh.png (3105x4050). Guna: node render.js
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:3105,height:4050}});
await p.goto('file://'+__dirname+'/grid.html',{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
await p.screenshot({path:__dirname+'/grid-penuh.png'});await b.close()})()
