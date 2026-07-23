# AI Story Channel

A personal automated pipeline for a short-form (vertical, Shorts-style)
narrated story video channel. Picks a genre and story, narrates it over
background gameplay footage, transcribes subtitles, and renders the final
video — with zero manual editing per video.

**Start here → [`channel/README.md`](channel/README.md)** for full setup and
usage instructions.

## What this actually is

Forked from [harry0703/MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo)
(an open-source AI short-video generation tool) and heavily customized for
one specific channel workflow. The original project's WebUI, general-purpose
multi-provider LLM script generation, and broader feature set have been
stripped down or replaced — this is not meant to be a general-purpose tool
anymore, just this channel's production pipeline.

## How it works, in short

1. **Content pool** — story premises live in [`channel/genres/`](channel/genres),
   one YAML file per genre (horror, true crime, revenge, relationship
   drama). Finished, ready-to-render scripts are written by Claude ahead of
   time (not a local LLM at generation time) and stored in
   [`channel/scripts_pending/`](channel/scripts_pending), one subfolder per
   genre. Four separate scheduled cloud routines keep this pool stocked,
   each researching trends and writing scripts for its own genre only.
2. **Footage** — you record your own gameplay, [`channel/process_footage.sh`](channel/process_footage.sh)
   slices it into clips and crops them to vertical.
3. **Generation** — [`channel/generate.sh`](channel/generate.sh) picks an
   unused story + a matching pre-written script + an unused clip, narrates
   it (Edge TTS), transcribes subtitles (Whisper), and renders the final
   video via a dockerized CLI pipeline.

See [`channel/README.md`](channel/README.md) for the actual runbook —
starting the stack, generating videos, adding content, troubleshooting.
