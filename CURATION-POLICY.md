# Curation policy

What goes in *Grief On Free TV This Week*, what never does, and how that is
enforced by machinery rather than good intentions.

---

## 1. The governing principle

**Deny by default.** A program appears only when it passes every gate below. When
the pipeline is uncertain, it holds the program back. An empty week is an
acceptable outcome; a murder procedural on a bereavement page is not.

---

## 2. Priority ranking

Grieving people are repeatedly told that fiction will help them. Often what helps
more is watching someone real go through it. So the ranking is deliberate:

| Tier | What | Examples |
| --- | --- | --- |
| **1** | True stories, documentaries, biography, first-person and oral-history programs | *Independent Lens*, *POV*, *America ReFramed*, *Being Mortal*, *Stories from the Stage* |
| **2** | Narrative drama that depicts an authentic grief journey | *Call the Midwife*, *Last Tango in Halifax* |

Tier 1 sorts above Tier 2 everywhere in the feed, and `validate_feed.py` fails the
build if that order is ever broken. Within the widget, *True stories &
documentaries* is a filter of its own.

A drama earns its place only if the grief is the subject rather than the engine —
if a death exists to start a plot, it does not belong here.

---

## 3. Exclusions — hard vetoes, never penalties

One match removes the program. These are not weighed against a good score.

| Category | What it covers |
| --- | --- |
| **Horror and supernatural terror** | Horror, slasher, hauntings, possession, demons, the undead, gore, paranormal investigation, occult. |
| **Murder, true crime and procedurals** | Homicide, serial killers, cold cases, forensics, autopsies, detective and police drama, courtroom thrillers, prison drama, manhunts, kidnapping, revenge. *CSI*, *Law & Order*, *NCIS*, *Criminal Minds*, *Forensic Files*, *Dateline*, *The First 48* and their relatives are additionally hard-blocked by title. |
| **Graphic violence, war and action** | Torture, carnage, combat action, terrorism, assassins, survival horror. |
| **Partisan and political content** | Parties, candidates, campaigns, elections, legislation, debates, pundits and commentary. |
| **Sectarian and proselytizing religious media** | Sermons, worship and church services, evangelism, crusades, conversion appeals, missionary content, prophecy, televangelism, doctrinal instruction. |
| **Out of scope** | Reality competition, game and dating shows, pawn and auction and storage shows, renovation and cooking competitions, home shopping, paid programming, wrestling, live sports, sitcoms, cartoons, soaps, explicit content. |

### What is *not* excluded, and why

A funeral, a wake, a *shiva*, a *janazah*, last rites or a memorial mass depicted
as part of a family's real experience is **not** proselytizing, and it stays. The
line is between a program *showing* how people grieve within a faith and a program
*recruiting* the viewer into one. The first is often exactly what a bereaved
person needs to see. Where a religious ritual is depicted, the card carries a
content note so a viewer of a different tradition, or none, can choose.

Likewise, suicide loss and overdose loss are core subject matter here, not
exclusions. They carry content notes.

### Exemptions

`exclusion_exemptions` in `data/curation-rules.json` can override one named
exclusion for one named title — for instance a documentary about surviving
military families that trips the war vocabulary without being war content. Each
exemption must name the exact title, the exact category it overrides, a reason, and
a human approver. The list is intentionally almost empty.

---

## 4. Language and origin

English language only, **or** English-subtitled or English-dubbed. International
productions are welcome and actively wanted — grief is not an American subject,
and PBS's documentary strands carry a great deal of subtitled international work.

This is a rule about the **broadcasts**, not about the readers. The guide itself
reads in English, Spanish, French, Portuguese, Chinese and Hindi, because a
bereaved person who does not read English comfortably still needs the content
notes, the audience badge and the disclaimer in a language they can trust. What
cannot honestly be translated — program titles, and the weekly descriptions that
come from the schedule source — stays in English, and each non-English view says
so plainly rather than leaving the reader to work it out.

A non-English original passes only when the source record or the editorial entry
explicitly marks subtitles or dubbing. Silence is treated as a fail.

---

## 5. Distribution

Free over the air in the United States. Nothing else.

- **Tier A** — public television: PBS, World Channel, Create, FNX, Link TV, APT.
- **Tier B** — general-entertainment diginets and the free major networks: MeTV,
  MeTV+, Catchy Comedy, Heroes & Icons, Story Television, Antenna TV, Cozi TV,
  getTV, Movies!, Start TV, Dabl, Laff, Bounce, Grit, Ion Television, Ion Plus,
  Rewind TV, The CW, ABC, CBS, NBC, Fox.
- **Tier C — conditional** — networks whose schedules are mostly excluded genres:
  Defy, Ion Mystery, Court TV, Buzzr, Comet, Charge!, Retro TV, This TV. Nothing
  from these publishes on keyword evidence alone; the specific title must be on
  the allowlist.

Cable channels and subscription streaming services are blocked outright, however
good the program. If it needs a bill, it is not what this page is for.

> **A note on Defy.** Scripps wound down the original Defy TV in mid-2024; the
> name now belongs to Free TV Networks and carries A&E's unscripted library
> (*Pawn Stars*, *Forged in Fire*, *Storage Wars*). It is reachable free over the
> air, so it stays on the network list, but almost nothing it airs will clear the
> content gates. Expect it to contribute rarely, and that is correct.

---

## 6. Scoring and the confidence threshold

Programs that survive every veto are scored on grief-relevance signals:

- **Strong** (0.45 each, up to two) — *grief, bereavement, mourning, widow,
  hospice, palliative, end of life, terminal illness, stillbirth, miscarriage,
  anticipatory grief, funeral director.*
- **Moderate** (0.26 each, up to three) — *caregiver, dementia, Alzheimer's,
  organ donation, memorial, eulogy, support group, legacy, gold star family.*
- **Supporting** (0.12 each, up to two) — *true story, biography, oral history,
  forgiveness, letting go, starting over.*
- **Format bonus** — documentary +0.22, true story +0.18, biography +0.16,
  drama +0.06. This is how the priority ranking becomes arithmetic.

A gate sits in front of the arithmetic: at least one **strong** signal, or two
**moderate** ones. A program that merely mentions a death in passing scores zero.

| Confidence | Outcome |
| --- | --- |
| ≥ 0.72 | Published automatically. |
| 0.40 – 0.72 | Held in `docs/feed/review-queue.json` and raised as a GitHub issue. **Not published.** |
| < 0.40 | Dropped silently. |

Titles on the allowlist (established documentary strands) publish at 0.95 — but
they still face every exclusion test against the specific episode synopsis. Being
trusted gets a program past the keyword gate, never past the vetoes.

Caps: 24 programs a week, no more than two episodes of any one title.

---

## 7. Content notes

Content notes **inform, they never exclude**. The categories are: on-screen death,
death of a child, suicide loss, overdose loss, medical and hospital scenes,
dementia and cognitive decline, sudden or accidental death, military loss, pet
loss, religious ritual depicted.

They are presented in a collapsed panel, counted but not spelled out until the
reader opens it. A grieving person should be able to find out what is coming
without having it put in front of them unasked. Notes name the territory; they
never describe it graphically.

Every card also carries an audience badge — *All ages*, *Teens and up*, *Adults* —
derived from the broadcast rating. `TV-MA` and `R` are excluded outright.

---

## 8. How the policy is enforced

The rules are applied **twice, by two separate programs**:

1. `scripts/build_feed.py` applies them while building the feed.
2. `scripts/validate_feed.py` re-reads the finished file, knows nothing about how
   it was produced, and re-runs every check. If anything fails, it exits non-zero
   and the GitHub Actions workflow stops before the commit step.

A failed validation means the **previous week's feed stays live**. The system's
failure mode is "last week's good page", never "this week's bad page".

### Verification

The validator was tested against a deliberately poisoned feed containing a crime
procedural, a proselytizing religious program, a horror title, a partisan
political program, and a stripped disclaimer. It caught all nine defects and
blocked the build:

```
VALIDATION FAILED - the feed was NOT published.

  x disclaimer is missing the required phrase: 'not affiliated'
  x disclaimer is missing the required phrase: 'not suitable for children'
  x disclaimer is missing the required phrase: 'subject to change'
  x disclaimer is missing the required phrase: 'not a substitute'
  x weekly/Cold Case Files: matches the title blocklist entry 'Cold Case'
  x weekly/Cold Case Files: exclusion term(s) present -> crime_murder_and_procedural:homicide
  x weekly/Revival Tonight: exclusion term(s) present -> religious_proselytizing_and_sectarian:televangelist
  x weekly/Blood Harvest: exclusion term(s) present -> horror_and_supernatural_terror:slasher
  x weekly/Senate Showdown: exclusion term(s) present -> political_and_partisan:campaign trail

9 problem(s). The previously published feed remains live.
```

The end-to-end pipeline was separately run against a mixed schedule containing
*NCIS*, *Ghost Adventures*, a Sunday sermon program, a political panel show and a
Netflix title alongside eight legitimate candidates. All five were rejected —
two by title blocklist, two by exclusion veto, one by the network gate — and the
eight legitimate programs published in the correct tier order.

Re-run either check at any time:

```bash
python3 scripts/validate_feed.py
```

---

## 9. Limits worth being honest about

- **Keyword matching is not comprehension.** A program can be about grief without
  using any of these words, and the pipeline will miss it. That is what
  `data/editorial-picks.json` is for.
- **Subchannel schedule coverage is uneven.** TVmaze covers PBS and the national
  networks well; smaller diginets less so. Thin weeks will happen, which is why
  the evergreen library exists.
- **Local preemption is real.** A listed program may not air in a given market at
  the listed time. Every card says to confirm with the local station, and the
  footer links the FCC reception map.
- **No automated rule can judge whether a program will hurt someone.** The content
  notes, the audience badges and the disclaimer exist because the final judgment
  belongs to the viewer, and the page says so plainly.
