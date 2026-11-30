---
name: astrology-station
description: The Astrology Station. Produces a client's Natal Crystal, the interactive 3D natal chart page with a NASA-checked chart, a written reading for every planet, house, aspect, pattern and sign, the four-act procession, and the starry dragon on the node axis. Then locks it with a password, publishes it to mushin.space/charts/<codename>/, and guides the client through it. Use when someone gives birth data for a chart, says "natal crystal", "make a chart for…", "publish the chart as <codename>", "update/rebuild a chart", or asks to walk or tour a client through their chart.
---

# Astrology Station

One station, four jobs: **make** the chart, **read** it, **publish** it, **guide** the client through it. Everything here was settled with Seonso over many rounds. Follow it as written and don't redesign the page unless asked.

## How Seonso works (applies to everything you write)

- Outcome first, then the explanation. No lead-ins. Never use the word "honest" (stay honest).
- Plain, human prose. The bans in `references/voice.md` apply to every client-facing word, chat included.
- Stay true to tradition and to sources. Don't invent symbolism or "facts". If unsure, say so.
- Refer to Seonso as they/them unless told otherwise.
- Privacy: a client's name and birth data go only into the locked page and the session's working files. Never put them in commit messages, URLs, file names on mushin.space, or requests to outside services. The only outside request is NASA JPL Horizons, and it carries an anonymous timestamp only.

## Files

```
scripts/setup.sh        one-time venv (pyswisseph needs Python 3.10-3.12)
scripts/tz.py           historical UTC offset for the birth moment (always use it)
scripts/build.py        chart + NASA check + constellations -> charts/<slug>/{data,summary,reading_input}.json + page.html
scripts/check.py        reading completeness + copy lint
scripts/preview.js      headless load, error check, drawer counts, screenshots
scripts/lock.py         password-lock a page (AES-256-GCM) / unlock a published one
scripts/publish.sh      push the locked page to mushin.space/charts/<codename>/ and wait until live
scripts/trace_dragon.py trace a new dragon image (only when Seonso supplies one)
assets/                 page template, dragon trace, NASA Blue Marble + night lights, star lines (d3-celestial, BSD), ephemeris files
references/reading-brief.md   how the reading is written (give it to the writer)
references/voice.md           client copy rules, learned the hard way
references/page.md            what the page contains and why (do not regress these)
references/qa.md              the checklist before anything is shown or published
references/guide.md           how to guide and tour a client through the chart in conversation
```

`S=<this skill's folder>`; `PY=$HOME/.astrology-station-venv/bin/python` after setup.

## 1. Make

1. **Intake.** You need: name (or "own" page), date, clock time, birthplace with coordinates, and the IANA time zone. If the time is uncertain, say what changes (see `references/qa.md`, birth-time sensitivity).
2. `bash $S/scripts/setup.sh` (once per session).
3. `$PY $S/scripts/tz.py <Zone/City> "YYYY-MM-DD HH:MM"` gives `--utc` and `--tz`. Never assume today's offset.
4. Build without a reading first. Work in the session's working folder; output lands in `charts/<slug>/`:
   `$PY $S/scripts/build.py --name <Name> --date YYYY-MM-DD --time HH:MM --utc <off> --lat <lat> --lon <lon> --place "<City, Country>" --tz <ABBR> --slug <slug>`
   Add `--own` when the page is the reader's own (second person, no name). The default dragon is the big one; Settings on the page switches sizes.
5. The build prints the NASA check. Every body should agree within about 1 arcsecond. If NASA didn't answer, rerun; don't publish unchecked.

## 2. Read

1. Write `charts/<slug>/reading.json` from `charts/<slug>/reading_input.json`, following `references/reading-brief.md` exactly. A client is addressed by name in the third person. An own page uses "you".
   For speed, hand the brief and the input to one writer agent per chart. The brief is the agent's whole context.
2. `$PY $S/scripts/check.py charts/<slug>` must pass. Then spot-check facts against `reading_input.json` (signs, houses, aspect types, which aspect is tightest). Writers sometimes misplace a house.
3. Rebuild (same command). The reading is baked in automatically.

## 3. Check, then show

Run everything in `references/qa.md`. At minimum: `node $S/scripts/preview.js charts/<slug>/page.html` (no errors, drawers 15 / patterns / aspects / 12) and look at both screenshots yourself.
To show Seonso before publishing, publish `page.html` as a private Artifact (see the Artifact tool). Keep the same file path for updates so the link stays.

## 4. Publish to mushin.space

Seonso supplies the **codename**. The **password** is the client's clan name from the Mushin register. If you can't read the register, ask Seonso and never guess.

1. `$PY $S/scripts/lock.py charts/<slug>/page.html --codename <codename> --password "<password>" --out charts/<slug>/index.html`
   (It round-trip checks the lock before writing. The locked file contains no name or birth data.)
2. Get the site repo: `add_repo metaseonso/mushin.space` with push access, then `git clone --depth 1 https://github.com/metaseonso/mushin.space $HOME/mushin.space`.
3. `bash $S/scripts/publish.sh charts/<slug>/index.html <codename>` commits only `charts/<codename>/index.html` to `main` (Seonso chose straight-to-live) and waits until `https://mushin.space/charts/<codename>/` serves it. Set `COMMIT_TRAILER` to the session's required commit attribution lines, if any. The commit message names only the codename.
4. Open the live URL headless, unlock it with the password, and confirm the chart renders (the same check as preview.js). Then tell Seonso: the URL, that it's live, and that the password is the clan name. Don't repeat the password in chat unless asked.

**Update a published chart:** rebuild, lock with the same codename and password, publish again (same URL).
**Recover a published chart with no local files:** `$PY $S/scripts/lock.py --unlock https://mushin.space/charts/<codename>/ --password "<password>" --out page.html`. The page carries its full data and reading (`const DATA = …`, `const READING = …`), so data.json and reading.json can be pulled back out of it.

## 5. Guide and tour

When Seonso or a client wants to be walked through a chart, follow `references/guide.md`. It works in conversation, from the page's own reading, in the order that makes a chart make sense. The on-page tour is Seonso's to design; don't add one to the page.
