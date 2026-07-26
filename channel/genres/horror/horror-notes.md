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

## Research: three distinct missing-persons mechanisms, and audio-horror pacing craft (2026-07-25)

Note: the pending script pool was found empty at the start of this run (all
33 premise/substory combos in horror.yaml unscripted), not just thin, so this
run treated the full pool as backlog rather than only new entries. Research
this run deliberately skipped re-covering ground from 07-23/07-24 (uncanny
vs. monster, liminal disorientation via countable detail, missing time,
changeling, general pacing) and went narrower on two specific follow ups.

**Three separate impossible-element mechanisms for missing-persons horror,
not two.** 07-24 logged "missing time" (a memory gap during otherwise
normal-feeling duration) and "changeling" (an indistinguishable substitute
swapped in for the real person) as the two available mechanisms. Digging
further surfaces a third, genuinely distinct one: **time-slip** (the Rip Van
Winkle mechanism, where a person's subjective sense of duration flatly
mismatches the time that actually passed, most simply used when the returned
person still insists it's the day they vanished, references appointments and
events from that exact week as upcoming, and reacts to now-old changes as if
they just happened). Time-slip differs from missing time because there's no
blank gap: the person has a continuous, confident, wrong sense of when "now"
is, which plays as more actively unsettling in dialogue than a blank "I don't
remember" would. There's also a fourth angle worth naming separately from
changeling: **duplication/bilocation** (nothing is swapped in, the missing
person's own ordinary belongings or access, a key, a lock, a signature, keep
working or keep existing somewhere they provably shouldn't, without anyone
claiming to be a copy). The distinguishing craft question for picking between
these three for a given substory: is the wrongness in what the person
*believes* (time-slip), in what they *don't remember* (missing time), or in
what still impossibly *works or exists* around them (duplication)? Source:
[Missing Time - TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/Main/MissingTime),
[Timeslip (Series) - TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/Series/Timeslip),
[Time-Slip - Wikipedia](https://en.wikipedia.org/wiki/Time-Slip),
[Doppelgänger - TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/Main/Doppelganger),
[Doppelmerger - TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/Main/Doppelmerger)

**Audio-only horror craft, from horror podcast writing (Knifepoint Horror and
similar).** The named suspense tools (a ticking clock, a creaking floorboard,
sudden silence) are consistently *stated sensory facts* the narrator names
aloud, not moods described in the abstract, which confirms rather than
replaces the 07-24 countable/named-detail rule for liminal premises, and
extends it to non-liminal premises too: any beat meant to land dread should
be a specific named sound, number, or object, never just "something felt
wrong." The other actionable idea is a pacing metaphor, sprint, jog, then
pause, for varying rhythm deliberately rather than by feel. We can't control
TTS delivery (no pauses, no whisper), but we can encode the metaphor directly
into sentence length: a slightly longer, matter-of-fact sentence right before
an escalation beat (the "held breath"), then a short, blunt sentence for the
beat itself. This matches style_base's existing sentence-variance instruction
and didn't require any change to horror.yaml's tone or hook_style fields,
since it confirms an existing rule rather than surfacing a new one. Source:
[Crafting Darkness: Captivating Audio Horror Writing](https://11thhouraudio.com/learn/writing/audio-horror-writing/),
[Podcast Storytelling Techniques](https://podcastingauthority.com/podcast-storytelling-techniques/)

**How this changed this run's approach:** each of the 5 scripts written this
run was assigned exactly one of the three missing-persons/uncanny mechanisms
above (never blended), keeps its single escalation detail numeric or named
(a turn count, a number of minutes, a floor number, seconds of mirror delay)
rather than atmospheric, and places a longer setup sentence immediately
before each escalation beat and a short one for the beat itself, per the
sprint/jog/pause idea.

## Research: the uncanny-to-active-threat ceiling, and Shorts title CTR craft (2026-07-26)

Pending pool at start of this run: 5 of 33 premise/substory combos scripted
(the liminal building premise, the 3-year-missing-woman premise, and one
reflection substory), 28 unscripted. Plenty of backlog, so no new premises
added this run. Research skipped re-covering uncanny-vs-monster,
liminal-through-audio, the three missing-persons mechanisms, and general
pacing (all logged 07-23 through 07-25) and went narrower on two follow-ups.

**There is a ceiling on escalation: uncanny stops being uncanny the moment it
becomes an active, physical threat.** Horror craft sources are specific that
the uncanny is a register, not just a lower gear of monster horror. An
object read as uncanny (subtly wrong, faintly threatening, ambiguous) stops
producing that effect the instant it crosses into overt action, the
canonical bad example being a living doll that stops being uncanny the
moment it's "just running around stabbing people," because at that point
it's a slasher-monster problem, not an uncanny one. This matters for our
pattern-then-fracture rule specifically at the final escalation beat: our
existing rule (each beat should be more deliberate, closer, or aware than
the last) is correct, but "more deliberate" has to keep expressing itself
through the same impossible-but-non-violent mechanism the story established,
not resolve into the thing lunging, chasing, or causing physical harm. A
reflection getting a full minute behind and staying mid-gesture is still
uncanny. A reflection climbing out of the mirror to grab the narrator would
cross into monster-horror and, per this principle, would read as less scary,
not more, despite being a "bigger" event. Practical rule for every script
this run and going forward: the final PAYOFF beat should be the most aware
or most deliberate expression of the same non-violent impossible mechanism,
never a new violent capability the earlier beats didn't already imply.
Source: [Underpinning Your Horror in the Uncanny](https://countercraft.substack.com/p/underpinning-your-horror-in-the-uncanny), [How to Use the Uncanny in Your Writing](https://mythcreants.com/blog/how-to-use-the-uncanny-in-your-writing/)

**Shorts-specific title CTR craft.** Beyond "under 100 characters" (YouTube's
hard limit, already in the pending-script README), Shorts-specific guidance
is narrower: declarative statements outperform questions, the concrete
keyword/fact should land in the first four or five words (mobile UI often
truncates past 55 to 60 characters even though the field allows more), and a
specific number in the title measurably lifts CTR versus a title with none.
This confirms rather than overturns what our best existing titles already do
("My Building Only Has 8 Floors. The Elevator Panel Lit Up Floor 11.",
"Her Watch Hasn't Lost A Second In 3 Years, It's Just 3 Years Behind") and
gives a concrete standard to hold every future title to: lead with the
single most concrete, countable fact of the story, state it declaratively,
and don't bury it after a throat-clearing clause. Source: [YouTube Title Best Practices: 12 Rules for Higher CTR (2026)](https://humbleandbrag.com/blog/youtube-title-best-practices), [YouTube Title Formulas 2026: 25 Formats That Hit 8%+ CTR](https://fluxnote.io/guides/how-to-write-viral-youtube-titles-2026)

**How this changed this run's approach:** every script written this run was
checked so its final escalation beat sharpens awareness/intent through the
same established mechanism rather than adding a new violent or physical
capability, and every youtube_title this run leads with one concrete
countable fact stated as a declarative sentence rather than a question or a
vague tease.
