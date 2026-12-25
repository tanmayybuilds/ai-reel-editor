// Faceless-reel style builders. Loaded after motion.js, so it can add to its `builders` table and reuse its helpers
// (el, clamp, smooth, EASE, BACK, reveal, pop, rise). One section per style in styles/ (see the skill's styles/README.md).
// Overlay times are beat-relative seconds, like every builder in motion.js.

const lerp = (a, b, p) => a + (b - a) * p;
const S4_DOT = '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="5" fill="currentColor"/></svg>';
const S4_ARROW = '<svg viewBox="0 0 24 24"><path fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" d="M5 12h13M13 6l6 6-6 6"/></svg>';
const S4_X = '<svg viewBox="0 0 24 24"><path fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" d="M6 6l12 12M18 6L6 18"/></svg>';
const S4_CHECK = '<svg viewBox="0 0 24 24"><path fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" d="M5 12.5l4.5 4.5L19 7.5"/></svg>';

// ---------- 04 Dark UI Walkthrough ----------
Object.assign(builders, {
  // Top-left section tag ("• 02 TOOL") and the creator's handle top-right.
  s4tag(o, ctx) {
    const b = window.__STUDIO_BRAND__ || {};
    const box = el('div', 's4-tag', ctx.root);
    const left = el('div', 's4-tag-left', box);
    el('b', 's4-tag-dot', left);
    el('span', 's4-tag-num', left, String(o.num).padStart(2, '0'));
    el('span', 's4-tag-label', left, o.label);
    const handle = o.handle === false ? '' : (o.handle ?? b.handle ?? '');
    if (handle) el('span', 's4-tag-handle', box, handle);
    ctx.anims.push({node: box, at: o.in, dur: .3, ease: EASE, frames: [{opacity: 0, transform: 'translateY(-10px)'}, {opacity: 1, transform: 'none'}]});
    return box;
  },

  // Captions: one chunk of 2-4 words, each word fades up on its spoken time; keywords in the accent colour.
  s4cap(o, ctx) {
    const box = el('div', 's4-cap', ctx.root);
    box.style.top = `${o.y ?? 1290}px`;
    for (const [text, at, key] of o.words) {
      const span = el('span', key ? 's4-key' : '', box, text);
      ctx.anims.push({node: span, at: at - .04, dur: .16, ease: EASE, frames: [{opacity: .0, transform: 'translateY(10px)', filter: 'blur(6px)'}, {opacity: 1, transform: 'none', filter: 'blur(0)'}]});
    }
    return box;
  },

  // A device in 3D: phone, dash (app window) or browser. The screen shows an image that can scroll, with optional
  // highlight boxes and taps (both in image pixels, so they move with the scroll), and an optional typed URL.
  device(o, ctx) {
    const kind = o.kind ?? 'phone';
    const persp = el('div', 's4-persp', ctx.root);
    const dev = el('div', `s4-dev s4-${kind}`, persp);
    const W = o.w ?? (kind === 'phone' ? 520 : 920), H = o.h ?? (kind === 'phone' ? 1060 : 560);
    Object.assign(dev.style, {left: `${o.x ?? (1080 - W) / 2}px`, top: `${o.y ?? 260}px`, width: `${W}px`, height: `${H}px`});
    if (kind === 'phone') el('div', 's4-notch', dev);
    let bar = null, urlText = null;
    if (kind !== 'phone' || o.url) {
      bar = el('div', 's4-bar', dev);
      if (kind !== 'phone') { const dots = el('div', 's4-dots', bar); for (let i = 0; i < 3; i++) el('i', '', dots); }
      const url = el('div', 's4-url', bar);
      urlText = el('span', '', url, o.url ? '' : (o.title ?? ''));
      if (o.url) el('b', 's4-caret', url);
    }
    const screen = el('div', 's4-screen', dev);
    const scroller = el('div', 's4-scroller', screen);
    const img = el('img', '', scroller);
    img.src = o.src;
    let img2 = null;
    if (o.src2) {  // a second picture wiped in left to right at wipeAt (e.g. blurry -> sharp)
      img2 = el('img', 's4-img2', scroller);
      img2.src = o.src2;
      const edge = el('div', 's4-wipe-edge', scroller);
      ctx.anims.push({node: img2, at: o.wipeAt, dur: .55, ease: EASE, frames: [{clipPath: 'inset(0 100% 0 0)'}, {clipPath: 'inset(0 0% 0 0)'}]});
      ctx.anims.push({node: edge, at: o.wipeAt, dur: .55, ease: EASE, frames: [{left: '0%', opacity: 1}, {left: '100%', opacity: 1, offset: .96}, {left: '100%', opacity: 0}]});
    }
    const marks = (o.marks ?? []).map(m => {
      const box = el('div', 's4-mark', scroller);
      ctx.anims.push({node: box, at: m.at, dur: .3, ease: BACK, frames: [{opacity: 0, transform: 'scale(1.15)'}, {opacity: 1, transform: 'none'}]});
      return {box, m};
    });
    const taps = (o.taps ?? []).map(tp => {
      const ring = el('div', 's4-tap', scroller);
      ctx.anims.push({node: ring, at: tp.at, dur: .5, ease: 'ease-out', frames: [{opacity: 0, transform: 'translate(-50%,-50%) scale(.2)'}, {opacity: 1, transform: 'translate(-50%,-50%) scale(.35)', offset: .08}, {opacity: 0, transform: 'translate(-50%,-50%) scale(1.5)'}]});
      return {ring, tp};
    });
    const blank = o.loadAt !== undefined ? el('div', 's4-blank', screen) : null;
    if (blank) el('div', 's4-spin', blank);
    const rx = o.rx ?? 9, ry = o.ry ?? (kind === 'phone' ? -12 : 10), rz = o.rz ?? 0;
    ctx.ticks.push(t => {
      const p = o.enter === false ? 1 : smooth((t - o.in) / .7);
      const T = t + (o.t0 ?? 0);  // reel time, so a device held across beats (enter: false) drifts without a jump
      const drift = Math.sin(T * .7) * 1.4, bob = Math.sin(T * .9) * 6;
      dev.style.opacity = o.enter === false ? 1 : clamp((t - o.in) / .25);
      dev.style.transform = `translateY(${lerp(170, 0, p) + bob}px) rotateX(${lerp(rx + 22, rx, p) + drift * .5}deg) rotateY(${lerp(ry * 2.2, ry, p) + drift}deg) rotateZ(${rz}deg) scale(${lerp(.88, 1, p)})`;
      const k = screen.clientWidth / (img.naturalWidth || o.imgW || screen.clientWidth);
      for (const {box, m} of marks) Object.assign(box.style, {left: `${m.x * k}px`, top: `${m.y * k}px`, width: `${m.w * k}px`, height: `${m.h * k}px`});
      for (const {ring, tp} of taps) Object.assign(ring.style, {left: `${tp.x * k}px`, top: `${tp.y * k}px`});
      const sp = o.scroll ? smooth((t - o.scroll.at) / (o.scroll.dur ?? 2)) : 0;
      const y = o.scroll ? lerp(o.scroll.from ?? 0, o.scroll.to, sp) : (o.top ?? 0);
      scroller.style.transform = `translateY(${-y * k}px)`;
      if (o.url && urlText) {
        const n = Math.round(o.url.length * clamp((t - o.typeAt) / Math.max(.2, o.url.length * .045)));
        urlText.textContent = o.url.slice(0, n);
      }
      if (blank) blank.style.opacity = t < o.loadAt ? 1 : 1 - clamp((t - o.loadAt) / .25);
    });
    return persp;
  },

  // A row of dark glass chips; `hot` fills with the accent. Items: {text, sub, icon: 'check'|'dot', at, hot}.
  s4chips(o, ctx) {
    const row = el('div', `s4-chips${o.stack ? ' stack' : ''}${o.big ? ' big' : ''}`, ctx.root);
    row.style.top = `${o.y}px`;
    if (o.x !== undefined) Object.assign(row.style, {left: `${o.x}px`, right: 'auto', justifyContent: 'flex-start'});
    for (const it of o.items) {
      const chip = el('div', `s4-chip${it.hot ? ' hot' : ''}${it.tone ? ' ' + it.tone : ''}`, row);
      if (it.icon) el('b', 's4-chip-icon', chip).innerHTML = {check: S4_CHECK, x: S4_X}[it.icon] ?? S4_DOT;
      const tx = el('div', 's4-chip-text', chip);
      el('span', '', tx, it.text);
      if (it.sub) el('small', '', tx, it.sub);
      ctx.anims.push(pop(chip, it.at));
      if (it.strikeAt !== undefined) {  // a red line strikes the chip out, and it dims
        const line = el('i', 's4-strike', chip);
        ctx.anims.push({node: line, at: it.strikeAt, dur: .22, ease: EASE, frames: [{transform: 'scaleX(0)'}, {transform: 'scaleX(1)'}]});
        ctx.anims.push({node: chip, at: it.strikeAt + .05, dur: .25, ease: EASE, frames: [{opacity: 1, filter: 'saturate(1)'}, {opacity: .55, filter: 'saturate(.2)'}]});
      }
    }
    return row;
  },

  // Big two-line headline (the hook card): every word is on screen at `in` (frame 1 for a hook); keywords turn
  // orange and pulse on their spoken time. words: [[text, at, key?]].
  s4head(o, ctx) {
    const box = el('div', 's4-head', ctx.root);
    box.style.top = `${o.y ?? 230}px`;
    for (const [text, at, key] of o.words) {
      const span = el('span', key ? 's4-key' : '', box, text);
      ctx.anims.push({node: span, at: o.in, dur: .25, ease: BACK, frames: [{opacity: 0, transform: 'translateY(24px) scale(.9)'}, {opacity: 1, transform: 'none'}]});
      if (key) ctx.anims.push({node: span, at, dur: .3, ease: 'ease-out', frames: [{scale: '1'}, {scale: '1.12', offset: .4}, {scale: '1'}]});
    }
    return box;
  },

  // An accent ring gauge with a counting number in the middle (like a points ring).
  s4gauge(o, ctx) {
    const box = el('div', 's4-gauge', ctx.root);
    const size = o.size ?? 360;
    Object.assign(box.style, {left: `${o.x ?? (1080 - size) / 2}px`, top: `${o.y}px`, width: `${size}px`, height: `${size}px`});
    box.innerHTML = '<svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="44" class="track"/><circle cx="50" cy="50" r="44" class="arc"/></svg>';
    const arc = box.querySelector('.arc');
    const num = el('div', 's4-gauge-num', box, '0');
    if (o.label) el('div', 's4-gauge-label', box, o.label);
    if (o.badge) { const b = el('div', 's4-gauge-badge', box, o.badge); ctx.anims.push(pop(b, o.at + (o.dur ?? .9))); }
    ctx.anims.push(pop(box, o.in));
    const L = 2 * Math.PI * 44;
    ctx.ticks.push(t => {
      const p = smooth((t - o.at) / (o.dur ?? .9));
      arc.style.strokeDasharray = `${L}`;
      arc.style.strokeDashoffset = `${L * (1 - p * (o.fill ?? .82))}`;
      num.textContent = `${Math.round(o.value * p)}${o.suffix ?? ''}`;
    });
    return box;
  },

  // An install card: app icon, name, a Download button that gets tapped, a progress bar, then a done line.
  s4install(o, ctx) {
    const persp = el('div', 's4-persp', ctx.root);
    const card = el('div', 's4-install', persp);
    card.style.top = `${o.y ?? 560}px`;
    const head = el('div', 's4-inst-head', card);
    const icon = el('div', 's4-inst-icon', head);
    if (o.icon) el('img', '', icon).src = o.icon; else icon.textContent = (o.name ?? '?')[0];
    const names = el('div', 's4-inst-names', head);
    el('strong', '', names, o.name);
    el('small', '', names, o.sub ?? '');
    const btn = el('div', 's4-inst-btn', card, o.button ?? 'Download');
    const prog = el('div', 's4-inst-prog', card);
    const fill = el('i', '', prog);
    const done = el('div', 's4-inst-done', card);
    el('b', '', done).innerHTML = S4_CHECK;
    el('span', '', done, o.done ?? 'Installed');
    const tap = el('div', 's4-tap', card);
    ctx.anims.push({node: tap, at: o.tapAt, dur: .5, ease: 'ease-out', frames: [{opacity: 0, transform: 'translate(-50%,-50%) scale(.2)'}, {opacity: 1, transform: 'translate(-50%,-50%) scale(.35)', offset: .08}, {opacity: 0, transform: 'translate(-50%,-50%) scale(1.5)'}]});
    ctx.anims.push(reveal(done, o.doneAt, .25));
    ctx.ticks.push(t => {
      const p = smooth((t - o.in) / .6);
      card.style.opacity = clamp((t - o.in) / .25);
      card.style.transform = `translateY(${lerp(140, 0, p) + Math.sin(t * .9) * 5}px) rotateX(${lerp(26, 8, p)}deg) rotateY(${lerp(-18, -6, p) + Math.sin(t * .7)}deg)`;
      btn.style.scale = 1 - .07 * Math.max(0, 1 - Math.abs(t - o.tapAt) / .12);
      btn.classList.toggle('busy', t >= o.tapAt);
      const q = clamp((t - o.tapAt - .1) / Math.max(.2, o.doneAt - o.tapAt - .15));
      fill.style.width = `${q * 100}%`;
      prog.style.opacity = t >= o.tapAt ? 1 : 0;
      Object.assign(tap.style, {left: `${btn.offsetLeft + btn.offsetWidth / 2}px`, top: `${btn.offsetTop + btn.offsetHeight / 2}px`});
    });
    return persp;
  },

  // The CTA: a two-line heading (keyword in the accent), a comment pill that types the keyword and sends,
  // a small caps line under it, then the DM notification slides in.
  s4cta(o, ctx) {
    const b = window.__STUDIO_BRAND__ || {};
    const avatar = o.avatar ?? b.initial ?? 'A';
    const box = el('div', 's4-cta', ctx.root);
    box.style.top = `${o.y ?? 620}px`;
    const head = el('div', 's4-cta-head', box);
    for (const [text, at, key] of o.head) ctx.anims.push(reveal(el('span', key ? 's4-key' : '', head, text), at, .22));
    const pill = el('div', 's4-cta-pill', box);
    el('b', 's4-cta-avatar', pill, avatar);
    const typed = el('span', 's4-cta-typed', pill);
    const send = el('b', 's4-cta-send', pill);
    send.innerHTML = S4_ARROW;
    const note = el('div', 's4-cta-note', box, o.note ?? `COMMENT "${o.keyword}"`);
    const dm = el('div', 's4-cta-dm', box);
    el('b', 's4-cta-dm-icon', dm, avatar);
    const dt = el('div', 's4-cta-dm-text', dm);
    el('strong', '', dt, o.dmTitle);
    el('small', '', dt, o.dmNote ?? '');
    el('span', 's4-cta-new', dm, 'NEW');
    ctx.anims.push(rise(pill, o.pillAt, .3), reveal(note, o.pillAt + .2, .25));
    ctx.anims.push({node: dm, at: o.dmAt, dur: .38, ease: BACK, frames: [{opacity: 0, transform: 'translateY(60px) scale(.9)'}, {opacity: 1, transform: 'none'}]});
    ctx.ticks.push(t => {
      const n = Math.round(o.keyword.length * clamp((t - o.typeAt) / Math.max(.15, o.keyword.length * .08)));
      typed.textContent = o.keyword.slice(0, n);
      const s = Math.max(0, 1 - Math.abs(t - o.sendAt) / .12);
      send.style.scale = 1 - .15 * s;
      send.classList.toggle('sent', t >= o.sendAt);
    });
    return box;
  }
});

// Terminal card (added 24 Nov 2026 for agent-browser): real commands and their real output, each line on its spoken time.
// lines: [{text, at, kind: 'cmd'|'ok'|'err'|'out'|'hot'}]; cmd lines type out, the rest fade in.
Object.assign(builders, {
  s4term(o, ctx) {
    const box = el('div', `s4-term${o.skin ? ' skin-' + o.skin : ''}`, ctx.root);
    Object.assign(box.style, {left: `${o.x ?? 70}px`, top: `${o.y ?? 760}px`, width: `${o.w ?? 940}px`});
    const bar = el('div', 's4-term-bar', box);
    const dots = el('div', 's4-dots', bar); for (let i = 0; i < 3; i++) el('i', '', dots);
    el('span', 's4-term-title', bar, o.title ?? 'terminal');
    const body = el('div', 's4-term-body', box);
    const rows = o.lines.map(l => {
      const row = el('div', `s4-term-line ${l.kind ?? 'out'}`, body);
      const txt = el('span', '', row, l.kind === 'cmd' ? '' : l.text);
      if (l.kind !== 'cmd') ctx.anims.push({node: row, at: l.at, dur: .22, ease: EASE, frames: [{opacity: 0, transform: 'translateY(8px)'}, {opacity: 1, transform: 'none'}]});
      return {row, txt, l};
    });
    ctx.anims.push(rise(box, o.in, .3));
    ctx.ticks.push(t => {
      for (const {row, txt, l} of rows) {
        if (l.kind !== 'cmd') continue;
        const n = Math.round(l.text.length * clamp((t - l.at) / Math.max(.2, l.text.length * (o.cps ?? .028))));
        txt.textContent = l.text.slice(0, n);
        row.style.opacity = t >= l.at ? 1 : 0;
        row.classList.toggle('typing', t >= l.at && n < l.text.length);
      }
    });
    return box;
  }
});

// ---------- Styles 01, 02, 03, 05, 06 (added 24 Nov 2026, first used on D01 agent-browser) ----------
// One shared set of builders; `style` ('s1'|'s2'|'s3'|'s5'|'s6') picks the skin in styles.css.
const X_ICONS = {
  tab: '<svg viewBox="0 0 48 48"><rect x="5" y="11" width="38" height="28" rx="4" fill="none" stroke="currentColor" stroke-width="4"/><path d="M5 18h38" stroke="currentColor" stroke-width="4"/><circle cx="11" cy="14.5" r="1.8" fill="currentColor"/></svg>',
  copy: '<svg viewBox="0 0 48 48"><rect x="14" y="14" width="24" height="28" rx="4" fill="none" stroke="currentColor" stroke-width="4"/><path d="M10 34V10a4 4 0 0 1 4-4h18" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round"/></svg>',
  robot: '<svg viewBox="0 0 48 48"><rect x="9" y="15" width="30" height="24" rx="7" fill="none" stroke="currentColor" stroke-width="4"/><circle cx="18" cy="27" r="3" fill="currentColor"/><circle cx="30" cy="27" r="3" fill="currentColor"/><path d="M24 15V8M20 8h8" stroke="currentColor" stroke-width="4" stroke-linecap="round"/></svg>',
  list: '<svg viewBox="0 0 48 48"><path d="M17 13h22M17 24h22M17 35h22" stroke="currentColor" stroke-width="4" stroke-linecap="round"/><circle cx="9" cy="13" r="2.6" fill="currentColor"/><circle cx="9" cy="24" r="2.6" fill="currentColor"/><circle cx="9" cy="35" r="2.6" fill="currentColor"/></svg>',
  lock: '<svg viewBox="0 0 48 48"><rect x="10" y="21" width="28" height="21" rx="4" fill="none" stroke="currentColor" stroke-width="4"/><path d="M16 21v-6a8 8 0 0 1 16 0v6" fill="none" stroke="currentColor" stroke-width="4"/></svg>',
  send: '<svg viewBox="0 0 48 48"><path d="M6 23L42 7 30 42l-7-14z" fill="none" stroke="currentColor" stroke-width="4" stroke-linejoin="round"/><path d="M23 28L42 7" stroke="currentColor" stroke-width="4"/></svg>',
  globe: '<svg viewBox="0 0 48 48"><circle cx="24" cy="24" r="17" fill="none" stroke="currentColor" stroke-width="4"/><path d="M7 24h34M24 7c6 6 6 28 0 34M24 7c-6 6-6 28 0 34" fill="none" stroke="currentColor" stroke-width="3.4"/></svg>',
  check: '<svg viewBox="0 0 48 48"><path d="M10 25l9 9 19-20" fill="none" stroke="currentColor" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  x: '<svg viewBox="0 0 48 48"><path d="M13 13l22 22M35 13L13 35" stroke="currentColor" stroke-width="5" stroke-linecap="round"/></svg>',
  star: '<svg viewBox="0 0 48 48"><path d="M24 6l5.4 11.6 12.6 1.4-9.4 8.6 2.6 12.4L24 33.6 12.8 40l2.6-12.4L6 19l12.6-1.4z" fill="currentColor"/></svg>',
  search: '<svg viewBox="0 0 48 48"><circle cx="21" cy="21" r="12" fill="none" stroke="currentColor" stroke-width="4"/><path d="M30 30l11 11" stroke="currentColor" stroke-width="5" stroke-linecap="round"/></svg>',
};
// Line drawings for style 05 (viewBox 0 0 400 400, single stroke weight). Each entry: list of path d strings.
const X_ART = {
  browser: ['M40 70h320v260H40z', 'M40 110h320', 'M64 90h0.1M88 90h0.1M112 90h0.1', 'M140 82h190v16H140z', 'M70 150h150M70 185h220M70 220h120', 'M240 260h90v40h-90z'],
  terminal: ['M40 80h320v240H40z', 'M40 118h320', 'M70 160l30 25-30 25', 'M120 210h80', 'M70 250h180M70 285h120'],
  towers: ['M50 340V140h80v200', 'M160 340V80h80v260', 'M270 340V170h80v170', 'M30 340h340', 'M70 170h40M70 200h40M180 110h40M180 140h40M290 200h40M290 230h40'],
  door: ['M110 340V90h180v250', 'M90 340h220', 'M170 200h60v60h-60z', 'M180 200v-20a20 20 0 0 1 40 0v20', 'M200 222v16'],
  plane: ['M40 220L360 80 270 330l-60-80z', 'M210 250L360 80', 'M210 250l-10 70 40-45'],
  tabs: ['M40 120h120v80H40z', 'M120 160h120v80H120z', 'M200 200h120v80H200z', 'M80 250h120v80H80z', 'M250 90h110v70H250z'],
  list: ['M60 90h280v230H60z', 'M100 140h0.1M100 190h0.1M100 240h0.1', 'M130 140h170M130 190h140M130 240h160', 'M86 126l14 14 24-24'],
  notebook: ['M110 60h190v280H110z', 'M140 60v280', 'M92 100h36M92 150h36M92 200h36M92 250h36M92 300h36', 'M165 120h110M165 165h110M165 210h80', 'M165 260h60', 'M240 250l40 40M280 250l-40 40'],
  phone: ['M145 45h110a16 16 0 0 1 16 16v278a16 16 0 0 1-16 16H145a16 16 0 0 1-16-16V61a16 16 0 0 1 16-16z', 'M129 90h142M129 305h142', 'M190 328h20', 'M155 130h90M155 170h70M155 210h90M155 250h50'],
  calendar: ['M60 90h280v240H60z', 'M60 140h280', 'M120 60v50M280 60v50', 'M100 185h40M180 185h40M260 185h40M100 235h40M180 235h40M100 285h40M180 285h40', 'M255 245l18 18 34-34'],
  bell: ['M200 75a85 85 0 0 1 85 85v80l30 40H85l30-40v-80a85 85 0 0 1 85-85z', 'M172 300a28 28 0 0 0 56 0', 'M200 50v25', 'M320 110a120 120 0 0 1 20 60M80 110a120 120 0 0 0-20 60'],
  chat: ['M60 80h280v180H175l-65 55v-55H60z', 'M100 130h200M100 170h160M100 210h110'],
  rupee: ['M200 50a150 150 0 1 1 0 300a150 150 0 1 1 0-300z', 'M150 130h100M150 170h100', 'M165 130c75 0 75 80 0 80l75 85'],
  shield: ['M200 50l120 45v90c0 80-55 135-120 160-65-25-120-80-120-160V95z', 'M150 195l35 35 70-70'],
  hero: [],
};
const X_HERO = '<svg viewBox="0 0 120 200"><defs><filter id="xg" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="7" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs><g filter="url(#xg)" fill="#ff5a1f"><path d="M60 10c22 0 34 16 34 36 0 14-6 24-14 30h-40c-8-6-14-16-14-30 0-20 12-36 34-36z"/><path d="M30 80h60l10 70H20z"/><path d="M34 150h20v44H34zM66 150h20v44H66z"/></g><circle cx="60" cy="46" r="15" fill="#140806"/></svg>';

Object.assign(builders, {
  // Captions for the other styles: one chunk of words, keywords in the style's accent.
  xcap(o, ctx) {
    const box = el('div', `xcap xcap-${o.style}`, ctx.root);
    box.style.top = `${o.y}px`;
    for (const [text, at, key] of o.words) {
      const span = el('span', key ? 'x-key' : '', box, o.upper ? text.toUpperCase() : text);
      ctx.anims.push({node: span, at: at - .04, dur: .16, ease: BACK, frames: [{opacity: 0, transform: 'translateY(14px) scale(.8)'}, {opacity: 1, transform: 'none'}]});
    }
    return box;
  },
  // A real screenshot on a card in the style's skin: {style, src, x, y, w, h, top, rot, title, marks[{x,y,w,h,at}]}
  xcard(o, ctx) {
    const card = el('div', `xcard xcard-${o.style}`, ctx.root);
    Object.assign(card.style, {left: `${o.x ?? 70}px`, top: `${o.y}px`, width: `${o.w ?? 940}px`, height: `${o.h}px`, rotate: `${o.rot ?? 0}deg`});
    if (o.title) el('div', 'xcard-title', card, o.title);
    const win = el('div', 'xcard-win', card);
    const img = el('img', '', win);
    img.src = o.src;
    const marks = (o.marks ?? []).map(m => {
      const box = el('div', 'xcard-mark', win);
      ctx.anims.push({node: box, at: m.at, dur: .3, ease: BACK, frames: [{opacity: 0, transform: 'scale(1.2)'}, {opacity: 1, transform: 'none'}]});
      return {box, m};
    });
    ctx.anims.push(o.enter === false ? {node: card, at: -1, dur: .01, frames: [{opacity: 1}, {opacity: 1}]} : pop(card, o.in, .34));
    ctx.ticks.push(t => {
      const k = win.clientWidth / (img.naturalWidth || 1080);
      img.style.transform = `translateY(${-(o.top ?? 0) * k}px)`;
      for (const {box, m} of marks) Object.assign(box.style, {left: `${m.x * k}px`, top: `${(m.y - (o.top ?? 0)) * k}px`, width: `${m.w * k}px`, height: `${m.h * k}px`});
      card.style.translate = `0 ${Math.sin((t + (o.t0 ?? 0)) * .9) * 5}px`;
    });
    return card;
  },
  // Free HTML block for brand end cards and logos: {html, x, y, w, at, cls}. Fades and lifts in at `at`.
  xhtml(o, ctx) {
    const box = el('div', `xhtml ${o.cls ?? ''}`, ctx.root);
    Object.assign(box.style, {left: `${o.x ?? 70}px`, top: `${o.y}px`, width: `${o.w ?? 940}px`});
    box.innerHTML = o.html;
    ctx.anims.push({node: box, at: o.at ?? o.in, dur: .5, ease: EASE, frames: [{opacity: 0, transform: 'translateY(30px)'}, {opacity: 1, transform: 'none'}]});
    return box;
  },
  // Labels: {style, kind: tag|sign|stamp|callout|bubble|headline|source|folder, x, y, w, text, sub, at, to:[x,y] (leader line end), tone}
  xlabel(o, ctx) {
    const box = el('div', `xlabel xl-${o.kind} xlabel-${o.style}${o.tone ? ' ' + o.tone : ''}`, ctx.root);
    Object.assign(box.style, {left: `${o.x}px`, top: `${o.y}px`});
    if (o.w) box.style.width = `${o.w}px`;
    if (o.center) Object.assign(box.style, {left: '70px', right: '70px', textAlign: 'center', marginInline: 'auto', width: 'fit-content'});
    if (o.icon) el('b', 'xlabel-icon', box).innerHTML = X_ICONS[o.icon] ?? '';
    const tx = el('div', 'xlabel-text', box);
    for (const [i, line] of String(o.text).split('|').entries()) el('span', i ? 'l2' : 'l1', tx, line);
    if (o.sub) el('small', '', tx, o.sub);
    ctx.anims.push(o.kind === 'stamp' ? {node: box, at: o.at, dur: .3, ease: BACK, frames: [{opacity: 0, transform: 'scale(1.8) rotate(-8deg)'}, {opacity: 1, transform: 'scale(1) rotate(-4deg)'}]} : pop(box, o.at));
    if (o.to) {
      const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
      svg.setAttribute('class', 'xlead');
      svg.setAttribute('viewBox', '0 0 1080 1920');
      const ln = document.createElementNS('http://www.w3.org/2000/svg', 'path');
      svg.appendChild(ln); ctx.root.appendChild(svg);
      const dot = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
      dot.setAttribute('r', 9); svg.appendChild(dot);
      ctx.ticks.push(t => {
        const r = box.getBoundingClientRect(), p = smooth((t - o.at) / .35);
        const x0 = o.x + r.width / 2, y0 = o.y + (o.to[1] > o.y ? r.height : 0);
        ln.setAttribute('d', `M${x0} ${y0}L${x0 + (o.to[0] - x0) * p} ${y0 + (o.to[1] - y0) * p}`);
        dot.setAttribute('cx', o.to[0]); dot.setAttribute('cy', o.to[1]); dot.style.opacity = p > .95 ? 1 : 0;
      });
    }
    if (o.strikeAt !== undefined) {
      const line = el('i', 'x-strike', box);
      ctx.anims.push({node: line, at: o.strikeAt, dur: .22, ease: EASE, frames: [{transform: 'scaleX(0)'}, {transform: 'scaleX(1)'}]});
    }
    return box;
  },
  // Flat icon card (style 01): {x, y, w, icon, label, at, tone}
  icard(o, ctx) {
    const card = el('div', `icard${o.tone ? ' ' + o.tone : ''}`, ctx.root);
    Object.assign(card.style, {left: `${o.x}px`, top: `${o.y}px`, width: `${o.w ?? 220}px`});
    el('b', 'icard-icon', card).innerHTML = X_ICONS[o.icon] ?? '';
    if (o.label) el('span', '', card, o.label);
    ctx.anims.push(pop(card, o.at, .3));
    ctx.ticks.push(t => { card.style.translate = `0 ${Math.sin(t * 1.3 + o.x * .01) * 6}px`; });
    if (o.xAt !== undefined) {
      const x = el('i', 'icard-x', card); x.innerHTML = X_ICONS.x;
      ctx.anims.push(pop(x, o.xAt));
    }
    return card;
  },
  // Thin connector lines drawn on (style 01): {lines: [[x1, y1, x2, y2, at]], color}
  xconnect(o, ctx) {
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('class', 'xconnect'); svg.setAttribute('viewBox', '0 0 1080 1920');
    ctx.root.appendChild(svg);
    const ls = o.lines.map(([x1, y1, x2, y2, at]) => {
      const p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
      p.setAttribute('d', `M${x1} ${y1}L${x2} ${y2}`); svg.appendChild(p);
      return {p, at, len: Math.hypot(x2 - x1, y2 - y1)};
    });
    ctx.ticks.push(t => ls.forEach(({p, at, len}) => { p.style.strokeDasharray = len; p.style.strokeDashoffset = len * (1 - smooth((t - at) / .4)); }));
    return svg;
  },
  // Mascot pose (style 01): {src, x, y, w, at, flip}
  mascot(o, ctx) {
    const wrap = el('div', 'mascot', ctx.root);
    Object.assign(wrap.style, {left: `${o.x ?? 290}px`, top: `${o.y ?? 1180}px`, width: `${o.w ?? 500}px`});
    const img = el('img', '', wrap); img.src = o.src;
    if (o.h) { Object.assign(img.style, {height: `${o.h}px`, width: 'auto', display: 'inline-block'}); wrap.style.textAlign = 'center'; }
    if (o.flip) img.style.transform = 'scaleX(-1)';
    ctx.anims.push({node: wrap, at: o.at ?? o.in, dur: .28, ease: BACK, frames: [{opacity: 0, transform: 'translateY(40px) scale(.9)'}, {opacity: 1, transform: 'none'}]});
    ctx.ticks.push(t => { wrap.style.translate = `0 ${Math.abs(Math.sin(t * 2.6)) * -10}px`; });
    return wrap;
  },
  // Line art drawn on (style 05): {art: key of X_ART | 'hero', x, y, w, at, dur, glow: [indexes of paths in orange]}
  xline(o, ctx) {
    const wrap = el('div', `xline${o.art === 'hero' ? ' hero' : ''}`, ctx.root);
    Object.assign(wrap.style, {left: `${o.x}px`, top: `${o.y}px`, width: `${o.w}px`, height: `${o.art === 'hero' ? o.w * 5 / 3 : o.w}px`});
    if (o.art === 'hero') {
      wrap.innerHTML = X_HERO;
      ctx.anims.push({node: wrap, at: o.at, dur: .5, ease: EASE, frames: [{opacity: 0, transform: 'translateX(-40px)'}, {opacity: 1, transform: 'none'}]});
      ctx.ticks.push(t => { wrap.style.translate = `${(o.walk ?? 0) * clamp((t - o.at) / 3)}px ${Math.sin(t * 3) * 3}px`; });
      return wrap;
    }
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('viewBox', '0 0 400 400'); wrap.appendChild(svg);
    const paths = X_ART[o.art].map((d, i) => {
      const p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
      p.setAttribute('d', d); if ((o.glow ?? []).includes(i)) p.setAttribute('class', 'glow');
      p.setAttribute('pathLength', '1'); svg.appendChild(p); return p;
    });
    const dur = o.dur ?? 1.2;
    ctx.ticks.push(t => paths.forEach((p, i) => {
      const q = smooth((t - o.at - i * dur / paths.length * .6) / (dur * .55));
      p.style.strokeDasharray = 1; p.style.strokeDashoffset = 1 - q;
    }));
    ctx.ticks.push(t => { wrap.style.translate = `0 ${Math.sin(t * .8) * 4}px`; });
    return wrap;
  },
});
