// Load a built page headless, report errors and drawer counts, and save screenshots for a one-look check.
//   node preview.js charts/<slug>/page.html            (uses the session's preinstalled Playwright)
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const file = process.argv[2], dir = path.dirname(file);
  const proxy = process.env.HTTPS_PROXY || process.env.https_proxy;
  const b = await chromium.launch(Object.assign({ args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-certificate-errors'] }, proxy ? { proxy: { server: proxy } } : {}));
  const p = await b.newPage({ viewport: { width: 1280, height: 800 } });
  const errs = []; p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  const html = require('fs').readFileSync(file, 'utf8');
  await p.setContent(html.trim().toLowerCase().startsWith('<!doctype') ? html : '<!doctype html><html><head><meta charset="utf-8"></head><body>' + html + '</body></html>', { waitUntil: 'networkidle', timeout: 90000 });
  await p.waitForTimeout(5000);
  const n = await p.evaluate(() => ({ planets: document.querySelectorAll('#listPlanets .item').length, patterns: document.querySelectorAll('#listGeo .item').length, aspects: document.querySelectorAll('#listAsp .item').length - 1, signs: document.querySelectorAll('#listSigns .item').length }));
  await p.screenshot({ path: path.join(dir, 'preview-chart.png') });
  await p.locator('[data-preset=dragon]').click(); await p.waitForTimeout(3000);
  await p.screenshot({ path: path.join(dir, 'preview-dragon.png') });
  await p.locator('#listPlanets .item-h').first().click(); await p.waitForTimeout(800);
  const opened = await p.evaluate(() => !!document.querySelector('#listPlanets .item.open'));
  console.log(JSON.stringify({ errors: errs.slice(0, 5), drawers: n, drawerOpens: opened, shots: ['preview-chart.png', 'preview-dragon.png'] }));
  await b.close(); process.exit(errs.length ? 1 : 0);
})();
