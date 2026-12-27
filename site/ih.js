/* Shared shell and helpers. Pages call IH.shell('timeline') then IH.load(). */
var IH = (function () {
  var NAV = [['', 'Eras'], ['turning-points/', 'Turning points'], ['atlas/', 'Map'], ['film/', 'Film<span class="nlong">&nbsp;and sound</span>']];
  var ALL = [['prehistory', 'To AD 400', 'Prehistory'], ['early-christian', '400–795', 'Early Christian Ireland'], ['viking-age', '795–1169', 'The Viking age'], ['normans', '1169–1534', 'Normans and Gaelic lordships'], ['conquest', '1534–1691', 'Conquest and plantation'], ['ascendancy', '1691–1845', 'Ascendancy and Union'], ['famine', '1845–1912', 'Famine to Home Rule'], ['1912-1923', '1912–1923', 'The revolutionary decade'], ['two-states', '1923–1968', 'Two states'], ['troubles', '1968–today', 'Troubles and peace']];
  var ERAS = {
    '1912-1923': { id: '1912-1923', yrs: '1912–1923', t: 'The revolutionary decade', nav: [['1912-1923/', 'Overview', 'era'], ['timeline/', 'Timeline', 'timeline'], ['people/', 'People', 'people'], ['map/', 'Map', 'map'], ['sources/', 'Sources', 'sources']] },
    'early-christian': { id: 'early-christian', yrs: '400–795', t: 'Early Christian Ireland', nav: [['early-christian/', 'Overview', 'ec'], ['early-christian/timeline/', 'Timeline', 'ec-timeline'], ['early-christian/people/', 'People', 'ec-people'], ['early-christian/sites/', 'Places and treasures', 'ec-sites'], ['early-christian/map/', 'Map', 'ec-map'], ['early-christian/sources/', 'Sources', 'ec-sources']] },
    'viking-age': { id: 'viking-age', yrs: '795–1169', t: 'The Viking age', nav: [['viking-age/', 'Overview', 'vk'], ['viking-age/timeline/', 'Timeline', 'vk-timeline'], ['viking-age/people/', 'People', 'vk-people'], ['viking-age/sites/', 'Places and treasures', 'vk-sites'], ['viking-age/map/', 'Map', 'vk-map'], ['viking-age/sources/', 'Sources', 'vk-sources']] },
    'normans': { id: 'normans', yrs: '1169–1534', t: 'Normans and Gaelic lordships', nav: [['normans/', 'Overview', 'nm'], ['normans/timeline/', 'Timeline', 'nm-timeline'], ['normans/people/', 'People', 'nm-people'], ['normans/sites/', 'Places and records', 'nm-sites'], ['normans/map/', 'Map', 'nm-map'], ['normans/sources/', 'Sources', 'nm-sources']] },
    'conquest': { id: 'conquest', yrs: '1534–1691', t: 'Conquest and plantation', nav: [['conquest/', 'Overview', 'cq'], ['conquest/timeline/', 'Timeline', 'cq-timeline'], ['conquest/people/', 'People', 'cq-people'], ['conquest/sites/', 'Places and records', 'cq-sites'], ['conquest/map/', 'Map', 'cq-map'], ['conquest/sources/', 'Sources', 'cq-sources']] },
    'ascendancy': { id: 'ascendancy', yrs: '1691–1845', t: 'Ascendancy and Union', nav: [['ascendancy/', 'Overview', 'as'], ['ascendancy/timeline/', 'Timeline', 'as-timeline'], ['ascendancy/people/', 'People', 'as-people'], ['ascendancy/sites/', 'Places and records', 'as-sites'], ['ascendancy/map/', 'Map', 'as-map'], ['ascendancy/sources/', 'Sources', 'as-sources']] },
    'famine': { id: 'famine', yrs: '1845–1912', t: 'Famine to Home Rule', nav: [['famine/', 'Overview', 'fm'], ['famine/timeline/', 'Timeline', 'fm-timeline'], ['famine/people/', 'People', 'fm-people'], ['famine/sites/', 'Places and records', 'fm-sites'], ['famine/map/', 'Map', 'fm-map'], ['famine/sources/', 'Sources', 'fm-sources']] },
    'two-states': { id: 'two-states', yrs: '1923–1968', t: 'Two states', nav: [['two-states/', 'Overview', 'ts'], ['two-states/timeline/', 'Timeline', 'ts-timeline'], ['two-states/people/', 'People', 'ts-people'], ['two-states/sites/', 'Places and records', 'ts-sites'], ['two-states/map/', 'Map', 'ts-map'], ['two-states/sources/', 'Sources', 'ts-sources']] },
    'troubles': { id: 'troubles', yrs: '1968–today', t: 'Troubles and peace', nav: [['troubles/', 'Overview', 'tr'], ['troubles/timeline/', 'Timeline', 'tr-timeline'], ['troubles/people/', 'People', 'tr-people'], ['troubles/sites/', 'Places and records', 'tr-sites'], ['troubles/map/', 'Map', 'tr-map'], ['troubles/sources/', 'Sources', 'tr-sources']] },
    'prehistory': { id: 'prehistory', yrs: 'To AD 400', t: 'Prehistory', nav: [['prehistory/', 'Overview', 'pre'], ['prehistory/timeline/', 'Timeline', 'pre-timeline'], ['prehistory/sites/', 'Sites', 'pre-sites'], ['prehistory/map/', 'Map', 'pre-map'], ['prehistory/sources/', 'Sources', 'pre-sources']] }
  };
  var MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  var KINDS = { politics: 'Politics', military: 'Conflict', labour: 'Labour', war: 'World War', society: 'Society', organisation: 'Organisations', election: 'Elections' };
  var root = document.currentScript.src.replace(/ih\.js.*$/, '');
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  // Irish: lang.js sets IH_LANG in <head>; the switch is the name of the other language, on the header and in the footer.
  var GA = window.IH_LANG === 'ga';
  function langBtn(c) { return '<button type="button" class="' + c + '" data-lang="' + (GA ? 'en' : 'ga') + '" lang="' + (GA ? 'en' : 'ga') + '" data-noi18n aria-label="' + (GA ? 'Switch to English' : 'Athraigh go Gaeilge (Irish)') + '">' + (c ? (GA ? 'EN' : 'GA') : (GA ? 'English' : 'Gaeilge')) + '</button>'; }
  function setLang(l) {
    try { localStorage.setItem('ih:lang', l); } catch (e) { }
    var u = new URL(location.href); u.searchParams.delete('lang'); if (u.href === location.href) location.reload(); else location.replace(u.href);
  }
  // Irish names go into the data itself, so lists, initials and searches use them; en keeps the English name so a search finds either.
  function irish(d, N) {
    var ga = function (id, n) { return N.q[id] || (Object.prototype.hasOwnProperty.call(N.n, n) ? N.n[n] : null); };
    (function go(o) {
      if (!o || typeof o !== 'object') return;
      if (typeof o.n === 'string' && !o.u) { var g = ga(o.id || (/Q\d+/.exec(o.href || '') || [])[0], o.n); if (g) { o.en = o.n; o.n = g; } }
      (Array.isArray(o) ? o : Object.keys(o).map(function (k) { return o[k]; })).forEach(go);
    })(d);
    if (d.p && d.l && d.k) { d.p.concat(d.l).forEach(function (x) { var g = ga(x[1], x[0]); if (g) { x.en = x[0]; x[0] = g; } }); d.k.forEach(function (x) { var g = window.IH_TR ? IH_TR(x[1]) : x[1]; if (g !== x[1]) { x.en = x[1]; x[1] = g; } }); }
    if (d.pts) d.pts.forEach(function (x) { var g = ga((/Q\d+/.exec(x[6]) || [])[0], x[4]); if (g) { x.en = x[4]; x[4] = g; } });
    return d;
  }
  function has(o, q) { return fold(o.n + ' ' + (o.en || '')).indexOf(fold(q)) >= 0; }
  // The page's opening label, title and introduction become one full-width colour field; section pages get one of the era's pictures beside it.
  function heading(main, ERA, cur) {
    if (!main || cur === '') return;
    var box = document.createElement('div'), t = document.createElement('div'), el, first = ERA && ERA.nav[0][2] === cur;
    box.className = 'phead bleed'; t.className = 'ph-t'; box.appendChild(t);
    while ((el = main.firstElementChild) && (el.tagName === 'H1' || /\b(label|lede)\b/.test(el.className))) t.appendChild(el);
    if (!t.firstChild) return;
    if (ERA && !first) t.insertAdjacentHTML('afterbegin', '<a class="crumb" href="' + root + ERA.nav[0][0] + '">' + ERA.t + ', ' + ERA.yrs + '</a>');
    main.insertBefore(box, main.firstChild);
    var hub = main.querySelector('.hubimg img');
    if (hub) { headImg(decodeURIComponent((/FilePath\/([^?]+)/.exec(hub.src) || [])[1] || ''), hub.alt); main.querySelector('.hubimg').remove(); }
    if (!ERA) return;
    var st = document.createElement('nav'), at = main.querySelector('.ehero') || box; st.className = 'estrip bleed'; st.setAttribute('aria-label', ERA.yrs);
    st.innerHTML = '<div class="in">' + ERA.nav.map(function (n) { return '<a href="' + root + n[0] + '" data-k="' + n[2].replace(/^.*-/, '') + '"' + (n[2] === cur ? ' aria-current="page"' : '') + '>' + n[1] + '</a>'; }).join('') + '</div>';
    main.insertBefore(st, at.nextSibling);
    var on = st.querySelector('[aria-current]'), sc = st.firstChild; if (on) sc.scrollLeft = Math.max(0, on.offsetLeft - 40);
    var k = (/(timeline|people|sites|sources)$/.exec(cur) || [])[1];
    // Pages about one person, place or event bring their own picture.
    if (k && !document.getElementById('h')) { box.classList.add('pic', 'sect'); json('looks').then(function (L) {
      var e = L.eras[ERA.id], ps = Object.keys(e.parts).map(function (x) { return e.parts[x]; });
      setHead(k === 'people' && e.people ? e.people : k === 'timeline' ? ps[1] : k === 'sites' ? ps[0] : ps[ps.length - 1]);
    }).catch(function () { box.classList.remove('pic', 'sect'); }); }
  }
  // Pictures from data/looks.json: src = a file here, big = its larger Commons original for wide screens, cw = a Commons file loaded by the visitor's browser.
  function pic(o, w, alt) {
    var full = o.src ? root + o.src : thumb(o.cw, w || 1000);
    return '<img src="' + full + '"' + (o.big && w > 1000 ? ' srcset="' + full + ' ' + o.w + 'w, ' + thumb(decodeURIComponent(o.big), 1800) + ' 1800w" sizes="100vw"' : '') + ' alt="' + esc(alt === undefined ? o.cap : alt) + '" loading="lazy" style="object-position:' + (o.pos || 'center') + '" onerror="if(this.srcset){this.removeAttribute(\'srcset\')}else{this.remove()}">';
  }
  function cap(o) { return '<a href="' + esc(o.page) + '">' + esc(o.cap) + '</a>. <span>' + esc(o.by) + '</span>'; }
  function setHead(o) {
    var b = document.querySelector('.phead'); if (!b || b.querySelector('.ph-i')) return;
    b.classList.add('pic'); b.insertAdjacentHTML('beforeend', '<figure class="ph-i">' + pic(o, 1000).replace('loading="lazy" ', '') + '<figcaption>' + cap(o) + '</figcaption></figure>');
  }
  // The picture of the person, place or event a page is about, from Commons, beside its title.
  function headImg(file, alt) {
    var b = document.querySelector('.phead'); if (!file || !b || b.querySelector('.ph-i')) return;
    b.classList.add('pic', 'face');
    b.insertAdjacentHTML('beforeend', '<figure class="ph-i"><img src="' + thumb(file, 900) + '" alt="' + esc(alt || '') + '" onerror="var b=this.closest(\'.phead\');b.classList.remove(\'pic\',\'face\');this.closest(\'figure\').remove()"><figcaption><a href="https://commons.wikimedia.org/wiki/File:' + encodeURIComponent(file.replace(/ /g, '_')) + '">Image: Wikimedia Commons</a></figcaption></figure>');
  }
  // Counts on the gold strip of an era home: {timeline: 412, people: 899, ...}
  function counts(c) { Object.keys(c).forEach(function (k) { var a = document.querySelector('.estrip a[data-k="' + k + '"]'); if (a) a.insertAdjacentHTML('beforeend', '<b>' + c[k] + '</b>'); }); }
  // The parts of an era: picture and words in turn, each row a link. list: [{id, yrs, t, p, href, n}]
  function parts(el, era, list) {
    return json('looks').catch(function () { return null; }).then(function (L) {
      var P = L ? L.eras[era].parts : {};
      el.innerHTML = list.map(function (c) {
        var o = P[c.id];
        return '<a class="part" href="' + c.href + '"><figure><span class="plate" aria-hidden="true">' + esc(c.yrs.replace(/ .*?–/, '–')) + '</span>' + (o ? pic(o, 1000) : '') + '</figure><span class="sp-t"><span class="yrs">' + esc(c.yrs) + '</span><h3>' + esc(c.t) + '</h3><p>' + esc(c.p) + '</p>' + (c.n ? '<span>' + esc(c.n) + '</span>' : '') + (o ? '<small>' + esc(o.cap) + '</small>' : '') + '</span></a>';
      }).join('');
    });
  }
  function hero(el, era) { return json('looks').then(function (L) { var o = L.eras[era].hero; el.innerHTML = pic(o, 1800).replace('loading="lazy" ', 'fetchpriority="high" ') + '<figcaption>' + cap(o) + '</figcaption>'; }); }
  // The browser's own bars take the colour at the top of the page.
  function tint() {
    var m = document.querySelector('meta[name=theme-color]'), h = document.querySelector('header.site'); if (!m || !h) return;
    var c = getComputedStyle(h).backgroundColor; m.content = /rgba\(0, 0, 0, 0\)|transparent/.test(c) ? getComputedStyle(document.body).backgroundColor : c;
  }
  function shell(cur) {
    try { var t = localStorage.getItem('ih:theme'); if (t) document.documentElement.setAttribute('data-theme', t); } catch (e) { }
    var ERA = null; Object.keys(ERAS).forEach(function (k) { if (ERAS[k].nav.some(function (n) { return n[2] === cur; })) ERA = ERAS[k]; });
    var inEra = !!ERA;
    if (inEra) document.documentElement.setAttribute('data-era', ERA.id);
    document.documentElement.setAttribute('data-sect', cur || 'home');
    var main = document.querySelector('main');
    // Person and place pages across eras take the colour of the first era they belong to.
    if (!inEra) { var ch = main && main.querySelector('.erachip'), cm = ch && /([^\/]+)\/$/.exec(ch.getAttribute('href')); if (cm && ERAS[cm[1]]) document.documentElement.setAttribute('data-era', cm[1]); }
    var h = document.createElement('header'); h.className = 'site';
    h.innerHTML = '<a class="skip" href="#main">Skip to content</a><div class="in"><a class="brand" href="' + root + '">Ireland: a history</a><nav class="main" aria-label="Site">' +
      NAV.map(function (n) { return '<a href="' + root + n[0] + '"' + (n[0].replace('/', '') === cur ? ' aria-current="page"' : '') + '>' + n[1] + '</a>'; }).join('') + '</nav><div class="tools"><button type="button" class="sbtn" id="ihSearch" aria-haspopup="dialog" aria-label="Search people, places and dates"><svg viewBox="0 0 20 20" width="20" height="20" aria-hidden="true"><circle cx="8.5" cy="8.5" r="6" fill="none" stroke="currentColor" stroke-width="2"/><path d="M13 13l5 5" stroke="currentColor" stroke-width="2"/></svg><span>Search</span></button>' + langBtn('lbtn') + '<button type="button" class="tbtn" id="ihTheme2" aria-label="Switch light or dark"><svg viewBox="0 0 20 20" width="20" height="20" aria-hidden="true"><circle cx="10" cy="10" r="7" fill="none" stroke="currentColor" stroke-width="2"/><path d="M10 3a7 7 0 0 1 0 14z" fill="currentColor"/></svg></button></div></div>';
    document.body.insertBefore(h, document.body.firstChild);
    heading(main, ERA, cur);
    tint();
    document.getElementById('ihSearch').addEventListener('click', openSearch);
    if (document.querySelector('main .filters')) setTimeout(filterChips, 0);
    document.addEventListener('keydown', function (ev) { if (ev.key === '/' && !/INPUT|TEXTAREA|SELECT/.test((ev.target || {}).tagName || '')) { ev.preventDefault(); openSearch(); } });
    var f = document.createElement('footer'); f.className = 'site';
    f.innerHTML = '<div class="in"><div class="fb"><a class="brand" href="' + root + '">Ireland: a history</a>' +
      '<p>Every event, person and place in Irish history, each linked to its sources. Dates and descriptions from Wikidata and Wikipedia (CC BY-SA 4.0).</p>' +
      '<button type="button" id="ihTheme">Light / dark</button> ' + langBtn('') + '</div>' +
      '<nav aria-label="Eras"><h2>Eras</h2><ul>' + ALL.map(function (e) {
        return ERAS[e[0]] ? '<li><a href="' + root + e[0] + '/"><span>' + e[1] + '</span>' + e[2] + '</a></li>' : '<li class="soon"><span>' + e[1] + '</span>' + e[2] + ' <em>coming</em></li>';
      }).join('') + '</ul></nav>' +
      '<nav aria-label="About"><h2>About</h2><ul><li><a href="' + root + 'about/"' + (cur === 'about' ? ' aria-current="page"' : '') + '>About this site</a></li><li><a href="' + root + 'about/">Method and limits</a></li><li><a href="' + root + 'about/#credits">Image credits</a></li><li><a href="https://richardmcallister.app">More sites by Richard McAllister</a></li></ul></nav></div>';
    if (inEra) {
      var ix = ALL.map(function (e) { return e[0]; }).indexOf(ERA.id), openI = ALL.map(function (e, i) { return ERAS[e[0]] ? i : -1; }).filter(function (i) { return i >= 0; });
      var prev = openI.filter(function (i) { return i < ix; }).pop(), next = openI.filter(function (i) { return i > ix; })[0];
      var st = document.createElement('nav'); st.className = 'erastrip'; st.setAttribute('aria-label', 'Where this era sits');
      st.innerHTML = '<div class="bars">' + ALL.map(function (e, i) { var tt = e[1] + ' · ' + e[2]; return i === ix ? '<span class="on" title="' + tt + '"></span>' : ERAS[e[0]] ? '<a href="' + root + e[0] + '/" title="' + tt + '" aria-label="' + tt + '"></a>' : '<span title="' + tt + ' (to come)"></span>'; }).join('') + '</div>' +
        '<div class="nav">' + (prev !== undefined ? '<a href="' + root + ALL[prev][0] + '/">← ' + ALL[prev][2] + '</a>' : '<span></span>') + '<span class="here">' + ERA.yrs + ' · ' + ERA.t + '</span>' + (next !== undefined ? '<a href="' + root + ALL[next][0] + '/">' + ALL[next][2] + ' →</a>' : '<span></span>') + '</div>';
      document.body.appendChild(st);
    }
    var fe = document.getElementById('feature');
    if (fe && ERA) json('features').then(function (F) {
      var x = F[ERA.id]; if (!x) return;
      var base = root + ERA.id + '/', wl = 'https://en.wikipedia.org/wiki/' + encodeURIComponent(x.w.replace(/ /g, '_')), more = x.href ? base + x.href : wl;

      var st = '';
      if (x.story) {
        var lk = function (l) { return l.map(function (o) { return '<a href="' + base + o.href + '">' + esc(o.n) + '</a>'; }).join(' · '); };
        st = '<details class="fstory bleed" id="story"' + (location.hash === '#story' ? ' open' : ' hidden') + '><summary>The full story</summary><div class="fs-in"><div class="fs-text">' +
          x.story.map(function (s) { return '<h3>' + esc(s.h) + '</h3>' + s.p.map(function (q) { return '<p>' + esc(q) + '</p>'; }).join(''); }).join('') +
          (x.note ? '<p class="credit">' + esc(x.note) + '</p>' : '') + '</div><aside class="fs-side">' +
          (x.steps ? '<h3>Step by step</h3><ol class="fs-steps">' + x.steps.map(function (s) { return '<li><time>' + esc(s.d) + '</time>' + esc(s.t) + '</li>'; }).join('') + '</ol>' : '') +
          (x.people ? '<h3>People</h3><p class="fs-links">' + lk(x.people) + '</p>' : '') + (x.places ? '<h3>Places and records</h3><p class="fs-links">' + lk(x.places) + '</p>' : '') +
          (x.sources ? '<h3>Sources</h3><ul class="fs-src">' + x.sources.map(function (s) { return '<li><a href="' + esc(s.u) + '">' + esc(s.n) + '</a><small>' + esc(s.by) + '</small></li>'; }).join('') + '</ul>' : '') +
          '</aside></div></details>';
      }
      fe.innerHTML = '<section class="split bleed' + (x.img ? '' : ' noimg') + '" style="--c:var(--slate)" aria-labelledby="ftH">' + (x.img ? '<figure><img src="' + thumb(x.img, 1000) + '" alt="" loading="lazy" onerror="var f=this.closest(\'section\');if(f)f.classList.add(\'noimg\');this.closest(\'figure\').remove()"></figure>' : '') +
        '<div class="sp-t"><p class="kick">' + esc(x.kick) + '</p><h2 id="ftH">' + esc(x.t) + '</h2><p>' + esc(x.p) + '</p><div class="acts">' + (x.story ? '<a class="btn gold" href="#story">Read the full story</a><a class="tlink" href="' + more + '">Place page</a>' : '<a class="btn gold" href="' + more + '">Read more</a>') + '<a class="tlink" href="' + wl + '">Wikipedia</a></div>' +
        (x.img ? '<p class="cap"><a href="https://commons.wikimedia.org/wiki/File:' + encodeURIComponent(x.img.replace(/ /g, '_')) + '">Image: Wikimedia Commons</a></p>' : '') + '</div></section>' + st;
      var sb = fe.querySelector('.acts a[href="#story"]'), sd = document.getElementById('story');
      if (sb) sb.onclick = function (ev) { ev.preventDefault(); sd.hidden = false; sd.open = true; sd.scrollIntoView({ behavior: 'smooth' }); };
      if (location.hash === '#story' || location.hash === '#feature') (location.hash === '#story' && sd || fe).scrollIntoView();
    }).catch(function () { });
    document.body.appendChild(f);
    document.getElementById('ihTheme').onclick = function () {
      var d = document.documentElement, now = d.getAttribute('data-theme') || (matchMedia('(prefers-color-scheme:dark)').matches ? 'dark' : 'light');
      var nx = now === 'dark' ? 'light' : 'dark'; d.setAttribute('data-theme', nx); try { localStorage.setItem('ih:theme', nx); } catch (e) { } tint(); window.dispatchEvent(new Event('ih:theme'));
    };
    [].forEach.call(document.querySelectorAll('button[data-lang]'), function (b) { b.onclick = function () { setLang(b.dataset.lang); }; });
    document.getElementById('ihTheme2').onclick = function () { document.getElementById('ihTheme').click(); };
  }
  function cssVar(n) { return getComputedStyle(document.documentElement).getPropertyValue(n).trim(); }
  var cache = {};
  function json(name) { return cache[name] || (cache[name] = fetch(root + 'data/' + name + '.json').then(function (r) { if (!r.ok) throw new Error(name + ' ' + r.status); return r.json(); }).then(function (d) { return GA ? IH_GA.then(function (g) { return irish(d, g[1]); }, function () { return d; }) : d; })); }
  function fmtDate(d) {
    if (!d) return '';
    var p = d.split('-');
    if (p.length === 1) return p[0];
    if (p.length === 2) return MONTHS[+p[1] - 1] + ' ' + p[0];
    return (+p[2]) + ' ' + MONTHS[+p[1] - 1] + ' ' + p[0];
  }
  function fmtDay(d) { var p = d.split('-'); return p.length === 3 ? (+p[2]) + ' ' + MONTHS[+p[1] - 1].slice(0, 3) : p.length === 2 ? MONTHS[+p[1] - 1].slice(0, 3) : ''; }


  // Active filter chips with Clear all, on any page whose filters are .filters groups (selects, a search box, pressed buttons)
  function filterChips() {
    var main = document.querySelector('main'), box = document.createElement('div');
    box.className = 'fchips'; box.setAttribute('aria-live', 'polite');
    var fl = main.querySelectorAll('.filters'), last = fl[fl.length - 1], anchor = document.getElementById('count');
    if (anchor) anchor.parentNode.insertBefore(box, anchor); else last.parentNode.insertBefore(box, last.nextSibling);
    function active() {
      var out = [];
      [].forEach.call(main.querySelectorAll('.filters select'), function (s) { if (s.value) out.push({ t: (s.getAttribute('aria-label') || '') + ': ' + s.options[s.selectedIndex].text, clear: function () { s.value = ''; s.dispatchEvent(new Event('change', { bubbles: true })); } }); });
      [].forEach.call(main.querySelectorAll('.filters input[type=search]'), function (s) { if (s.value.trim()) out.push({ t: '“' + s.value.trim() + '”', clear: function () { s.value = ''; s.dispatchEvent(new Event('input', { bubbles: true })); } }); });
      [].forEach.call(main.querySelectorAll('.filters[role=group]'), function (g) { var b = g.querySelector('button[aria-pressed=true]'); if (b && b.dataset.v) out.push({ t: (g.getAttribute('aria-label') || '') + ': ' + b.textContent.replace(/\s*\(\d+\)$/, ''), clear: function () { var z = g.querySelector('button[data-v=""]'); if (z) z.click(); } }); });
      return out;
    }
    function draw() {
      var a = active();
      box.innerHTML = a.length ? a.map(function (x, i) { return '<button type="button" class="fchip" data-i="' + i + '" aria-label="Remove filter ' + esc(x.t) + '">' + esc(x.t) + ' <span aria-hidden="true">×</span></button>'; }).join('') + (a.length > 1 ? '<button type="button" class="fclear">Clear all</button>' : '') : '';
      box._a = a;
    }
    box.addEventListener('click', function (ev) {
      var b = ev.target.closest('button'); if (!b) return;
      if (b.classList.contains('fclear')) box._a.slice().reverse().forEach(function (x) { x.clear(); }); else box._a[+b.dataset.i].clear();
      setTimeout(draw, 0);
    });
    ['click', 'change', 'input'].forEach(function (k) { main.addEventListener(k, function (ev) { if (ev.target.closest('.filters')) setTimeout(draw, 0); }); });
    draw();
  }

  // Span of Irish history: two proportional strips (prehistory against recorded history, then AD 400 to today), each era a link
  function span(el, eras, opt) {
    opt = opt || {}; var now = new Date().getFullYear(), dk = function () { var t = document.documentElement.getAttribute('data-theme'); return t ? t === 'dark' : matchMedia('(prefers-color-scheme:dark)').matches; };
    if (!el.onTheme) { el.onTheme = true; window.addEventListener('ih:theme', function () { span(el, eras, opt); }); }
    function rng(e) { if (e.id === 'prehistory') return [-10500, 400]; var m = e.yrs.split('–'); return [+m[0], m[1] === 'today' ? now : +m[1]]; }
    function seg(e, a, b, lo, hi) { var w = (Math.min(b, hi) - Math.max(a, lo)) / (hi - lo) * 100; return '<a class="sp-seg' + (e.id === opt.cur ? ' cur' : '') + '" href="' + (opt.href ? opt.href(e) : root + e.id + '/') + '" style="flex:' + w.toFixed(3) + ' 0 0;--era:' + (dk() ? e.cd : e.c) + '" title="' + esc(e.t + ', ' + e.yrs) + '"><span>' + esc(e.t) + '</span></a>'; }
    var pre = eras[0], r0 = rng(pre), hist = eras.slice(1);
    var whole = seg(pre, r0[0], r0[1], -10500, now) + '<a class="sp-seg sp-rest" href="#sp2" style="flex:' + ((now - 400) / (now + 10500) * 100).toFixed(3) + ' 0 0" title="AD 400 to today, shown below"><span>400–today</span></a>';
    var rec = hist.map(function (e) { var r = rng(e); return seg(e, r[0], r[1], 400, now); }).join('');
    el.innerHTML = '<div class="sp-row"><span class="sp-lbl">c. 10500 BC</span><div class="sp-bar">' + whole + '</div><span class="sp-lbl">today</span></div>' +
      '<p class="sp-note">Prehistory covers about ' + Math.round((400 + 10500) / (now + 10500) * 100) + ' per cent of the time people have lived in Ireland. The nine eras of written history, AD 400 to today, drawn to the same scale as each other:</p>' +
      '<div class="sp-row" id="sp2"><span class="sp-lbl">400</span><div class="sp-bar sp-hist">' + rec + '</div><span class="sp-lbl">today</span></div>';
  }
  // Site search: people, places and key dates from every era (data/search.json, built by tools/build_index.py, loaded on first use)
  var SIX = null, sdlg = null;
  // Irish: a séimhiú doesn't count, so "Cluain Tarbh" finds "Cath Chluain Tarbh"
  function fold(s) { s = (s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase(); return window.IH_LANG === 'ga' ? s.replace(/(^|[^a-z])([bcdfgmpst])h/g, '$1$2') : s; }
  function openSearch() {
    if (!sdlg) {
      sdlg = document.createElement('div'); sdlg.className = 'sdlg'; sdlg.setAttribute('role', 'dialog'); sdlg.setAttribute('aria-modal', 'true'); sdlg.setAttribute('aria-label', 'Search');
      sdlg.innerHTML = '<div class="sbox"><div class="srow"><input type="search" id="sq" placeholder="Search people, places and dates in every era" autocomplete="off" aria-label="Search"><button type="button" class="sx" aria-label="Close">Close</button></div><div class="sres" id="sres" aria-live="polite"><p class="shint">Type a name, place or event. Press / to search from any page.</p></div></div>';
      document.body.appendChild(sdlg);
      var q = sdlg.querySelector('#sq'), close = function () { sdlg.hidden = true; document.body.classList.remove('snoscroll'); };
      sdlg.querySelector('.sx').addEventListener('click', close);
      sdlg.addEventListener('click', function (ev) { if (ev.target === sdlg) close(); });
      sdlg.addEventListener('keydown', function (ev) { if (ev.key === 'Escape') close(); if (ev.key === 'Enter') { var a = sdlg.querySelector('.sres a'); if (a) location.href = a.href; } });
      q.addEventListener('input', function () { runSearch(q.value); });
    }
    sdlg.hidden = false; document.body.classList.add('snoscroll'); var q = sdlg.querySelector('#sq'); q.focus(); q.select();
    if (!SIX) json('search').then(function (d) { SIX = d; d.p.forEach(function (x) { x.f = fold(x[0] + (x.en ? ' ' + x.en : '')); }); d.l.forEach(function (x) { x.f = fold(x[0] + (x.en ? ' ' + x.en : '')); }); d.k.forEach(function (x) { x.f = fold(x[1] + (x.en ? ' ' + x.en : '')); }); runSearch(q.value); });
  }
  function runSearch(v) {
    var out = document.getElementById('sres'); if (!SIX) { out.innerHTML = '<p class="shint">Loading the index…</p>'; return; }
    var w = fold(v).trim().split(/\s+/).filter(Boolean); if (!w.length || w.join('').length < 2) { out.innerHTML = '<p class="shint">Type a name, place or event. Press / to search from any page.</p>'; return; }
    function hit(f) { return w.every(function (t) { return f.indexOf(t) >= 0; }); }
    function score(f) { return (f.indexOf(w[0]) === 0 ? 0 : 1) + f.length / 1000; }
    var era = function (ix) { return ix.map(function (i) { return SIX.eras[i][1]; }).join(' · '); };
    var P = SIX.p.filter(function (x) { return hit(x.f); }).sort(function (a, b) { return score(a.f) - score(b.f) || b[3].length - a[3].length; }).slice(0, 8);
    var L = SIX.l.filter(function (x) { return hit(x.f); }).sort(function (a, b) { return score(a.f) - score(b.f); }).slice(0, 6);
    var K = SIX.k.filter(function (x) { return hit(x.f); }).slice(0, 6);
    var h = '';
    if (P.length) h += '<h3>People</h3><ul>' + P.map(function (x) { return '<li><a href="' + root + 'p/' + x[1] + '/"><b>' + esc(x[0]) + '</b><small>' + esc((x[2] ? x[2] + ' · ' : '') + era(x[3])) + '</small></a></li>'; }).join('') + '</ul>';
    if (L.length) h += '<h3>Places and records</h3><ul>' + L.map(function (x) { return '<li><a href="' + root + 'pl/' + x[1] + '/"><b>' + esc(x[0]) + '</b><small>' + esc((x[2] ? x[2] + ' · ' : '') + era(x[3])) + '</small></a></li>'; }).join('') + '</ul>';
    if (K.length) h += '<h3>Key dates</h3><ul>' + K.map(function (x) { return '<li><a href="' + (x[2] ? root + x[2] : root + 'turning-points/') + '"><b>' + esc(x[1]) + '</b><small>' + esc(x[0] + ' · ' + SIX.eras[x[3]][1]) + '</small></a></li>'; }).join('') + '</ul>';
    out.innerHTML = h || '<p class="shint">Nothing found for “' + esc(v) + '”.</p>';
  }
  function evHref(e) { return root + 'event/?id=' + encodeURIComponent(e.id); }
  function pHref(p) { return root + 'person/?id=' + encodeURIComponent(p.id); }
  // On this day: rows are {m:1-12, dd:1-31, y, html}. Shows today's rows; if there are none, the next date that has any.
  var MN = ['January','February','March','April','May','June','July','August','September','October','November','December'];
  function dayOf(s) {
    var m = /^(\d{4})-(\d\d)-(\d\d)$/.exec(s || ''); if (m) return [+m[2], +m[3]];
    m = /\b(\d{1,2})\s+(January|February|March|April|May|June|July|August|September|October|November|December)\b/.exec(s || '') || /\b(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2})\b(?!\d)/.exec(s || '');
    if (!m) return null;
    return isNaN(+m[1]) ? [MN.indexOf(m[1]) + 1, +m[2]] : [MN.indexOf(m[2]) + 1, +m[1]];
  }
  function otd(rows) {
    var now = new Date(), probe = new Date(2000, now.getMonth(), now.getDate());
    for (var i = 0; i < 366; i++) {
      var mo = probe.getMonth() + 1, dd = probe.getDate();
      var hit = rows.filter(function (r) { return r.m === mo && r.dd === dd; }).sort(function (a, b) { return a.y - b.y; });
      if (hit.length) return { hit: hit, html: hit.map(function (r) { return r.html; }).join(''), note: i === 0 ? '' : 'Nothing on record for ' + now.getDate() + ' ' + MN[now.getMonth()] + '. The next date with an entry is ' + dd + ' ' + MN[mo - 1] + '.' };
      probe.setDate(probe.getDate() + 1);
    }
    return { hit: [], html: '<li>Nothing on record.</li>', note: '' };
  }
  // Year ruler: one bar per year (or month), height = entries; key dates marked; parts shaded; a bar jumps to its heading.
  // o = {keys: [..in order], counts: {key:n}, marks: {key:1}, bands: [{a:key, b:key, t:label}], id: key->element id, label: key->text, tick: key->tick text or ''}
  function ruler(el, o) {
    el.style.setProperty('--n', o.keys.length);
    var max = 1; o.keys.forEach(function (k) { max = Math.max(max, o.counts[k] || 0); });
    var bi = function (k) { for (var i = 0; i < o.bands.length; i++) if (k >= o.bands[i].a && k <= o.bands[i].b) return i; return -1; };
    var h = '<div class="rl-in" style="grid-template-columns:repeat(' + o.keys.length + ',minmax(2px,1fr))">';
    o.keys.forEach(function (k) {
      var n = o.counts[k] || 0, b = bi(k), ht = n ? Math.max(3, Math.round(44 * Math.sqrt(n / max))) : 0, tk = o.tick(k);
      h += '<button type="button" class="rl-b' + (b % 2 ? ' odd' : '') + (n ? '' : ' none') + '" data-k="' + k + '"' + (n ? '' : ' tabindex="-1" disabled') + (o.items ? ' data-t="' : ' title="') + esc(o.label(k)) + ': ' + n + (n === 1 ? ' entry' : ' entries') + (o.marks[k] ? ' · key date' : '') + '" aria-label="' + esc(o.label(k)) + ', ' + n + ' entries">' +
        (o.marks[k] ? '<i class="rl-m"></i>' : '') + '<span style="height:' + ht + 'px"></span>' + (tk ? '<em>' + esc(tk) + '</em>' : '') + '</button>';
    });
    h += '</div><div class="rl-bands" style="grid-template-columns:repeat(' + o.keys.length + ',minmax(2px,1fr))">' + o.bands.map(function (b, i) {
      var s = o.keys.indexOf(b.a), e = o.keys.indexOf(b.b); if (s < 0 || e < 0) return '';
      return '<span class="' + (i % 2 ? 'odd' : '') + '" style="grid-column:' + (s + 1) + '/' + (e + 2) + '">' + esc(b.t) + '</span>';
    }).join('') + '</div>';
    el.innerHTML = h;
    if (o.items) {
      var tip = document.getElementById('rlTip');
      if (!tip) { tip = document.createElement('div'); tip.id = 'rlTip'; tip.className = 'rl-tip'; tip.setAttribute('role', 'tooltip'); document.body.appendChild(tip); }
      var show = function (b) {
        var k = b.dataset.k, its = o.items[k] || [], n = o.counts[k] || 0; if (!n) { tip.hidden = true; return; }
        tip.innerHTML = '<b>' + esc(o.label(k)) + '</b><small>' + n + (n === 1 ? ' entry' : ' entries') + '</small><ul>' + its.slice(0, 5).map(function (x) {
          return '<li' + (x.k ? ' class="key"' : '') + '>' + esc(x.t.length > 110 ? x.t.slice(0, 107) + '…' : x.t) + '</li>'; }).join('') + '</ul>' +
          (its.length > 5 ? '<small>and ' + (its.length - 5) + ' more. Click to see them.</small>' : '<small>Click to jump to the list.</small>');
        tip.hidden = false;
        var r = b.getBoundingClientRect(), w = Math.min(320, innerWidth - 16), x = Math.max(8, Math.min(innerWidth - w - 8, r.left + r.width / 2 - w / 2));
        tip.style.width = w + 'px'; tip.style.left = x + 'px';
        var th = tip.offsetHeight, y = r.top - th - 8; if (y < 8) y = r.bottom + 8;
        tip.style.top = y + 'px';
      };
      var hide = function () { tip.hidden = true; };
      el.onmouseover = function (ev) { var b = ev.target.closest('.rl-b'); if (b && matchMedia('(hover:hover)').matches) show(b); };
      el.onmouseleave = hide; el.onscroll = hide;
      el.addEventListener('focusin', function (ev) { var b = ev.target.closest('.rl-b'); if (b) show(b); });
      el.addEventListener('focusout', hide);
      addEventListener('scroll', hide, { passive: true });
    }
    el.onclick = function (ev) {
      var b = ev.target.closest('.rl-b'); if (!b || b.disabled) return;
      var tp = document.getElementById('rlTip'); if (tp) tp.hidden = true;
      var t = document.getElementById(o.id(b.dataset.k)); if (t) t.scrollIntoView({ behavior: 'smooth', block: 'start' });
    };
  }
  function evRow(e, full) {
    return '<li' + (full ? ' class="full"' : '') + '><time datetime="' + esc(e.d) + '">' + esc(full ? fmtDate(e.d) : fmtDay(e.d)) + '</time><div><a href="' + evHref(e) + '">' + esc(e.t) + '</a>' +
      (e.k && KINDS[e.k] ? '<span class="tag">' + KINDS[e.k] + '</span>' : '') + (e.desc ? '<span class="sub">' + esc(e.desc) + '</span>' : '') + '</div></li>';
  }
  function thumb(file, w) { return 'https://commons.wikimedia.org/wiki/Special:FilePath/' + encodeURIComponent(file) + '?width=' + (w || 330); }
  function initials(n) { return n.split(/\s+/).map(function (x) { return x[0]; }).slice(0, 2).join(''); }
  function life(p) { return (p.b ? p.b.slice(0, 4) : '?') + '–' + (p.dd ? p.dd.slice(0, 4) : ''); }
  function pCard(p) {
    return '<a class="pcard" href="' + pHref(p) + '">' + '<span class="ph" aria-hidden="true">' + esc(initials(p.n)) + (p.img ? '<img loading="lazy" width="54" height="54" alt="" src="' + thumb(p.img, 120) + '" onerror="this.remove()">' : '') + '</span>' +
      '<span><b>' + esc(p.n) + '</b><span>' + esc(life(p)) + (p.desc ? ' · ' + esc(p.desc) : '') + '</span></span></a>';
  }
  // A portrait on the dark wall; without one, the initials stand in.
  function wCard(p, href) {
    var l = p.life !== undefined ? p.life : p.b || p.dd ? life(p) : '';
    return '<a class="wcard" href="' + href + '"><span class="wp" aria-hidden="true">' + esc(initials(p.n.replace(/^(Saint|St\.?) /, ''))) + (p.img ? '<img loading="lazy" alt="" src="' + thumb(p.img, 500) + '" onerror="this.remove()">' : '') + '</span><span class="wt">' + (l ? '<i>' + esc(l) + '</i>' : '') + '<b>' + esc(p.n) + '</b>' + (p.desc ? '<small>' + esc(p.desc) + '</small>' : '') + '</span></a>';
  }
  // People pages: everyone with a portrait first, as a wall (#list), the rest as a list of names (#names). n = portraits shown; four names to each.
  function folk(rows, n, href) {
    var a = rows.filter(function (p) { return p.img; }), b = rows.filter(function (p) { return !p.img; }), nm = document.getElementById('names');
    document.getElementById('list').innerHTML = a.slice(0, n).map(function (p) { return wCard(p, href(p)); }).join('');
    nm.innerHTML = b.slice(0, n * 4).map(function (p) { var l = p.life !== undefined ? p.life : p.b || p.dd ? life(p) : ''; return '<li><a href="' + href(p) + '"><b>' + esc(p.n) + '</b><span>' + esc(l) + (p.desc ? (l ? ' · ' : '') + esc(p.desc) : '') + '</span></a></li>'; }).join('');
    document.getElementById('nh').hidden = !b.length;
    document.getElementById('more').hidden = a.length <= n && b.length <= n * 4;
  }
  /* Wikipedia lead paragraph, fetched in the visitor's browser and credited. */
  function wikiLead(title, el, noimg) {
    if (!title) return;
    var get = function (l, t) { return fetch('https://' + l + '.wikipedia.org/api/rest_v1/page/summary/' + encodeURIComponent(t.replace(/ /g, '_'))).then(function (r) { return r.ok ? r.json() : null; }).then(function (d) { return d && d.extract ? d : null; }); };
    var put = function (d, l) {
      if (!d) return;
      if (!noimg && !document.querySelector('.ph-i') && el.closest('.two') && d.originalimage && /\/commons\//.test(d.originalimage.source)) headImg(decodeURIComponent(d.originalimage.source.replace(/^.*\/commons\/(?:thumb\/)?\w\/\w\w\//, '').split('/')[0].split('?')[0]), title);
      var img = !noimg && !(el.closest('.two') && document.querySelector('.ph-i')) && d.thumbnail && d.originalimage ? '<img class="hero-img" alt="" src="' + esc(d.thumbnail.source.replace(/\/\d+px-/, '/500px-')) + '" style="max-width:330px;float:right;margin:0 0 10px 16px">' : '';
      var a = '<a href="' + esc(d.content_urls.desktop.page) + '">';
      el.innerHTML = '<div data-noi18n>' + img + '<p lang="' + l + '">' + esc(d.extract) + '</p><p class="credit">' + (GA ?
        'Téacs ' + (img ? 'agus íomhá ' : '') + 'ó ' + a + (l === 'ga' ? 'Vicipéid' : 'Wikipedia') + ': ' + esc(d.title) + '</a>' + (l === 'ga' ? '' : ' (Béarla)') + ', CC BY-SA 4.0' + (img ? ' (ceadúnas na híomhá ar leathanach an chomhaid)' : '') + '.' :
        'Text ' + (img ? 'and image ' : '') + 'from ' + a + 'Wikipedia: ' + esc(d.title) + '</a>, CC BY-SA 4.0' + (img ? ' (image licence on its file page)' : '') + '.') + '</p></div>';
    };
    var en = function () { return get('en', title).then(function (d) { put(d, 'en'); }); };
    // In Irish: the Irish Wikipedia's article where there is one, else the English one.
    (GA ? IH_GA.then(function (g) { var t = g[1].w[title]; return t ? get('ga', t).catch(function () { }).then(function (d) { return d ? put(d, 'ga') : en(); }) : en(); }, en) : en()).catch(function () { });
  }
  function qs(k) { return new URLSearchParams(location.search).get(k); }

  /* Film and sound: lazy YouTube players (archives' own channels), native audio (public-domain recordings), link cards (RTÉ, IFI). */
  var MED = {
    card: function (m, big) {
      var cap = '<figcaption><span class="md">' + esc(m.d) + '</span><b>' + esc(m.t) + '</b>' + (m.p ? '<span class="mp">' + esc(m.p) + '</span>' : '');
      if (m.k === 'yt') return '<figure class="mclip' + (big ? ' big' : '') + '" data-yt="' + esc(m.id) + '"><button type="button" class="mplay" aria-label="Play: ' + esc(m.t) + '"><img loading="lazy" alt="" src="https://i.ytimg.com/vi/' + esc(m.id) + '/hqdefault.jpg"><span class="mbtn" aria-hidden="true"></span></button>' +
        cap + '<span class="ms">' + esc(m.by) + ' · <a href="https://www.youtube.com/watch?v=' + esc(m.id) + '">YouTube ↗</a>' + (m.also ? ' · <a href="' + esc(m.also) + '">Also at ' + (/ifiarchive/.test(m.also) ? 'IFI Archive Player' : 'RTÉ Archives') + ' ↗</a>' : '') + '</span></figcaption></figure>';
      if (m.k === 'ia') return '<figure class="mclip snd' + (big ? ' big' : '') + '"><div class="mdisc" aria-hidden="true"><i></i></div>' + cap +
        '<audio controls preload="none" src="https://archive.org/download/' + esc(m.id) + '/' + esc(m.file) + '"></audio><span class="ms">' + esc(m.by) + ' · <a href="https://archive.org/details/' + esc(m.id) + '">Source ↗</a></span></figcaption></figure>';
      return '<figure class="mclip lnk' + (m.f === 'sound' ? ' snd' : '') + (m.w ? ' hasph' : '') + '"' + (m.w ? ' data-w="' + esc(m.w.join('|')) + '"' : '') + '><a class="mlink" href="' + esc(m.u) + '"><span class="mph" aria-hidden="true"></span><span class="mbtn" aria-hidden="true"></span><span class="mgo">' + (m.f === 'sound' ? 'Listen' : 'Watch') + ' at ' + esc(m.by) + ' ↗</span></a>' + cap + '<span class="ms">' + esc(m.by) + ' (opens their site)<span class="mpc"></span></span></figcaption></figure>';
    },
    photos: function (root) {
      root.querySelectorAll('.mclip.hasph:not(.phd)').forEach(function (f) {
        f.classList.add('phd');
        var ws = f.getAttribute('data-w').split('|');
        (function next(i) {
          if (i >= ws.length) return;
          var w = ws[i]; MED.cache = MED.cache || {};
          var p = MED.cache[w] || (MED.cache[w] = fetch('https://en.wikipedia.org/api/rest_v1/page/summary/' + encodeURIComponent(w.replace(/ /g, '_'))).then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; }));
          p.then(function (d) {
            if (!d || !d.thumbnail || /\/wikipedia\/en\//.test(d.thumbnail.source)) return next(i + 1); /* en-only files are usually non-free */
            var src = d.thumbnail.source.replace(/\/\d+px-/, '/640px-');
            f.querySelector('.mph').innerHTML = '<img loading="lazy" alt="" src="' + esc(src) + '" onerror="this.remove()">';
            f.querySelector('.mpc').innerHTML = '<br>Photo, not from the clip: <a href="' + esc(d.content_urls.desktop.page) + '">Wikipedia, ' + esc(d.title) + '</a> (licence on the file page)';
          });
        })(0);
      });
    },
    bind: function (root) {
      MED.photos(root);
      if (root.__mb) { return; } root.__mb = 1;
      new MutationObserver(function () { MED.photos(root); }).observe(root, { childList: true, subtree: true });
      root.addEventListener('click', function (ev) {
        var b = ev.target.closest('.mplay'); if (!b) return;
        var f = b.closest('.mclip'), id = f.getAttribute('data-yt');
        document.querySelectorAll('.mclip.on').forEach(function (o) { if (o !== f && o.__btn) { o.querySelector('.mframe').replaceWith(o.__btn); o.classList.remove('on'); } });
        f.__btn = b; f.classList.add('on');
        var w = document.createElement('div'); w.className = 'mframe';
        w.innerHTML = '<iframe src="https://www.youtube-nocookie.com/embed/' + encodeURIComponent(id) + '?autoplay=1&rel=0&playsinline=1" title="' + esc(f.querySelector('b').textContent) + '" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe>';
        b.replaceWith(w);
      });
      root.addEventListener('play', function (ev) { document.querySelectorAll('audio').forEach(function (a) { if (a !== ev.target) a.pause(); }); }, true);
    },
    /* Era-home section: el gets heading, kind filter and a grid; shows 9 then "Show all". */
    section: function (el, era) {
      return json('media').then(function (d) {
        var all = d.items.filter(function (m) { return m.e === era; }); if (!all.length) { el.hidden = true; return; }
        var nf = all.filter(function (m) { return m.f === 'film'; }).length, ns = all.length - nf, kind = '', open = false;
        el.innerHTML = '<h2 id="mediaH">Film and sound</h2><p class="credit">' + (nf ? 'Newsreel and television footage plays here from the archives’ own YouTube channels (British Pathé, the BFI, AP Archive, Reuters, British Movietone); RTÉ and IFI clips open on their sites. ' : '') + (ns ? 'Recordings are public-domain discs from the Library of Congress National Jukebox and the Internet Archive. ' : '') + 'Dates are the archives’ own; captions are ours. <a href="' + root + 'film/?e=' + era + '">Every era’s film and sound</a></p>' +
          (nf && ns ? '<div class="filters mk" role="group" aria-label="Show"><button type="button" class="chip" aria-pressed="true" data-k="">All ' + all.length + '</button><button type="button" class="chip" aria-pressed="false" data-k="film">Film ' + nf + '</button><button type="button" class="chip" aria-pressed="false" data-k="sound">Sound ' + ns + '</button></div>' : '') +
          '<div class="mgrid"></div><p class="mmore" hidden><button type="button" class="btn">Show all</button></p>';
        var g = el.querySelector('.mgrid'), more = el.querySelector('.mmore');
        function draw() {
          var l = all.filter(function (m) { return !kind || m.f === kind; });
          g.innerHTML = (open ? l : l.slice(0, 9)).map(function (m) { return MED.card(m); }).join('');
          more.hidden = open || l.length <= 9; more.querySelector('button').textContent = 'Show all ' + l.length;
        }
        el.addEventListener('click', function (ev) {
          var c = ev.target.closest('.mk .chip'); if (c) { kind = c.getAttribute('data-k'); el.querySelectorAll('.mk .chip').forEach(function (x) { x.setAttribute('aria-pressed', x === c ? 'true' : 'false'); }); draw(); }
          if (ev.target.closest('.mmore button')) { open = true; draw(); }
        });
        draw(); MED.bind(el);
      }).catch(function () { el.hidden = true; });
    }
  };
  /* Map popup: photo (credited on the page it opens), linked name, kind and date, one line. o: {img, href, n, meta, desc} */
  function pop(o) {
    return '<div class="mpop">' + (o.img ? '<img alt="" src="' + thumb(o.img, 330) + '" onerror="this.remove()">' : '') + '<b><a href="' + o.href + '">' + esc(o.n) + '</a></b><small>' + esc(o.meta) + '</small>' + (o.desc ? '<p>' + esc(o.desc) + '</p>' : '') + '</div>';
  }
  return { pic: pic, cap: cap, headImg: headImg, counts: counts, parts: parts, hero: hero, folk: folk, wCard: wCard, media: MED, pop: pop, shell: shell, json: json, esc: esc, fmtDate: fmtDate, fmtDay: fmtDay, evRow: evRow, ruler: ruler, otd: otd, dayOf: dayOf, pCard: pCard, evHref: evHref, pHref: pHref, wikiLead: wikiLead, has: has, fold: fold, GA: GA, qs: qs, span: span, KINDS: KINDS, MONTHS: MONTHS, cssVar: cssVar, ERAS: ERAS, thumb: thumb, life: life, root: root };
})();
