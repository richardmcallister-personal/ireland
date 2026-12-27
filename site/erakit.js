/* Helpers shared by era sections that list sites and finds. Usage: var K = ERAKIT('prehistory'); */
function ERAKIT(era) {
  var E = IH.esc, R = IH.root + era + '/';
  var NI = { Antrim: 1, Armagh: 1, Down: 1, Fermanagh: 1, Londonderry: 1, Tyrone: 1 };
  function cap(s) { return s.charAt(0).toUpperCase() + s.slice(1); }
  function href(s) { return R + 'site/?id=' + encodeURIComponent(s.id); }
  function pHref(p) { return R + 'person/?id=' + encodeURIComponent(p.id); }
  function where(s) { return s.co ? 'County ' + s.co : (s.pl || ''); }
  function card(s) {
    return '<a class="site" href="' + href(s) + '"><span class="pic">' + (s.img ? '<img loading="lazy" alt="" src="' + IH.thumb(s.img, 330) + '" onerror="this.remove()">' : '') + '<span class="plate" aria-hidden="true">' + IH.esc((s.n || '?').replace(/^(The|An|Na)\s+/, '').charAt(0)) + '</span></span>' +
      '<span class="txt"><span class="ty">' + E(cap(s.ty)) + (s.p ? ' · ' + E(s.p) : '') + '</span><b>' + E(s.n) + '</b><span class="co">' + E(where(s)) + '</span></span></a>';
  }
  function pCard(p) {
    var ini = p.n.replace(/^(Saint|St\.?) /, '').split(/\s+/).map(function (x) { return x[0]; }).slice(0, 2).join('');
    return '<a class="pcard" href="' + pHref(p) + '"><span class="ph" aria-hidden="true">' + E(ini) + (p.img ? '<img loading="lazy" width="56" height="56" alt="" src="' + IH.thumb(p.img, 120) + '" onerror="this.remove()">' : '') + '</span>' +
      '<span><b>' + E(p.n) + '</b><span>' + E(p.life || '') + (p.desc ? (p.life ? ' · ' : '') + E(p.desc) : '') + '</span></span></a>';
  }
  function wCard(p) { return IH.wCard(p, pHref(p)); }
  function mRow(m, byW) {
    var s = byW[m.w], link = s ? (s.life !== undefined || s.r ? pHref(s) : href(s)) : 'https://en.wikipedia.org/wiki/' + encodeURIComponent(m.w.replace(/ /g, '_'));
    return '<li class="wide"><time>' + E(m.d) + '</time><div><a href="' + link + '">' + E(m.t) + '</a>' + (m.p ? '<span class="tag">' + E(m.p) + '</span>' : '') + '</div></li>';
  }
  function index(list) { var o = {}; list.forEach(function (s) { o[s.w] = s; }); return o; }
  return { card: card, pCard: pCard, wCard: wCard, mRow: mRow, href: href, pHref: pHref, where: where, cap: cap, index: index, NI: NI, root: R };
}
