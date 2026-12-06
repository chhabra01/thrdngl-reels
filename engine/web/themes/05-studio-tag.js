// 05 Studio Tag: measuring tape with a sliding marker (stat + lesson), and the active layout on #reel for subtitle colours.
(function () {
  let root = null, cur = '';
  function tape(d, to) {
    const t = document.createElement('div');
    t.className = 'mtape el';
    t.style.setProperty('--d', d.toFixed(3) + 's');
    t.style.setProperty('--to', to + '%');
    let h = '<div class="tk"></div>';
    for (let i = 1; i <= 13; i++) h += `<span style="left:${i * 90}px">${i}</span>`;
    t.innerHTML = h + '<div class="mk"></div>';
    return t;
  }
  const last = (a) => (a && a.length ? a[a.length - 1] : null);
  // Shrink-to-fit, run once when fonts are ready (before the first seek):
  // 1) big display text that would overflow its box or the safe area gets a smaller font-size;
  // 2) a scene whose content is taller than the safe area gets its children zoomed down.
  function fitText(root, sel) {
    const off = document.createElement('style');
    off.textContent = '#reel *,#reel *::before,#reel *::after{animation:none!important}';
    document.head.appendChild(off);
    const px = (v) => parseFloat(v) || 0;
    const contentW = (n) => { const c = getComputedStyle(n); return n.clientWidth - px(c.paddingLeft) - px(c.paddingRight); };
    root.querySelectorAll(sel).forEach((el) => {
      const p = el.parentElement, cs = getComputedStyle(p), es = getComputedStyle(el);
      let avail = contentW(p);
      if (cs.display.includes('flex') && !cs.flexDirection.startsWith('column')) {
        for (const s of p.children) if (s !== el && getComputedStyle(s).position !== 'absolute') avail -= s.offsetWidth + px(cs.columnGap);
      }
      const inner = el.closest('.inner');
      if (inner && inner !== p && es.position !== 'absolute') avail = Math.min(avail, contentW(inner));
      const padX = px(es.paddingLeft) + px(es.paddingRight);
      let r = 1;
      if (avail > 0 && el.offsetWidth > avail + 1) r = avail / el.offsetWidth;
      if (el.scrollWidth > el.clientWidth + 1) r = Math.min(r, (el.clientWidth - padX) / (el.scrollWidth - padX));
      if (r < 1) el.style.fontSize = Math.floor(px(es.fontSize) * r * 0.97) + 'px';
    });
    root.querySelectorAll('.scene > .inner').forEach((inner) => {
      const c = getComputedStyle(inner), kids = [...inner.children].filter((k) => getComputedStyle(k).position !== 'absolute');
      if (!kids.length) return;
      let h = px(c.paddingTop) + px(c.paddingBottom) + px(c.rowGap) * (kids.length - 1);
      kids.forEach((k) => { const ks = getComputedStyle(k); h += k.offsetHeight + px(ks.marginTop) + px(ks.marginBottom); });
      const limit = c.bottom === 'auto' || inner.style.bottom === 'auto' ? 1380 - inner.offsetTop : inner.clientHeight;
      if (h > limit + 2) { const z = Math.max(0.6, limit / h * 0.98); kids.forEach((k) => { if (px(getComputedStyle(k).marginLeft) >= 0) k.style.zoom = z; }); }
    });
    off.remove();
  }
  window.THEME = {
    scene(n, sc) {
      const inner = n.querySelector('.inner');
      if (sc.layout === 'stat' && sc.value && sc.value.d != null) {
        const v = inner.querySelector('.value');
        if (v) v.after(tape(sc.value.d, 58));
      }
      if (sc.layout === 'lesson') {
        const l = last(sc.lines), ls = inner.querySelector('.lines');
        if (ls && l && l.d != null) ls.after(tape(l.d + 0.1, 45));
      }
    },
    frame(r) {
      root = r;
      void r.offsetWidth; // force layout so the fonts in use start loading before we wait on them
      document.fonts.ready.then(() => fitText(r, '.punch,.L-hook .line,.title,.L-list .total .value,.stamp,.L-stat .value,.vvalue,.stitle,.L-lesson .line,.dm,.word,.L-story .line'));
    },
    seek(t, data) {
      let lay = '';
      data.scenes.forEach((sc, k) => { if (t >= sc.s && (t < sc.e || k === data.scenes.length - 1)) lay = sc.layout; });
      if (lay !== cur && root) { root.dataset.cur = lay; cur = lay; }
    },
  };
})();
