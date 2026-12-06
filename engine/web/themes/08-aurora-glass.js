// 08 Aurora Glass: global drifting orbs whose colours cross-fade per scene, glass wrappers, filling bars and rings.
(function () {
  const PAL = [
    [[255, 122, 89], [124, 92, 255], [46, 197, 255]],   // orange / violet / cyan
    [[255, 77, 109], [124, 92, 255], [255, 154, 122]],  // pink / violet / peach
    [[46, 197, 255], [255, 122, 89], [124, 92, 255]],   // cyan / orange / violet
    [[200, 107, 250], [255, 122, 89], [46, 197, 255]],  // lilac / orange / cyan
    [[255, 122, 89], [46, 197, 255], [200, 107, 250]],
    [[124, 92, 255], [255, 77, 109], [46, 197, 255]],
  ];
  const mk = (tag, cls, html) => { const n = document.createElement(tag); if (cls) n.className = cls; if (html != null) n.innerHTML = html; return n; };
  let orbs = [], root = null, lastLayout = '';

  // move the given nodes into .gwrap > .glass(.float) placed where the first node was
  function glassify(nodes, float) {
    nodes = nodes.filter(Boolean);
    if (!nodes.length) return null;
    const wrap = mk('div', 'gwrap'), g = mk('div', 'glass' + (float ? ' float' : ''));
    wrap.appendChild(g);
    nodes[0].parentNode.insertBefore(wrap, nodes[0]);
    nodes.forEach((n) => g.appendChild(n));
    return g;
  }
  const num = (s) => { const v = parseFloat(String(s || '').replace(/<[^>]*>/g, '').replace(/[^0-9.]/g, '')); return isFinite(v) ? v : NaN; };

  window.THEME = {
    scene(n, sc, k) {
      const inner = n.querySelector('.inner');
      const q = (s) => inner.querySelector(s);
      if (sc.layout === 'hook') glassify([q('.kicker'), q('.lines'), q('.punch')], true);
      if (sc.layout === 'story') glassify([q('.kicker'), q('.lines')], true);
      if (sc.layout === 'cta') {
        const g = glassify([q('.kicker'), q('.dm'), q('.word'), q('.offer')], true);
        if (g) {
          const h = mk('div', 'dmhead', '<b>TA</b><span>thrdngl.explains</span>');
          g.insertBefore(h, g.firstChild);
          const last = sc.offer || sc.word || sc.dm;
          const b = mk('div', 'sendbtn el', 'Send message');
          b.style.setProperty('--d', ((last && last.d != null ? last.d : sc.s) + 0.3).toFixed(3) + 's');
          g.appendChild(b);
        }
      }
      if (sc.layout === 'list') {
        const card = q('.card');
        if (card) { const w = mk('div', 'gwrap'); card.parentNode.insertBefore(w, card); w.appendChild(card); }
        const rows = [...inner.querySelectorAll('.row')];
        const vals = (sc.rows || []).map((r) => num(r.value));
        const max = Math.max(0, ...vals.filter((v) => !isNaN(v)));
        if (max > 0) rows.forEach((row, i) => {
          const v = vals[i]; if (isNaN(v)) return;
          const b = mk('div', 'bar', '<i></i>');
          b.firstChild.style.setProperty('--w', Math.max(3, (v / max) * 100).toFixed(1) + '%');
          row.appendChild(b);
        });
      }
      if (sc.layout === 'stat') {
        const v = q('.value');
        if (v) {
          const ring = mk('div', 'ring');
          let frac = 0.75;
          const c = sc.value && sc.value.count;
          if (c && /%/.test(c.suffix || '') && c.to <= 100) frac = Math.max(.05, c.to / 100);
          ring.style.setProperty('--d', (sc.value.d != null ? sc.value.d : sc.s).toFixed(3) + 's');
          ring.style.setProperty('--off', (302 * (1 - frac)).toFixed(1));
          const id = 'agGrad' + k;
          ring.innerHTML = '<svg viewBox="0 0 120 120" aria-hidden="true"><defs><linearGradient id="' + id + '" x1="0" y1="0" x2="1" y2="1">' +
            '<stop offset="0" stop-color="#FFB49C"/><stop offset=".5" stop-color="#E9A2FF"/><stop offset="1" stop-color="#8FB6FF"/></linearGradient></defs>' +
            '<circle class="trk" cx="60" cy="60" r="48"/><circle class="arc" cx="60" cy="60" r="48" stroke="url(#' + id + ')"/></svg>';
          v.parentNode.insertBefore(ring, v);
          ring.appendChild(v);
        }
      }
    },
    frame(r, data, bg) {
      root = r;
      orbs = ['o1', 'o2', 'o3'].map((c) => bg.appendChild(mk('div', 'orb ' + c)));
      bg.appendChild(mk('div', 'grain'));
      // fix the cta handle text to the real handle
      const h = (data.handle || '@thrdngl.explains').replace(/^@/, '');
      r.querySelectorAll('.dmhead span').forEach((s) => (s.textContent = h));
    },
    seek(t, data) {
      const sc = data.scenes;
      let k = 0;
      for (let i = 0; i < sc.length; i++) if (t >= sc[i].s) k = i;
      const p = Math.max(0, Math.min(1, (t - sc[k].s) / 0.9));
      const e = p * p * (3 - 2 * p);
      const A = PAL[(k + PAL.length - 1) % PAL.length], B = PAL[k % PAL.length];
      orbs.forEach((o, j) => {
        const c = (k === 0 ? B[j] : A[j].map((a, m) => Math.round(a + (B[j][m] - a) * e)));
        o.style.setProperty('--c', c.join(','));
      });
      const L = sc[k].layout;
      if (root && L !== lastLayout) { root.dataset.layout = L; lastLayout = L; }
    },
  };
})();
