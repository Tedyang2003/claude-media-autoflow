# Horror: what works, what doesn't

Craft notes for this channel's "scary story" genre (horror + true-crime-style
cases merged into one, 2026-07-26). Read alongside `horror.yaml`'s `tone`/
`hook_style` fields - those are the actual instructions given to whoever
writes a script; this file is the compressed reasoning and evidence behind
them, kept short on purpose so it stays worth reading in full every run.

## Core rules

- **Uncanny, not monster.** Make something *familiar* subtly wrong (a
  mirror, a child's imaginary friend, an apartment) rather than introducing
  an external threat. Horror from wrongness and inevitability, not from
  something to fight or outrun.
- **First person by default, one exception.** Testimony framing ("this
  happened to me"), not "here's a story about someone else." The one
  exception: a grounded, procedural case recounted by someone else (the
  r/UnresolvedMysteries convention) reads naturally in third person - stay
  close third there instead of forcing an artificial "I".
- **Two valid registers, don't blend them.** A missing-persons or
  crime-flavored premise can go one of two ways: impossible-element (something
  about the disappearance/reappearance is flatly, inexplicably wrong -
  classic uncanny horror) or grounded-procedural (a real-feeling case told
  with specific concrete details - times, objects, small inconsistencies -
  staying ambiguous the way a real cold case would, no neat solution). Pick
  one per story. A "grounded" case with one inexplicable detail treated as
  incidental, or an impossible-element story hedged with an ordinary
  explanation, is the craft mistake - not picking either register cleanly.
- **Escalation via pattern-then-fracture (impossible-element flavor).**
  Establish a repeated, mundane pattern (a routine check, a habit), then
  have each repetition come back slightly more wrong than the last. Each
  PAYOFF beat must reveal the threat is closer, smarter, or more deliberate
  than the one before it - not just relocate the same discovery somewhere
  new (mirror-then-TV-then-microwave is the canonical miss, see below).
- **There's a ceiling on escalation.** Uncanny stops being uncanny the
  instant it becomes an active physical threat - a doll that's uncanny while
  subtly wrong stops being uncanny the moment it's "running around stabbing
  people," because that's a slasher-monster problem, not an uncanny one. The
  final PAYOFF beat should be the most aware/deliberate expression of the
  *same* non-violent impossible mechanism the story already established,
  never a new violent capability.
- **Grounded-procedural flavor plays by different rules.** Favor concrete
  specific details over dread-adjectives, and keep the LOOP procedurally
  ambiguous or unresolved - a real cold case doesn't get a tidy close. Open
  on the dramatic mid-case moment ("she vanished from a locked room"), not
  biographical setup - backstory comes after the hook, not before it. Order
  the PAYOFF for suspense, not chronology: a false lead or dead end the
  investigation actually chased is worth including before the real answer,
  since it's what makes the reveal feel earned rather than just stated. One
  small, specific human detail about the missing/victim (not a backstory
  dump) is worth more than none - it's what separates a real-feeling case
  from a puzzle box.
- **Narrator confusion can itself be the dread (impossible-element
  flavor).** An unreliable narrator in horror doesn't have to mean a liar -
  more often it means someone who doesn't yet understand what's happening
  around them, so the listener pieces it together first. This is a natural
  fit for the missing-time and time-slip mechanisms below: let the narrator
  state their own confusion plainly (what they don't remember, what they
  wrongly believe) rather than narrating with full retrospective clarity,
  and let the gap between what they know and what the listener has already
  pieced together do some of the dread's work.
- **End on a lingering image, not a resolution.** For impossible-element
  stories that means staying sensorially open (still watching, still
  waiting). For grounded-procedural stories it means staying unresolved.
  Never trail off into a moral or a wrap-up line.
- **Audio-only constraint.** No visuals to lean on, so wrongness has to be
  carried through *countable, named* physical details (a number of turns, an
  exact time, a specific object) rather than mood adjectives like "it felt
  off." A broken count or name is the one kind of "visual" detail that
  survives audio-only narration intact.
- **Pacing as a craft tool, not incidental.** Vary sentence length on
  purpose: a longer, matter-of-fact sentence right before an escalation beat
  (the held breath), then a short blunt one for the beat itself.
- **Title CTR.** Lead with the single most concrete, countable fact of the
  story, stated as a declarative sentence in the first 4-5 words (mobile UI
  truncates long titles) - not a question, not buried after a clause. A
  specific number in the title measurably helps.

## Impossible-element mechanisms (reference)

Four distinct mechanisms for a missing-persons/duplicate-return premise -
pick one, don't blend: **missing time** (a blank memory gap during an
otherwise normal-feeling duration), **changeling** (an indistinguishable
substitute swapped in for the real person - dread from paranoia, nobody else
can tell or cares), **time-slip** (no blank gap; the person has a
continuous, confident, *wrong* sense of what day/year it is), **duplication/
bilocation** (nothing swapped in; the missing person's own belongings or
access - a key, a signature - keep working somewhere they provably
shouldn't). Ask: is the wrongness in what the person believes (time-slip),
doesn't remember (missing time), or in what still impossibly works/exists
around them (duplication)?

## Checklist before finalizing a script

- Does each PAYOFF beat feel more deliberate/aware than the last, or does it
  just repeat the discovery somewhere new?
- Is the wrongness happening to something familiar, not an external monster?
- (Impossible-element) Does the final beat stay within the same non-violent
  mechanism, rather than escalating into physical threat/violence?
- (Grounded-procedural) Is the LOOP still ambiguous/unresolved, not a solved
  mystery? Does it open on the case's dramatic moment rather than
  biography, with at least one false lead before the reveal?
- Would any spatial/visual beat still parse through audio-only narration?
- Does the youtube_title lead with one concrete, declarative fact rather
  than a question or a vague tease?

## Known misses / borderlines

- **Miss (rewritten): `reflection_tv_screen.json`** (mirror to TV to
  microwave) - direct viewer feedback was "not scary." It relocated the same
  discovery three times instead of escalating what each one implied.
- **Borderline: `rideshare_call_own_phone.json`** - good uncanny mechanism,
  but the payoff leans on a spatial distinction ("behind her shoulder" vs.
  "inside the phone") that's easy to see but harder to track by ear alone.
  Worth listening to the rendered narration specifically for whether it
  lands.

## History

- **Liminal-space premises (a disorienting familiar place with nothing to
  run from) were tried and retired.** Do not reintroduce them even from old
  research or PR history discussing the angle favorably.
- **The separate true_crime genre was retired and merged into horror
  (2026-07-26).** Its 7 grounded-procedural premises now live in
  `horror.yaml`; see "two valid registers" above for how the merge changed
  the craft rules.

## Research log

### 2026-07-26 - impossible-element mechanisms, true-crime pacing, short-form craft

No prior dated research section flagged a specific gap, so this pass went
deeper on the three fallback areas: concrete missing-time/time-slip/
duplication tropes, grounded true-crime pacing conventions, and general
narrated short-form horror craft. Findings, and what each changed or
confirmed:

- **Missing time should open on a lost object, not a vague feeling.** The
  classic reference case (L. Ron Hubbard's "Fear") opens with the
  character noticing his hat is missing before he registers that four
  hours are also missing. The concrete, countable loss comes first and the
  time gap is inferred from it, not announced directly. This confirms and
  sharpens the existing missing-time mechanism note: a script in this
  mechanism should surface a small, specific, already-known object or
  detail as wrong first (a missing hat, a full tank now empty, a load of
  laundry already folded) and let the narrator do the arithmetic on-page
  that reveals the gap, rather than opening with "I don't remember what
  happened." This is a stronger HOOK for missing-time stories than
  starting with the confusion itself.
- **Folklore doppelganger "tells" are a ready-made pattern-then-fracture
  device for duplication stories.** European doppelganger folklore holds
  that a double casts no shadow and has no reflection, i.e. there's a
  known, checkable test for the impossible thing. That's a mundane,
  repeatable action (check the shadow, check the mirror) our escalation
  technique already wants, and it comes with a built-in fracture: the
  test should keep passing (no shadow, as expected) right up until it
  doesn't, at which point the double clearing the "should be impossible"
  test is a sharper, more deliberate final beat than just seeing the
  double again somewhere new. Useful specifically for the duplication/
  bilocation mechanism, not a general instruction to add folklore lore
  dumps into scripts.
- **True crime structure: narrative order, not discovery order.** Multiple
  sources on podcast/case writing converge on the same point already in
  our rules (order PAYOFF for suspense, include a false lead) but add a
  sharper framing: open on the single most compelling moment of the case
  (the body found, the detail that overturns the official account) and
  trust that the hook's only job is earning the next few seconds, not
  fully contextualizing the case. Full biographical or timeline context
  can wait until after that moment lands. This is a confirmation of an
  existing rule, not a new one, but it sharpens "open on the dramatic
  moment" into "open on the single most compelling fact, full stop, before
  any context."
- **Grounded true-crime tropes worth having in the toolbox:** a trusted,
  ordinary-seeming person turning out to hold the dark secret (versus a
  stranger), and small case details that only make sense in hindsight.
  These are character/detail patterns for grounded-procedural premises,
  not mechanisms to force into impossible-element stories.
- **General short-form horror craft confirms "one mechanism only."**
  Advice on short horror repeatedly stresses a small cast, one location,
  and one central idea driving the whole piece, plus endings that are
  memorable specifically because they're ambiguous or unsettling rather
  than resolved. This confirms two things already in practice here: don't
  bolt a second impossible element onto a story that already established
  one (the mirror-then-TV-then-microwave mistake was partly this too, not
  just repetition without escalation), and the LOOP beat carries
  disproportionate narrative weight, so it should never be rushed or
  treated as a wrap-up line.

Net effect on this run's scripts: missing-time-flavored beats favor
opening on a specific lost object where the premise allows it; duplication-
flavored beats can use a "checkable folklore tell" as the mundane pattern
that eventually fails; true-crime-flavored scripts open harder on the
single strangest fact with context deferred; and no script this run
introduces more than one impossible mechanism.

### 2026-07-26 - grounded-procedural craft, carried forward from an earlier unmerged run

While preparing this run's branch, an earlier, never-merged run's commit
was found already sitting on the same branch name (10 scripts plus its own
research addition, never opened as a PR). That work predates this repo's
actual true_crime merge commit, so its own pool-status notes are stale
(it believed horror.yaml had zero grounded-procedural premises at all,
which was true of the branch it was working from but not of what actually
landed on main) and its 10 scripts are all impossible-element or liminal.
Its scripts were verified against the current horror.yaml, found valid and
non-duplicative of anything else in the pending pool, and folded into this
run rather than discarded (see the PR for the full list). Its
grounded-procedural research, however, is still accurate and wasn't
duplicated by this run's own research above, so it's captured here:

- **Concrete staging/inconsistency tropes.** Real staged-scene cases turn
  on specific, checkable mismatches: obviously valuable items (cash,
  jewelry) left untouched in a supposed burglary, a claimed distance or
  timeline contradicted by physical evidence or a witness account. For our
  writing, the grounded-procedural equivalent of "one undeniable fact" is
  one specific, checkable physical or record-based mismatch, not a pile of
  vague unease.
- **Avoid the "quiet, tight-knit town" opener as a cliche.** True-crime
  narration reaching for longtime-resident testimony about how peaceful
  and safe the town was, right before the crime undercuts it, is
  recognizable enough now to read as a cliche rather than a hook. Establish
  setting fast without leaning on that specific frame.
- **The unresolved ending still needs a sharp, specific unanswered detail,
  not a shrug.** This matches our own rule that grounded-procedural LOOP
  beats stay unresolved, with an added edge: unresolved has to mean one
  pointed, still-unexplained fact or contradiction, the same way the
  impossible-element register's LOOP needs a specific lingering image
  rather than vague dread, not a story that just trails off.

Sources (from the carried-forward research): [Why Some Crimes Feel
Familiar](https://www.guyhadleigh.com/blog/why-some-crimes-feel-familiar-the-story-patterns-true-crime-fans-can-t-resist),
[Crime Reconstruction - TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/Main/CrimeReconstruction),
[How Investigators Expose Staged Crime
Scenes](https://becomecrimesceneinvestigator.com/how-investigators-expose-staged-crime-scenes/),
[10 Most Unrealistic True Crime Show
Cliches](https://www.watchmojo.com/articles/10-most-unrealistic-true-crime-show-cliches).
