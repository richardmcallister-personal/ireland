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
  window.IH_GA = Promise.all([get('ga'), get('names')]);
  window.IH_SHOW = function () { D.classList.remove('i18n-wait'); };
  IH_GA.catch(IH_SHOW); setTimeout(IH_SHOW, 3000);
  var s = document.createElement('script'); s.src = '/i18n.js'; document.head.appendChild(s);
})();
