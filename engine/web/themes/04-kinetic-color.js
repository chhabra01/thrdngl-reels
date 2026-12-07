// 04 Kinetic Color: full-bleed colour plates per beat, one phrase at a time, whip-wipe into the next scene's colour,
// auto-fit giant condensed type, tick/cross marks on lessons, chrome tone follows the plate under it.
(function () {
  const COL = { blue: '#1E3BFF', orange: '#070B33', lime: '#C8FF2E', ink: '#111111', white: '#FFFFFF' };
  // text colour on each plate (beats) and chrome tone (light text = 'dark' plate)
  const BEAT_TEXT = { blue: '#FFFFFF', ink: '#C8FF2E', orange: '#FFFFFF', lime: '#111111', white: '#111111' };
  const TONE = { blue: 'dark', orange: 'dark', ink: 'dark', lime: 'light', white: 'light' };
  const BASE = { hook: 'blue', list: 'orange', stat: 'blue', versus: 'ink', steps: 'white', lesson: 'white', cta: 'lime', story: 'blue' };
  const BEATS = ['blue', 'ink', 'orange', 'lime', 'blue', 'ink'];
  const NO = /(^|[^a-z])(nahi|nahin|not|no|never|mat|don'?t|stop)([^a-z]|$)/i;
  const X = '<svg class="kn-mark" viewBox="0 0 40 40" aria-hidden="true"><path d="M9 9 L31 31 M31 9 L9 31" stroke="#FF5A1F" stroke-width="7" stroke-linecap="round" fill="none"/></svg>';
  const V = '<svg class="kn-mark" viewBox="0 0 40 40" aria-hidden="true"><path d="M7 21 L16 30 L33 10" stroke="#2B3BFF" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" fill="none"/></svg>';
  let root = null, fitted = false, last = '';
  const timeline = []; // per scene: [{t, color}] plate changes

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

  function el(tag, cls) { const n = document.createElement(tag); n.className = cls; return n; }
  function baseOf(sc) { return COL[sc.color] ? sc.color : BASE[sc.layout] || 'blue'; }
  function d(sc, x) { return x && x.d != null ? x.d : sc.s; }

  function fit(n, max, min, maxH) {
    let lo = min, hi = max;
    for (let i = 0; i < 14; i++) {
      const mid = (lo + hi) / 2;
      n.style.fontSize = mid + 'px';
      const ok = n.scrollWidth <= n.clientWidth + 1 && (!maxH || n.offsetHeight <= maxH);
      if (ok) lo = mid; else hi = mid;
    }
    n.style.fontSize = Math.floor(lo) + 'px';
    return lo;
  }

  window.THEME = {
    scene(n, sc, k, data) {
      n._sc = sc;
      const base = baseOf(sc);
      n.dataset.plate = base;
      n.style.setProperty('--plate', COL[base]);
      const marks = [{ t: sc.s, c: base }];
      const inner = n.querySelector('.inner');

      if (sc.layout === 'hook') {
        // one phrase per beat, each on its own colour plate
        const beats = Array.from(inner.querySelectorAll('.line, .punch'));
        beats.forEach((b, i) => {
          const c = i === 0 ? base : BEATS[i % BEATS.length];
          const t = d(sc, i === beats.length - 1 && b.classList.contains('punch') ? sc.punch : (sc.lines || [])[i]);
          b.style.color = b.classList.contains('accent') && c === 'blue' ? COL.lime : BEAT_TEXT[c];
          b.classList.add('kn-fit');
          if (i > 0) {
            const p = el('div', 'kn-plate');
            p.style.background = COL[c];
            p.style.setProperty('--d', Math.max(sc.s, t - 0.1).toFixed(3) + 's'); // plate lands as the phrase pops
            n.insertBefore(p, inner);
            marks.push({ t, c });
          }
          const nx = beats[i + 1];
          if (nx) {
            const nt = d(sc, nx.classList.contains('punch') ? sc.punch : (sc.lines || [])[i + 1]);
            b.style.setProperty('--x', nt.toFixed(3) + 's');
            b.classList.add('kn-exit');
          }
        });
        const kick = inner.querySelector('.kicker');
        if (kick) n.dataset.kick = '1';
      }
      if (sc.layout === 'lesson') {
        const lines = Array.from(inner.querySelectorAll('.line'));
        const neg = lines.map((l) => NO.test(l.textContent));
        lines.forEach((l, i) => {
          const nx = lines[i + 1];
          if (neg[i] && nx) {
            l.classList.add('kn-no');
            l.innerHTML = X + l.innerHTML;
            l.style.setProperty('--x', d(sc, (sc.lines || [])[i + 1]).toFixed(3) + 's');
          } else if (neg.some(Boolean) && i === lines.length - 1) {
            l.classList.add('kn-yes');
            l.innerHTML = V + l.innerHTML;
          }
        });
      }
      ['.L-stat .value', '.vvalue', '.dm', '.word', '.total .value', '.L-story .line', '.L-lesson .line'].forEach((q) => {
        n.querySelectorAll(q).forEach((x) => {
          if (n.matches(q.split(' ')[0]) || !q.startsWith('.L-')) x.classList.add('kn-fit');
        });
      });

      // whip-wipe in the next scene's colour
      const nxt = data.scenes[k + 1];
      if (nxt) {
        const w = el('div', 'kn-whip');
        const nc = baseOf(nxt);
        w.style.background = COL[nc];
        n.appendChild(w);
        marks.push({ t: sc.e - 0.14, c: nc });
      }
      timeline[k] = marks;
    },
    frame(r) { root = r; },
    seek(t, data) {
      if (!root) return;
      if (!fitted) {
        fitted = true;
        root.querySelectorAll('.scene').forEach((n) => {
          const lay = n.className.match(/L-(\w+)/)[1];
          const sv = n._sc && n._sc.value && n._sc.value.count ? n.querySelector('.inner > .value') : null;
          const saved = sv ? sv.innerHTML : null;
          if (sv) sv.textContent = String(n._sc.value.text || '').replace(/\*/g, '') || saved;
          n.querySelectorAll('.kn-fit').forEach((x) => {
            if (lay === 'hook') fit(x, 330, 80, 760);
            else if (lay === 'story') fit(x, 230, 70);
            else if (lay === 'lesson') fit(x, 230, 70);
            else if (x.classList.contains('dm')) fit(x, 520, 100, 470);
            else if (x.classList.contains('word')) fit(x, 340, 80, 330);
            else if (lay === 'stat') fit(x, 560, 120, 520);
            else if (x.classList.contains('vvalue')) fit(x, 250, 70);
            else fit(x, 330, 90, 320);
          });
          if (sv) sv.innerHTML = saved;
          // story/lesson lines share one size so the stack reads as a block
          ['story', 'lesson'].forEach((L) => {
            if (lay !== L) return;
            const ls = Array.from(n.querySelectorAll('.line'));
            const m = Math.min(...ls.map((x) => parseFloat(x.style.fontSize)));
            ls.forEach((x) => { x.style.fontSize = m + 'px'; });
          });
          if (lay !== 'hook') autofit(n, n._sc, n.querySelector('.inner').clientHeight, '.title,.stitle,.offer,.label,.vtitle');
        });
      }
      let k = 0;
      data.scenes.forEach((sc, i) => { if (t >= sc.s) k = i; });
      let c = 'blue';
      (timeline[k] || []).forEach((m) => { if (t >= m.t) c = m.c; });
      if (c !== last) { last = c; root.dataset.tone = TONE[c]; root.dataset.plate = c; }
    },
  };
})();
