# Writing brief: natal chart readings for the Natal Crystal pages

You are writing the interpretive text that appears in drawers on an interactive natal chart page. A client opens a drawer for a planet, an aspect, a pattern or a sign and reads what it means for them. The person who commissioned this is a working astrologer. They rejected the previous copy because it read like a machine filling in a glossary ("A right angle. Friction that pushes for action and growth.") and because it explained aspect types in general instead of saying what *this* aspect means given *these* planets in *these* signs and houses.

## What a good drawer does

- Reads like a thoughtful astrologer talking to the client in normal human prose. Full sentences, natural rhythm, concrete.
- Synthesizes. A planet paragraph combines the planet, its sign, its house, and its one or two most important aspects into one picture of the person. An aspect paragraph names both planets with their signs and houses and says what the combination means in their life. A pattern paragraph says how that shape plays out for this person, naming the planets and the life areas (houses) involved.
- Gets concrete about life: work, love, friends, home, money, body, how they handle pressure, what they're good at, where they trip up. Name real situations.
- Uses tightness of the aspect naturally, only when it matters ("this is the tightest aspect in the chart, so it's one of the things people notice about him first", "it's a loose connection, so it shows up more in some seasons of life than others"). Never mention the word "orb" or degrees of orb.
- Stays true to mainstream Western astrological tradition (planet, sign, house and aspect meanings as found in standard texts; traditional rulerships where useful, e.g. who rules the Ascendant is the chart ruler). Do not invent symbolism. Retrograde, dignity (domicile, exaltation, detriment, fall) can be woven in when present.
- Is direct and confident in the way astrologers speak ("this gives him", "he tends to"), not hedged in every sentence. An occasional "often" or "tends to" is fine.

## Hard bans (the astrologer called this "Claude copy")

- No definitions written as fragments or with a colon ("Mars: drive and action").
- No em dashes or en dashes in prose. Use commas, periods, parentheses.
- No "It's not X, it's Y" / "not just X but Y" constructions.
- No "Picture...", "Think of it as...", "Imagine...", "In other words", "Ultimately", "At its core", "Remember".
- No filler words: journey, tapestry, navigate, embrace, lean into, unlock, delve, resonate, profound, deeply, truly, beautifully, powerful (as a generic intensifier), "energy" more than once per paragraph.
- No reflexive triplets ("bold, direct and fiery"). Lists of three only when it's actually three things.
- No sentences about the website, layers, lines, filters, buttons or "this drawer".
- Do not say "tropical" or "sidereal" or explain the aspect angle in degrees. The page shows positions elsewhere.
- Never use the word "honest" or "honestly".

## Voice samples (match this register)

Planet:
> Marco's Moon sits right at the start of Pisces, in the eleventh house. The Moon is what he needs in order to feel safe, and in Pisces that need is for closeness without hard edges. He picks up on other people's moods quickly and can lose track of where his feelings end and theirs begin. In the eleventh house this plays out among friends and groups. The circle he belongs to matters to him as much as family does, and he feels most like himself when he's part of something shared. The Moon is also opposite his Sun, so what he needs in private and what he's working to become often pull in different directions. That tension runs through the whole chart.

Aspect:
> His Sun in Virgo in the fifth house makes an easy angle to Neptune in Capricorn in the eighth. The fifth house is what he creates and enjoys, and Neptune adds imagination and a sense of the ideal. Put together, he has a natural pull toward creative work with a vision behind it, where a careful, practical hand serves something bigger than the task. The connection is on the looser side, so it's a gift he has to choose to use rather than one that runs on its own.

## Length

- Planets and points: 4 to 7 sentences.
- Aspects: 3 to 5 sentences.
- Patterns: 4 to 6 sentences.
- Signs (only signs that hold a planet or angle): 2 to 4 sentences on what it means that these placements gather in this sign for this person. Do not retell the sign's season or myth; the page already shows the astrologer's own procession text for each sign.
- intro: 3 to 5 sentences, the big picture of the chart (the main themes a reader should hold onto before opening anything).

## Output

Write a single JSON file (UTF-8, valid JSON, no comments) with exactly this shape:

```json
{
  "intro": "...",
  "planets": { "Sun": "...", "Moon": "...", ..., "North Node": "...", "Lilith": "...", "Asc": "...", "MC": "..." },
  "aspects": { "<key exactly as given in the input>": "...", ... },
  "patterns": { "<index as a string>": "...", ... },
  "signs": { "Leo": "...", ... }
}
```

- `planets` must cover every name in `placements` except South Node (fold the South Node into the North Node paragraph), plus `Asc` (the Ascendant) and `MC` (the Midheaven).
- `aspects` must cover every aspect key in the input, using the key string exactly.
- `patterns` must cover every pattern index. Some patterns overlap (two Wedges on the same opposition, several T-squares sharing planets). Write each one so it stands on its own but doesn't repeat the other's wording; you can mention how it relates to the neighboring pattern.
- `signs` covers each sign that holds at least one placement or angle.
- Asc / MC / house cusps are computed from the recorded birth time; you don't need to caveat that.

Before finishing, reread every entry against the hard bans and fix any violations. Then validate the JSON with `python3 -c "import json;json.load(open('<path>'))"` and check that every required key is present.
