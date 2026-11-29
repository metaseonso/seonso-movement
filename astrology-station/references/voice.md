# Client copy rules

Everything a client can read (the page, the reading, the hover labels, and what you say in a guided session) follows these. Each rule exists because a draft broke it and Seonso caught it.

## Say what it means, never how the page works
- No sentences about lines, layers, filters, buttons, drawers, beams, axes, "true latitude", "log scale", "exaggerate", orbs, or what the code does. ("The gold axis points away from here" was build commentary that reached a client. Never again.)
- Numbers sit in one quiet line under the prose (position · house · distance). The prose carries the meaning.
- The NASA note is one plain line in a drawer: "Position confirmed against NASA JPL to within 0.21″." Detail lives in About the data.

## Speak like an astrologer, not a glossary
- Synthesize: planet + sign + house + its strongest aspects into one picture of the person, with concrete life situations.
- An aspect drawer explains *this* pair in *these* signs and houses. Explaining "a trine is easy" in general isn't enough.
- How close an aspect is matters only when it changes the meaning ("the tightest aspect in the chart, so people notice it first").
- Confident, traditional, mainstream Western meanings. No invented symbolism.

## Banned (check.py lints for these)
- Em and en dashes in prose. Definitions as colon fragments ("Mars: drive").
- "It's not X, it's Y", "not just X but Y", "Picture…", "Imagine…", "Think of it as…", "In other words", "Ultimately", "At its core", "Remember".
- journey, tapestry, navigate, embrace, lean into, unlock, delve, resonate, profound, deeply, truly, beautifully, "powerful" as filler, "energy" more than once a paragraph.
- Reflexive triplets. The word "honest" in any form.

## Names and persons
- Client pages use the client's name ("Marco's Moon", "he") where "your" would confuse whose chart it is. Own pages use "you".
- Pronouns: use the client's if known. Seonso is they/them.
- Template tokens `{{Your}} {{your}} {{you}}` become "Marco's / Marco's / Marco" or "Your / your / you". So never write a template sentence that needs a verb to agree with `{{you}}` ("how {{you}} think" breaks).

## Facts you must get right
- Say the North Node's sign from the chart, never from memory of another chart (a slip once named the sign from a different chart).
- Positions come from build.py output only. Don't recompute in your head.
