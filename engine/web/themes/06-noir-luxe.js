// 06 Noir Luxe: drifting warm glow per scene, film grain, vignette and letterbox bars.
(function () {
  const div = (cls) => { const d = document.createElement('div'); d.className = cls; return d; };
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
    scene(n, sc, k) {
      n.insertBefore(div('glow ' + (k % 2 ? 'b' : 'a')), n.firstChild);
    },
    frame(root, data, bg, chrome) {
      chrome.appendChild(div('vign'));
      chrome.appendChild(div('grain'));
      chrome.appendChild(div('lbox t'));
      chrome.appendChild(div('lbox b'));
      void root.offsetWidth; // force layout so the fonts in use start loading before we wait on them
      document.fonts.ready.then(() => fitText(root, '.punch,.L-hook .line,.title,.L-list .total .value,.stamp,.L-stat .value,.vvalue,.stitle,.L-lesson .line,.dm,.word,.L-story .line'));
    },
  };
})();
