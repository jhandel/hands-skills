// Scripted walkthrough of a web app, captured frame-by-frame with Chrome's CDP screencast. Works on Windows, macOS, Linux.
//   node record.mjs [--url=https://app.example.org/] [--state=state.json] [--desktop] [--headed] [--ch=<chapter>]
//   → frames/ + frames.json + markers.json (+ fail.png on error)
// Single video: fill in the WALKTHROUGH section below.
// A series: put one file per video in chapters/<name>.mjs (export default async function(helpers){...}) and pass
// --ch=<name>; output goes to out/<name>/ (out/<name>-phone/ in phone mode). See the example at the bottom.
//
// Phone mode (default): 390-wide iPhone view, frames are 1080 × 1764 (stack a 156-px address bar on top → 1080 × 1920).
// Desktop mode (--desktop): 1280 × 720 view at 1.5× → 1920 × 1080 frames.
import {mkdirSync, rmSync, writeFileSync, existsSync} from 'node:fs';
import {dirname, join} from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';
import {launch} from './browser.mjs';

/* ---------- configure ---------- */
const arg = (name) => process.argv.find(a => a.startsWith(`--${name}=`))?.slice(name.length + 3);
// Flags work in every shell; the REEL_* environment variables are kept for bash/zsh users.
const START_URL = arg('url') || process.env.REEL_URL || 'https://example.com/';
const STATE = arg('state') || process.env.REEL_STATE;   // Playwright storageState file from save-login.mjs
const CH = arg('ch');
const DESKTOP = process.argv.includes('--desktop'), HEADED = process.argv.includes('--headed');
const HEADER_SEL = 'header';   // the app's sticky/fixed header, so show() doesn't tuck content under it

const ROOT = dirname(fileURLToPath(import.meta.url));
const HERE = CH ? join(ROOT, 'out', CH + (DESKTOP ? '' : '-phone')) : ROOT;
mkdirSync(HERE, {recursive: true});
// W×H is the CSS viewport the page sees; OUT_W×OUT_H the frame size; WIN_W the real window width.
// Headless Chrome won't make a window under 500 px wide, so the phone view is an emulated 390-wide viewport inside a
// 500-wide window. The screencast captures the emulated viewport at the browser's device scale factor, so that
// factor is OUT_W/W (2.77 for phone): every frame is a sharp 1080 × 1764, not an upscaled 843-wide one.
const P = DESKTOP ? {W: 1280, H: 720, OUT_W: 1920, OUT_H: 1080, WIN_W: 1280} : {W: 390, OUT_W: 1080, OUT_H: 1764, WIN_W: 500};
P.DPR = P.OUT_W / P.W; P.H ??= Math.round(P.OUT_H / P.DPR); const S = 1;   // window px per page px (kept for the mouse maths)
rmSync(join(HERE, 'frames'), {recursive: true, force: true}); mkdirSync(join(HERE, 'frames'));

const browser = await launch({headless: !HEADED,
  args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--hide-scrollbars', `--force-device-scale-factor=${P.DPR}`]});
const context = await browser.newContext({viewport: null, hasTouch: !DESKTOP, ...(STATE ? {storageState: STATE} : {}),
  ...(DESKTOP ? {} : {userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1'})});
const page = await context.newPage();
// confirm()/alert() dialogs block the script. Accept them so flows like "Cancel this?" continue.
// Only ever record against test data: this clicks OK on every confirmation.
page.on('dialog', d => d.accept());
{const emu = await context.newCDPSession(page), {windowId} = await emu.send('Browser.getWindowForTarget');
  // Window chrome height differs headless vs headed and per OS: measure it, then size the window so its content area is W×H×S.
  const chromeH = await page.evaluate(() => outerHeight - innerHeight);
  await emu.send('Browser.setWindowBounds', {windowId, bounds: {width: P.WIN_W, height: Math.round(P.H * S) + chromeH}});
  await emu.send('Emulation.setDeviceMetricsOverride', {width: P.W, height: P.H, deviceScaleFactor: P.DPR, mobile: !DESKTOP, scale: S});}
page.on('pageerror', e => console.error('page error:', e.message));

// Overlay helpers injected into every page: a touch/click dot, smooth scrolling, and a fake photo picker.
await page.addInitScript(() => {
  const css = `#reel-dot{position:fixed;left:0;top:0;width:44px;height:44px;margin:-22px 0 0 -22px;border-radius:50%;background:rgba(255,255,255,.55);border:3px solid rgba(25,23,19,.55);box-shadow:0 2px 10px rgba(0,0,0,.25);pointer-events:none;z-index:2147483647;opacity:0;transform:scale(.6);transition:opacity .15s,transform .15s}
  #reel-dot.on{opacity:1;transform:scale(1)}#reel-dot.press{transform:scale(.8);background:rgba(255,255,255,.8)}
  #reel-pick{position:fixed;inset:0;z-index:2147483646;background:#000;display:flex;flex-direction:column;opacity:0;transition:opacity .2s;font-family:-apple-system,"Segoe UI",Helvetica,Arial,sans-serif}
  #reel-pick.on{opacity:1}#reel-pick img{flex:1;min-height:0;object-fit:contain;width:100%}
  #reel-pick div{display:flex;justify-content:space-between;padding:18px 26px 26px;color:#fff;font-size:18px}`;
  const ensure = () => {if (document.getElementById('reel-dot')) return; const s = document.createElement('style'); s.textContent = css; document.head.append(s); const d = document.createElement('div'); d.id = 'reel-dot'; document.body.append(d);};
  const ease = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  window.__reel = {
    dot(x, y, state) {ensure(); const d = document.getElementById('reel-dot'); d.style.left = x + 'px'; d.style.top = y + 'px'; d.className = state || '';},
    scrollTo(y, ms, el) {return new Promise(done => {const box = el || document.scrollingElement, y0 = box.scrollTop, t0 = performance.now(), max = box.scrollHeight - box.clientHeight; y = Math.max(0, Math.min(max, y));
      const step = now => {const t = Math.min(1, (now - t0) / ms); box.scrollTop = y0 + (y - y0) * ease(t); t < 1 ? requestAnimationFrame(step) : done();}; requestAnimationFrame(step);});},
    pick(src) {ensure(); const p = document.createElement('div'); p.id = 'reel-pick'; p.innerHTML = `<img src="${src}"><div><span>Retake</span><span id="reel-use">Use Photo</span></div>`; document.body.append(p);
      return new Promise(r => p.querySelector('img').onload = () => {requestAnimationFrame(() => p.classList.add('on')); r();});},
    unpick() {const p = document.getElementById('reel-pick'); if (!p) return; p.classList.remove('on'); setTimeout(() => p.remove(), 250);}
  };
});

/* ---------- capture ---------- */
// The screencast only sends a frame when the page repaints, so each frame keeps its own timestamp (assemble.py
// turns those into per-frame durations). markers.json records when each scene starts, in recording seconds.
const cdp = await context.newCDPSession(page), frames = [], markers = [];
cdp.on('Page.screencastFrame', ({data, metadata, sessionId}) => {
  cdp.send('Page.screencastFrameAck', {sessionId}).catch(() => {});
  if (!frames.length && Math.abs(metadata.deviceHeight / metadata.deviceWidth - P.H / P.W) > .004) {console.error('window is', metadata.deviceWidth, 'x', metadata.deviceHeight, '- expected the', P.W, 'x', P.H, 'shape'); process.exit(2);}
  const file = `frames/${String(frames.length).padStart(5, '0')}.jpg`; writeFileSync(join(HERE, file), Buffer.from(data, 'base64')); frames.push({file, t: metadata.timestamp});
});
const start = () => cdp.send('Page.startScreencast', {format: 'jpeg', quality: 92, maxWidth: P.OUT_W, maxHeight: P.OUT_H, everyNthFrame: 1});
// Frame timestamps are wall-clock seconds, so the marker uses the clock too: on a still page the last frame can be
// seconds old, and stamping the marker with it would start the scene early.
const mark = label => {markers.push({label, t: frames.length ? Math.max(frames.at(-1).t, Date.now() / 1000) : 0}); console.log('>', label);};

/* ---------- gestures (all coordinates are page CSS px) ---------- */
const wait = ms => page.waitForTimeout(ms);
// The dot survives taps that navigate: a call that lands mid-navigation is simply skipped.
const dot = ([x, y], state) => page.evaluate(([x, y, s]) => window.__reel?.dot(x, y, s), [x, y, state]).catch(() => {});
// Centre of an element; for an inline element that wraps onto two lines, the centre of its first line.
const centre = async loc => {const b = await loc.first().boundingBox(); if (!b) throw Error('not visible: ' + loc);
  const r = await loc.first().evaluate(e => {const rs = e.getClientRects(); if (rs.length > 1) {const r = rs[0]; return [r.x + r.width / 2, r.y + r.height / 2];} return null;});
  return r || [b.x + b.width / 2, b.y + b.height / 2];};
/** Smoothly scroll so `loc` sits `at` px below the top (minus a sticky header matched by HEADER_SEL). */
async function show(loc, {at = 12, ms = 900, pause = 250, scroller} = {}) {
  await loc.first().waitFor({state: 'attached'});
  const y = await loc.first().evaluate((el, sc) => {const box = sc ? document.querySelector(sc) : document.scrollingElement; return el.getBoundingClientRect().top - (sc ? box.getBoundingClientRect().top : 0) + box.scrollTop;}, scroller);
  const head = scroller ? 0 : await page.evaluate(sel => {const h = document.querySelector(sel); if (!h) return 0; const s = getComputedStyle(h).position; return s === 'sticky' || s === 'fixed' ? h.getBoundingClientRect().height : 0;}, HEADER_SEL);
  await page.evaluate(([y, ms, sc]) => window.__reel.scrollTo(y, ms, sc && document.querySelector(sc)), [y - head - at, ms, scroller]); await wait(pause);
}
/** Tap/click with the visible dot. noClick: show the tap only (when the action is done another way). */
async function tap(loc, {hold = 120, after = 450, noClick = false} = {}) {
  loc = loc.first(); await loc.scrollIntoViewIfNeeded(); const [x, y] = await centre(loc);
  await dot([x, y], 'on'); await wait(260);
  await dot([x, y], 'on press'); await wait(hold);
  if (!noClick) await page.mouse.click(x * S, y * S);
  await dot([x, y], 'on'); await wait(140);
  await dot([x, y], ''); await wait(after);
}
/** Hover (desktop): glide the dot to an element and leave the pointer there. */
async function hover(loc, {ms = 500, after = 400} = {}) {const [x, y] = await centre(loc); await dot([x, y], 'on'); await page.mouse.move(x * S, y * S, {steps: Math.max(2, Math.round(ms / 30))}); await wait(after); await dot([x, y], '');}
/** One-finger drag shown with the dot (the page receives mouse pointer events). */
async function drag(from, to, {ms = 900, steps = 36} = {}) {
  await dot(from, 'on'); await wait(220);
  await page.mouse.move(from[0] * S, from[1] * S); await page.mouse.down(); await dot(from, 'on press');
  for (let i = 1; i <= steps; i++) {const t = i / steps, e = t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2, x = from[0] + (to[0] - from[0]) * e, y = from[1] + (to[1] - from[1]) * e;
    await page.mouse.move(x * S, y * S); await dot([x, y], 'on press'); await wait(ms / steps);}
  await page.mouse.up(); await dot(to, ''); await wait(300);
}
/** Type like a person (tap the field first). Never use this for real passwords. */
async function typeSlow(loc, text, {per = 110} = {}) {await tap(loc, {after: 200}); for (const ch of text) {await page.keyboard.type(ch); await wait(per);} }
/** Choose a <select> option visibly. value: 'option-value' or {label:'Visible text'}.
 *  Native <select> popups are drawn by the OS and never reach the screencast, so this draws the open list in the page,
 *  highlights the choice, taps it, then sets the real value. Tell the user the open list is a drawn stand-in. */
async function choose(loc, value, {after = 600, look = 1200} = {}) {
  const sel = loc.first(); await sel.scrollIntoViewIfNeeded();
  await tap(sel, {after: 120, noClick: true}); await sel.focus();
  const want = typeof value === 'string' ? {value} : value;
  const idx = await sel.evaluate((el, want) => {
    const opts = [...el.options]; const i = opts.findIndex(o => want.label != null ? o.label.trim() === want.label : o.value === want.value);
    if (i < 0) return -1; const r = el.getBoundingClientRect();
    const box = document.createElement('div'); box.id = 'reel-select';
    const below = window.innerHeight - r.bottom, h = Math.min(opts.length * 30 + 8, Math.max(below - 12, r.top - 12, 160), 300);
    const up = below < h + 12 && r.top > below;
    Object.assign(box.style, {position: 'fixed', left: r.left + 'px', top: (up ? r.top - h - 2 : r.bottom + 2) + 'px', width: Math.max(r.width, 180) + 'px', maxHeight: h + 'px', overflow: 'hidden',
      background: '#fff', color: '#1d1d1f', border: '1px solid #9aa0a6', borderRadius: '6px', boxShadow: '0 6px 18px rgba(0,0,0,.25)', zIndex: 2147483646,
      font: '14px system-ui,-apple-system,"Segoe UI",sans-serif', padding: '4px 0'});
    opts.forEach((o, j) => {const d = document.createElement('div'); d.textContent = o.label || o.text || ' ';
      Object.assign(d.style, {padding: '0 12px', height: '30px', lineHeight: '30px', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis',
        color: o.disabled ? '#9aa0a6' : 'inherit', background: j === el.selectedIndex ? '#e8eaed' : 'transparent'}); box.appendChild(d);});
    document.body.appendChild(box);
    box.scrollTop = Math.max(0, box.children[i].offsetTop - h / 2 + 15);
    return i;}, want);
  if (idx < 0) {await sel.selectOption(value); await wait(after); return;}
  await wait(look);
  const row = page.locator('#reel-select > div').nth(idx);
  await row.evaluate(d => {d.style.background = '#1a73e8'; d.style.color = '#fff';});
  await tap(row, {after: 350, noClick: true});
  await page.evaluate(() => document.getElementById('reel-select')?.remove());
  await sel.selectOption(value); await wait(after);
}
/** Type into an autocomplete field, wait for the suggestion list, and tap the item matching `item`
 *  (a locator, e.g. page.locator('.pac-item').filter({hasText:'Main St'}) for Google Places). */
async function suggest(loc, query, item, {per = 70, look = 1500, after = 1200} = {}) {
  await typeSlow(loc, query, {per});
  await item.first().waitFor({state: 'visible', timeout: 15000}); await wait(look);
  await tap(item, {after: 200}); await wait(after);
}
/** Show a fake phone photo picker with `src`, tap "Use Photo", then hand the real file to the input. */
async function pickPhoto(input, src, file) {await page.evaluate(src => window.__reel.pick(src), src); await wait(1300); await tap(page.locator('#reel-use'), {after: 50}); await page.evaluate(() => window.__reel.unpick()); await input.setInputFiles(file);}

const helpers = {page, context, START_URL, DESKTOP, start, mark, wait, dot, show, tap, hover, drag, typeSlow, choose, suggest, pickPhoto, centre};

/* ---------- WALKTHROUGH: replace this with the feature tour (or use --ch=<chapter>) ---------- */
async function walkthrough({page, start, mark, wait, dot, show, tap, hover}) {
  // Sign in / seed state BEFORE start() so the login never appears in the video (use test accounts only).
  await page.goto(START_URL, {waitUntil: 'networkidle'});
  await dot([0, 0], ''); await wait(1200);
  await start(); await wait(400);

  mark('Intro'); await wait(1500);
  await show(page.locator('p').first(), {ms: 900, pause: 900});
  mark('Follow the link');
  await hover(page.locator('a').first());
  await tap(page.locator('a').first(), {after: 1500});

  mark('End'); await wait(800);
}

try {
  if (CH) {
    const file = join(ROOT, 'chapters', CH + '.mjs');
    if (!existsSync(file)) throw Error('no chapter file ' + file);
    await (await import(pathToFileURL(file).href)).default(helpers);   // a file URL, so Windows paths import too
  } else await walkthrough(helpers);
  await cdp.send('Page.stopScreencast').catch(() => {});
} catch (error) {console.error(error); await page.screenshot({path: join(HERE, 'fail.png')}).catch(() => {}); process.exitCode = 1;}
finally {
  writeFileSync(join(HERE, 'frames.json'), JSON.stringify(frames));
  writeFileSync(join(HERE, 'markers.json'), JSON.stringify(markers.map(m => ({label: m.label, at: +Math.max(0, m.t - (frames[0]?.t ?? 0)).toFixed(2)})), null, 1));
  console.log(frames.length, 'frames', frames.length ? (frames.at(-1).t - frames[0].t).toFixed(1) + 's' : '', `(${P.OUT_W}x${P.OUT_H})`, '->', HERE);
  await browser.close();
}

/* Example chapters/intro.mjs, run with: node record.mjs --desktop --ch=intro
export default async function({page, START_URL, start, mark, wait, show, tap}) {
  await page.goto(START_URL, {waitUntil: 'networkidle'}); await start();
  mark('Intro'); await wait(1500);
  mark('End'); await wait(500);
}
*/
