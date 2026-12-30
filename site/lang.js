/* Language: runs in <head> before anything shows. English is the page as written. ?lang=ga or ?lang=en sets the choice, kept on the device.
   In Irish it hides the page for a moment and fetches the translations; site/i18n.js does the swapping. */
(function () {
  var D = document.documentElement, L = 'en';
  try {
    var q = new URLSearchParams(location.search).get('lang');
    if (q === 'ga' || q === 'en') localStorage.setItem('ih:lang', q);
    L = q || localStorage.getItem('ih:lang');
  } catch (e) { }
  if (L !== 'ga') return;
  window.IH_LANG = 'ga'; D.lang = 'ga'; D.classList.add('i18n-wait');
  var get = function (u) { return fetch('/i18n/' + u + '.json').then(function (r) { if (!r.ok) throw new Error(u); return r.json(); }); };
  // a page can name a dictionary of its own: <html data-i18n="adoption"> also loads i18n/adoption.json
  var own = D.getAttribute('data-i18n');
  window.IH_GA = Promise.all([get('ga'), get('names')].concat(own ? get(own) : [])).then(function (r) {
    if (r[2]) { Object.assign(r[0].exact, r[2].exact); r[0].patterns = r[2].patterns.concat(r[0].patterns); }
    return r;
  });
  window.IH_SHOW = function () { D.classList.remove('i18n-wait'); };
  IH_GA.catch(IH_SHOW); setTimeout(IH_SHOW, 3000);
  var s = document.createElement('script'); s.src = '/i18n.js'; document.head.appendChild(s);
})();
