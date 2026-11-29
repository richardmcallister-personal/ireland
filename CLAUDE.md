# Ireland 1912–1923 — working notes for Claude

Richard's Irish history site. First slice: the revolutionary decade, 1912 to 1923. The aim is the best-connected
index to the period (one page per event and person, one timeline, one map, every page linked to its sources),
then widen period by period. Modelled on manutd.wiki's working pattern, with its own design.

## Layout

```
site/                 the site, served as static assets (no Hugo, no Worker script yet)
site/ih.css ih.js     shared tokens + shell (IH.shell, IH.json, IH.evRow, IH.pCard, IH.wikiLead)
site/data/            events.json, people.json (built) · chapters.json, sources.json (hand-written)
site/<page>/index.html  timeline, event (?id=), people, person (?id=), map, sources, about
tools/                Python builders; tools/update.sh runs them in order
tools/data/anchors.json  70 hand-entered turning points (date, title, article, place)
wrangler.jsonc        assets-only config
```

## Data rules

- Every event carries `ds`: `hand` (anchors.json), `wd` (Wikidata date), `text` (date read from the article intro,
  strict event titles only), `year` (entry from Wikipedia's "<year> in Ireland", credited on the page via `src`).
- People come from Wikipedia categories; kept only if born 1820–1908 and alive in 1912. `r` = roles from categories.
- "People mentioned" = the article or entry links to that person. Never present it as participation.
- Wikipedia lead text and portraits are fetched in the visitor's browser and credited; they are not stored.
- External archives (DIB, BMH, census, Dúchas …) are linked, never copied. Check a collection's terms before
  storing anything from it.
- Contested events: state what happened and when, neutral wording, source on the page. No unsourced casualty figures.
- Wikimedia rate-limits this kind of container hard. Use tools/wd.py (curl, contact user agent, retries); never spoof
  a browser. Everything is cached in tools/data/cache.

## Design

Tokens in `ih.css` `:root` (`--bg --paper --ink --muted --rule --accent --tint --band --mark`), dark variants below.
Never hard-code a colour in a page (the map markers are the one exception to fix). Serif headings, system body text,
44px tap targets, sentence case.

## Checks before pushing

`node --check` each page's last script block and `site/ih.js`; load every page at 1280 and 390, light and dark:
no page errors, no horizontal overflow.

## Richard's preferences

Concise, plain words. Decimal point is `.`; no thousands separators. He checks on an iPhone and a Mac in Chrome.
