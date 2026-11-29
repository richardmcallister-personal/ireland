# Ireland: a history, indexed — working notes for Claude

Richard's Irish history site. It will cover all of Irish history in ten eras (site/data/eras.json); the first open
era is the revolutionary decade, 1912 to 1923. The aim is the best-connected index (one page per event and person,
one timeline, one map, every page linked to its sources), widened era by era. Modelled on manutd.wiki's working pattern, with its own design.

## Layout

```
site/                 the site, served as static assets (no Hugo, no Worker script yet)
site/ih.css ih.js     shared tokens + shell (IH.shell, IH.json, IH.evRow, IH.pCard, IH.wikiLead)
site/data/            events.json, people.json (built) · chapters.json, sources.json (hand-written)
site/index.html       whole-history home: hero + ten era cards from eras.json
site/1912-1923/       era home (stats, on this day, nine parts, turning points)
site/<page>/index.html  timeline, event (?id=), people, person (?id=), map, sources (all still 1912–1923 only), about
site/img/ site/fonts/ era images (Wikimedia Commons, credited in eras.json) · self-hosted fonts (@fontsource, OFL)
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

Chosen 29 Nov 2026 from the Design canvas (board E): one shell for every era, imagery-led, one colour per era.
Limestone ground, ink band, index cards (square, offset shadow), Playfair Display 900 headings, Oswald letterspaced
labels, Source Serif 4 body; all three self-hosted. Tokens in `ih.css` `:root` (`--bg --paper --ink --muted --rule
--shadow --accent --accent-ink --tint --band --on-band --mark --gold`), dark variants below. `--accent` is the era
colour: `IH.shell(cur)` sets `data-era` on `<html>` for era pages and `ih.css` has one colour block per open era
(light `c`, dark `cd` from eras.json). Never hard-code a colour in a page. Every image needs its credit in eras.json;
the about page lists them. Period-specific heading faces per era (broadside for 1912–1923, uncial for Early
Christian) were discussed but are not built. 44px tap targets, sentence case.

## Checks before pushing

`node --check` each page's last script block and `site/ih.js`; load every page at 1280 and 390, light and dark:
no page errors, no horizontal overflow.

## Richard's preferences

Concise, plain words. Decimal point is `.`; no thousands separators. He checks on an iPhone and a Mac in Chrome.
