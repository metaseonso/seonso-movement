# QA before showing or publishing

1. **Time and place.** The UTC offset came from `tz.py` for that date (daylight saving and war time rules changed). The coordinates are the birthplace's.
2. **NASA.** The build printed 15/15 bodies (planets, Chiron and four asteroids; Eros is taken from NASA directly), every position within about 1″. (Typical: 0.2 to 0.4″.)
3. **Birth-time sensitivity.** If the time isn't from a record, say what moves. The Ascendant shifts about 1° every 4 minutes. Check the times at which the Asc, MC or Moon would change sign. To see the edges, rebuild with the time 30 or 60 minutes off and compare `summary.json`.
4. **Reading.** `check.py` passes (it requires every point, house, aspect, pattern, occupied sign and the Together lines). Then spot-check against `reading_input.json`: signs, houses, the tightest aspect, the chart ruler, the North Node's sign.
5. **Page.** `node preview.js charts/<slug>/page.html`: no errors; drawer counts 23 planets and points, every pattern, every aspect, 12 signs (and 12 houses). A drawer opens. Look at both screenshots: the dragon reads, the outline is in the North Node's sign color, the labels don't collide badly.
6. **Copy.** No build commentary anywhere (`references/voice.md`). The title is "<Name>'s Natal Crystal" (client) or "Natal Crystal" (own).
7. **Locked file** (before publishing): `grep -c "<client name>" charts/<slug>/index.html` prints 0. Unlocking it with the password returns the page (lock.py does this round trip itself).
8. **Live** (after publishing): the URL serves the lock screen. Unlocking it headless renders the chart with no errors.
