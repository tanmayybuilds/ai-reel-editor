// Draws every sticker, HUD piece and cartoon reaction in this kit as a transparent PNG. All original artwork.
// Usage: node make_graphics.cjs     (needs Tools/node_modules/puppeteer-core and Google Chrome)
const fs = require('fs'), path = require('path'), { pathToFileURL } = require('url');
const KIT = path.resolve(__dirname, '..'), STUDIO = path.resolve(KIT, '../..');
const puppeteer = require(path.join(STUDIO, 'Tools/node_modules/puppeteer-core'));
const paths = JSON.parse(fs.readFileSync(path.join(STUDIO, 'Tools/paths.json'), 'utf8'));
const chrome = paths.chrome || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const font = f => pathToFileURL(path.join(STUDIO, '.claude/skills/talking-head-reel/template/storyboard/fonts', f)).href;
const fonts = fs.readdirSync(path.join(STUDIO, '.claude/skills/talking-head-reel/template/storyboard/fonts'));
const upright = fonts.find(f => /archivo/i.test(f) && !/italic/i.test(f)), italic = fonts.find(f => /archivo/i.test(f) && /italic/i.test(f));
const items = [], add = (dir, name, html) => items.push({ dir, name, html });
const g = (n, h) => add('graphics', n, h), m = (n, h) => add('memes', n, h);
const O = '#141414';
const svg = (w, h, body) => `<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" xmlns="http://www.w3.org/2000/svg" stroke-linejoin="round" stroke-linecap="round">${body}</svg>`;

// ---- timers, pauses, shock marks
for (const s of ['30', '10', '03', '02', '01', '00']) g(`timer_00-${s}`, `<div class="timer">00:${s}</div>`);
for (const n of [3, 2, 1]) g(`count_${n}`, `<div class="comic big red">${n}</div>`);
g('pause', `<div class="pause"><i></i><i></i></div>`);
g('shock_2', `<div class="comic big red tilt">!!</div>`);
g('shock_3', `<div class="comic big yellow tilt">!!!</div>`);
g('question', `<div class="comic big yellow tilt">?</div>`);
g('cross', svg(300, 300, `<path d="M60 60 240 240M240 60 60 240" stroke="${O}" stroke-width="74"/><path d="M60 60 240 240M240 60 60 240" stroke="#ff2a22" stroke-width="46"/>`));
g('check', svg(340, 290, `<path d="M55 150 135 230 290 60" fill="none" stroke="${O}" stroke-width="76"/><path d="M55 150 135 230 290 60" fill="none" stroke="#2fe04a" stroke-width="46"/>`));

// ---- arrows
const arrow = (c, d) => svg(420, 330, `<path d="M40 60C150 20 290 70 300 190" fill="none" stroke="${O}" stroke-width="62"/><path d="M215 180 305 290 385 170Z" fill="${c}" stroke="${O}" stroke-width="18"/><path d="M40 60C150 20 290 70 300 190" fill="none" stroke="${c}" stroke-width="38"/>`);
g('arrow_curved_yellow', arrow('#ffd51e')); g('arrow_curved_red', arrow('#ff2f25'));
g('arrow_down_yellow', svg(240, 320, `<path d="M85 25H155V165H220L120 295 20 165H85Z" fill="#ffd51e" stroke="${O}" stroke-width="20"/>`));

// ---- money and captions
for (const [n, t] of [['500', '₹500'], ['1000', '₹1,000'], ['10000', '₹10,000'], ['60000', '₹60,000']]) g(`price_green_${n}`, `<div class="comic price green">${t}</div>`);
g('price_red_sample', `<div class="comic price red">₹60,000</div>`);
g('price_struck_sample', `<div class="comic price red struck">₹8,000</div>`);
g('caption_white', `<div class="comic cap white">ek sawaal</div>`);
g('caption_yellow', `<div class="comic cap yellow">challenge</div>`);
g('caption_green', `<div class="comic cap green">jeet gaya</div>`);
g('label_before', `<div class="tag" style="--c:#e5352b">BEFORE</div>`); g('label_after', `<div class="tag" style="--c:#1fa83c">AFTER</div>`);

// ---- levels (green > yellow > gold > amber > red > cyan > purple) and power gauge
['#35ff5c', '#ffe83a', '#ffb21f', '#ff8a1c', '#ff3326', '#28e8e0', '#b45cff'].forEach((c, i) => g(`level_${i + 1}`, `<div class="level" style="--c:${c}">LEVEL ${i + 1}</div>`));
g('tool_name_cyan', `<div class="tool" style="--c:#4df0ff">Hammer</div>`); g('tool_name_yellow', `<div class="tool" style="--c:#ffe23a">Drill</div>`);
const gauge = v => { const bars = []; for (let i = 0; i < 12; i++) { const h = 34 + i * 7, hue = i * 11; bars.push(`<rect x="${30 + i * 52}" y="${150 - h}" width="46" height="${h}" rx="6" fill="hsl(${hue} 95% 50%)" stroke="${O}" stroke-width="5"/>`); } const x = 30 + v * 618; return svg(690, 200, bars.join('') + `<path d="M${x} 20V172" stroke="${O}" stroke-width="20"/><path d="M${x} 20V172" stroke="#fff" stroke-width="9"/><path d="M${x - 20} 190 ${x} 164 ${x + 20} 190Z" fill="#fff" stroke="${O}" stroke-width="6"/>`); };
g('gauge_weak', gauge(.1)); g('gauge_mid', gauge(.5)); g('gauge_strong', gauge(.93));
g('gauge_label_weak', `<div class="comic cap red">weak</div>`); g('gauge_label_strong', `<div class="comic cap green">strong</div>`);

// ---- progress HUD: failed / active / locked
const icon = { hammer: '<path d="M30 40H92V66H30Z"/><path d="M55 66H69V128H55Z"/>', lock: '<path d="M34 66H98V122H34Z"/><path d="M46 66V48a20 20 0 0 1 40 0V66" fill="none" stroke="currentColor" stroke-width="12"/>', star: '<path d="M66 20 80 54 116 56 88 79 98 115 66 95 34 115 44 79 16 56 52 54Z"/>' };
const tile = (s, i) => `<div class="tile ${s}">${svg(132, 144, `<g fill="currentColor" color="${s === 'active' ? '#1b1b1b' : '#fff'}">${icon[i]}</g>`)}${s === 'failed' ? `<b>${svg(132, 144, '<path d="M24 28 108 116M108 28 24 116" stroke="#fff" stroke-width="14"/>')}</b>` : ''}</div>`;
g('tile_failed', tile('failed', 'hammer')); g('tile_active', tile('active', 'star')); g('tile_locked', tile('locked', 'lock'));
g('hud_row_sample', `<div class="row">${tile('failed', 'hammer')}${tile('failed', 'hammer')}${tile('active', 'star')}${tile('locked', 'lock')}${tile('locked', 'lock')}</div>`);

// ---- CTA
g('subscribe', `<div class="sub">SUBSCRIBE</div>`); g('subscribed', `<div class="sub done">SUBSCRIBED</div>`); g('follow', `<div class="sub">FOLLOW</div>`); g('following', `<div class="sub done">FOLLOWING</div>`);
g('cursor', svg(130, 170, `<path d="M20 15V125L50 98 70 150 94 140 73 90H113Z" fill="#fff" stroke="${O}" stroke-width="9"/>`));
g('comment', `<div class="comment">COMMENT<div>${'<i></i>'.repeat(2)}</div></div>`);

// ---- effects
const heart = (x, y, s, c = '#ff2c55') => `<path transform="translate(${x} ${y}) scale(${s})" d="M0 30C-60-20-30-70 0-38 30-70 60-20 0 30Z" fill="${c}" stroke="${O}" stroke-width="5"/>`;
g('hearts', svg(560, 420, heart(120, 280, 1.5) + heart(280, 160, 2.2, '#ff4b6e') + heart(440, 300, 1.3) + heart(420, 100, .9, '#ff7a94') + heart(150, 100, .8, '#ff7a94')));
g('heart', svg(240, 230, heart(120, 150, 1.7)));
g('laser_eyes', `<div class="lasers"><i></i><i></i></div>`);
let seed = 7; const R = () => (seed = seed * 16807 % 2147483647) / 2147483647;
const crack = () => { let o = ''; for (let i = 0; i < 17; i++) { const a = i / 17 * 6.283 + R() * .25; let p = `M450 450`, pts = []; for (let r = 60; r < 440; r += 55 + R() * 40) { const b = a + (R() - .5) * .22; pts.push([450 + r * Math.cos(b), 450 + r * Math.sin(b)]); p += `L${pts.at(-1).map(v => v.toFixed(0)).join(' ')}`; if (R() > .5) p += `l${((R() - .5) * 110).toFixed(0)} ${((R() - .5) * 110).toFixed(0)}L${pts.at(-1).map(v => v.toFixed(0)).join(' ')}`; } o += `<path d="${p}" fill="none" stroke="#0007" stroke-width="7"/><path d="${p}" fill="none" stroke="#fffd" stroke-width="${(1.5 + R() * 3).toFixed(1)}"/>`; } return o; };
g('glass_crack', svg(900, 900, crack() + `<circle cx="450" cy="450" r="26" fill="#111"/>`));
g('speed_lines', svg(1080, 1920, Array.from({ length: 70 }, (_, i) => { const a = i / 70 * 6.283 + R() * .06, w = .006 + R() * .02, r = 400 + R() * 170, c = (b, q) => `${(540 + q * Math.cos(b)).toFixed(0)} ${(960 + q * 1.6 * Math.sin(b)).toFixed(0)}`; return `<path d="M${c(a, r)}L${c(a - w, 1500)}L${c(a + w, 1500)}Z" fill="#ffffffd0"/>`; }).join('')));

// ---- original cartoon reactions (one character, drawn here: no real person, no borrowed meme)
const face = (body, o = {}) => svg(620, 620, `${o.behind || ''}<ellipse cx="310" cy="330" rx="205" ry="215" fill="${o.skin || '#ffc93c'}" stroke="#fff" stroke-width="44"/><ellipse cx="310" cy="330" rx="205" ry="215" fill="${o.skin || '#ffc93c'}" stroke="${O}" stroke-width="16"/><path d="M130 240C150 110 250 78 330 96 420 70 500 150 494 250 430 200 380 210 320 190 260 220 190 200 130 240Z" fill="#2b2233" stroke="${O}" stroke-width="14"/>${body}`);
const eye = (x, y, r, px = 0, py = 0, p = 12) => `<circle cx="${x}" cy="${y}" r="${r}" fill="#fff" stroke="${O}" stroke-width="10"/><circle cx="${x + px}" cy="${y + py}" r="${p}" fill="${O}"/>`;
const L = (d, w = 14, c = O) => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}"/>`;
m('shocked', face(eye(235, 310, 56, 0, 0, 10) + eye(385, 310, 56, 0, 0, 10) + `<ellipse cx="310" cy="452" rx="46" ry="62" fill="#5b1020" stroke="${O}" stroke-width="12"/>` + L('M180 222 250 206M440 222 370 206')));
m('crying', face(L('M190 320Q235 280 280 320M340 320Q385 280 430 320', 16) + `<path d="M205 345C180 430 190 520 215 560H262C255 480 262 400 265 345ZM355 345C358 400 365 480 358 560H405C430 520 440 430 415 345Z" fill="#4ec3ff" stroke="${O}" stroke-width="9"/><path d="M240 470Q310 400 380 470Q310 505 240 470Z" fill="#5b1020" stroke="${O}" stroke-width="12"/>`));
m('deadpan', face(eye(235, 320, 46, 0, 8) + eye(385, 320, 46, 0, 8) + `<path d="M186 318A49 49 0 0 1 284 318ZM336 318A49 49 0 0 1 434 318Z" fill="#e6ad22" stroke="${O}" stroke-width="10"/>` + L('M240 455H380', 16)));
m('side_eye', face(eye(235, 320, 50, 30, 4, 16) + eye(385, 320, 50, 30, 4, 16) + L('M180 246 285 262M335 250 440 226', 18) + L('M250 462Q320 440 375 458', 16)));
m('laughing', face(L('M185 320 270 300 190 275M435 320 350 300 430 275', 16) + `<path d="M205 380H415Q405 510 310 512 215 510 205 380Z" fill="#5b1020" stroke="${O}" stroke-width="13"/><path d="M215 386H405L398 416H222Z" fill="#fff"/><path d="M160 330q-50 40-22 66 34 10 22-66M460 330q50 40 22 66-34 10-22-66" fill="#4ec3ff" stroke="${O}" stroke-width="8"/>`));
m('boss_shades', face(`<path d="M150 278H470L455 350Q395 385 335 340L325 300H295L285 340Q225 385 165 350Z" fill="${O}"/><path d="M185 295 225 345M365 295 405 345" stroke="#fff" stroke-width="10"/>` + L('M240 455Q320 485 390 435', 16) + `<path d="M205 535Q310 600 415 535" fill="none" stroke="#ffd51e" stroke-width="24"/>`));
m('mind_blown', face(eye(235, 345, 50, 0, 0, 9) + eye(385, 345, 50, 0, 0, 9) + `<ellipse cx="310" cy="470" rx="62" ry="40" fill="#5b1020" stroke="${O}" stroke-width="12"/>`, { behind: '' }).replace('</svg>', `<path d="M120 190 60 120 150 130 140 40 220 100 270 10 320 95 400 15 415 110 520 55 480 145 570 150 500 215Q310 150 120 190Z" fill="#ff7a1c" stroke="${O}" stroke-width="14"/><path d="M205 165 190 120 250 140 285 80 320 140 385 100 385 150 440 150 420 175Q310 140 205 165Z" fill="#ffe23a"/></svg>`));
m('rage', face(L('M175 250 285 300M445 250 335 300', 24) + eye(245, 335, 34, 0, 0, 12) + eye(375, 335, 34, 0, 0, 12) + `<path d="M215 430H405V495H215Z" fill="#fff" stroke="${O}" stroke-width="12"/>` + L('M253 430V495M291 430V495M329 430V495M367 430V495M215 462H405', 7), { skin: '#ff4a36' }));
m('money_eyes', face(`<circle cx="230" cy="315" r="62" fill="#39d957" stroke="${O}" stroke-width="11"/><circle cx="390" cy="315" r="62" fill="#39d957" stroke="${O}" stroke-width="11"/><text x="230" y="349" class="rs">₹</text><text x="390" y="349" class="rs">₹</text><path d="M215 415H405Q395 510 310 512 225 510 215 415Z" fill="#5b1020" stroke="${O}" stroke-width="13"/><path d="M255 475q55-30 110 0l-5 55q-50 30-100 0Z" fill="#ff6b84" stroke="${O}" stroke-width="9"/>`));
m('sweating', face(eye(235, 320, 48, -18, 6, 10) + eye(385, 320, 48, -18, 6, 10) + L('M225 465 255 445 285 468 315 445 345 468 385 448', 14) + `<path d="M470 190q46 62 0 84-46-22 0-84ZM148 300q32 46 0 62-32-16 0-62Z" fill="#4ec3ff" stroke="${O}" stroke-width="9"/>`));
m('skull_dead', svg(620, 620, `<g stroke="${O}" stroke-width="16"><path d="M310 80C150 80 90 190 100 310 106 370 140 400 180 415V520H440V415C480 400 514 370 520 310 530 190 470 80 310 80Z" fill="#fff"/><ellipse cx="225" cy="290" rx="56" ry="64" fill="${O}"/><ellipse cx="395" cy="290" rx="56" ry="64" fill="${O}"/><path d="M310 355 285 405H335Z" fill="${O}"/><path d="M245 450V520M310 450V520M375 450V520" fill="none"/></g>`));
m('crickets_tumbleweed', svg(620, 460, `<path d="M20 420H600" stroke="${O}" stroke-width="14"/><g fill="none" stroke="${O}" stroke-width="17">${[0, 30, 60, 90, 120, 150].map(a => `<ellipse cx="300" cy="260" rx="150" ry="62" transform="rotate(${a} 300 260)"/>`).join('')}</g><g fill="none" stroke="#c98b45" stroke-width="9">${[0, 30, 60, 90, 120, 150].map(a => `<ellipse cx="300" cy="260" rx="150" ry="62" transform="rotate(${a} 300 260)"/>`).join('')}</g><path d="M480 200H590M500 250H600M480 300H570" stroke="${O}" stroke-width="12"/>`));

const css = `@font-face{font-family:A;src:url("${font(upright)}");font-weight:100 900;font-stretch:62% 125%}@font-face{font-family:AI;src:url("${font(italic)}");font-weight:100 900;font-stretch:62% 125%}
*{box-sizing:border-box;margin:0}body{background:transparent;width:1400px}.it{display:table;padding:36px}.it:has(.level,.tool,.active,.timer,.pause){padding:130px}
svg{display:block}.rs{font:900 96px A;text-anchor:middle;fill:#fff;stroke:${O};stroke-width:10px;paint-order:stroke}
.timer{font:900 120px/1 AI;font-stretch:88%;font-variant-numeric:tabular-nums;color:#fff8ef;padding:22px 46px 26px;border-radius:99px;background:linear-gradient(#ff5646,#d9140d 55%,#9c0604);box-shadow:0 0 0 7px #4b0503,0 0 34px #ff2a1c99,inset 0 5px 0 #ffffff55;text-shadow:0 5px 0 #57100c,0 0 5px #57100c}
.comic{font-family:AI;font-weight:900;font-stretch:84%;line-height:1;letter-spacing:-.01em;-webkit-text-stroke:.16em ${O};paint-order:stroke fill;filter:drop-shadow(0 .05em 0 #000a);white-space:nowrap}
.big{font-size:330px;padding:10px 40px}.tilt{transform:rotate(-7deg)}.price{font-size:170px}.cap{font-size:130px}
.red{color:#ff2f25}.yellow{color:#ffd91e}.green{color:#35e84f}.white{color:#fff}
.struck{position:relative}.struck:after{content:"";position:absolute;left:-3%;right:-3%;top:47%;height:22px;background:#fff;border:6px solid ${O};transform:rotate(-7deg)}
.pause{display:flex;gap:40px;padding:10px}.pause i{width:86px;height:270px;border-radius:20px;background:linear-gradient(90deg,#ff3b30,#e00000);box-shadow:0 0 0 7px #6d0000,0 0 60px 14px #ff1a1acc;transform:skewX(-8deg)}
.tag{font:900 78px/1 A;color:#fff;background:var(--c);border:9px solid #fff;border-radius:18px;padding:18px 34px;box-shadow:0 10px 0 #0005}
.level{font:900 150px/1 AI;font-stretch:96%;color:#0f0f12;-webkit-text-stroke:15px var(--c);paint-order:stroke fill;filter:drop-shadow(0 0 14px var(--c)) drop-shadow(0 0 40px var(--c));padding:24px 40px;white-space:nowrap}
.tool{font:900 130px/1 A;font-variant:small-caps;font-stretch:80%;padding:16px 24px;position:relative;white-space:nowrap;background:repeating-linear-gradient(var(--c) 0 7px,color-mix(in srgb,var(--c) 62%,#000) 7px 10px);-webkit-background-clip:text;color:transparent;filter:drop-shadow(6px 0 0 ${O}) drop-shadow(-6px 0 0 ${O}) drop-shadow(0 6px 0 ${O}) drop-shadow(0 -6px 0 ${O}) drop-shadow(0 0 20px var(--c))}
.row{display:flex;gap:16px}.tile{position:relative;width:148px;height:160px;border-radius:24px;border:7px solid #fff;display:grid;place-items:center;box-shadow:0 8px 0 #0006}.tile b{position:absolute;inset:0;display:grid;place-items:center}.failed{background:linear-gradient(#ff5a49,#c3130c)}.active{background:linear-gradient(#fff06a,#ffc400);box-shadow:0 0 42px #ffe23a}.locked{background:#6b6f78;border-color:#c9ccd2}
.sub{font:900 104px/1 A;font-stretch:92%;color:#fff;background:#f3120c;border-radius:26px;padding:34px 62px;box-shadow:0 12px 34px #0007}.sub.done{background:#5c6068}
.comment{font:900 170px/1 A;font-stretch:78%;color:#fff;background:#0b0b0b;border:12px solid #fff;padding:20px 40px 26px;text-align:center;transform:rotate(-2deg);white-space:nowrap}.comment div{display:flex;justify-content:center;gap:90px;margin-top:8px}.comment i{border:52px solid transparent;border-top-color:#fff;border-bottom:0}
.lasers{display:flex;gap:120px;padding:150px}.lasers i{width:80px;height:80px;border-radius:50%;background:radial-gradient(#fff 15%,#ff5a3a 40%,#f00 70%);box-shadow:0 0 60px 30px #ff1a08cc,0 0 150px 70px #ff1a0877}`;
(async () => {
  const tmp = path.join(__dirname, '.sheet.html');
  fs.writeFileSync(tmp, `<!doctype html><meta charset="utf8"><style>${css}</style>` + items.map((x, i) => `<div class="it" id="i${i}">${x.html}</div>`).join(''));
  const b = await puppeteer.launch({ executablePath: chrome, headless: true, args: ['--allow-file-access-from-files'] });
  const p = await b.newPage(); await p.setViewport({ width: 1400, height: 1000 }); await p.goto(pathToFileURL(tmp).href); await p.evaluate(() => document.fonts.ready);
  for (const d of ['graphics', 'memes']) fs.mkdirSync(path.join(KIT, d), { recursive: true });
  for (const [i, x] of items.entries()) await (await p.$('#i' + i)).screenshot({ path: path.join(KIT, x.dir, x.name + '.png'), omitBackground: true });
  // contact sheet on mid-grey for a quick look
  await p.setContent(`<style>body{margin:0;background:#58606b;font:20px sans-serif;color:#fff;width:1600px;display:grid;grid-template-columns:repeat(8,1fr);gap:8px}div{text-align:center}img{width:100%;height:150px;object-fit:contain}</style>` + items.map(x => `<div><img src="data:image/png;base64,${fs.readFileSync(path.join(KIT, x.dir, x.name + '.png')).toString('base64')}">${x.name}</div>`).join(''));
  await p.setViewport({ width: 1600, height: 1000 }); await p.screenshot({ path: path.join(KIT, 'contact-sheet.png'), fullPage: true });
  await b.close(); fs.unlinkSync(tmp); console.log(items.length, 'images');
})();
