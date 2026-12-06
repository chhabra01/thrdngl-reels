window.THEME = {
  scene(n, sc, k) {
    if (sc.layout === 'hook' || sc.layout === 'story') {
      const t = document.createElement('div');
      t.className = 'tape';
      t.innerHTML = '<span>' + (sc.layout === 'story' ? 'NAYA REEL' : 'NEW DROP • THRDNGL') + '</span>';
      n.insertBefore(t, n.firstChild);
    }
    if (sc.layout === 'hook' || sc.layout === 'cta') {
      const b = document.createElement('div');
      b.className = 'barcode';
      n.appendChild(b);
    }
  },
};
