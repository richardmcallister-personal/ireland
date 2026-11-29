/* Shared helpers for the Prehistory era pages. */
var PRE = (function () {
  var E = IH.esc, R = IH.root;
  var NI = { Antrim: 1, Armagh: 1, Down: 1, Fermanagh: 1, Londonderry: 1, Tyrone: 1 };
  function cap(s) { return s.charAt(0).toUpperCase() + s.slice(1); }
  function href(s) { return R + 'prehistory/site/?id=' + encodeURIComponent(s.id); }
  function where(s) { return s.co ? 'County ' + s.co : ''; }
  function card(s) {
    return '<a class="site" href="' + href(s) + '"><span class="pic">' + (s.img ? '<img loading="lazy" alt="" src="' + IH.thumb(s.img, 330) + '" onerror="this.remove()">' : '') + '<span>No photograph</span></span>' +
      '<span class="txt"><span class="ty">' + E(cap(s.ty)) + (s.p ? ' · ' + E(s.p) : '') + '</span><b>' + E(s.n) + '</b><span class="co">' + E(where(s)) + '</span></span></a>';
  }
  function mRow(m, byW) {
    var s = byW[m.w], link = s ? href(s) : 'https://en.wikipedia.org/wiki/' + encodeURIComponent(m.w.replace(/ /g, '_'));
    return '<li class="wide"><time>' + E(m.d) + '</time><div><a href="' + link + '">' + E(m.t) + '</a><span class="tag">' + E(m.p) + '</span></div></li>';
  }
  function index(sites) { var o = {}; sites.forEach(function (s) { o[s.w] = s; }); return o; }
  return { card: card, mRow: mRow, href: href, where: where, cap: cap, index: index, NI: NI };
})();
