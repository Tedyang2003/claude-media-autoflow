Drop royalty-free/licensed instrumental tracks here for the true_crime genre.
`channel/pick_bgm.py` picks randomly from whatever's in this folder when
rendering a true_crime video (see channel/genres/true_crime/true_crime.yaml for the tone
this should match: grounded, procedural, suspenseful - not melodramatic).

Supported formats: mp3, m4a, aac, wav, flac, ogg, opus, wma.

A handful of tracks (5-10) is plenty - repeats across videos are fine, same
as background footage. If this folder is empty, generate.sh falls back to
the pipeline's default random-from-generic-pool behavior instead of failing.
