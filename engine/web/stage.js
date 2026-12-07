// Stage for HTML Reels. Python (web.py) calls boot(data), then seek(t) per frame.
// data: {theme, handle, total, scenes:[{layout, s, e, idx, n, source, ...items with d (abs seconds)}], subs:[{text,d,e}], story?}
(function () {
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const rich = (s) => esc(s).replace(/\*([^*]+)\*/g, '<em>$1</em>');
  let D = null, scenesEl = [], subsEl = [], counters = [];

  function E(tag, cls, html, d) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (html != null) n.innerHTML = html;
    if (d != null) { n.classList.add('el'); n.style.setProperty('--d', d.toFixed(3) + 's'); }
    return n;
  }
  function add(p, c) { if (c) p.appendChild(c); return c; }
  function item(parent, cls, it, tag) {
    if (!it) return null;
    if (typeof it === 'string') it = { text: it };
    const n = E(tag || 'div', cls, rich(it.text), it.d);
    if (it.accent) n.classList.add('accent');
    if (it.color) n.dataset.color = it.color;
    return add(parent, n);
  }
  function list(parent, wrapCls, cls, arr) {
    if (!arr || !arr.length) return null;
    const w = add(parent, E('div', wrapCls));
    arr.forEach((it, i) => { const n = item(w, cls, it); if (n) n.style.setProperty('--i', i); });
    return w;
  }
  function inr(v) {
    const neg = v < 0; v = Math.round(Math.abs(v));
    let s = String(v);
    if (s.length > 3) { const last = s.slice(-3); let rest = s.slice(0, -3); rest = rest.replace(/\B(?=(\d{2})+(?!\d))/g, ','); s = rest + ',' + last; }
    return (neg ? '−' : '') + s;
  }

  const L = {
    hook(sc, n) {
      item(n, 'kicker', sc.kicker);
      list(n, 'lines', 'line', sc.lines);
      item(n, 'punch', sc.punch);
    },
    list(sc, n) {
      item(n, 'title', sc.title);
      const card = add(n, E('div', 'card'));
      const rows = add(card, E('div', 'rows'));
      (sc.rows || []).forEach((r, i) => {
        const row = add(rows, E('div', 'row', null, r.d));
        row.style.setProperty('--i', i);
        if (r.accent) row.classList.add('accent');
        row.appendChild(E('span', 'label', rich(r.label)));
        row.appendChild(E('span', 'value', rich(r.value)));
      });
      if (sc.total) {
        const t = add(card, E('div', 'total', null, sc.total.d));
        t.appendChild(E('span', 'label', rich(sc.total.label || 'TOTAL')));
        t.appendChild(E('span', 'value', rich(sc.total.value)));
      }
      item(n, 'stamp', sc.stamp);
    },
    stat(sc, n) {
      item(n, 'kicker', sc.kicker);
      const v = item(n, 'value', sc.value);
      if (v && sc.value.count) counters.push({ node: v, ...sc.value.count, d: sc.value.d });
      item(n, 'label', sc.label);
      list(n, 'pills', 'pill', sc.pills);
    },
    versus(sc, n) {
      item(n, 'title', sc.title);
      const w = add(n, E('div', 'cards'));
      ['left', 'right'].forEach((k) => {
        const c = sc[k]; if (!c) return;
        const card = add(w, E('div', 'vcard ' + k, null, c.d));
        if (c.accent) card.classList.add('accent');
        card.appendChild(E('div', 'vtitle', rich(c.title)));
        card.appendChild(E('div', 'vvalue', rich(c.value)));
        if (c.sub) card.appendChild(E('div', 'vsub', rich(c.sub)));
      });
      add(w, E('div', 'vs', 'VS', sc.right ? sc.right.d : 0));
      item(n, 'result', sc.result);
    },
    steps(sc, n) {
      item(n, 'title', sc.title);
      const w = add(n, E('div', 'steps'));
      (sc.steps || []).forEach((s, i) => {
        const st = add(w, E('div', 'step', null, s.d));
        st.style.setProperty('--i', i);
        st.appendChild(E('div', 'num', esc(s.num || String(i + 1))));
        const b = add(st, E('div', 'body'));
        b.appendChild(E('div', 'stitle', rich(s.title)));
        if (s.sub) b.appendChild(E('div', 'ssub', rich(s.sub)));
      });
    },
    lesson(sc, n) {
      item(n, 'kicker', sc.kicker);
      list(n, 'lines', 'line', sc.lines);
      item(n, 'note', sc.note);
    },
    cta(sc, n) {
      item(n, 'kicker', sc.kicker);
      item(n, 'dm', sc.dm);
      item(n, 'word', sc.word);
      item(n, 'offer', sc.offer);
      item(n, 'follow', sc.follow);
    },
    story(sc, n) {
      item(n, 'kicker', sc.kicker);
      list(n, 'lines', 'line', sc.lines);
      item(n, 'tap', sc.cta);
    },
  };

  function build(data) {
    D = data;
    const root = document.getElementById('reel');
    root.innerHTML = '';
    root.dataset.theme = data.theme;
    root.style.setProperty('--total', data.total + 's');
    const bg = add(root, E('div', 'bg'));
    const stage = add(root, E('div', 'scenes'));
    scenesEl = data.scenes.map((sc, k) => {
      const n = add(stage, E('section', 'scene L-' + sc.layout));
      n.dataset.idx = k;
      n.style.setProperty('--s', sc.s.toFixed(3) + 's');
      n.style.setProperty('--e', sc.e.toFixed(3) + 's');
      n.style.setProperty('--sd', (sc.e - sc.s).toFixed(3) + 's');
      if (sc.color) n.dataset.color = sc.color;
      const inner = add(n, E('div', 'inner'));
      L[sc.layout](sc, inner);
      if (sc.source) add(n, E('div', 'src', esc(sc.source)));
      add(n, E('div', 'counter', String(k + 1).padStart(2, '0') + '/' + String(data.scenes.length).padStart(2, '0')));
      if (window.THEME && THEME.scene) THEME.scene(n, sc, k, data);
      return n;
    });
    const chrome = add(root, E('div', 'chrome'));
    add(chrome, E('div', 'handle', esc(data.handle || '@thrdngl.explains')));
    const subs = add(root, E('div', 'subs'));
    subsEl = (data.subs || []).map((s) => { const n = add(subs, E('div', 'sub', rich(s.text))); n._s = s; return n; });
    fxFlash = add(root, E('div', 'fx-flash'));
    fxStage = stage;
    if (window.THEME && THEME.frame) THEME.frame(root, data, bg, chrome);
  }

  // camera energy layer: beat pulse, impact punch + shake + flash + RGB split, zoom-in on every cut
  let fxFlash = null, fxStage = null;
  function camera(t) {
    const F = D.fx; if (!F || !fxStage) return;
    const En = F.energy == null ? 1 : F.energy;
    if (!En) { fxStage.style.transform = ''; fxStage.style.filter = ''; fxFlash.style.opacity = 0; return; }
    if (F.style !== 'punchy') {  // smooth: soft settle-in on cuts, gentle push on key moments, nothing else
      const eo = (k) => 1 - Math.pow(1 - k, 3);
      let zs = 0, ys = 0;
      for (const ci of [0].concat(F.cuts || [])) { const dt = t - ci; if (dt >= 0 && dt < 0.9) { const k = 1 - eo(dt / 0.9); zs += 0.04 * k * En; ys += 18 * k * En; } }
      for (const im of F.impacts || []) {
        const ti = Array.isArray(im) ? im[0] : im, st = Array.isArray(im) ? im[1] : 1;
        const dt = t - ti; if (dt >= 0 && dt < 0.8) zs += 0.018 * Math.sin(Math.PI * Math.min(1, dt / 0.8)) * st * En;
      }
      fxStage.style.transform = `translateY(${ys.toFixed(1)}px) scale(${(1 + zs).toFixed(4)})`;
      fxStage.style.filter = ''; fxFlash.style.opacity = 0;
      return;
    }
    const per = 60 / (F.bpm || 120);
    let z = Math.exp(-((t % per) / per) * 9) * 0.012 * En, x = 0, y = 0, r = 0, flash = 0, rgb = 0;
    for (const im of F.impacts || []) {
      const ti = Array.isArray(im) ? im[0] : im, st = Array.isArray(im) ? im[1] : 1;
      const dt = t - ti; if (dt < 0 || dt > 0.5) continue;
      const a = Math.pow(1 - dt / 0.5, 2) * st;
      x += Math.sin(t * 91) * 24 * a * En; y += Math.cos(t * 77) * 18 * a * En; r += Math.sin(t * 63) * 1.1 * a * En;
      z += 0.075 * a * En; flash = Math.max(flash, Math.max(0, 1 - dt / 0.12) * 0.32 * En);
      if (dt < 0.2) rgb = Math.max(rgb, (1 - dt / 0.2) * 12 * En);
    }
    for (const ci of F.cuts || []) {
      const dt = t - ci; if (dt < 0 || dt > 0.45) continue;
      const a = Math.pow(1 - dt / 0.45, 3);
      z += 0.11 * a * En; r += -1.6 * a * En;
    }
    if (x || y || r) z = Math.max(z, 0.035 * En);
    fxStage.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) scale(${(1 + z).toFixed(4)}) rotate(${r.toFixed(2)}deg)`;
    fxStage.style.filter = rgb > 0.5 ? `drop-shadow(${rgb.toFixed(1)}px 0 0 rgba(255,0,90,.55)) drop-shadow(${(-rgb).toFixed(1)}px 0 0 rgba(0,210,255,.55))` : '';
    fxFlash.style.opacity = flash.toFixed(3);
  }

  function seek(t) {
    for (const a of document.getAnimations()) { a.pause(); a.currentTime = t * 1000; }
    scenesEl.forEach((n, k) => {
      const sc = D.scenes[k];
      const on = t >= sc.s && (t < sc.e || k === D.scenes.length - 1);
      n.style.visibility = on ? 'visible' : 'hidden';
      n.classList.toggle('on', on);
      if (on) document.getElementById('reel').dataset.layout = sc.layout;
    });
    subsEl.forEach((n) => { const s = n._s; n.style.visibility = (t >= s.d && t < s.e) ? 'visible' : 'hidden'; });
    counters.forEach((c) => {
      const p = Math.max(0, Math.min(1, (t - c.d - (c.delay || 0.1)) / (c.dur || 0.8)));
      const e = 1 - Math.pow(1 - p, 3);
      const v = (c.from || 0) + ((c.to || 0) - (c.from || 0)) * e;
      c.node.innerHTML = esc((c.prefix || '') + (c.decimals ? v.toFixed(c.decimals) : inr(v)) + (c.suffix || ''));
    });
    camera(t);
    if (window.THEME && THEME.seek) THEME.seek(t, D);
  }

  async function boot(data) {
    const css = document.getElementById('themecss');
    await new Promise((res) => { css.onload = res; css.onerror = res; css.href = 'themes/' + data.theme + '.css'; });
    await new Promise((res) => {
      const s = document.createElement('script');
      s.src = 'themes/' + data.theme + '.js';
      s.onload = res; s.onerror = res; document.head.appendChild(s);
    });
    build(data);
    await document.fonts.ready;
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    seek(0);
    return { scenes: scenesEl.length, anims: document.getAnimations().length };
  }

  window.boot = boot;
  window.seek = seek;
})();
