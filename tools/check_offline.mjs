import { chromium } from 'playwright-core';
const base = process.argv[2] || 'http://127.0.0.1:8787/';
const b = await chromium.launch({ ...(process.env.CHROME ? { executablePath: process.env.CHROME } : { channel: 'chrome' }), headless: true });
const ctx = await b.newContext({ viewport: { width: 390, height: 844 } });
const pg = await ctx.newPage();
const cdp = await ctx.newCDPSession(pg);
await pg.goto(base, { waitUntil: 'networkidle' });
await pg.waitForFunction(() => navigator.serviceWorker.controller, null, { timeout: 15000 }).catch(() => {});
const opened = ['', 'it/devops/kubernetes/05-config/', 'life/todo/', 'it/devops/kubernetes/'];
for (const p of opened) await pg.goto(base + p, { waitUntil: 'networkidle' });
await pg.waitForTimeout(1500);
const counts = await pg.evaluate(async () => Object.fromEntries(await Promise.all((await caches.keys()).map(async k => [k, (await (await caches.open(k)).keys()).length]))));
console.log('caches:', JSON.stringify(counts));
await cdp.send('Network.clearBrowserCache');
await cdp.send('Network.setCacheDisabled', { cacheDisabled: true });
await ctx.setOffline(true);
let fails = 0;
for (const p of [...opened, 'english/skills/reading/']) {
  try {
    await pg.goto(base + p, { waitUntil: 'load', timeout: 10000 });
    const t = await pg.title();
    const bg = await pg.evaluate(() => getComputedStyle(document.querySelector('header,.sign,.usign') || document.body).backgroundColor);
    const want = p === 'english/skills/reading/' ? 'No signal' : 'page';
    const ok = want === 'No signal' ? t.startsWith('No signal') : !t.startsWith('No signal') && bg === 'rgb(28, 42, 74)';
    if (!ok) fails++;
    console.log(`${ok ? 'PASS' : 'FAIL'} offline /${p} -> "${t}" header ${bg}`);
  } catch (e) { fails++; console.log(`FAIL offline /${p} -> ${e.message.split('\n')[0]}`); }
}
console.log(fails ? `${fails} FAILED` : 'ALL PASS');
process.exitCode = fails ? 1 : 0;
await b.close();
