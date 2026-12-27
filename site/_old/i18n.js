/* Irish: swaps text in place as the page draws, so the pages themselves stay in English. Loaded by lang.js in Irish only.
   Words come from i18n/ga.json (exact strings, patterns, paragraphs with links) and i18n/names.json, both built by tools/build_i18n.py.
   Timeline entries from Wikipedia stay in English. Anything inside [data-noi18n] is left alone; data-ga gives the Irish where one English word has two meanings. */
(function () {
  if (!window.IH_GA) return;
  var D = document, X, B, P, N, done = new WeakMap(), bdone = new WeakSet();
  var MON = { January: 'Eanáir', February: 'Feabhra', March: 'Márta', April: 'Aibreán', May: 'Bealtaine', June: 'Meitheamh', July: 'Iúil', August: 'Lúnasa', September: 'Meán Fómhair', October: 'Deireadh Fómhair', November: 'Samhain', December: 'Nollaig', Jan: 'Ean', Feb: 'Feabh', Mar: 'Márta', Apr: 'Aib', Jun: 'Meith', Jul: 'Iúil', Aug: 'Lún', Sep: 'MFómh', Oct: 'DFómh', Nov: 'Samh', Dec: 'Noll' };
  var ML = Object.keys(MON).join('|'), US = new RegExp('^(' + ML + ') (\\d{1,2})( \\d{3,4})?$'), DATE = new RegExp('^(\\d{1,2}(?:[–-]\\d{1,2})? )?(' + ML + ')( \\d{3,4})?$');
  var has = function (o, k) { return Object.prototype.hasOwnProperty.call(o, k); };
  function low(s) { return s.charAt(0).toLowerCase() + s.slice(1); }
  function tr(s) {
    if (has(X, s)) return X[s];
    if (has(N, s)) return N[s];
    if (/^[a-z]/.test(s) && has(X, s.charAt(0).toUpperCase() + s.slice(1))) return low(X[s.charAt(0).toUpperCase() + s.slice(1)]);
    if (s.length > 260 || !/[A-Za-z]/.test(s)) return s;
    var m = DATE.exec(s); if (m) return (m[1] || '') + MON[m[2]] + (m[3] || '');
    if ((m = US.exec(s))) return m[2] + ' ' + MON[m[1]] + (m[3] || '');
    if (s.indexOf(' · ') > 0) return s.split(' · ').map(tr).join(' · ');
    for (var i = 0; i < P.length; i++) if ((m = P[i][0].exec(s))) {
      return P[i][1].replace(/\{([tT])(\d)\}/g, function (_, k, n) { var r = tr(m[+n] || ''); return k === 't' && r !== m[+n] ? low(r) : r; }).replace(/\$(\d)/g, function (_, n) { return m[+n] || ''; });
    }
    return s;
  }
  function node(n) {
    var p = n.parentElement; if (!p || /^(SCRIPT|STYLE|TEXTAREA|NOSCRIPT)$/.test(p.tagName) || p.closest('[data-noi18n]')) return;
    var v = n.nodeValue; if (done.get(n) === v || !/[A-Za-z]/.test(v)) return;
    var t = v.replace(/\s+/g, ' ').trim(), r = p.getAttribute('data-ga') || tr(t);
    if (r === t) {
      // text that runs on from or into a link: try it without the full stop, colon or dot around it
      var m = /^([\s·:,.(]*)(.*?)([\s·:,.)]*)$/.exec(t), c = m && m[2] !== t ? tr(m[2]) : t; if (m && m[2] !== t && c !== m[2]) r = m[1] + c + m[3];
    }
    if (p.tagName === 'OPTION' && !p.hasAttribute('value')) p.setAttribute('value', v);
    var nv = r === t ? v : /^\s*/.exec(v)[0] + r + /\s*$/.exec(v)[0]; done.set(n, nv); if (nv !== v) n.nodeValue = nv;
  }
  // A paragraph with links inside is swapped whole; {0}, {1}… are its own child elements, kept as they are.
  var BSEL = 'p,li,h1,h2,figcaption,summary,small';
  function block(el) {
    if (!el.children.length || bdone.has(el)) return; var key = el.textContent; if (key.length > 1500) return;
    key = key.replace(/\s+/g, ' ').trim(); if (!has(B, key)) return; bdone.add(el);
    var kids = [].slice.call(el.children), f = D.createDocumentFragment();
    B[key].split(/(\{\d+\})/).forEach(function (b) { var m = /^\{(\d+)\}$/.exec(b); if (m && kids[+m[1]]) f.appendChild(kids[+m[1]]); else if (b) { var x = D.createTextNode(b); done.set(x, b); f.appendChild(x); } });
    el.textContent = ''; el.appendChild(f);
  }
  var ATT = ['placeholder', 'title', 'aria-label', 'alt'];
  function attrs(e) { if (e.closest('[data-noi18n]')) return; ATT.forEach(function (a) { var v = e.getAttribute(a); if (v) { var r = tr(v.trim()); if (r !== v.trim()) e.setAttribute(a, r); } }); }
  function walk(r) {
    if (r.nodeType === 3) { node(r); return; } if (r.nodeType !== 1) return;
    if (r.matches(BSEL)) block(r); [].forEach.call(r.querySelectorAll(BSEL), block);
    attrs(r); [].forEach.call(r.querySelectorAll('[placeholder],[title],[aria-label],[alt]'), attrs);
    var w = D.createTreeWalker(r, NodeFilter.SHOW_TEXT), n; while ((n = w.nextNode())) node(n);
  }
  IH_GA.then(function (r) {
    X = r[0].exact; B = r[0].blocks; P = r[0].patterns.map(function (p) { return [new RegExp(p[0]), p[1]]; }); N = r[1].n;
    window.IH_TR = tr;
    var go = function () {
      walk(D.documentElement);
      new MutationObserver(function (L) {
        L.forEach(function (m) { if (m.type === 'characterData') node(m.target); else if (m.type === 'attributes') attrs(m.target); else [].forEach.call(m.addedNodes, walk); });
      }).observe(D.documentElement, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ATT });
      IH_SHOW();
    };
    if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', go); else go();
  }).catch(function (e) { IH_SHOW(); throw e; });
})();
