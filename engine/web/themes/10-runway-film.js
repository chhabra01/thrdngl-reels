// 10 Runway Film: viewfinder chrome, REC + running timecode, light-leak flares on cuts, sprockets, clapper CTA.
(function () {
  const FPS = 24;
  const mk = (tag, cls, html) => { const n = document.createElement(tag); if (cls) n.className = cls; if (html != null) n.innerHTML = html; return n; };
  const p2 = (v) => String(v).padStart(2, '0');
  let tc = null, root = null, lastLayout = '', lastTc = '';

  window.THEME = {
    scene(n, sc, k, data) {
      const inner = n.querySelector('.inner');
      const q = (s) => inner.querySelector(s);
      const L = sc.layout;
      const ctr = n.querySelector('.counter');
      if (ctr) ctr.textContent = L === 'story' ? '' : 'SCENE ' + p2(k + 1) + ' · TAKE 1';
      if (k > 0) n.appendChild(mk('div', 'flare'));
      if (L === 'list' || L === 'steps') { n.insertBefore(mk('div', 'spr l'), n.firstChild); n.insertBefore(mk('div', 'spr r'), n.firstChild); }
      if (L === 'steps') inner.querySelectorAll('.num').forEach((m) => { if (/^\d$/.test(m.textContent)) m.textContent = '0' + m.textContent; });
      if (L === 'cta') {
        const mq = mk('div', 'marquee', 'THRDANGL STUDIO · THRDANGL STUDIO · ');
        n.insertBefore(mq, n.firstChild);
        const nodes = [q('.kicker'), q('.dm'), q('.word'), q('.offer')].filter(Boolean);
        if (nodes.length) {
          const c = mk('div', 'clap');
          nodes[0].parentNode.insertBefore(c, nodes[0]);
          c.appendChild(mk('div', 'claphead', '<span>CLAP</span><span>ROLL ' + p2(k + 1) + '</span>'));
          nodes.forEach((x) => c.appendChild(x));
          c.parentNode.insertBefore(mk('div', 'stripes'), c.nextSibling);
        }
      }
      if (L === 'story' || L === 'hook') n.insertBefore(mk('div', 'leak'), n.firstChild);
    },
    frame(r, data, bg, chrome) {
      root = r;
      bg.appendChild(mk('div', 'glow'));
      ['tl', 'tr', 'bl', 'br'].forEach((c) => chrome.appendChild(mk('div', 'vf ' + c)));
      const story = data.scenes.length === 1 && data.scenes[0].layout === 'story';
      chrome.appendChild(mk('div', 'rec', '<i></i>' + (story ? 'NEW REEL' : 'REC')));
      tc = chrome.appendChild(mk('div', 'tc', '00:00:00:00'));
      chrome.appendChild(mk('div', 'meta', '<span>ISO 800 · 24FPS · 1/50</span><span>' + (story ? 'STORY' : '2.39 : 1') + '</span>'));
      chrome.insertBefore(mk('div', 'vignette'), chrome.firstChild);
    },
    seek(t, data) {
      if (tc) {
        const f = Math.floor(t * FPS + 1e-6), s = Math.floor(f / FPS);
        const txt = '00:' + p2(Math.floor(s / 60)) + ':' + p2(s % 60) + ':' + p2(f % FPS);
        if (txt !== lastTc) { tc.textContent = txt; lastTc = txt; }
      }
      const sc = data.scenes;
      let k = 0;
      for (let i = 0; i < sc.length; i++) if (t >= sc[i].s) k = i;
      const L = sc[k].layout;
      if (root && L !== lastLayout) { root.dataset.layout = L; lastLayout = L; }
    },
  };
})();
