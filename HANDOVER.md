# Ireland 1912–1923 — handover (29 Nov 2026)

Read `CLAUDE.md` first. This file says where things stand.

## State

v1 pushed to `main` on 29 Nov 2026. Repo and Cloudflare Worker are both named `ireland`; no custom domain yet.
- 379 events (70 hand-entered turning points, 44 from Wikipedia event articles, 265 from the "<year> in Ireland" pages),
  186 of them mapped; 782 people, 367 with a Dictionary of Irish Biography link; 16 source collections.
- Pages: home (stats, on this day, nine parts, turning points), timeline (year/theme/word filters, `?year=`, `?part=`),
  event, people (role filter), person, map (year filter), sources, about.
- Checked at 1280 light and 390 dark: no errors, no overflow. Wikipedia leads and portraits could not be seen from the
  build container (Wikimedia blocks it); check them in a real browser after the first deploy.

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
