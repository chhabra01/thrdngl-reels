// 03 Editorial: folio bar per page, footer rule, versus gutter rule, paper grain, subtitle tone.
(function () {
  const SECTION = {
    hook: 'The Cover', list: 'The Ledger', stat: 'By the Numbers', versus: 'Side by Side',
    steps: 'How To', lesson: 'The Lesson', cta: 'Write to Us', story: 'New Issue',
  };
  const DARK = { lesson: 'dark', cta: 'orange' };
  let root = null, last = -1, fitted = false;
  const WIDE = '.line,.punch,.title,.vvalue,.value,.dm,.word,.stitle,.stamp,.result,.num';

  // Overflow guard (runs once, after fonts load): shrink big type that is wider than its box, then zoom the
  // scene's blocks down until the stack fits the safe area. Counters are measured with their final text.
  function autofit(sec, sc, avail, wideSel) {
    const inner = sec.querySelector('.inner');
    inner.classList.add('fit-measure'); // neutralise entry transforms while measuring
    const v = sc && sc.value && sc.value.count ? inner.querySelector(':scope > .value') : null;
    let saved = null;
    if (v) { saved = v.innerHTML; v.textContent = String(sc.value.text || v.textContent).replace(/\*/g, ''); }
    inner.querySelectorAll(wideSel).forEach((e) => {
      const p = e.parentElement, cs = getComputedStyle(p);
      const es = getComputedStyle(e);
      const pw = p.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight)
        - Math.min(0, parseFloat(es.marginLeft)) - Math.min(0, parseFloat(es.marginRight));
      let fs = parseFloat(getComputedStyle(e).fontSize);
      for (let i = 0; i < 40 && fs > 18; i++) {
        const m = e.querySelector(':scope > .ed-m > .ed-r') || e;
        const wide = (m.clientWidth > 0 && m.scrollWidth > m.clientWidth + 1) || m.offsetWidth > pw + 1;
        if (!wide) break;
        fs *= 0.95; e.style.fontSize = fs.toFixed(1) + 'px';
      }
    });
    if (v) v.innerHTML = saved;
    const kids = Array.from(inner.children);
    const natural = (z) => {
      kids.forEach((c) => { c.style.zoom = z === 1 ? '' : z.toFixed(4); });
      const jc = inner.style.justifyContent;
      inner.style.justifyContent = 'flex-start';
      const h = inner.scrollHeight;
      inner.style.justifyContent = jc;
      return h;
    };
    if (natural(1) > avail + 1) {
      let lo = 0.45, hi = 1; // zoom changes wrapping, so search rather than scale once
      for (let i = 0; i < 9; i++) { const mid = (lo + hi) / 2; if (natural(mid) <= avail) lo = mid; else hi = mid; }
      natural(lo);
    }
    inner.classList.remove('fit-measure');
  }

  function el(tag, cls, html) {
    const n = document.createElement(tag);
    n.className = cls;
    if (html != null) n.innerHTML = html;
    return n;
  }

  window.THEME = {
    scene(n, sc, k, data) {
      n._sc = sc;
      const folio = el('div', 'ed-folio',
        '<span>' + (SECTION[sc.layout] || '') + '</span><span>' +
        (sc.layout === 'story' ? 'Out now' : 'p. ' + (k + 1) + ' / ' + data.scenes.length) + '</span>');
      n.insertBefore(folio, n.firstChild);
      if (sc.layout !== 'story') n.appendChild(el('div', 'ed-foot'));
      if (sc.layout === 'lesson') {
        const q = el('div', 'ed-quote', '&ldquo;');
        n.querySelector('.inner').insertBefore(q, n.querySelector('.inner').firstChild);
      }
      if (sc.layout === 'versus') {
        const cards = n.querySelector('.cards');
        if (cards) cards.insertBefore(el('div', 'ed-gutter'), cards.firstChild);
      }
      if (k === 0) n.classList.add('ed-first');
      // mask-rise: wrap simple text elements so the text slides up inside a padded overflow mask
      n.querySelectorAll('.inner .el').forEach((e) => {
        if (e.matches('.row,.total,.vcard,.step,.stamp,.pill,.vs,.tap,.L-stat .value')) return;
        e.classList.add('ed-mask');
        e.innerHTML = '<span class="ed-m"><span class="ed-r">' + e.innerHTML + '</span></span>';
      });
    },
    frame(r) {
      root = r;
      r.appendChild(el('div', 'ed-grain'));
    },
    seek(t, data) {
      if (!root) return;
      if (!fitted) {
        fitted = true;
        root.querySelectorAll('.scene').forEach((n) => autofit(n, n._sc, n.querySelector('.inner').clientHeight, WIDE));
      }
      let k = 0;
      data.scenes.forEach((sc, i) => { if (t >= sc.s) k = i; });
      if (k === last) return;
      last = k;
      root.dataset.cur = data.scenes[k].layout;
      root.dataset.tone = DARK[data.scenes[k].layout] || 'paper';
    },
  };
})();
