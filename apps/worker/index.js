const LOCKED = {
  'it/assurance': 'Technical Assurance',
};
const COOKIE = 'sb_session';
const MAX_AGE = 30 * 86400;
const ITERATIONS = 100000;
const enc = new TextEncoder();

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    const path = url.pathname;
    if (path === '/login') {
      return req.method === 'POST' ? login(req, env, url) : account(req, env, url);
    }
    if (path === '/logout') {
      return req.method === 'POST' ? logout(req, url) : redirect('/login');
    }
    const book = lockedBook(path);
    if (!book) return env.ASSETS.fetch(req);
    if (!ready(env)) return page(503, 'Login is not set up', '<p>The site owner has not set up accounts yet.</p>');
    const user = await currentUser(req, env);
    if (!user) return redirect('/login?next=' + encodeURIComponent(path + url.search));
    if (!canOpen(user, book)) {
      return page(403, 'No access', `<p>You are signed in as <b>${esc(user.name)}</b>, but this account cannot open <b>${esc(LOCKED[book])}</b>.</p>
<p lang="km">គណនីនេះមិនមានសិទ្ធិបើកវគ្គនេះទេ។</p>${accountLinks(user)}${logoutForm()}`);
    }
    const res = await env.ASSETS.fetch(req);
    const out = new Response(res.body, res);
    out.headers.set('Cache-Control', 'private, no-store');
    out.headers.set('X-Robots-Tag', 'noindex, nofollow');
    out.headers.append('Vary', 'Cookie');
    return out;
  },
};

function lockedBook(path) {
  const p = decodeSafe(path).replace(/\\/g, '/').replace(/\/{2,}/g, '/').replace(/^\//, '').toLowerCase();
  return Object.keys(LOCKED).find((b) => p === b || p.startsWith(b + '/')) || null;
}

function decodeSafe(s) {
  try {
    return decodeURIComponent(s);
  } catch {
    return s;
  }
}

function ready(env) {
  return Boolean(env.SESSION_SECRET && env.SESSION_SECRET.length >= 32 && accounts(env));
}

function accounts(env) {
  try {
    const all = JSON.parse(env.ACCOUNTS || '');
    return all && typeof all === 'object' && !Array.isArray(all) ? all : null;
  } catch {
    return null;
  }
}

function canOpen(user, book) {
  const books = Array.isArray(user.books) ? user.books : [];
  return books.includes('*') || books.includes(book);
}

async function currentUser(req, env) {
  if (!ready(env)) return null;
  const raw = cookie(req, COOKIE);
  if (!raw) return null;
  const parts = raw.split('.');
  if (parts.length !== 3) return null;
  const [nameB64, exp, sig] = parts;
  const name = fromB64url(nameB64);
  const when = Number(exp);
  if (!name || !Number.isInteger(when) || when < Date.now() / 1000) return null;
  const acct = Object.prototype.hasOwnProperty.call(accounts(env), name) ? accounts(env)[name] : null;
  if (!acct || !acct.hash) return null;
  const want = await sign(env, `${name}.${when}.${acct.hash}`);
  if (!sameBytes(enc.encode(sig), enc.encode(want))) return null;
  return { name, books: acct.books };
}

async function login(req, env, url) {
  if (req.headers.get('Origin') !== url.origin) return page(403, 'Not allowed', '<p>Please sign in from this site.</p>');
  if (!ready(env)) return page(503, 'Login is not set up', '<p>The site owner has not set up accounts yet.</p>');
  const ip = req.headers.get('CF-Connecting-IP') || 'local';
  if (env.LOGIN_LIMIT) {
    const { success } = await env.LOGIN_LIMIT.limit({ key: ip });
    if (!success) return form(url, 'Too many tries. Wait one minute, then try again.', 429);
  }
  let data;
  try {
    data = await req.formData();
  } catch {
    return form(url, 'Please fill in your name and password.', 400);
  }
  const name = String(data.get('name') || '').trim().toLowerCase().slice(0, 64);
  const password = String(data.get('password') || '').slice(0, 256);
  const all = accounts(env);
  const acct = Object.prototype.hasOwnProperty.call(all, name) ? all[name] : null;
  const ok = await checkPassword(password, acct);
  if (!ok) return form(url, 'Wrong name or password.', 401);
  const exp = Math.floor(Date.now() / 1000) + MAX_AGE;
  const token = `${toB64url(enc.encode(name))}.${exp}.${await sign(env, `${name}.${exp}.${acct.hash}`)}`;
  return redirect(nextPath(url), {
    'Set-Cookie': `${COOKIE}=${token}; Path=/; Max-Age=${MAX_AGE}; HttpOnly; Secure; SameSite=Lax`,
  });
}

function logout(req, url) {
  if (req.headers.get('Origin') !== url.origin) return page(403, 'Not allowed', '<p>Please sign out from this site.</p>');
  return redirect('/login', { 'Set-Cookie': `${COOKIE}=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax` });
}

async function account(req, env, url) {
  const user = await currentUser(req, env);
  if (!user) return form(url, '', 200);
  return page(200, 'Your account', `<p>You are signed in as <b>${esc(user.name)}</b>.</p>${accountLinks(user)}${logoutForm()}`);
}

function accountLinks(user) {
  const open = Object.keys(LOCKED).filter((b) => canOpen(user, b));
  if (!open.length) return '<p>This account cannot open any locked course yet.</p>';
  return '<h2>You can open</h2><ul>' + open.map((b) => `<li><a href="/${esc(b)}/">${esc(LOCKED[b])}</a></li>`).join('') + '</ul>';
}

function logoutForm() {
  return '<form method="post" action="/logout"><button type="submit" class="quiet">Sign out</button></form>';
}

function form(url, error, status) {
  const next = nextPath(url);
  return page(status, 'Sign in', `<p>This course is locked. Sign in to open it.</p>
<p lang="km">វគ្គនេះត្រូវបានចាក់សោ។ សូមចូលគណនី ដើម្បីបើកវា។</p>
${error ? `<p class="err" role="alert">${esc(error)}</p>` : ''}
<form method="post" action="/login?next=${encodeURIComponent(next)}">
  <label>Name<input name="name" autocomplete="username" autocapitalize="none" spellcheck="false" required maxlength="64"></label>
  <label>Password<input name="password" type="password" autocomplete="current-password" required maxlength="256"></label>
  <button type="submit">Sign in</button>
</form>`);
}

function nextPath(url) {
  const raw = url.searchParams.get('next') || '';
  if (!raw.startsWith('/') || raw.startsWith('//') || raw.includes('\\')) return '/';
  try {
    const u = new URL(raw, url.origin);
    return u.origin === url.origin ? u.pathname + u.search : '/';
  } catch {
    return '/';
  }
}

async function checkPassword(password, acct) {
  const valid = acct && typeof acct.salt === 'string' && typeof acct.hash === 'string';
  const salt = valid ? fromB64(acct.salt) : new Uint8Array(16);
  const iter = valid && Number.isInteger(acct.iter) && acct.iter > 0 && acct.iter <= ITERATIONS ? acct.iter : ITERATIONS;
  const got = await pbkdf2(password, salt, iter);
  const want = valid ? fromB64(acct.hash) : new Uint8Array(32);
  return sameBytes(got, want) && Boolean(valid);
}

async function pbkdf2(password, salt, iterations) {
  const key = await crypto.subtle.importKey('raw', enc.encode(password), 'PBKDF2', false, ['deriveBits']);
  const bits = await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt, iterations }, key, 256);
  return new Uint8Array(bits);
}

async function sign(env, text) {
  const key = await crypto.subtle.importKey('raw', enc.encode(env.SESSION_SECRET), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  return toB64url(new Uint8Array(await crypto.subtle.sign('HMAC', key, enc.encode(text))));
}

function sameBytes(a, b) {
  if (a.byteLength !== b.byteLength) return false;
  if (crypto.subtle.timingSafeEqual) return crypto.subtle.timingSafeEqual(a, b);
  let diff = 0;
  for (let i = 0; i < a.byteLength; i++) diff |= a[i] ^ b[i];
  return diff === 0;
}

function cookie(req, name) {
  const header = req.headers.get('Cookie') || '';
  for (const part of header.split(';')) {
    const i = part.indexOf('=');
    if (i > 0 && part.slice(0, i).trim() === name) return part.slice(i + 1).trim();
  }
  return '';
}

function toB64url(bytes) {
  let s = '';
  for (const b of bytes) s += String.fromCharCode(b);
  return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}

function fromB64url(s) {
  try {
    const bin = atob(s.replace(/-/g, '+').replace(/_/g, '/'));
    return new TextDecoder().decode(Uint8Array.from(bin, (c) => c.charCodeAt(0)));
  } catch {
    return '';
  }
}

function fromB64(s) {
  try {
    return Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
  } catch {
    return new Uint8Array(0);
  }
}

function esc(s) {
  return String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
}

function redirect(location, extra = {}) {
  return new Response(null, { status: 303, headers: { Location: location, 'Cache-Control': 'no-store', ...extra } });
}

function page(status, title, body) {
  const html = `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow">
<title>${esc(title)} · Studybook</title>
<meta name="theme-color" content="#1C2A4A">
<link rel="stylesheet" href="/public/assets/fonts.css">
<style>
:root{--f:'Gothic A1','Noto Sans Khmer',system-ui,-apple-system,sans-serif;--ground:#EEF0F4;--card:#fff;--ink:#16203A;--ink-2:#4F5970;--rule:#D5DAE3;--line:#0052A4;--err:#B3261E}
@media (prefers-color-scheme:dark){:root{--ground:#0E1322;--card:#18203A;--ink:#EEF1F8;--ink-2:#AAB3C7;--rule:#2B3654;--line:#3D8BFF;--err:#FF8A80}}
*{box-sizing:border-box}html,body{margin:0}
body{background:var(--ground);color:var(--ink);font-family:var(--f);line-height:1.5;min-height:100vh}
.stripe{height:8px;background:var(--line)}
.wrap{max-width:480px;margin:0 auto;padding:2.4rem 1.1rem}
h1{font-size:1.6rem;font-weight:800;margin:0 0 .6rem}
h2{font-size:1rem;margin:1.4rem 0 .4rem}
p{color:var(--ink-2);margin:0 0 1rem}
a{color:var(--line);font-weight:700}
.err{color:var(--err);font-weight:700}
form{display:grid;gap:.9rem;margin-top:1rem}
label{display:grid;gap:.3rem;font-weight:700}
input{font:1rem var(--f);min-height:48px;padding:0 .8rem;border:1px solid var(--rule);border-radius:10px;background:var(--card);color:var(--ink)}
input:focus-visible,button:focus-visible{outline:3px solid var(--line);outline-offset:2px}
button{font:800 1rem var(--f);min-height:52px;width:100%;border:0;border-radius:12px;background:var(--line);color:#fff;cursor:pointer}
button.quiet{background:transparent;color:var(--ink);border:1px solid var(--rule)}
ul{padding-left:1.2rem}li{margin:.3rem 0}
.home{display:inline-block;margin-top:1.6rem}
</style>
</head>
<body>
<div class="stripe" aria-hidden="true"></div>
<main class="wrap">
<h1>${esc(title)}</h1>
${body}
<a class="home" href="/">Back to Studybook</a>
</main>
</body>
</html>`;
  return new Response(html, {
    status,
    headers: {
      'Content-Type': 'text/html; charset=utf-8',
      'Cache-Control': 'no-store',
      'X-Robots-Tag': 'noindex, nofollow',
      'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
      'X-Content-Type-Options': 'nosniff',
      'X-Frame-Options': 'DENY',
      'Referrer-Policy': 'strict-origin-when-cross-origin',
      'Content-Security-Policy': "default-src 'self'; style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self' data:; script-src 'none'; form-action 'self'; base-uri 'none'; object-src 'none'; frame-ancestors 'none'",
    },
  });
}
