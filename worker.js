// One job: old.irishhistory.app shows the site as it was before the picture-led redesign (27 Dec 2026).
// Those files are a frozen copy in site/_old/. The person and place pages (p/, pl/) are shared: they load
// ih.css and ih.js by path, so on the old address they get the old ones. irishhistory.app is served as plain files.
const OLD = 'old.irishhistory.app';

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (url.hostname !== OLD) {
      if (/^\/_old(\/|$)/.test(url.pathname)) return Response.redirect('https://' + OLD + (url.pathname.slice(5) || '/') + url.search, 301);
      return env.ASSETS.fetch(req);
    }
    const era = /^\/1912-1923\/([a-z]+)(\/.*)?$/.exec(url.pathname);
    if (era) return Response.redirect(url.origin + '/' + era[1] + (era[2] || '/') + url.search, 302);
    const at = p => env.ASSETS.fetch(new Request(url.origin + p + url.search, req));
    const old = await at('/_old' + url.pathname);
    let res = old;
    if (old.status === 404) { const now = await at(url.pathname); if (now.status !== 404) res = now; }
    res = new Response(res.body, res);
    const to = res.headers.get('Location');
    if (to) res.headers.set('Location', to.replace(/^(https?:\/\/[^/]+)?\/_old(?=\/)/, ''));
    res.headers.set('X-Robots-Tag', 'noindex'); // only the current site belongs in search
    return res;
  },
};
