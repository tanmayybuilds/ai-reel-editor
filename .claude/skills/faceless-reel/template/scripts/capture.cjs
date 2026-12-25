// Capture real pages for a faceless reel: crisp screenshots, tall full-page images and smooth scroll recordings.
// Run from the edit folder; files land in storyboard/assets/ unless the name has a folder.
//
//   node scripts/capture.cjs shot   <url> <name.png> [--mobile] [--full] [--width 1280] [--wait 2500] [--el "css selector"] [--hide "sel1,sel2"]
//   node scripts/capture.cjs scroll <url> <name.mp4> [--mobile] [--secs 8] [--from 0] [--to 2400] [--wait 2500] [--hide "..."]
//
// shot --full gives one tall page image, the input repoScroll / browser / render_base image scrolling want.
// --mobile renders as a phone (390 px wide at 3x), so text is big and sharp in a 9:16 reel.
// --el crops to one element (for example "article.markdown-body" for a GitHub README).
// Scroll recordings are rendered frame by frame (deterministic, no dropped frames), eased in and out.
// Public pages only: it uses a fresh, signed-out browser profile and never logs in.
const path = require('node:path');
const fs = require('node:fs');
const {spawn} = require('node:child_process');
const edit = path.resolve(__dirname, '..');
const config = JSON.parse(fs.readFileSync(path.join(edit, 'project.json'), 'utf8'));
const puppeteer = require(path.join(config.studio, 'Tools', 'node_modules', 'puppeteer-core'));
const FPS = config.fps || 30;

function opts(argv) {
  const o = {};
  for (let i = 0; i < argv.length; i++) {
    if (!argv[i].startsWith('--')) continue;
    const k = argv[i].slice(2), v = argv[i + 1];
    if (v === undefined || v.startsWith('--')) o[k] = true; else { o[k] = v; i++; }
  }
  return o;
}

async function open(url, o) {
  const browser = await puppeteer.launch({executablePath: config.chrome, headless: true, args: ['--disable-gpu', '--hide-scrollbars', '--no-first-run']});
  const page = await browser.newPage();
  if (o.mobile) {
    await page.setUserAgent('Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1');
    await page.setViewport({width: 390, height: 844, deviceScaleFactor: 3, isMobile: true, hasTouch: true});
  } else {
    await page.setViewport({width: Number(o.width || 1280), height: Number(o.height || 800), deviceScaleFactor: 2});
  }
  await page.goto(url, {waitUntil: 'networkidle2', timeout: 60000});
  await new Promise(r => setTimeout(r, Number(o.wait || 2500)));
  // Hide cookie banners, sign-in nags and sticky headers that would sit over the content.
  const hide = ['#onetrust-banner-sdk', '[id*="cookie" i]', '[class*="cookie" i]', '[aria-label*="cookie" i]', '.js-header-wrapper.sticky',
    ...(o.hide ? String(o.hide).split(',') : [])];
  await page.evaluate(sels => {
    for (const s of sels) { try { document.querySelectorAll(s).forEach(n => { if (n.tagName !== 'BODY' && n.tagName !== 'HTML') n.style.setProperty('display', 'none', 'important'); }); } catch {} }
    document.documentElement.style.scrollBehavior = 'auto';
  }, hide);
  return {browser, page};
}

function target(name) {
  const out = name.includes('/') ? path.resolve(edit, name) : path.join(edit, 'storyboard', 'assets', name);
  fs.mkdirSync(path.dirname(out), {recursive: true});
  return out;
}

(async () => {
  const [mode, url, name, ...rest] = process.argv.slice(2);
  if (!['shot', 'scroll'].includes(mode) || !url || !name) {
    console.error('usage: capture.cjs shot|scroll <url> <name> [options]  (see the top of this file)');
    process.exit(2);
  }
  const o = opts(rest);
  const out = target(name);
  const {browser, page} = await open(url, o);
  if (mode === 'shot') {
    if (o.el) {
      const node = await page.$(o.el);
      if (!node) throw new Error(`no element matches ${o.el}`);
      await node.screenshot({path: out});
    } else {
      await page.screenshot({path: out, fullPage: Boolean(o.full)});
    }
  } else {
    const max = await page.evaluate(() => document.documentElement.scrollHeight - innerHeight);
    const from = Number(o.from || 0), to = Math.min(Number(o.to || max), max);
    const n = Math.round(Number(o.secs || 8) * FPS);
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', '-',
      '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', out], {stdio: ['pipe', 'inherit', 'inherit']});
    for (let i = 0; i < n; i++) {
      const p = i / Math.max(1, n - 1), e = p * p * (3 - 2 * p);
      await page.evaluate(y => window.scrollTo(0, y), from + (to - from) * e);
      await new Promise(r => setTimeout(r, 30));
      const shot = await page.screenshot({type: 'png'});
      if (!ff.stdin.write(shot)) await new Promise(r => ff.stdin.once('drain', r));
    }
    ff.stdin.end();
    await new Promise(r => ff.on('close', r));
  }
  await browser.close();
  console.log('saved', path.relative(edit, out));
})().catch(error => { console.error(error.message || error); process.exit(1); });
