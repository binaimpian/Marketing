const {chromium}=require('playwright');const path=require('path');
const [dir,names]=[process.argv[2],process.argv.slice(3)];
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:3240,height:1350}});
await p.goto('file://'+path.resolve(dir,'layer.html'),{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
await p.screenshot({path:path.resolve(dir,'preview-layer.jpg'),type:'jpeg',quality:85});
for(let i=0;i<3;i++)await p.screenshot({path:path.resolve(dir,names[i]),type:'jpeg',quality:92,clip:{x:i*1080,y:0,width:1080,height:1350}});
// mockup grid IG (potongan 3:4, jarak 4px)
const crop=1350*3/4,off=(1080-crop)/2,w=360,h=480;
const tiles=[0,1,2].map(i=>`<div style="width:${w}px;height:${h}px;overflow:hidden;position:relative"><img src="file://${path.resolve(dir,names[i])}" style="position:absolute;height:${h}px;left:${-off*h/1350}px"></div>`).join('');
await p.setViewportSize({width:3*w+8,height:h+120});
await p.setContent(`<body style="margin:0;background:#fff;font-family:sans-serif"><div style="padding:14px 0 10px;text-align:center;font:600 18px sans-serif;color:#555">Preview grid IG – Layer 1</div><div style="display:flex;gap:4px">${tiles}</div></body>`);
await p.waitForTimeout(300);await p.screenshot({path:path.resolve(dir,'preview-grid-ig.jpg'),type:'jpeg',quality:90,fullPage:true});
await b.close()})();
