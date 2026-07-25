Drop royalty-free/licensed instrumental tracks here for the relationship_drama
genre. `channel/pick_bgm.py` picks randomly from whatever's in this folder
when rendering a relationship_drama video (see
channel/genres/relationship_drama/relationship_drama.yaml for the tone this should match:
interpersonal and specific, quiet betrayals rather than melodrama).

Supported formats: mp3, m4a, aac, wav, flac, ogg, opus, wma.

A handful of tracks (5-10) is plenty - repeats across videos are fine, same
as background footage. If this folder is empty, generate.sh falls back to
the pipeline's default random-from-generic-pool behavior instead of failing.
