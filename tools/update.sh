#!/bin/sh
# Rebuild site/data from Wikipedia + Wikidata. Every response is cached in tools/data/cache; delete that folder for a full refresh.
set -e
cd "$(dirname "$0")/.."
python3 tools/fetch_pages.py     # category crawl -> tools/data/pages.json
python3 tools/build_data.py      # page details, Wikidata claims, intros, links -> tools/data/gathered.json
python3 tools/assemble.py        # first pass (writes yearlinks.json)
python3 tools/years.py           # "<year> in Ireland" wikitext + coordinates
python3 tools/assemble.py
python3 tools/dib.py             # Dictionary of Irish Biography links via doi.org
python3 tools/assemble.py        # final: site/data/events.json + people.json, prints a check report

# Prehistory era
python3 tools/pre_fetch.py     # categories + page details -> tools/data/prehistory/
python3 tools/pre_build.py     # -> site/data/prehistory/sites.json (extra.json comes from the hand list; see HANDOVER)

# Early Christian era
python3 tools/ec_fetch.py      # slow: Wikimedia rate limits
python3 tools/ec_build.py      # -> site/data/early-christian/{events,people,sites}.json

# Viking age era
until python3 tools/vk_fetch.py; do sleep 60; done   # very slow: Wikimedia rate limits
python3 tools/vk_build.py      # -> site/data/viking-age/{events,people,sites}.json

# Normans and Gaelic lordships era
until python3 tools/nm_fetch.py; do sleep 60; done   # slow: Wikimedia rate limits
python3 tools/nm_build.py      # -> site/data/normans/{events,people,sites}.json

# Conquest and plantation era
until python3 tools/cq_fetch.py; do sleep 60; done   # slow: Wikimedia rate limits
python3 tools/cq_build.py      # -> site/data/conquest/{events,people,sites}.json

# Ascendancy and Union era
until python3 tools/as_fetch.py; do sleep 60; done   # slow: Wikimedia rate limits
python3 tools/late_build.py ascendancy   # hand lists in tools/late_cfg.py
python3 tools/dib_era.py ascendancy && python3 tools/late_build.py ascendancy

# Famine to Home Rule era
until python3 tools/fm_fetch.py; do sleep 60; done
python3 tools/late_build.py famine
python3 tools/dib_era.py famine && python3 tools/late_build.py famine
until python3 tools/ts_fetch.py; do sleep 60; done
python3 tools/late_build.py two-states
python3 tools/dib_era.py two-states && python3 tools/late_build.py two-states
until python3 tools/tr_fetch.py; do sleep 60; done
python3 tools/late_build.py troubles
python3 tools/dib_era.py troubles && python3 tools/late_build.py troubles
python3 tools/build_media.py   # film and sound: data/media.json from tools/data/media/*.tsv
python3 tools/build_index.py   # last: On this day months, turning points, search index, person/place pages, sitemap
python3 tools/build_i18n.py    # Irish: site/i18n/{ga,names}.json from tools/data/i18n; lists hand-written text with no Irish yet
# python3 tools/ga_names.py    # by hand after adding people or places: Irish names from Wikidata -> tools/data/i18n/wd_ga.json
