import { existsSync, readFileSync } from 'node:fs';

const src = readFileSync(new URL('../apps/worker/index.js', import.meta.url), 'utf8');
const block = src.match(/const LOCKED = \{([\s\S]*?)\};/);
const books = block ? [...block[1].matchAll(/'([^']+)'\s*:/g)].map((m) => m[1]) : [];
const missing = books.filter((b) => !existsSync(new URL(`../apps/web/${b}/index.html`, import.meta.url)));
const production = Boolean(process.env.WORKERS_CI) && process.env.WORKERS_CI_BRANCH === 'main';

if (!missing.length) {
  console.log(`Locked books here: ${books.join(', ') || 'none'}`);
  process.exit(0);
}
const msg = `The files of these locked books are not here: ${missing.join(', ')} (they are git-ignored).`;
if (production) {
  console.error(`${msg}\nStopped: this deploy would remove them from the live site. Deploy from the Mac that has them: npx wrangler deploy`);
  process.exit(1);
}
console.warn(`${msg}\nNot a production build, so going on. A deploy from here would remove them from the live site.`);
