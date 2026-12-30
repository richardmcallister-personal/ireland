# Ireland: a history, indexed — working notes for Claude

Richard's Irish history site. It will cover all of Irish history in ten eras (site/data/eras.json); the site is
live at https://irishhistory.app (Cloudflare custom domain on the `ireland` Worker; workers.dev is off). The aim is the best-connected index (one page per event and person,
one timeline, one map, every page linked to its sources), widened era by era. Modelled on manutd.wiki's working pattern, with its own design.

## Layout

```
site/                 the site, served as static assets (no Hugo, no Worker script yet)
site/ih.css ih.js     shared tokens + shell (IH.shell, IH.json, IH.evRow, IH.pCard, IH.wikiLead)
site/data/            events.json, people.json (built) · chapters.json, sources.json (hand-written)
site/index.html       whole-history home: hero + ten era cards from eras.json
site/1912-1923/       era home (stats, on this day, nine parts, turning points)
site/erakit.js        ERAKIT(era): site card, person card, key-date row, links; used by every era but 1912–1923
Timelines: IH.ruler draws the year ruler (bar per year; key dates; parts; hover popup) above each era list. The 1912–1923 timeline
(site/timeline/) instead has a decade navigator (a button per year with month bars and key-date diamonds, counts follow theme
and search), theme chips, search (names, places, people), and the list beside a sticky context panel (desktop only; phones link straight to the event page).
site/prehistory/      Prehistory era: index, timeline/, sites/, site/ (?id=), map/, sources/
site/early-christian/ Early Christian era (400–795): the same pages plus people/ and person/ (?id=)
site/viking-age/      Viking age era (795–1169): same page set as early-christian (generated from it, then reworded)
site/normans/         Normans and Gaelic lordships era (1169–1534): same page set, generated from viking-age then reworded
site/conquest/        Conquest and plantation era (1534–1691): same page set, generated from normans then reworded
site/two-states/  Two states (1923–1968): generated from ascendancy, plus politics and film sections
site/troubles/  Troubles and peace (1968–today): generated from two-states
site/ascendancy/ site/famine/  Ascendancy and Union (1691–1845), Famine to Home Rule (1845–1912): generated from conquest by tools/make_era_pages.py
site/data/ascendancy/ site/data/famine/  events.json, people.json, sites.json (built) · periods, milestones, sources (hand-written)
site/data/features.json  one "Start here" story per era (hand-written)
site/data/conquest/   events.json, people.json, sites.json (built) · periods, milestones, sources (hand-written)
site/data/normans/    events.json, people.json, sites.json (built) · periods, milestones, sources (hand-written)
site/data/viking-age/ events.json, people.json, sites.json (built) · periods, milestones, sources (hand-written)
site/data/early-christian/ events.json, people.json, sites.json (built) · periods, milestones, sources (hand-written)
site/data/prehistory/ sites.json (built) · periods.json, milestones.json, sources.json (hand-written)
site/<page>/index.html  timeline, event (?id=), people, person (?id=), map, sources (all still 1912–1923 only), about
site/img/ site/fonts/ era images (Wikimedia Commons, credited in eras.json) · self-hosted fonts (@fontsource, OFL)
site/turning-points/  every era's key dates in one timeline (data/turning.json)
site/atlas/           all-eras map (header "Map"): every mapped place and 1912–1923 event from data/atlas.json (built by
                      build_index.py), a year slider under the map (Play, era jumps, All dates, ?y=YEAR); points dated to a
                      period or century show for all of it; the window widens with distance from today
                      Opens at 1014 (`go()`), not on every point. Its base is our own plain map, no borders, roads or modern
                      names: land.json and relief.webp from tools/basemap.py (run by hand), coloured by `.bm-*` in ih.css.
                      The era maps still use OpenStreetMap tiles. Popups on every map: IH.pop.
site/film/            Film and sound (header): every clip in data/media.json by era, era and film/sound filters (?e= ?k=)
                      With all eras showing, each era lists six clips (three on phones) and "Show all"; one era lists all
site/old-maps/        Old maps (30 Dec 2026): ten maps of Ireland, 1598 to 1893, from data/oldmaps.json (hand-written; Irish in text.tsv, where = map).
                      ?m=<id> opens one: our 1500 px copy (img/maps/) with 512 px tiles from the Library of Congress IIIF server on top,
                      loaded by the visitor. `look` = places to fly to, as fractions of the scan. Three era homes show one (.om-era).
                      Only scans the Library marks free to use and reuse. Say what is on the map; check it on the scan first.
site/adoption/        History of adoption (30 Dec 2026). UNLISTED at Richard's wish: noindex, no link from any page, menu, search, sitemap or
                      robots.txt; keep it that way. See "Adoption section" below.
site/p/<Q>/ site/pl/<Q>/  static person and place pages joining every era (built, about 7900; do not edit by hand)
site/404.html sitemap.xml robots.txt  404 page (wrangler not_found_handling) and search-engine files (sitemap built)
tools/build_media.py  data/media.json from tools/data/media/clips.tsv (YouTube), audio.tsv (sound) and the era films.json links
tools/build_index.py  run after any era build: data/otd/MM.json (home On this day), turning.json, search.json, p/, pl/, sitemap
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

## Prehistory rules

- No calendar dates. Milestones carry a display label `d` (a range or "c.") and a sort number `y`; every date must
  be supported by the intro of the linked article (tools/data/prehistory/intros.json holds the text checked).
- Sites: tools/pre_fetch.py (categories) + extra_titles.json (hand list) -> tools/pre_build.py -> sites.json.
  `ty` type, `p` period, `pt:1` when the period is only the usual one for that type (shown with an asterisk).
  FORCE / PERF / DROP in pre_build.py are the hand overrides. Medieval items (ringforts, crannogs, shrines,
  croziers) are excluded on purpose.
- Site-card photos are hot-linked Commons thumbnails (IH.thumb, width 330); the site page credits the image.

## Early Christian rules (400–795)

- tools/ec_fetch.py (categories + extra_titles.json hand list -> info.json, ent.json) then tools/ec_build.py.
- Events are the entries of Wikipedia's "5th–8th century in Ireland" pages (tools/data/early-christian/centuries.json),
  year-level, credited on the timeline page. Key dates (milestones.json) are hand-worded but each takes its year from
  one of those entries; do not add one without an entry behind it.
- People's dates come from Wikidata and are always shown with "c."; fifth and sixth century dates are traditional.
- Places: `p` is the century of foundation (or making, for manuscripts and metalwork; `pk` says which). Manuscripts
  are an allow-list of Irish books (MS_ALLOW); English and Northumbrian Insular books are left out on purpose.
  High crosses and round towers are mostly ninth century or later and belong to the Viking age era.

## Viking age rules (795–1169)

- tools/vk_fetch.py then tools/vk_build.py; same shapes as Early Christian. Events come from the "9th–11th century in
  Ireland" pages and the "1101–1169 in Ireland" year pages (Events sections only).
- Place types are set by hand lists in vk_build.py (TOWN, VSITE, RAID, ROYAL, CENTRE, MS, METAL, SYNOD, CHURCH) plus
  categories for battles, high crosses, round towers and monasteries. A monastery or battle is kept only if a date
  inside 795–1169 was found. Never call a place "raided" or a "Viking base" without an annal entry behind it.
- Dictionary of Irish Biography links: Wikidata P6829 resolved through doi.org into tools/data/viking-age/dib.json.

## Normans and Gaelic lordships rules (1169–1534)

- tools/nm_fetch.py then tools/nm_build.py. Events come only from the "<year> in Ireland" pages for 1169–1534
  (Events sections). Five century filters, 12th (from 1169) to 16th (to 1534).
- Places: hand list in tools/data/normans/extra_titles.json is always kept if on the island; category items (religious
  houses, battles, castles) only when a date inside the period was found. TOWNS, LAW, LAND, MS, OBJ, CFORCE and DROPS
  in nm_build.py are the overrides. Houses founded before 1169 (Mellifont, Boyle) stay in the Viking age era.
- Use neutral names for the two communities: "the colony" or "the Lordship" and "Gaelic lords"; avoid "the English"
  for settler families who had been in Ireland for generations.

## Conquest and plantation rules (1534–1691)

- tools/cq_fetch.py then tools/cq_build.py. Period filters are year ranges, not centuries: 1534–1603, 1603–1641,
  1641–1660, 1660–1691 (`c` on events and people, `p` on places). A person's period comes from death year minus five.
- The most disputed era on the site. Year-page entries are shown as Wikipedia words them and credited; key dates
  (milestones.json) are hand-worded from those entries in neutral terms. No casualty figures of our own.
- Places: battles and sieges from the Irish categories (CFORCE gives years the text lacks), plus hand lists (LAW,
  BOOK, FORT, PCAST, PTOWN, WARS) in cq_build.py.

## Ascendancy and Union (1691–1845) and Famine to Home Rule (1845–1912) rules

- tools/as_fetch.py / tools/fm_fetch.py, then one builder for both: `python3 tools/late_build.py ascendancy|famine`, with every
  hand list in tools/late_cfg.py (PER periods, EV event years, D/B people bounds, TYPES, CATTYPE, CFORCE, DROPS, TOP).
  tools/late_extra.py adds a few titles without re-reading the crawl (re-running a fetch would shift its cached batches).
  tools/dib_era.py <era> resolves Dictionary of Irish Biography links.
- Event years: Ascendancy 1692–1844, Famine 1845–1911, so the boundary years are not shown twice.
- Famine: no death or emigration figures of our own; the year entries and the linked sources carry them. "Historians debate"
  rather than a verdict on government policy.

## Two states rules (1923–1968)

- tools/ts_fetch.py, then `python3 tools/late_build.py two-states` (CFG['two-states'] in tools/late_cfg.py), tools/dib_era.py two-states.
  Year pages for both "<year> in Ireland" and "<year> in Northern Ireland", 1924–1967; each entry carries `rg` (`ie` or `ni`) and
  the timeline filters on it (`?r=ie|ni`). Some events are on both pages and show twice; that is deliberate.
- People: party, office and IRA categories plus a hand list. Period = death minus five or birth plus fifty (`PEAK`), whichever is earlier.
- Era home adds "The politics, part by part" (periods.json `ie` and `ni` paragraph arrays, Dublin and Belfast side by side)
  and "Film and sound" (see Film and sound rules).
- Neutral wording for both communities and all parties; quotes only where the source gives them; no casualty figures of our own.

## Troubles and peace rules (1968–today)

- tools/tr_fetch.py, then `python3 tools/late_build.py troubles` (CFG['troubles']), tools/dib_era.py troubles. Year pages for Ireland and
  Northern Ireland, 1968–2025, with `rg` as in Two states. Last part is "1998–today" (late_build reads "today" as open-ended).
- The most contested era. Neutral names (republican, loyalist, unionist, nationalist; the IRA, the UVF, the security forces);
  no casualty figures of our own (the lede cites the CAIN index of deaths); no list of the dead; people killed in the conflict are not
  crawled as a category. Living people appear only for their public roles.
- Same era-home sections as Two states (politics part by part, Film and sound).

## Film and sound rules (23 Dec 2026)

- One list for the whole site: tools/data/media/clips.tsv (film) and audio.tsv (sound), columns era, year, date shown, caption,
  kind, id, source, match words; `python3 tools/build_media.py` writes site/data/media.json and matches 1912–1923 clips to event
  pages by year, month and match words (`-` = no event). The era films.json files (IFI, RTÉ) are read in as link cards.
- Embed only what the rights holder offers for embedding: YouTube uploads on the archive's own channel (British Pathé, BFI,
  AP Archive, Reuters, British Movietone, Government of Ireland; check `youtube.com/oembed` returns 200 and the author is the
  archive), played through youtube-nocookie only after a click; public-domain or CC recordings on the Internet Archive (Library
  of Congress National Jukebox, PD mark; CC BY-SA uploads credited) as native audio. RTÉ Archives and the IFI Archive Player
  require a licence for reuse (stills included): links only. Never re-host a file; never use a re-upload by someone other than the archive.
- Where an archive channel has the same event, clips.tsv column 9 (`also`) holds the RTÉ/IFI page: the clip embeds and the link shows as
  "Also at …", and the separate link card is dropped. Remaining link cards carry `w` (Wikipedia titles, PHOTO in build_media.py): the
  visitor's browser fetches that article's lead photo, labelled "Photo, not from the clip", skipping en-only (non-free) files.
- Captions are ours and neutral; the date shown is the archive's. For eras before film, say when the song or place was recorded or
  filmed. Wikimedia Commons film and sound (tools/media_fetch.py) is not in yet: the crawl was rate-limited on 23 Dec.
- Era homes: `<section id="media">` filled by IH.media.section(el, era); event pages by IH.media.card; IH.media.bind handles play.

## Irish version (27 Dec 2026)

- Richard's scope: menus, names and everything hand-written is in Irish; the dated entries from English Wikipedia stay in English.
- `site/lang.js` (first script in every page's head) reads `ih:lang` from the browser (or `?lang=ga|en`), and only in Irish loads
  `site/i18n.js` with `site/i18n/ga.json` (exact strings and patterns) and `names.json`. Pages stay English in the source; i18n.js
  swaps text as it is drawn. English visitors download nothing extra. The GA/EN button is in the top bar and the footer (IH.shell).
- **New or changed English text needs a line in `tools/data/i18n/`**: text.tsv (hand-written data text), ui.tsv (page text and labels),
  patterns.tsv (regex, for text with numbers or names in it; `{t1}` translates group 1 in lower case, `{T1}` as is, `$1` leaves it).
  Then run `python3 tools/build_i18n.py`: it lists data text with no Irish. Never edit site/i18n/ by hand.
- Names come from Wikidata and the Irish Wikipedia (`tools/ga_names.py` -> wd_ga.json); corrections go in names_fix.tsv.
  `IH.json` puts the Irish name in `n` and keeps the English in `en`; searches must use `IH.has(p, q)` or `IH.fold` so both names work.
- Short Wikidata descriptions ("Irish politician") are built by tools/ga_desc.py; those it can't build stay English.
- `data-noi18n` leaves an element alone; `data-ga` gives its Irish where one English word has two meanings. Keep logic off `textContent`.
- Article summaries come from ga.wikipedia.org where it has the article (names.json `w`), else English.
- Richard reviews the Irish. Terms to keep: Rialtas Dúchais, Éirí Amach na Cásca, Cogadh na Saoirse, Cogadh Cathartha, an Gorta Mór,
  Ré na Lochlannach, Deich mbliana na réabhlóide, Dhá stát, Na Trioblóidí agus an tsíocháin.

## Adoption section (unlisted, 30 Dec 2026)

- site/adoption/: seven parts (`?p=before|law|homes|abroad|illegal|records|find`), timeline/, map/, sources/. ad.js and ad.css are its own; its
  accent is slate blue. Text, dates, places, figures and Irish are in tools/data/adoption/*.txt (English and Irish side by side);
  `python3 tools/build_adoption.py` writes site/data/adoption/ and site/i18n/adoption.json, which only these pages load
  (`<html data-i18n="adoption">`, read by lang.js). It is not part of tools/build_i18n.py or build_index.py.
- Every paragraph, date and place carries source ids from sources.txt; the build stops on an unknown id, missing Irish, or if the yearly
  figures don't add up to the published totals (45288 orders; 1638 sent abroad).
- Pictures (30 Dec 2026): `images.txt` (file, maker, licence, alt and caption in both languages, size). Commons files are shown from Commons, the Sean Ross
  ones from Flickr (CC BY-NC, so only while the site carries no ads). `!img a b` or `!who a b` in the parts files places them; the last column of
  places.txt and timeline.txt and the second word of an `@` line name one. All are credited beside the picture and on the section's Sources page. The build
  stops on an unused or unknown one. Say so when a picture is of the town and not the home; no identifiable children, no private graves.
- Figures only where a source gives them. No private person is named unless they told their story publicly. Consent is disputed: give the
  Commission's view and its critics' side by side. Our own words; no text copied from the reports.
- Goes out of date: payment scheme and Tuam figures, the northern inquiry, commencement of the NI 2022 Act, adoption orders each year.

## Design

Chosen 29 Nov 2026 from the Design canvas (board E): one shell for every era, imagery-led, one colour per era.
Limestone ground, ink band, index cards (square, offset shadow), Playfair Display 900 headings, Oswald letterspaced
labels, Source Serif 4 body; all three self-hosted. Tokens in `ih.css` `:root` (`--bg --paper --ink --muted --rule
--shadow --accent --accent-ink --tint --band --on-band --mark --gold`), dark variants below. `--accent` is the era
colour: `IH.shell(cur)` sets `data-era` on `<html>` for era pages and `ih.css` has one colour block per open era
(light `c`, dark `cd` from eras.json). Top bar has Eras, Turning points, Map, Film and sound ("Film" under 640 px) and Search (IH.shell; panel loads data/search.json on first use, '/' opens it); About, method, credits and all ten eras live in the footer (IH.shell, ALL list in ih.js).
Era pages (2 Dec 2026, from Richard's redesign brief): `.eraopen` puts title, lede and "Explore the era" beside the captioned
hero image (caption from eras.json); `#feature` is filled from data/features.json, one hand-written "Start here" story per
era, worded only from that era's sourced key dates and linked to its place page and article; IH.shell adds `.erastrip`
(ten bars, previous and next open era) at the foot of every era page. Kept against the brief: one colour per era, People in the nav.
Never hard-code a colour in a page. Every image needs its credit in eras.json;
the about page lists them. Period-specific heading faces per era (broadside for 1912–1923, uncial for Early
Christian) were discussed but are not built. 44px tap targets, sentence case.
Favicon (chosen 2 Dec 2026, option 3 on the canvas): round tower, limestone on ink with a gold cap. site/favicon.svg is
the source; favicon.ico, apple-touch-icon.png (square, no rounding), icon-192/512, icon-mask-512 and site.webmanifest
are made from it with rsvg-convert. Every page head links them and names the home-screen icon "Irish History"
(apple-mobile-web-app-title, application-name, manifest short_name); a new page must copy that block. Saved to a home screen it opens
full screen (manifest display "standalone", apple-mobile-web-app-capable): no browser bar, so no Safari back button; the site nav does the job.

## Adaptive layout (iPhone Duo and other widths, 3 Dec 2026)

Width only, no device checks. One switch at 600 px: below it one column (phones, the Duo closed at about 466, Split View
halves); from 600 the two-pane layouts (era opening and Start here card side by side, timeline list beside its panel,
two-column footer); the full desktop layout from 861 is unchanged. Every page has `viewport-fit=cover`, and the page
containers pad each side with `max(20px, env(safe-area-inset-*))`. The 1912–1923 timeline's JS uses the same 600 check.
Touch targets: the era strip bars are 44 px tall hit areas (12 px visible); footer links are 44 px on touch screens
(`pointer:coarse`). The home hero drops to 240 px when the screen is under 520 px tall (Duo closed landscape, phones in landscape).
Re-check (7 Dec 2026) matrix: 420 and 466 x 678, 678 x 466, 669 x 951, 951 x 669, Split View 470, plus resize without reload.

## Checks before pushing

`node --check` each page's last script block and `site/ih.js`; load every page at 1280 and 390, light and dark, plus 466, 669 and 951 (the Duo's closed and open widths):
no page errors, no horizontal overflow, in English and in Irish.

## Richard's preferences

Concise, plain words. Decimal point is `.`; no thousands separators. He checks on an iPhone and a Mac in Chrome.
