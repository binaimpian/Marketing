const {chromium} = require('playwright');
(async () => {
  const b = await chromium.launch();
  const pg = await b.newPage({viewport: {width: 1080, height: 1920}});
  await pg.goto('file://' + __dirname + '/rough.html', {waitUntil: 'networkidle'});
  await pg.evaluate(() => document.fonts.ready);
  const T = await pg.evaluate(() => window.T);
  for (const [i, t] of T.entries()) {
    const d = t.date.split('/');
    await (await pg.$('#t' + i)).screenshot({path: `${__dirname}/rough-${d[2]}-${d[1]}-${d[0]}.png`});
  }
  await b.close();
})();
