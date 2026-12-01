const {chromium} = require('playwright');
const fs = require('fs');
(async () => {
  const b = await chromium.launch();
  const pg = await b.newPage({viewport: {width: 1170, height: 1920}});
  await pg.goto('file://' + __dirname + '/covers.html', {waitUntil: 'networkidle'});
  await pg.evaluate(() => document.fonts.ready);
  fs.mkdirSync(__dirname + '/cover', {recursive: true});
  const HL = await pg.evaluate(() => window.HL);
  for (const [i, [n]] of HL.entries()) {
    const slug = n.toLowerCase().replace(/\s+/g, '-');
    await (await pg.$('#c' + i)).screenshot({path: `${__dirname}/cover/${String(i + 1).padStart(2, '0')}-${slug}.png`});
  }
  await (await pg.$('#mock')).screenshot({path: __dirname + '/mockup-profil.png'});
  await b.close();
})();
