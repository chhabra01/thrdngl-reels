// 09 Split-Flap 3D: re-wraps key text into per-character flap tiles. Each tile flips in at its own --d,
// a flap ticks --n times (CSS) while seek() cycles the glyph, then it lands on the real character.
(function () {
  const P = 0.055;                       // seconds per flap tick (matches CSS .055s)
  const DIG = '0123456789', ABC = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
  const mk = (tag, cls, html) => { const n = document.createElement(tag); if (cls) n.className = cls; if (html != null) n.innerHTML = html; return n; };
  const tiles = [];
  let root = null, lastLayout = '', SMOOTH = true;

  // collect [char, accent] from an element (text inside <em> = accent)
  function chars(el) {
    const out = [];
    (function walk(n, acc) {
      n.childNodes.forEach((c) => {
        if (c.nodeType === 3) for (const ch of c.textContent) out.push([ch, acc]);
        else if (c.nodeType === 1) walk(c, acc || c.tagName === 'EM');
      });
    })(el, false);
    return out;
  }

  // o: {d, W (available px), T (max tile px), stag, n0, nr, accent}
  function tileify(el, o) {
    if (!el) return null;
    const cs = chars(el);
    while (cs.length && cs[cs.length - 1][0] === ' ') cs.pop();
    const words = [[]];
    cs.forEach((c) => { if (c[0] === ' ') { if (words[words.length - 1].length) words.push([]); } else words[words.length - 1].push(c); });
    const longest = Math.max(1, ...words.map((w) => w.length));
    const n = words.reduce((a, w) => a + w.length, 0);
    const tw = Math.floor(Math.min(o.T, o.W / (longest * 1.075)));
    el.innerHTML = '';
    el.classList.add('tiled');
    el.style.setProperty('--tw', tw + 'px');
    const stag = o.stag != null ? o.stag : Math.min(0.06, 0.55 / Math.max(1, n));
    let i = 0;
    words.forEach((w) => {
      const wn = el.appendChild(mk('span', 'w'));
      w.forEach(([ch, acc]) => {
        const t = wn.appendChild(mk('span', 't' + (acc || o.accent ? ' a' : '')));
        const d = o.d + i * stag;
        const pool = SMOOTH ? '' : /\d/.test(ch) ? DIG : /[a-z]/i.test(ch) ? ABC : '';
        const nt = pool ? (o.n0 || 3) + ((i * 7 + 3) % (o.nr || 4)) : 1;
        t.style.setProperty('--d', d.toFixed(3) + 's');
        t.style.setProperty('--n', nt);
        tiles.push({ node: t, f: ch.toUpperCase(), d, end: d + nt * P, pool, seed: i * 5 + ch.charCodeAt(0), cur: null });
        i++;
      });
    });
    return el;
  }

  const D = (it, fb) => (it && it.d != null ? it.d : fb);

  window.THEME = {
    scene(n, sc, k, data) {
      SMOOTH = !(data && data.fx && data.fx.style === 'punchy');
      const inner = n.querySelector('.inner');
      const q = (s) => inner.querySelector(s), qa = (s) => [...inner.querySelectorAll(s)];
      n.appendChild(mk('div', 'scan'));
      const L = sc.layout;
      if (L === 'hook') {
        qa('.line').forEach((el, i) => tileify(el, { d: D(sc.lines[i], sc.s), W: 880, T: 100, accent: (sc.lines[i] || {}).accent }));
        const p = tileify(q('.punch'), { d: D(sc.punch, sc.s), W: 880, T: 118, n0: 4, nr: 4 });
        if (p) p.classList.add('amb');
      }
      if (L === 'story') {
        qa('.line').forEach((el, i) => tileify(el, { d: D(sc.lines[i], sc.s), W: 880, T: 110, accent: !!el.querySelector('em') }));
      }
      if (L === 'list') {
        qa('.row').forEach((row, i) => tileify(row.querySelector('.value'), { d: D(sc.rows[i], sc.s) + 0.08, W: 470, T: 46, stag: 0.035, n0: 2, nr: 3, accent: (sc.rows[i] || {}).accent }));
        const t = q('.total .value');
        if (t) tileify(t, { d: D(sc.total, sc.s) + 0.05, W: 560, T: 66, stag: 0.045, n0: 3, nr: 4, accent: true });
        const st = tileify(q('.stamp'), { d: D(sc.stamp, sc.s), W: 600, T: 92, stag: 0.05 });
        if (st) st.classList.add('amb');
      }
      if (L === 'stat') {
        const v = q('.value');
        if (v && sc.value) {
          const nv = mk('div', 'value');
          nv.innerHTML = String(sc.value.text || '').replace(/\*([^*]+)\*/g, '<em>$1</em>');
          v.classList.add('src0');
          v.parentNode.insertBefore(nv, v.nextSibling);
          tileify(nv, { d: D(sc.value, sc.s), W: 880, T: 176, stag: 0.07, n0: 8, nr: 6, accent: true });
        }
      }
      if (L === 'versus') {
        ['left', 'right'].forEach((side) => {
          const c = inner.querySelector('.vcard.' + side);
          if (c) tileify(c.querySelector('.vvalue'), { d: D(sc[side], sc.s) + 0.15, W: 350, T: 110, stag: 0.06, n0: 4, nr: 4, accent: !!(sc[side] || {}).accent });
        });
      }
      if (L === 'steps') {
        qa('.step').forEach((st, i) => {
          const nm = tileify(st.querySelector('.num'), { d: D(sc.steps[i], sc.s), W: 130, T: 100, stag: 0, n0: 3, nr: 3 });
          if (nm) nm.classList.add('amb');
        });
      }
      if (L === 'cta') {
        tileify(q('.dm'), { d: D(sc.dm, sc.s), W: 880, T: 150, stag: 0.08, n0: 3, nr: 3 });
        tileify(q('.word'), { d: D(sc.word, sc.s), W: 880, T: 150, stag: 0.07, n0: 4, nr: 4, accent: true });
      }
    },
    frame(r, data, bg, chrome) {
      root = r;
      chrome.appendChild(mk('div', 'live', '<i>●</i> LIVE'));
    },
    seek(t, data) {
      for (const tl of tiles) {
        let ch;
        if (t < tl.d) ch = '';
        else if (t >= tl.end || !tl.pool) ch = tl.f;
        else { const j = Math.floor((t - tl.d) / P); ch = tl.pool[(tl.seed + j * 7) % tl.pool.length]; }
        if (ch !== tl.cur) { tl.node.textContent = ch; tl.cur = ch; }
      }
      const sc = data.scenes;
      let k = 0;
      for (let i = 0; i < sc.length; i++) if (t >= sc[i].s) k = i;
      const L = sc[k].layout;
      if (root && L !== lastLayout) { root.dataset.layout = L; lastLayout = L; }
    },
  };
})();
