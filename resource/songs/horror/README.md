Drop royalty-free/licensed instrumental tracks here for the horror genre.
`channel/pick_bgm.py` picks randomly from whatever's in this folder when
rendering a horror video (see channel/genres/horror/horror.yaml for the tone this
should match: eerie, slow-building dread, grounded rather than jump-scare-y).

Supported formats: mp3, m4a, aac, wav, flac, ogg, opus, wma.

A handful of tracks (5-10) is plenty - repeats across videos are fine, same
as background footage. If this folder is empty, generate.sh falls back to
the pipeline's default random-from-generic-pool behavior instead of failing.
