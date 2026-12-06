// 07 Liquid Chrome: morphing liquid-metal blobs behind each scene.
(function () {
  // [left, top, size, opacity, morph-phase] per layout (canvas px)
  const B = {
    hook: [[520, 1010, 720, .9, 0], [-180, 120, 300, .45, -3]],
    list: [[260, 1360, 560, .6, -2]],
    stat: [[600, 150, 620, .95, -1]],
    versus: [[770, 1270, 430, .75, -4]],
    steps: [[830, 1030, 520, .55, -2.5]],
    lesson: [[360, 225, 360, 1, -1]],
    cta: [[-170, 560, 260, .5, -3], [820, 1150, 420, .6, -5]],
    story: [[350, 250, 380, 1, -2]],
  };
  function blob(l, t, s, o, ph) {
    const w = document.createElement('div');
    w.className = 'blobw';
    w.style.cssText = `left:${l}px;top:${t}px;width:${s}px;height:${s}px;--o:${o};--md:${ph}s`;
    const m = w.appendChild(document.createElement('div'));
    m.className = 'blobm';
    m.appendChild(document.createElement('div')).className = 'blob';
    return w;
  }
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
      (B[sc.layout] || []).forEach((b) => n.insertBefore(blob(...b), n.firstChild));
    },
    frame(root) {
      void root.offsetWidth; // force layout so the fonts in use start loading before we wait on them
      document.fonts.ready.then(() => fitText(root, '.punch,.L-hook .line,.title,.L-list .total .value,.stamp,.L-stat .value,.vvalue,.stitle,.L-lesson .line,.dm,.word,.L-story .line'));
    },
  };
})();
