/* The adoption section. AD.page('home'|'timeline'|'map'|'sources'). Data: site/data/adoption/, built by tools/build_adoption.py. */
var AD = (function () {
  var E = IH.esc, B = IH.root + 'adoption/', $ = function (i) { return document.getElementById(i); };
  var J = function (n) { return IH.json('adoption/' + n); }, SRC = [], PIC = {};
  function bar(cur) {
    var h = document.querySelector('header.site'), d = document.createElement('div'); d.className = 'erabar ad';
    d.innerHTML = '<nav class="in" aria-label="Adoption section"><span>Adoption in Ireland</span>' + [['', 'Overview', 'home'], ['timeline/', 'Timeline', 'timeline'], ['map/', 'Map', 'map'], ['?p=find', 'Finding records', 'find'], ['sources/', 'Sources', 'sources']].map(function (n) {
      return '<a href="' + B + n[0] + '"' + (n[2] === cur ? ' aria-current="page" style="text-decoration:underline;text-underline-offset:5px"' : '') + '>' + n[1] + '</a>';
    }).join('') + '</nav>'; h.appendChild(d);
  }
  function num(id) { for (var i = 0; i < SRC.length; i++) if (SRC[i].id === id) return i + 1; return 0; }
  function cite(s) { return '<span class="ad-c" data-noi18n>' + s.map(function (x) { var n = num(x); return '<a href="' + B + 'sources/#s-' + x + '" aria-label="' + (IH.GA ? 'Foinse ' : 'Source ') + n + ': ' + E(SRC[n - 1].n) + '">' + n + '</a>'; }).join('') + '</span>'; }
  function srcLi(s) { return '<li id="s-' + s.id + '"><b data-noi18n>' + num(s.id) + '</b><div>' + (s.u ? '<a href="' + E(s.u) + '" data-noi18n>' + E(s.n) + '</a>' : '<span data-noi18n>' + E(s.n) + '</span>') + '<small data-noi18n>' + E(s.by) + '</small><small>' + E(s.d) + '</small></div></li>'; }
  // Pictures: images.json. Commons files and the Sean Ross photos on Flickr are shown from there, each with its maker and licence.
  function url(i, w) { var p = PIC[i]; return p.u ? p.f : IH.thumb(p.f, w); }
  function img(i, w, dec) { var p = PIC[i]; return '<img src="' + E(url(i, w)) + '" width="' + p.wh[0] + '" height="' + p.wh[1] + '" alt="' + (dec ? '' : E(p.a)) + '" loading="lazy" decoding="async" referrerpolicy="no-referrer" onerror="AD.gone(this)">'; }
  function by(i) { var p = PIC[i], c = 'https://creativecommons.org/licenses/' + p.l.replace('CC ', '').toLowerCase().replace(' ', '/') + '/'; return '<small class="by"><a href="' + E(p.u || 'https://commons.wikimedia.org/wiki/File:' + encodeURIComponent(p.f)) + '" data-noi18n>' + E(p.by) + '</a>, ' + (/^CC/.test(p.l) ? '<a href="' + c + '" data-noi18n>' + p.l + '</a>' : '<span>' + p.l + '</span>') + '</small>'; }
  function fig(i, w) { return '<figure class="ad-pic' + (PIC[i].wh[1] > PIC[i].wh[0] ? ' tall' : '') + '">' + img(i, w) + '<figcaption><span>' + E(PIC[i].c) + '</span>' + by(i) + '</figcaption></figure>'; }
  function gone(e) { var f = e.closest('figure.ad-pic,.ad-th'); (f || e).remove(); }
  function chart(k) {
    return '<figure class="ad-fig" data-chart="' + k + '"><figcaption>' + (k === 'orders' ? 'Adoption orders made in the Republic each year' : 'Children sent abroad from the homes investigated, by the year they left') + '</figcaption><div class="ad-out" aria-live="polite" data-noi18n></div><div class="ad-plot" tabindex="0" role="group" aria-label="Touch or point at a bar for its year, or use the arrow keys."></div><span class="n">' +
      (k === 'orders' ? 'Orders by the Adoption Board and Adoption Authority, 1953 to 2025. Adoptions from abroad are not included.' : '1522 children, 1945 to 1969. Another 28 left in other years and 88 have no date.') + '</span><span class="n">Touch or point at a bar for its year, or use the arrow keys.</span><details><summary>Show as a table</summary><div class="tb"></div></details></figure>';
  }
  function draw(f, D) {
    var top = Math.max.apply(0, D.map(function (d) { return d[1]; })), step = top > 500 ? 500 : 40, max = top * 1.04, p = f.querySelector('.ad-plot'), out = f.querySelector('.ad-out'), h = '', cur = D.reduce(function (a, d, i) { return d[1] > D[a][1] ? i : a; }, 0);
    for (var v = step; v < max; v += step) h += '<i style="bottom:' + v / max * 100 + '%"><b>' + v + '</b></i>';
    h += '<div class="ad-bars">' + D.map(function (d) { return '<s style="height:' + d[1] / max * 100 + '%"></s>'; }).join('') + '</div>';
    var every = D.length > 40 ? 10 : 5; D.forEach(function (d, i) { if (d[0] % every === 0) h += '<u style="left:' + (i + .5) / D.length * 100 + '%">' + d[0] + '</u>'; });
    p.innerHTML = h; var bars = p.querySelector('.ad-bars'), S = bars.children;
    function show(i, on) { cur = Math.max(0, Math.min(D.length - 1, i)); out.innerHTML = D[cur][1] + '<small>' + D[cur][0] + '</small>'; bars.classList.toggle('on', !!on);[].forEach.call(S, function (s, j) { s.classList.toggle('on', j === cur); }); }
    var peak = cur; show(cur, true);
    p.addEventListener('pointermove', at); p.addEventListener('pointerdown', at); p.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse') show(peak, true); });
    function at(e) { var r = p.getBoundingClientRect(); show(Math.floor((e.clientX - r.left) / r.width * D.length), true); }
    p.addEventListener('keydown', function (e) { var k = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (k) { e.preventDefault(); show(cur + k, true); } });
    f.querySelector('.tb').innerHTML = '<table><tbody>' + D.map(function (d) { return '<tr><th scope="row">' + d[0] + '</th><td>' + d[1] + '</td></tr>'; }).join('') + '</tbody></table>';
  }
  function compare(C) {
    return '<figure class="ad-fig"><figcaption>Side by side</figcaption><table class="ad-cmp"><thead><tr><td></td><th scope="col">Northern Ireland</th><th scope="col">The Republic</th></tr></thead><tbody>' + C.map(function (r) { return '<tr><th scope="row">' + E(r[0]) + '</th><td><b>Northern Ireland</b><span>' + E(r[1]) + '</span></td><td><b>The Republic</b><span>' + E(r[2]) + '</span></td></tr>'; }).join('') + '</tbody></table></figure>';
  }
  function part(P, i, N) {
    var p = P[i], used = [], h = '<p class="label">Part ' + (i + 1) + ' of 7</p><h1>' + E(p.t) + '</h1><p class="lede">' + E(p.lede) + '</p>', open = false;
    p.secs.forEach(function (s) {
      h += '<h2>' + E(s.t) + '</h2>';
      s.b.forEach(function (b) {
        if (b.s) b.s.forEach(function (x) { if (used.indexOf(x) < 0) used.push(x); });
        if (!b.li && open) { h += '</ul>'; open = false; }
        if (b.li) { if (!open) { h += '<ul class="st">'; open = true; } h += '<li><span>' + E(b.li) + '</span>' + cite(b.s) + '</li>'; }
        else if (b.p) h += '<p><span>' + E(b.p) + '</span>' + cite(b.s) + '</p>';
        else if (b.x === 'compare') h += compare(N.compare);
        else if (b.x === 'map') h += '<p><a class="btn" href="map/">See the homes and societies on a map</a></p>';
        else if (/^(img|who) /.test(b.x)) { var g = b.x.split(' '), k = g.shift(); h += '<div class="ad-pics ' + k + (g.length > 1 ? ' many' : '') + '">' + g.map(function (x) { return fig(x, k === 'who' || g.length > 1 ? 500 : 960); }).join('') + '</div>'; }
        else h += chart(b.x.split(' ')[1]);
      });
      if (open) { h += '</ul>'; open = false; }
    });
    var a = P[i - 1], z = P[i + 1];
    h += '<nav class="ad-nav" aria-label="The history in seven parts">' + (a ? '<a href="?p=' + a.id + '"><small>Previous</small><span>' + E(a.t) + '</span></a>' : '') + (z ? '<a href="?p=' + z.id + '"><small>Next</small><span>' + E(z.t) + '</span></a>' : '') + '</nav>';
    h += '<h2>Sources for this part</h2><ul class="src ad-src">' + SRC.filter(function (s) { return used.indexOf(s.id) >= 0; }).map(srcLi).join('') + '</ul>';
    $('main').innerHTML = '<div class="ad-read"><nav class="ad-toc" aria-label="The history in seven parts"><ol>' + P.map(function (x, j) { return '<li><a href="?p=' + x.id + '"' + (j === i ? ' aria-current="page"' : '') + '>' + E(x.t) + '</a></li>'; }).join('') + '</ol></nav><article class="ad-text">' + h + '</article></div>';
    [].forEach.call(document.querySelectorAll('[data-chart]'), function (f) { draw(f, N[f.dataset.chart]); });
    document.title = p.t + ' · Ireland: a history';
  }
  function home(P) {
    $('parts').innerHTML = P.map(function (p, i) { return '<li><a href="?p=' + p.id + '">' + img(p.img, 500, true) + '<span class="k">Part ' + (i + 1) + ' of 7</span><b>' + E(p.t) + '</b><span class="d">' + E(p.lede) + '</span></a></li>'; }).join('');
  }
  function timeline(T) {
    var W = { n: 'Northern Ireland', r: 'The Republic' }, w = '';
    function go() {
      $('tl').innerHTML = T.filter(function (x) { return !w || x.w === w || x.y < 1921; }).map(function (x) { return '<li><time>' + E(x.d) + '</time><div><span class="tag">' + (x.y < 1921 ? 'Ireland' : W[x.w]) + '</span><span>' + E(x.t) + '</span>' + cite(x.s) + '</div>' + (x.i ? '<a class="ad-th" href="' + B + 'sources/#p-' + x.i + '">' + img(x.i, 330) + '</a>' : '') + '</li>'; }).join('');
      [].forEach.call(document.querySelectorAll('#tf button'), function (b) { b.setAttribute('aria-pressed', b.dataset.w === w); });
    }
    $('tf').addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) { w = b.dataset.w; go(); } }); go();
  }
  function map(P) {
    var K = { home: 'Mother and baby home', county: 'County home', baby: 'Baby home', society: 'Adoption society', early: 'Foundling hospital' }, k = '', mk = [], V = { all: [[51.35, -10.65], [55.45, -5.4]], dub: [[53.29, -6.36], [53.42, -6.19]], bel: [[54.54, -6.0], [54.64, -5.85]] };
    var m = L.map('map', { scrollWheelZoom: false, zoomSnap: .5, minZoom: 5.5, maxZoom: 14, maxBounds: [[50.4, -13], [56.2, -3.5]] }).fitBounds(V.all);
    ['land', 'relief', 'water'].forEach(function (n, i) { m.createPane(n).style.zIndex = 210 + i * 10; m.getPane(n).style.pointerEvents = 'none'; });
    fetch(IH.root + 'atlas/land.json').then(function (r) { return r.json(); }).then(function (g) {
      L.imageOverlay(IH.root + 'atlas/relief.webp', g.bounds, { pane: 'relief' }).addTo(m);
      function soft() { m.getPane('relief').style.opacity = m.getZoom() > 8 ? .35 : .7; } m.on('zoomend', soft); soft();
      ['land', 'water'].forEach(function (pane) { L.geoJSON(g, { pane: pane, interactive: false, filter: function (f) { return /land|far/.test(f.properties.k) === (pane === 'land'); }, style: function (f) { return { className: 'bm-' + f.properties.k, weight: 1, smoothFactor: .5 }; } }).addTo(m); });
    });
    m.attributionControl.addAttribution('Land &copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors, ONS; Natural Earth; heights Mapzen');
    var g = L.layerGroup().addTo(m);
    function pick(i, scroll) {
      [].forEach.call(document.querySelectorAll('#pl li'), function (l) { var on = +l.dataset.i === i; l.classList.toggle('on', on); if (on && scroll && innerWidth > 860) { var o = $('pl'); o.scrollTop = l.offsetTop - o.offsetTop - 8; } });
      mk.forEach(function (x, j) { var e = x.getElement && x.getElement(); if (e) e.classList.toggle('on', j === i); });
    }
    P.forEach(function (p, i) { mk[i] = L.circleMarker(p.ll, { radius: 8, className: 'adm m-' + p.k }).bindPopup(function () { return '<div class="mpop">' + (p.i ? img(p.i, 330) : '') + '<b>' + E(p.n) + '</b><small>' + K[p.k] + (p.d ? ' · ' + E(p.d) : '') + '</small>' + (p.i ? '<small>' + E(PIC[p.i].c) + '</small>' + by(p.i) : '') + '</div>'; }, { minWidth: 200, maxWidth: 260 }).on('popupopen', function () { pick(i, true); }); });
    function go() {
      g.clearLayers(); $('pl').innerHTML = P.map(function (p, i) { if (k && p.k !== k) return ''; mk[i].addTo(g); return '<li data-i="' + i + '"><span class="dot ' + p.k + '" aria-hidden="true"></span><div><button type="button">' + E(p.n) + '<small>' + K[p.k] + (p.d ? ' · ' + E(p.d) : '') + '</small></button><p><span>' + E(p.t) + '</span>' + cite(p.s) + '</p>' + (p.i ? fig(p.i, 330) : '') + '</div></li>'; }).join('');
      [].forEach.call(document.querySelectorAll('#mf button'), function (b) { b.setAttribute('aria-pressed', b.dataset.k === k); });
    }
    $('mf').addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) { k = b.dataset.k; go(); } });
    $('mv').addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) { m.closePopup(); m.fitBounds(V[b.dataset.v]); } });
    $('pl').addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; var i = +b.closest('li').dataset.i; if (innerWidth <= 860) $('map').scrollIntoView({ block: 'center' }); m.setView(P[i].ll, Math.max(m.getZoom(), 12), { animate: false }); mk[i].openPopup(); });
    go();
  }
  function sources() {
    $('src').innerHTML = [['report', 'Reports and inquiries'], ['lawie', 'Laws of the Republic'], ['lawni', 'Laws of Northern Ireland'], ['study', 'Histories and studies'], ['archive', 'Archives and records'], ['guide', 'Applying for records and payments'], ['news', 'News']].map(function (g) { return '<h2>' + g[1] + '</h2><ul class="src ad-src card">' + SRC.filter(function (s) { return s.g === g[0]; }).map(srcLi).join('') + '</ul>'; }).join('') + '<h2 id="pictures">Pictures</h2><p>Every picture in this section, who made it and the licence it is shared under. The name leads to the original.</p><ul class="ad-gal">' + Object.keys(PIC).map(function (i) { return '<li id="p-' + i + '">' + fig(i, 330) + '</li>'; }).join('') + '</ul>';
    var t = location.hash && $(location.hash.slice(1)); if (t) { t.scrollIntoView(); location.replace(location.hash); }
  }
  function page(w) {
    var q = w === 'home' ? IH.qs('p') : null; IH.shell('adoption'); bar(q ? (q === 'find' ? 'find' : '') : w);
    return Promise.all([J('sources'), J('images')]).then(function (R) {
      SRC = R[0]; PIC = R[1]; if (w === 'sources') return sources(); if (w === 'timeline') return J('timeline').then(timeline); if (w === 'map') return J('places').then(map);
      return J('parts').then(function (P) { var i = P.map(function (p) { return p.id; }).indexOf(q); return i < 0 ? home(P) : J('numbers').then(function (N) { part(P, i, N); if (location.hash) { var t = $(location.hash.slice(1)); if (t) t.scrollIntoView(); } }); });
    });
  }
  return { page: page, gone: gone };
})();
