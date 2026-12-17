// Incollare nel javascript_tool del browser sulla home del sito del cliente.
// Restituisce le variabili colore globali (Elementor, WordPress, CSS custom properties)
// e i colori più usati per sfondi e testo, pesati per area.
(() => {
  const cnt = {};
  const add = (k, w) => { if (!k || /rgba\(0, 0, 0, 0\)|transparent/.test(k)) return; cnt[k] = (cnt[k] || 0) + w; };
  document.querySelectorAll('body *').forEach(e => {
    const s = getComputedStyle(e), r = e.getBoundingClientRect();
    add('bg ' + s.backgroundColor, Math.max(1, r.width * r.height / 1000));
    if ([...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) add('fg ' + s.color, 1);
  });
  const vars = {};
  for (const sh of document.styleSheets) {
    try {
      for (const r of sh.cssRules) {
        if (!r.style) continue;
        for (const p of r.style) if (/^--.*(color|colour|brand|primary|secondary|accent)/i.test(p))
          vars[p] = r.style.getPropertyValue(p).trim();
      }
    } catch (e) { /* fogli di stile di altri domini */ }
  }
  const meta = document.querySelector('meta[name="theme-color"]');
  return { themeColor: meta && meta.content, vars,
           top: Object.entries(cnt).sort((a, b) => b[1] - a[1]).slice(0, 25) };
})()
