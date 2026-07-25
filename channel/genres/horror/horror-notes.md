# Horror: what works, what doesn't

Living notes on horror story craft for this channel — updated as scripts get
written, rendered, and reacted to. Read alongside `horror.yaml`'s `tone`/
`hook_style` fields (the actual instructions given to whoever writes a
script); this file is the reasoning and evidence behind those instructions,
plus a running log of specific wins/misses so the reasoning doesn't have to
be rediscovered every time.

## What the research says works

Pulled from creepypasta/analog-horror/missing-persons craft analysis
(2026-07-23):

- **The uncanny, not the monster.** The scariest material makes something
  *familiar* subtly wrong (a mirror, a child's imaginary friend, a photo, an
  apartment) rather than introducing an external threat. Horror from
  wrongness and inevitability, not from something to fight or outrun.
- **First-person, direct-address framing.** Found-footage and creepypasta
  both lean on "this happened to me" / "you are the target," not "here's a
  story about someone else." It reads as testimony, not fiction. Our
  first-person narration already does this by default — don't drift into
  third-person distance.
- **Liminal spaces are a distinct fear, not a variant of monster-fear.** The
  backrooms/liminal aesthetic unsettles because there's *nothing to run
  from* — the fear is directionlessness, absence, a familiar place that's
  lost its purpose and won't let you get your bearings. This is a
  structurally different scare than "something is watching you," and our
  pool currently has zero stories built on it.
- **Missing-persons horror needs an impossible element to differ from
  true_crime.** True_crime's job is the grounded, ambiguous, procedural
  mystery (see true_crime.yaml). A missing-persons *horror* story only
  earns its genre if something about the disappearance (or reappearance) is
  flatly impossible, not just unsolved.
- **Pacing: establish a pattern, then fracture it.** The strongest
  structural technique found across sources: show a repeated, mundane
  action or check-in, then have each repetition come back slightly more
  wrong than the last. This is the concrete version of the "escalation"
  note already in horror.yaml's tone field — the pattern-break *is* the
  escalation mechanism, not just a reminder to "raise stakes."
- **End on a lingering image, not a resolution.** Horror's LOOP beat should
  be the scariest unanswered image, not a wrap-up. (true_crime's LOOP can
  stay procedurally ambiguous; horror's should stay *sensorially* open —
  something still watching, still waiting, still unexplained.)

Sources: [Examining the Most Popular Creepypasta Themes and Tropes](https://vocal.media/horror/examining-the-most-popular-creepypasta-themes-and-tropes) · [Creepypasta and the Power of Viral Storytelling](https://vocal.media/horror/creepypasta-and-the-power-of-viral-storytelling-why-some-go-global) · [The Rise of Liminal Horror](https://www.yahoo.com/entertainment/movies/articles/rise-liminal-horror-backrooms-reveals-202700349.html) · [The Philosophy of Liminal Spaces](https://agapesophia.substack.com/p/the-philosophy-of-liminal-spaces) · [Why Are We So Obsessed with Missing Persons Stories?](https://crimereads.com/why-are-we-so-obsessed-with-missing-persons-stories/) · [Sean David Robinson on Why Missing Person Thrillers Are Addictive](https://crimereads.com/sean-david-robinson-on-why-missing-person-thrillers-are-addictive-according-to-science/) · [Everything there is to know about the analog horror genre](https://www.videomaker.com/how-to/directing/film-history/everything-there-is-to-know-about-the-analog-horror-genre/) · [What Is Analog Horror?](https://screenrant.com/what-is-analog-horror-subgenre-explained-examples/) · [The short-form scare: writing horror for TikTok/Shorts](https://thelittlehouseofhorrors.com/the-short-form-scare-a-guide-for-students-for-writing-horror-for-tiktok-and-youtube-shorts/) · [How to Increase Retention & Watch-Time on Shorts](https://virvid.ai/blog/ai-shorts-increase-retention-watch-time)

## Reviewed against our own pool (2026-07-23)

Read all 12 pending scripts against the above. 11 of 12 are strong. One
clear miss, one borderline:

**Miss: `reflection_tv_screen.json`** (mirror → TV → microwave). This is the
one that prompted the horror.yaml tone rewrite in the first place — direct
viewer feedback was "not scary." Diagnosis: it lists three occurrences of
the same discovery in three locations instead of escalating what each one
*implies*. "It moved from the mirror to the TV" is not scarier than "it's
in the mirror" — it's just relocated. Rewritten (see below) so each
occurrence reveals the thing is more deliberate/aware than the last, per
the pattern-break-escalation principle above.

**Borderline: `rideshare_call_own_phone.json`.** Good uncanny mechanism
(calling a number and hearing your own phone answer), but the payoff
depends on a spatial distinction — "behind her shoulder" vs. "inside the
phone she's holding" — that's easy to see on screen and harder to track by
ear alone in a pure-audio medium. Not rewritten (it's not flat, unlike the
TV screen one), but worth listening to the rendered narration specifically
for whether that beat lands, since this is the kind of thing that reads
fine on the page and confuses on audio.

**Strong pattern across the other 10:** all of them commit to one clean,
specific, impossible detail rather than several vague ones, and all end on
an image/line that implies ongoing awareness or intent from whatever the
threat is (it's still watching, still waiting, still approaching) rather
than a solved mystery or a moral.

## Pool gaps (added 2026-07-23)

Added two new premises to `horror.yaml` to cover angles the existing pool
had zero coverage of, both evidenced above as genuinely different scare
mechanisms rather than reskins of what we already have:

- **Liminal space** — no tech gimmick, no watching figure; the scare is a
  familiar place that's lost its bearings (a hallway, stairwell, parking
  garage that goes on longer than it should, or leads somewhere it
  shouldn't).
- **Uncanny missing person** — a disappearance or reappearance with a
  flatly impossible element, kept distinct from true_crime by refusing the
  procedural/ambiguous treatment true_crime is supposed to own.

No scripts written yet for these two - they're premises only, waiting on
the next horror routine run (or hand-written scripts) same as any other
unscripted premise in the pool.

## Checklist for writing/reviewing a horror script

- Does each beat in the PAYOFF reveal something *more* deliberate, closer,
  or aware than the beat before it — or does it just repeat the discovery
  somewhere new?
- Is the wrongness happening to something familiar/mundane, not introducing
  an external monster?
- Would the ending line work as a freeze-frame — an image that's still
  unresolved and still watching — rather than a wrap-up or a solved
  mystery?
- If the story hinges on a spatial or visual distinction, will it still be
  parseable through audio narration alone (no visuals to lean on)?

## Deeper research: liminal-through-audio, impossible missing-persons mechanisms, narrated pacing (2026-07-24)

This run's research deliberately skipped re-covering "why creepypasta/uncanny
works" (already established above) and went narrower on three specific gaps.

**(a) How liminal/analog horror lands disorientation with no visual medium.**
Analog horror leans heavily on sound design itself (tape hiss, static,
distorted ambient tone) to carry the dread, and liminal-space writing more
broadly works by making the *setting* disorienting before anything even
happens: a corridor that doesn't lead where it should, a loop that returns to
the same point, a stretched or distorted sense of scale, so the reader feels
wrongness in the space itself ahead of any discrete event. The actionable
translation for us, since we have neither sound design nor visuals, only
narration: the wrongness has to be carried through *countable, trackable*
physical details stated aloud (a number of turns, a number of doors, a named
landmark recurring) rather than mood adjectives like "it felt off" or "the
air felt wrong." An audience with zero visual reference can only track what's
explicitly counted or named. This sharpens our existing pattern-then-fracture
rule specifically for liminal premises: the "pattern" should be something
countable (three lefts to the loading dock, the fourth floor button, the same
red fire door), and the "fracture" should break that exact count or name, not
a vague sense of wrongness, since a broken number is the one kind of "visual"
detail that survives audio-only narration perfectly intact. Time-of-night
specificity (the deadest hour of a graveyard shift, the exact minute) does
the same job liminal fiction gets from "transitional" settings like dawn or
the last day of a season: it's a concrete anchor the ear can hold onto.
Source: [Liminal Spaces: Writing Horror in Places Between](https://cwesleyclough.wordpress.com/2025/10/06/liminal-spaces-writing-horror-in-places-between/), [Writing the In-Between: Liminality, Time Distortion, and the Architecture of Fear](https://www.gilliamwritersgroup.com/blog/writing-the-in-between-liminality-time-distortion-and-the-architecture-of-fear), [Analog Horror | Aesthetics Wiki](https://aesthetics.fandom.com/wiki/Analog_Horror), [What Is Liminal Horror? | Cafe Crashdown](https://cafecrashdown.com/liminal-horror/)

**(b) Concrete impossible-element mechanisms for missing-persons horror.**
Two tropes map directly onto what we need. "Missing Time" is the mechanism
where a person's life visibly jumps, at work one moment and home the next,
with no memory of the interval, used across fiction for anything from
possession to abduction; it's the exact shape of our existing "no memory of
ever being gone" substory. "Changeling" folklore (a substitute swapped in for
the real, taken person, indistinguishable on the surface) is the mechanism
behind exact-duplicate-return stories and doppelganger horror generally,
which draws its dread from paranoia (nobody else can tell, or worse, nobody
else cares) rather than from a chase or a monster. The craft lesson for our
pool: the impossible element needs to be ONE undeniable, singular fact (zero
memory of three years, an old key that still fits a door it has no right to
fit, a healed injury that comes back unhealed) rather than a pile of
suspicious-but-explainable clues, since a pile of clues is what turns the
story back into true_crime's ambiguous procedural territory instead of
horror's flatly impossible territory. Source: [Missing Time - TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/Main/MissingTime), [Changeling - TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/Main/Changeling)

**(c) Pacing/hook notes specific to narrated (not visual) short-form horror.**
Beyond the curiosity-gap hook already in horror.yaml, short-form horror
guidance breaks the runtime into a build-up phase that establishes a
repeated, slightly-off pattern, and a turn/reveal phase that reframes what
came before, which lines up with our existing 4-beat structure (CONTEXT
plus early PAYOFF as the build, late PAYOFF plus LOOP as the turn). The one
addition worth banking: several sources note pacing and delivery cadence
(a pause before the reveal, short clipped phrasing at the turn versus longer
sentences during the mundane setup) matter as much as word choice for
suspense. We don't control TTS delivery directly, but we can encode cadence
into the script text itself: keep the pattern-establishing sentences a
little longer and more matter-of-fact, then drop to short, blunt sentences
right at each escalation beat and especially the LOOP line, so the sentence
rhythm itself does the work a pause or vocal shift would do in a
performed reading. Source: [The short-form scare: writing horror for TikTok/Shorts](https://thelittlehouseofhorrors.com/the-short-form-scare-a-guide-for-students-for-writing-horror-for-tiktok-and-youtube-shorts/)

**How this changed this run's approach:** the liminal and missing-person
scripts below lean on one countable/trackable detail each (a turn count, a
floor number, a key, a specific memory gap) rather than atmosphere alone, and
every script written this run tightens toward short, blunt sentences at each
escalation beat and the final LOOP line specifically, rather than spreading
the reveal across a longer sentence.
