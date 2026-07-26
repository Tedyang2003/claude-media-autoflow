# Cloud routines — what they are and how to manage them

The content pool (`channel/genres/<genre>/<genre>.yaml` and
`channel/scripts_pending/`) is
kept stocked by scheduled Claude cloud agents ("routines"). This doc is
about *those routines themselves* — how they're set up, and how to ask me
(Claude) to create, change, or manage them. For what they actually produce
and how the local pipeline consumes it, see `channel/README.md` §5.

## What a routine actually is

A routine is a scheduled cloud agent session — it runs on Anthropic's cloud
infrastructure on a cron schedule, with its own fresh checkout of a GitHub
repo. It is **not** a local process, doesn't touch your machine at all, and
starts with zero memory of any previous run or of this conversation. Every
run gets the task instructions fresh from the routine's stored prompt.

Because it only has repo access (no local filesystem), a routine can read/
write files and open PRs, but it can never directly update anything on your
machine — you always have to `git pull` after merging its PR.

## Current routines (all Friday 9am Singapore time / 1am UTC)

| Routine | Genre | Trigger ID |
|---|---|---|
| Weekly horror story pool + scripts | horror | `trig_01HhNX4gtZYcni1LVAZxgwZ9` |
| Weekly revenge story pool + scripts | revenge | `trig_01NYj894mtGPjp7BwMtnTNkC` |
| Weekly relationship drama story pool + scripts | relationship_drama | `trig_013j5PQTBcFMrqwiRkCQPnvu` |

`horror` is now a broad "scary story" genre covering both impossible-element
horror and grounded true-crime-style cases (see `channel/genres/horror/
horror.yaml`'s `tone` field) - the separate true_crime genre/routine was
retired and merged into it on 2026-07-26. Its trigger
(`trig_01JUARczPCN2cvg1dB8K6hro`) can't be deleted via the API, so it's
disabled and renamed to `RETIRED - true_crime merged into horror (do not
enable)` instead; re-enabling it would fail since `channel/genres/
true_crime/` no longer exists.

Each remaining routine is scoped to exactly one genre (reads/writes only
that genre's YAML file and script subfolder) so a run's effort doesn't get
diluted across multiple tones in one session, and so none of them ever
collide writing to the same files. There's also an old combined-genre
routine (`trig_012Bv7vg2kLRgAVj6tKaufwa`), disabled and kept only for
history.

Repo: `https://github.com/Tedyang2003/claude-media-autoflow`

## How to ask me to create a new routine

Just tell me in plain language, e.g.:
> "Set up a weekly routine that does X for genre Y, scheduled for Z."

I need to know, and will ask if you don't specify:
- **What it should actually do** — the more specific the better, since the
  routine gets zero context beyond what's in its stored prompt (it doesn't
  see this conversation)
- **Schedule** — day/time in your local time; I'll convert to the UTC cron
  expression (minimum interval is 1 hour, and cron times are always UTC)
- **Which repo** it needs access to

One-time setup requirement: the repo needs the Claude GitHub App installed
and granted access (separate from your own git push access) — I'll tell you
if a routine creation fails because of this, with a link to fix it.

## How to ask me to manage an existing one

All of these just require asking me directly, in this or a future
conversation — I use the trigger IDs above:
- **Change what it does or when it runs** — describe the change, I update
  the routine's stored prompt or schedule
- **Run it right now** instead of waiting for the schedule — just ask
- **Check its status / list all routines** — I can query this directly
- **Disable it** — I can do this myself (sets `enabled: false`, keeps it
  around for history)
- **Delete it entirely** — I can't do this via the API; I'll give you the
  link to `https://claude.ai/code/routines` where you can remove it
  yourself

## Things worth knowing

- **Claude Pro vs. the routines**: routines run under your claude.ai
  account access, not a separate Anthropic API key/billing — you don't need
  to set up anything extra for the routines themselves (this is different
  from, and unrelated to, ever wiring an Anthropic API key directly into
  MoneyPrinterTurbo's own script generation, which we decided against - see
  `channel/README.md` §6).
- **A routine's prompt is the entire spec** — it has no access to this
  conversation's context, so vague instructions produce vague/generic
  output. The 4 genre routines' prompts are quite long and explicit
  (schema, format, hard rules like "no em dashes") specifically because of
  this.
- **Splitting work across multiple routines** (like the 4 genre ones) is a
  real lever for quality — a single routine trying to do too much in one
  session risks diluting effort on the later parts of the task. If a
  routine's output quality seems to fall off partway through, that's the
  first thing to check.
