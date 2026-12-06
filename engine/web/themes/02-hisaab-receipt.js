// 02 Hisaab Receipt: receipt card + torn edge + printer slot, stamp shake timing, story card wrap, subtitle tone.
(function () {
  const CARD = { hook: 1, list: 1, steps: 1, cta: 1 };
  const pad = (x) => String(x).padStart(2, '0');
  const now = new Date();
  const stampDate = pad(now.getDate()) + '-' + pad(now.getMonth() + 1) + '-' + now.getFullYear();
  let root = null, secs = [], last = -1, fitted = false;
  const WIDE = '.line,.punch,.title,.vvalue,.value,.dm,.word,.stitle,.stamp,.result,.kicker,.pill';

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
        const wide = (e.clientWidth > 0 && e.scrollWidth > e.clientWidth + 1) || e.offsetWidth > pw + 1;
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
      const inner = n.querySelector('.inner');
      // accent lines get the highlighter swipe (per text fragment, so it hugs wrapped lines)
      n.querySelectorAll('.line.accent').forEach((ln) => {
        if (!ln.querySelector('em')) ln.innerHTML = '<em>' + ln.innerHTML + '</em>';
      });
      if (CARD[sc.layout]) {
        n.classList.add('rc-card-scene');
        const head = el('div', 'rc-head',
          '<b>THRDANGL STUDIO</b><span>' + stampDate + ' &middot; BILL ' + pad(k + 1) + '/' + pad(data.scenes.length) + '</span>');
        inner.insertBefore(head, inner.firstChild);
        n.insertBefore(el('div', 'rc-slot'), n.firstChild);
      } else if (sc.layout === 'story') {
        const card = el('div', 'rc-card');
        const kick = inner.querySelector('.kicker');
        const lines = inner.querySelector('.lines');
        if (kick) card.appendChild(kick);
        if (lines) card.appendChild(lines);
        inner.insertBefore(card, inner.firstChild);
      } else {
        n.classList.add('rc-paper-scene');
      }
      // stamp slam -> camera shake on the whole scene
      const hit = (sc.layout === 'list' && sc.stamp && sc.stamp.d != null) ? sc.stamp.d
        : (sc.layout === 'versus' && sc.result && sc.result.d != null) ? sc.result.d : null;
      if (hit != null) {
        n.classList.add('rc-shake');
        n.style.setProperty('--sk', hit.toFixed(3) + 's');
      }
    },
    frame(r) {
      root = r;
      secs = Array.from(r.querySelectorAll('.scene'));
    },
    seek(t, data) {
      if (!root) return;
      if (!fitted) {
        fitted = true;
        secs.forEach((n) => autofit(n, n._sc, n.classList.contains('rc-card-scene') ? 1100 : 1130, WIDE));
      }
      let k = 0;
      data.scenes.forEach((sc, i) => { if (t >= sc.s) k = i; });
      if (k === last) return;
      last = k;
      const lay = data.scenes[k].layout;
      root.dataset.cur = lay;
      root.dataset.tone = CARD[lay] ? 'desk' : lay === 'story' ? 'red' : 'paper';
    },
  };
})();
