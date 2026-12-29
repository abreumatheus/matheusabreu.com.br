// Checks the page in real browsers. Needs Playwright in the current folder:
//   npm i playwright && node <this file> [chrome|webkit|firefox] [folder for screenshots]
import { createRequire } from 'node:module';
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import assert from 'node:assert/strict';

setTimeout(() => { console.error('stuck: stopped after two minutes'); process.exit(1); }, 120000).unref();
const playwright = createRequire(process.cwd() + '/')('playwright');
const [name = 'chrome', shots] = process.argv.slice(2);
const root = new URL('../public', import.meta.url).pathname;
const types = { html: 'text/html', css: 'text/css', js: 'text/javascript', png: 'image/png', woff: 'font/woff', txt: 'text/plain' };
let old = false;        // pretend to be the site before December 2026, which had a service worker
const server = createServer(async (q, a) => {
  const path = q.url.split('?')[0].replace(/\/$/, '/index.html');
  if (old && path === '/sw.js') return a.setHeader('content-type', types.js).end("onactivate = e => e.waitUntil(clients.claim()); oninstall = e => e.waitUntil(caches.open('old').then(c => c.put('/x', new Response('old'))))");
  if (old) return a.setHeader('content-type', types.html).end("<script>navigator.serviceWorker.register('/sw.js')</script>");
  try { const body = await readFile(root + path); a.setHeader('content-type', types[path.split('.').pop()]).end(body); } catch { a.writeHead(404).end(); }
}).listen(0);
await new Promise(r => server.once('listening', r));
const url = `http://localhost:${server.address().port}/`;

const browser = await (name === 'chrome' ? playwright.chromium.launch({ channel: 'chrome' }) : playwright[name].launch());
const open = async (options = {}, path = '') => {
  const p = await (await browser.newContext({ viewport: { width: 1100, height: 900 }, ...options })).newPage();
  p.bad = [];
  p.on('pageerror', e => p.bad.push(String(e)));
  p.on('response', r => r.status() >= 400 && p.bad.push(r.url()));
  p.on('request', r => r.url().startsWith(url) || p.bad.push('outside: ' + r.url()));
  await p.goto(url + path);
  if (options.javaScriptEnabled !== false) await p.evaluate(() => document.fonts.ready);        // Firefox never answers with scripts off
  return p;
};
const shown = p => p.$$eval('article', l => l.filter(a => a.offsetParent).map(a => a.id).join());
const phone = { viewport: { width: 390, height: 844 } };

let p = await open();
assert.equal(await shown(p), 'disctwo');
assert(await p.evaluate(() => document.fonts.check('16px disctwo')));
const text = await p.content();
for (const word of [/mailto:|@nubank/i, /pcb/i, /\bcv\b/i, /olist/i, /Enginner/, /not tested|untested|hasn't run/i]) assert(!word.test(text), String(word));
if (shots) await p.screenshot({ path: `${shots}/${name}-wide.png`, fullPage: true });

assert.equal(await p.$$eval('li', l => new Set(l.map(e => Math.round(e.getBoundingClientRect().height))).size), 1, 'all slots are the same size');

// choosing, addresses, back
await p.click('[href="#pspdash"]');
assert.equal(await shown(p), 'pspdash'); assert(p.url().endsWith('#pspdash'));
await p.click('[href="#sqdecoder"]');
if (shots) await p.screenshot({ path: `${shots}/${name}-sq.png`, fullPage: true });
await p.goBack(); assert.equal(await shown(p), 'pspdash');
await p.goBack(); assert.equal(await shown(p), 'disctwo');
await p.evaluate(() => { location.hash = 'tip'; }); await p.waitForFunction(() => !document.getElementById('tip').hidden);
assert.equal(await shown(await open({}, '#github')), 'github');
assert.equal(await shown(await open({}, '#nope')), 'disctwo');

// arrows and Enter
p = await open();
const at = () => p.evaluate(() => document.activeElement.hash);
await p.focus('[href="#disctwo"]');
await p.keyboard.press('ArrowLeft'); assert.equal(await at(), '#disctwo');
await p.keyboard.press('ArrowRight'); await p.keyboard.press('ArrowRight'); await p.keyboard.press('ArrowRight'); assert.equal(await at(), '#sqdecoder');
await p.keyboard.press('ArrowRight'); assert.equal(await at(), '#linkedin');
await p.keyboard.press('Enter'); assert.equal(await shown(p), 'linkedin');

// a second click opens a link, and does nothing to a project
await p.route('https://**', r => r.fulfill({ body: 'opened' }));
await p.click('[href="#disctwo"]'); await p.click('[href="#disctwo"]'); assert.equal(await shown(p), 'disctwo');
await p.click('[href="#tip"]'); assert.equal(await shown(p), 'tip');
await p.click('[href="#tip"]'); await p.waitForURL('https://ko-fi.com/matheusabreu');

// phone: the details go under the chosen card, and the finger stays on the save it touched
p = await open({ ...phone, hasTouch: true });
const tops = () => p.evaluate(() => ['projects', 'links', 'details'].map(i => [document.getElementById(i).getBoundingClientRect().top, i]).sort((a, b) => a[0] - b[0]).map(x => x[1]).join());
assert.equal(await tops(), 'projects,details,links');
if (shots) await p.screenshot({ path: `${shots}/${name}-phone.png`, fullPage: true });
await p.locator('[href="#github"]').scrollIntoViewIfNeeded();
await p.tap('[href="#github"]');
assert.equal(await tops(), 'projects,links,details');
const seen = await p.evaluate(() => { const b = document.querySelector('#github .go').getBoundingClientRect(); return b.top >= 0 && b.bottom <= innerHeight; });
assert(seen, 'the details are on the screen');
if (shots) await p.screenshot({ path: `${shots}/${name}-phone-link.png` });
await p.tap('[href="#pspdash"]');
assert(await p.evaluate(() => { const b = document.querySelector('#pspdash .soon').getBoundingClientRect(); return b.top >= 0 && b.bottom <= innerHeight; }), 'the project is on the screen');
await p.focus('[href="#disctwo"]'); await p.keyboard.press('ArrowDown'); assert.equal(await at(), '#linkedin');
await p.keyboard.press('ArrowUp'); assert.equal(await at(), '#disctwo');

// nothing sticks out sideways
await Promise.all([320, 390, 480, 600, 719, 720, 1100, 1920].map(async width => {
  for (const path of ['', '#pspdash', '#tip']) {
    const q = await open({ viewport: { width, height: 800 } }, path);
    assert(await q.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${width} ${path}`);
    assert.deepEqual(q.bad, []);
    await q.context().close();
  }
}));

// without scripts everything is listed; with less motion nothing moves
p = await open({ javaScriptEnabled: false });
assert.equal(await shown(p).catch(() => 'no scripts'), await p.locator('article:visible').count() === 8 ? 'disctwo,dvdtwo,pspdash,sqdecoder,linkedin,github,instagram,tip' : 'some hidden');
const moves = q => q.$eval('[aria-current] i', e => getComputedStyle(e).animationName);
assert.equal(await moves(await open()), 'save');
assert.equal(await moves(await open({ reducedMotion: 'reduce' })), 'none');

// the old site's service worker and what it saved are removed
old = true;
p = await open();
await p.evaluate(() => navigator.serviceWorker.ready); await p.waitForFunction(() => caches.keys().then(k => k.length));
old = false;
await p.goto(url); assert.equal(await shown(p), 'disctwo');
await p.evaluate(() => navigator.serviceWorker.getRegistration().then(r => r?.update()).catch(() => {}));        // it may be gone already
await p.waitForFunction(async () => !(await navigator.serviceWorker.getRegistration()) && !(await caches.keys()).length, null, { timeout: 10000 });

await browser.close(); server.close();
console.log(name, 'ok');
