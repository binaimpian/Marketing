const {chromium} = require('playwright');
(async () => {
  const b = await chromium.launch();
  const pg = await b.newPage({viewport: {width: 794, height: 1123}, deviceScaleFactor: 2});
  await pg.goto('file://' + __dirname + '/katalog.html', {waitUntil: 'networkidle'});
  await pg.evaluate(() => document.fonts.ready);
  await pg.pdf({path: __dirname + '/katalog-bina-impian-empire.pdf', format: 'A4', printBackground: true});
  const els = await pg.$$('section.page');
  for (const [i, e] of els.entries())
    await e.screenshot({path: `${__dirname}/halaman-${String(i + 1).padStart(2, '0')}.png`});
  await b.close();
})();
