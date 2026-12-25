// Challenge style overlays. Loaded after motion.js; adds its builders to the same timeline-driven stage.
// Every overlay has in/out (seconds inside the beat). x/y is the centre on the 1080x1920 canvas. Full list with examples: ../README.md
{
  const KIT = 'assets/kit/';
  const NEON = ['#35ff5c', '#ffe83a', '#ffb21f', '#ff8a1c', '#ff3326', '#28e8e0', '#b45cff'];
  const src = s => s.includes('/') ? s : `${KIT}${s.replace(/\.png$/, '')}.png`;
  // Nothing fades: things arrive in two or three blurred frames, overshoot, then sit.
  const slam = (node, at, from = 'scale(1.9)') => ({node, at, dur: .13, ease: EASE, frames: [{opacity: 0, transform: from, filter: 'blur(14px)'}, {opacity: 1, transform: 'scale(.94)', filter: 'blur(0)', offset: .7}, {opacity: 1, transform: 'none', filter: 'blur(0)'}]});
  const leave = (node, o, to = 'scale(.4)') => ({node, at: o.out - .08, dur: .08, ease: 'ease-in', frames: [{opacity: 1, transform: 'none', filter: 'blur(0)'}, {opacity: 0, transform: to, filter: 'blur(12px)'}]});
  // Outer node holds the position (and visibility); `body` holds enter motion, `inner` holds exit and idle motion.
  const place = (o, ctx, cls, x = 540, y = 900) => {
    const host = el('div', 'ch ch-at', ctx.root), out = el('div', '', host), body = el('div', cls, out);
    Object.assign(host.style, {left: `${o.x ?? x}px`, top: `${o.y ?? y}px`, zIndex: o.z ?? 5});
    if (o.rot) host.style.rotate = `${o.rot}deg`;
    if (o.exit !== false) ctx.anims.push(leave(out, o));
    return {host, out, body};
  };
  const stepAt = (steps, t) => { let k = -1; steps.forEach(([at], i) => { if (t >= at - 1e-6) k = i; }); return k; };
  const letters = (text, body, ctx, at) => [...text].forEach((ch, i) => ctx.anims.push(slam(el('span', '', body, ch), at + i * .045, 'translateY(40px) scale(1.6)')));

  Object.assign(builders, {
    // Keywords, one or a few at a time: words [[text, at, "white|yellow|green|red|cyan"]]
    chCap(o, ctx) {
      const row = el('div', 'ch ch-row', ctx.root);
      row.style.top = `${o.y ?? 1180}px`; if (o.size) row.style.fontSize = `${o.size}px`;
      for (const [text, at, tone] of o.words) ctx.anims.push(slam(el('span', `ch-ink ch-${tone ?? 'white'}`, row, text), at, 'translateY(24px) scale(.5)'));
      return row;
    },
    // Countdown pill: steps [[at, secondsShown]], so jumps such as 10, 09, 07, 03 are deliberate
    chTimer(o, ctx) {
      const {host, body} = place(o, ctx, 'ch-timer', 540, 330);
      ctx.anims.push(slam(body, o.in, 'translateY(-160px)'));
      ctx.ticks.push(t => {
        const k = Math.max(0, stepAt(o.steps, t)), [at, v] = o.steps[k];
        body.textContent = `00:${String(v).padStart(2, '0')}`;
        host.style.scale = 1 + (v <= 3 ? .16 : .07) * Math.max(0, 1 - (t - at) / .14);
      });
      return host;
    },
    // Big centre count: steps [[at, "3"], ...]
    chCount(o, ctx) {
      const {host, body} = place(o, ctx, `ch-count ch-ink ch-${o.tone ?? 'red'}`);
      ctx.ticks.push(t => {
        const k = stepAt(o.steps, t); body.textContent = k < 0 ? '' : o.steps[k][1];
        const p = k < 0 ? 1 : clamp((t - o.steps[k][0]) / .12); host.style.scale = 1.7 - .7 * (1 - (1 - p) ** 3);
      });
      return host;
    },
    // Small glowing red || : put x/y on the person's forehead
    chPause(o, ctx) { const {host, body} = place(o, ctx, 'ch-pause', 540, 520); el('i', '', body); el('i', '', body); ctx.anims.push(slam(body, o.in)); return host; },
    chShock(o, ctx) { const {host, body} = place(o, ctx, `ch-count ch-ink ch-${o.tone ?? 'red'}`, 800, 480); body.textContent = o.text ?? '!!'; body.style.fontSize = `${o.size ?? 280}px`; ctx.anims.push(slam(body, o.in)); ctx.ticks.push(t => { host.style.translate = `${Math.sin(t * 61) * 7}px ${Math.cos(t * 53) * 5}px`; }); return host; },
    // Any PNG: src is a kit name ("shocked", "arrow_curved_yellow") or a project path ("assets/phone.png"). from: left|right|up|down|pop
    chSticker(o, ctx) {
      const {host, body} = place(o, ctx, 'ch-sticker'); body.style.width = `${o.w ?? 340}px`;
      const img = el('img', '', body); img.src = src(o.src); if (o.flip) img.style.scale = '-1 1';
      ctx.anims.push(slam(body, o.in, {left: 'translateX(-500px)', right: 'translateX(500px)', up: 'translateY(-500px)', down: 'translateY(500px)'}[o.from] ?? 'scale(.3) rotate(-14deg)'));
      if (o.idle !== false) ctx.ticks.push(t => { host.style.translate = `0 ${Math.sin((t - o.in) * 7) * 6}px`; });
      return host;
    },
    // Price: text, or from/to counting up; tone green (gain) or red (shock); strikeAt crosses it out
    chPrice(o, ctx) {
      const at = o.at ?? o.in, {host, body} = place(o, ctx, `ch-price ch-ink ch-${o.tone ?? 'green'}`);
      if (o.size) body.style.fontSize = `${o.size}px`;
      const num = el('span', '', body, o.text ?? ''); ctx.anims.push(slam(body, at));
      if (o.to !== undefined) ctx.ticks.push(t => { const p = clamp((t - at) / (o.dur ?? .5)); num.textContent = `₹${Math.round((o.from ?? 0) + (o.to - (o.from ?? 0)) * (1 - (1 - p) ** 3)).toLocaleString('en-IN')}`; });
      if (o.strikeAt !== undefined) ctx.anims.push({node: el('em', '', body), at: o.strikeAt, dur: .1, ease: EASE, frames: [{opacity: 0, transform: 'rotate(-7deg) scaleX(0)'}, {opacity: 1, transform: 'rotate(-7deg) scaleX(1)'}]});
      return host;
    },
    chLevel(o, ctx) { const {host, body} = place(o, ctx, 'ch-level', 540, 420); body.style.setProperty('--c', o.color ?? NEON[(o.n - 1) % 7]); letters(o.text ?? `LEVEL ${o.n}`, body, ctx, o.in); return host; },
    chTool(o, ctx) { const {host, body} = place(o, ctx, 'ch-tool', 540, 1250); body.style.setProperty('--c', o.color ?? '#4df0ff'); letters(o.text, body, ctx, o.in); return host; },
    // Progress row: items [{src or text, state: "locked|active|failed|done", changes: [[at, state]]}]
    chHud(o, ctx) {
      const row = el('div', 'ch ch-hud', ctx.root); row.style.top = `${o.y ?? 230}px`;
      const tiles = o.items.map((item, i) => { const n = el('div', 'ch-tile', row); if (item.src) el('img', '', n).src = src(item.src); else el('span', '', n, item.text ?? String(i + 1)); if (o.enter !== false) ctx.anims.push(slam(n, o.in + i * .07, 'translateY(-90px)')); return n; });
      ctx.ticks.push(t => o.items.forEach((item, i) => {
        const ch = item.changes ?? [], k = stepAt(ch, t), state = k < 0 ? item.state ?? 'locked' : ch[k][1];
        tiles[i].className = `ch-tile ${state}`;
        tiles[i].style.scale = state === 'active' ? 1.06 + .05 * Math.sin(t * 9) : k >= 0 ? 1 + .25 * Math.max(0, 1 - (t - ch[k][0]) / .15) : 1;
      }));
      return row;
    },
    // Strength meter: to 0 (weak) .. 1 (strong)
    chGauge(o, ctx) {
      const at = o.at ?? o.in, d = o.dur ?? .6, {host, body} = place(o, ctx, 'ch-gauge', 540, 1180);
      for (let i = 0; i < 12; i++) Object.assign(el('i', '', body).style, {height: `${40 + i * 8}px`, background: `hsl(${i * 11} 95% 50%)`});
      const mark = el('b', '', body), label = el('u', `ch-ink ch-${o.to > .6 ? 'green' : o.to < .3 ? 'red' : 'yellow'}`, body, o.label ?? (o.to > .6 ? 'strong' : o.to < .3 ? 'weak' : 'medium'));
      ctx.anims.push(slam(body, o.in, 'translateY(120px)'), {node: label, at: at + d, dur: .1, ease: EASE, frames: [{opacity: 0}, {opacity: 1}]});
      ctx.ticks.push(t => { const p = clamp((t - at) / d), v = o.to * (1 - (1 - p) ** 3) + .12 * Math.sin(p * 14) * (1 - p), x = `${clamp(v, .02, .98) * 100}%`; mark.style.left = x; label.style.left = `${clamp(o.to, .12, .88) * 100}%`; });
      return host;
    },
    // Subscribe/Follow pill with a cursor click, or COMMENT with arrows (kind: "comment")
    chCta(o, ctx) {
      const {host, body} = place(o, ctx, 'ch-cta', 540, 1240);
      if (o.kind === 'comment') { const im = el('img', '', body); im.src = `${KIT}comment.png`; im.style.width = `${o.w ?? 720}px`; ctx.anims.push(slam(body, o.in)); ctx.ticks.push(t => { host.style.translate = `0 ${Math.abs(Math.sin(t * 6)) * 12}px`; }); return host; }
      const word = o.text ?? 'FOLLOW', done = o.doneText ?? (word === 'SUBSCRIBE' ? 'SUBSCRIBED' : 'FOLLOWING'), pill = el('div', 'ch-pill', body, word);
      ctx.anims.push(slam(body, o.in, 'translateY(260px)'));
      if (o.clickAt !== undefined) {
        const cur = el('img', 'ch-cursor', body); cur.src = `${KIT}cursor.png`;
        ctx.anims.push({node: cur, at: o.clickAt - .45, dur: .4, ease: EASE, frames: [{opacity: 0, transform: 'translate(260px,320px)'}, {opacity: 1, transform: 'none'}]});
        ctx.ticks.push(t => { const on = t >= o.clickAt; pill.textContent = on ? done : word; pill.classList.toggle('done', on); host.style.scale = 1 - .1 * Math.max(0, 1 - Math.abs(t - o.clickAt) / .08); });
      }
      return host;
    },
    // Laser eyes on a face or cartoon: eyes [[x, y], [x, y]]
    chEyes(o, ctx) { const box = el('div', 'ch-full', ctx.root); for (const [x, y] of o.eyes) { const e = el('div', 'ch-eye', box); Object.assign(e.style, {left: `${x}px`, top: `${y}px`}); ctx.ticks.push(t => { const p = clamp((t - o.in) / .18); e.style.scale = (o.size ?? 1) * p * (1 + .12 * Math.sin(t * 40)); }); } return box; },
    chCrack(o, ctx) { const {host, body} = place({exit: false, ...o}, ctx, 'ch-sticker'); body.style.width = `${o.w ?? 900}px`; el('img', '', body).src = `${KIT}glass_crack.png`; ctx.anims.push({node: body, at: o.in, dur: .07, ease: 'steps(2)', frames: [{opacity: 0, transform: 'scale(.3)'}, {opacity: 1, transform: 'none'}]}); return host; },
    chHearts(o, ctx) {
      const box = el('div', 'ch-full ch-hearts', ctx.root), x = o.x ?? 540, y = o.y ?? 900;
      for (let i = 0; i < 9; i++) { const im = el('img', '', box); im.src = `${KIT}heart.png`; const d = i * .09, sx = Math.sin(i * 2.4) * 230; ctx.ticks.push(t => { const p = clamp((t - o.in - d) / 1.2); im.style.transform = `translate(${x + sx + Math.sin(p * 9 + i) * 22 - 65}px,${y - p * 520}px) scale(${.5 + (i % 3) * .25})`; im.style.opacity = p <= 0 ? 0 : Math.min(1, (1 - p) * 3); }); }
      return box;
    }
  });
}
