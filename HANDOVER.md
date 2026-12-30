# Ireland 1912–1923 — handover (29 Nov 2026)

Read `CLAUDE.md` first. This file says where things stand.

## 30 Dec 2026: history of adoption, unlisted
- 30 Dec 2026: 35 credited pictures added to the adoption section (parts, map, timeline, Sources). No free photo found of Bessborough, the Castlepollard home, the northern homes, Philomena Lee or Catherine Corless.

- irishhistory.app/adoption/, asked for by Richard as a section not linked from the homepage. Seven parts, 63 dates, 47 places, two charts,
  a guide to finding records north and south, 48 sources, all in English and Irish. How it works: CLAUDE.md, "Adoption section".
- Anyone with the address can open it; it is only kept out of links and search. A password would be a separate job.
- The Irish has not been checked by a fluent reader. Map positions are to the street or town.

## 27 Dec 2026: picture-led look tried live, then taken back

- A picture-led redesign of the whole site was live for part of the day. Richard asked for the previous look back as the live site, so this is it.
- The redesign is complete and tested in the history of main, last commit 20798775 (docs included). Don't bring it back unless Richard asks.
- old.irishhistory.app (site/_old/, worker.js) still serves the same look; it is a frozen copy made that morning.
- Kept from it: the 1912–1923 "Read more" link, which led to a missing page.

## 27 Dec 2026: Irish version

- GA/EN button on every page, remembered on the device. Menus, page introductions, era text, key dates, stories, captions and sources
  are in Irish (about 1630 pieces plus 75 patterns), 1764 names, and 1154 of 3740 short descriptions. Timeline entries from
  Wikipedia stay in English, as Richard chose. How it works: CLAUDE.md, "Irish version".
- The Irish was written by Claude and has not been checked by a fluent reader. Richard has the list to review
  (irish-translations.xlsx); corrections go in tools/data/i18n/*.tsv, then tools/build_i18n.py.
- Phones: the language button sits beside the site name. Person and place pages no longer overflow at 669 wide.
- Request to RTÉ Archives sent by Richard on 27 Dec; waiting for a reply.

## 23 Dec 2026: film and sound

- 118 clips across six eras: 81 newsreel and TV clips embedded from the archives' own YouTube channels (British Pathé 57, AP Archive 16,
  BFI 4, British Movietone 2, Reuters 1, Government of Ireland 1; every one checked embeddable), 11 public-domain or CC recordings
  played natively from the Internet Archive (Library of Congress National Jukebox: McCormack, Moore's Irish Melodies, Patsy Touhey,
  Morrison), and 26 link cards to RTÉ Archives and the IFI Archive Player (RTÉ requires a licence for any reuse), including the 2RN
  opening, de Valera 1943 and his 1945 reply to Churchill.
- Same day, later: 11 RTÉ/IFI links replaced by the same event from AP Archive or British Pathé, with the RTÉ/IFI page kept as
  "Also at"; one new clip (2015 marriage referendum, AP). The 15 remaining RTÉ links show a labelled Wikipedia photo of the subject.
  A request to RTÉ Archives (archivesales@rte.ie) for thumbnails or embedding was drafted for Richard to send.
- New page film/ ("Film and sound" in the top bar), a Film and sound section on six era homes (replacing On film), and the clip at
  the top of 26 matching 1912–1923 event pages.
- Not done: Wikimedia Commons film and sound (rate-limited; tools/media_fetch.py ready); no media yet for Prehistory, Viking age,
  Normans or Conquest beyond what could be honestly labelled as filmed or recorded later.

## 23 Dec 2026: all-eras map

- New page `atlas/` ("Map" in the top bar): 871 points from every era (mapped places plus 1912–1923 events), built into
  `data/atlas.json` by `tools/build_index.py`. Year slider under the map with Play, era jump buttons and an All dates box;
  `?y=1798` opens at a year. Places dated only to a period or century show for the whole of it; the window around the
  chosen year is wide in prehistory (600 years) and narrows to 3 years after 1900.
- Phones: header puts the site name on its own row with Eras, Turning points, Map, search and theme below; on the map
  page the timeline sits between the map and the list.
- Checked at 1280, 390, 466, 669, 951, light and dark, every page: no errors, no overflow.

## State

v1 pushed to `main` on 29 Nov 2026. Repo and Cloudflare Worker are both named `ireland`; no custom domain yet.
- 379 events (70 hand-entered turning points, 44 from Wikipedia event articles, 265 from the "<year> in Ireland" pages),
  186 of them mapped; 782 people, 367 with a Dictionary of Irish Biography link; 16 source collections.
- Pages: home (stats, on this day, nine parts, turning points), timeline (year/theme/word filters, `?year=`, `?part=`),
  event, people (role filter), person, map (year filter), sources, about.
- Checked at 1280 light and 390 dark: no errors, no overflow. Wikipedia leads and portraits could not be seen from the
  build container (Wikimedia blocks it); check them in a real browser after the first deploy.

- 29 Nov (live): redesign to the whole-history shell. Home is now the ten-era page (hero: Clonmacnoise; cards with
  images); 1912–1923 lives at /1912-1923/ with an era bar (Overview, Timeline, People, Map, Sources). The other
  pages keep their root paths and are still 1912–1923 only: when a second era opens they must move under the era
  path or take an era parameter, and ih.js `ERA` becomes a lookup. Fonts self-hosted in site/fonts. Image credits on
  /about/#credits. Design mockups: claude.ai/artifact/MjnKDsFvKr9HZKdcvXfyZF.
- Era names and date boundaries in eras.json are a first cut for Richard to confirm. The Viking age card uses a round
  tower (of that age, not Viking): replace with a Viking Dublin image if one with a clear licence turns up.

- 29 Nov pm (live): Prehistory opened as the second era at /prehistory/. 169 sites and finds (147 mapped), 24 key
  dates, 4 periods, 10 source collections. ih.js `ERAS` is now a lookup and `IH.shell(cur)` picks the era from the
  page key (`pre`, `pre-timeline`, `pre-sites`, `pre-map`, `pre-sources`). Home counts open eras from eras.json.
  Not seen from the build container: Commons thumbnails on site cards and Wikipedia leads (Wikimedia blocks it);
  check in a real browser. tools/pre_wd.py (Wikidata query for every megalith on the island) never returned: the
  query service timed out for over 30 minutes. Rerun it and merge to lift coverage well past 169.
  Thin spots: Mesolithic (4 sites), wedge tombs (6), rock art (1). heritagemaps.ie and museum.ie did not answer
  the link check cleanly; check by hand.

- 29 Nov evening (live): Early Christian Ireland opened as the third era at /early-christian/. 301 dated entries,
  704 people (334 kings, 239 saints), 157 places and treasures (136 mapped), 17 key dates, 11 source collections.
  prehistory/pre.js became the shared site/erakit.js. Era bar now scrolls sideways on phones instead of wrapping.
  Gaps: 106 of 157 places have no century; Dictionary of Irish Biography IDs were not fetched for this era (person
  pages link to the DIB front page only: add P6829 to ec_fetch.py and reuse tools/dib.py); no women beyond 20 tagged;
  treasures (Tara Brooch, Ardagh Chalice, Book of Durrow) have no key-date entries because the annals do not record
  them; dil.ie and museum.ie did not answer the link check. Wikipedia rate-limited the fetch to about 80 minutes.

- 29 Nov night (live): the Viking age opened as the fourth era at /viking-age/. 243 dated entries, 589 people
  (333 kings, 81 Norse and Norse-Gaels; 108 with a Dictionary of Irish Biography link), 123 places and treasures
  (82 mapped), 24 key dates, 11 source collections. Pages were generated from early-christian/ and reworded, so a fix
  to one set usually belongs in both. Gaps: only 3 round towers and 21 high crosses came through (Wikipedia's round
  tower category is mostly non-Irish; add a hand list); 49 places have no century; Cormac's Chapel has no article of
  its own so the Rock of Cashel stands in; early-christian people still lack DIB links. The fetch took about
  3 hours because of Wikimedia rate limits and crashed once (now run inside an until-loop).

- 29 Nov late (live): Normans and Gaelic lordships opened as the fifth era at /normans/. 641 dated entries (261 of
  them fourteenth century), 757 people (198 with a Dictionary of Irish Biography link), 157 places and records
  (129 mapped: 57 abbeys and friaries, 44 castles, 17 battles, 16 manuscripts), 26 key dates, 10 source collections.
  Gaps: no Ulster castles beyond Carrickfergus, Dundrum, Greencastle and Dunluce; the Northern Ireland monastery
  categories were not crawled; Magna Carta Hiberniae, the Remonstrance of 1317 and Baginbun have no article and so no
  page; CIRCLE (chancery.tcd.ie) was left out of the sources because it did not answer; monastic.ie only answers over
  http. Five eras remain: conquest (1534–1691), ascendancy (1691–1845), famine (1845–1912), two states (1923–1968),
  troubles (1968–today).

- 2 Dec (live): site moved to irishhistory.app (+ www) via `routes` in wrangler.jsonc; workers.dev now 404s.
- 2 Dec (live): Conquest and plantation opened as the sixth era at /conquest/. 831 dated entries, 1366 people
  (457 with a Dictionary of Irish Biography link), 120 places and records (76 mapped: 38 battles, 24 sieges),
  33 key dates, 9 source collections. Gaps: Plantation of Munster, Laois-Offaly, Act of Explanation and the 1641
  Depositions have no article of their own (they redirect or are missing), so they appear only as key dates or
  sources; plantation castles are a short hand list; the Wikipedia entry for the Treaty of Limerick says its terms
  were "immediately broken by the English", shown as written. downsurvey.tcd.ie only answers over http.
  Four eras remain: ascendancy (1691–1845), famine (1845–1912), two states (1923–1968), troubles (1968–today).

## Known gaps

- Coverage follows Wikipedia: the unionist and Home Rule sides are thin (10 Ulster Volunteers, 1 Home Rule person);
  add the Irish Parliamentary Party and Ulster Unionist MP categories. Labour and the land question are thin too.
- build_data.py's links step (event article -> people) had fetched 150 of ~340 articles when v1 was assembled; rerun
  tools/update.sh to complete it.
- No search page, sitemap, structured data, llms.txt, Irish language or Ask yet. No Worker script.
- The Custom House has no coordinates under that article title.
- UCD Digital Library link did not answer from the container; Oireachtas and NLI block bots. Check all three by hand.

## Next

1. Custom domain; check Wikipedia leads and portraits in a real browser.
2. Parse Wikipedia's War of Independence and Civil War timelines for several hundred more dated entries.
3. County pages (events and people by county), then search + sitemap.
4. Link people to their Bureau of Military History witness statements and pension files.

## Favicon (2 Dec 2026)
Round tower (option 3 of six on the design canvas). Files in site/ root, linked from all 47 pages.

## 2 Dec 2026: two eras, redesign, ruler

- Open now: eight eras. New: Ascendancy and Union (1691–1845: 742 entries, 1616 people, 121 places, 26 key dates) and
  Famine to Home Rule (1845–1912: 552 entries, 890 people, 76 places, 29 key dates). One builder, tools/late_build.py,
  with hand lists in tools/late_cfg.py; tools/late_extra.py adds titles; tools/dib_era.py resolves DIB links.
- Era pages redesigned from Richard's brief: title beside captioned image, "Start here" story (data/features.json),
  ten-era strip at the foot. Kept: colour per era, People in the nav. Rejected: "Stories" nav, single green accent.
- Timelines: year ruler (IH.ruler). On this day now draws on every era and never falls back to the month.
- Footer holds the ten eras and About; top bar is Eras only. Favicon: round tower ("Irish History" on home screens).
- richardmcallister.app lists the site under History (commit author there is richardmcallister-personal, not Richard's
  name: a privacy check blocked putting his email in the command).
- Known gaps: Famine places map only 21 points (workhouses category gave none); Famine hero image is small (405 px);
  Michael Cusack (disambiguation), Maud Gonne and Alice Milligan are not in Famine people; 3226 people have no portrait
  (sheet: https://claude.ai/artifact/9xMso5aLfRGEUB2t4F1esV). Two eras still closed: Two states, Troubles and peace.

## 8 Dec 2026: Two states (1923–1968)

- Open now: nine eras. Two states: 695 year entries (527 Free State/Ireland, 168 Northern Ireland, tagged and filterable),
  337 people (181 with DIB links), 98 places and records (every general election in both states), 43 key dates for both states.
- Era home has "The politics, part by part" (Dublin and Belfast side by side for each of four parts), "On film" (ten clips,
  1928–1968, opening at the IFI Archive Player or RTÉ Archives) and a full Boundary Commission "Start here" story.
- Fix for every era: in dark mode the era bar links were light text on the pale era colour; they now use --accent-ink.
- Gaps: map has only 8 points (most records are laws, parties and elections); the Boundary Commission story has no image;
  1968 entries are left to the Troubles era, so the civil rights marches of 1968 appear only as a film and in the part text.
  Last closed era: Troubles and peace.

## 9 Dec 2026: Troubles and peace (1968–today); home page redesign

- All ten eras open. Troubles and peace: 2191 year entries (Ireland and Northern Ireland, 1968–2025, tagged by state, capped at 30
  per year page with entries tied to the era's people and records kept first), 407 people (79 with DIB links), 153 places and records,
  51 key dates, 14 RTÉ Archives clips, Good Friday Agreement "Start here" story, four parts with Dublin and Belfast side by side.
- late_build.py: `SUBHEADS` (month sub-headings and date-only bullets on modern year pages), `CAP`/`PRIO` (per-year cap; key-date
  entries kept), `THIN` (people found only through armed-group categories are dropped unless hand-listed), "today" as a period end.
- Home page, from an outside review: Start exploring button; Story of the day (one era's Start here story, changes daily, with its
  sources and links to the other nine); era cards carry a one-line hook (eras.json `hook`) and their Start here title; On this day leads
  with one entry and its era picture, the rest as one-line links (IH.otd now also returns `hit`).
- Not done from the review: a cross-era Turning points page (next), a whole-island map, a quick tour.
- Gaps: Troubles map has 26 points; Republic politicians thin where Wikipedia files them only in sub-categories; the Good Friday
  story has no image.

## 11 Dec 2026: site review fixes

- Search on every page (top bar, or press /): people, places and key dates from all eras, from data/search.json (436 KB, loaded on first use).
- One page per person and per place across all eras: site/p/<Q>/ (6729) and site/pl/<Q>/ (1135), static HTML with title, description,
  canonical and og tags, built by tools/build_index.py. Every era person and place page links to it ("across every era").
- Search engines: sitemap.xml (7925 addresses), robots.txt, custom 404 page (wrangler.jsonc not_found_handling: 404-page).
- Home On this day now loads one month file (data/otd/MM.json, about 60–80 KB) instead of every era's events: about 1000 KB down to about 610 KB on a phone (the rest is images).
- Turning points page: 343 key dates from all ten eras, era jump bar.
- Famine people: Maud Gonne and Alice Milligan added (people bound widened to deaths up to 1955). Michael Cusack not added: his
  Wikipedia title resolves to a disambiguation item in Wikidata.
- Not done: map gaps in the late eras, 1912–1923 page structure, Irish-language names, images for the Boundary Commission and Good Friday stories.

## 20 Dec 2026: design review fixes (Grok review, the points we agreed with)

- Bugs: no duplicate portrait on p/ and pl/ pages (IH.wikiLead third argument drops its image when the page has one); parts grids
  are 2x2 (4 across from 1100 px; 3 across for 3 or 6 parts); About title; Start here image falls back to the text-only card if it fails.
- Header: light/dark button beside Search (#ihTheme2 clicks the footer button).
- Lists: removable filter chips and Clear all on every page with .filters (IH filterChips, automatic); place cards without a photo
  show an era-tinted plate with the name's initial instead of "No photograph".
- Era homes: stat tiles are a ruled index line (no shadows).
- Maps: muted tiles (CSS filter; inverted in dark mode) and a list beside each era map: click a place to fly to it, click a marker
  to highlight its row.
- Span of Irish history (IH.span): prehistory against recorded history, then AD 400 to today to scale; on the home page and Turning points.
- Turning points: each era has its picture beside its list; key dates bolder with a marker.
- Famine era home: census population chart 1821–1911 (data/famine/population.json, figures as given in Wikipedia's
  "Irish population analysis", which cites Ó Gráda 1979). Province figures were not used: no single citable table was found.
- Not done, by choice: timeline drag filter, proportional spacing on Turning points, inline quotes beyond public-domain texts.

## 27 Dec 2026: second design review (Grok), the points we agreed with

- Map list on /atlas/ had an empty box on every row: it now shows the place's photo, or its initial (the year for events) where there is none.
- Popups on every map: photo, kind and date, one line from Wikidata (IH.pop).
- /atlas/ has its own plain base map without modern borders, roads or names (tools/basemap.py) and opens in 1014. The coastline is
  today's, Dublin port included.
- Film and sound: six clips an era (three on phones) with "Show all". On a phone the page went from about 45 screens to about 10.
- Already done before the review: muted tiles, era-coloured markers, portraits in People. Not found: "No photograph" text.
- Next, if Richard agrees: more mapped places in Famine to Home Rule (21) and Two states (8). Irish toggle waits on its scope.

## 30 Dec 2026: old maps (Richard's idea)

- /old-maps/: ten maps from the Library of Congress with zoom, "Look closer" points and full screen; linked from the footer, the
  all-eras map and three era homes (Conquest 1606, Ascendancy 1715, Famine 1893). Other eras have none yet: no maps of the right date.
- If the Library's tile server is down, the 1500 px copy still shows.
