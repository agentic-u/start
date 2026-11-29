# Recorded arrival clips

Read the current public clip library at https://agenticu.surf/clips.json and select `id: g-welcome`. Use that entry's `file`, `poster` and `captions` URLs for the in-thread welcome. No university account or CLI installation is needed to read the library. Keep its URLs for this arrival; do not substitute an older rehearsal URL or guess an object path. If the library is unavailable or the entry is missing, say the welcome could not be loaded and continue helping without it.

Ryan's 2026-11-29 take covers the hello and celebration, what becomes possible, the capability graph, permissions and ways to get started. It is a full continuous draft, not a short greeting. Do not require playback to finish before helping; the owner can read, reply and work while it plays. Missing points are explained by staff, never attributed to Ryan.

The same current library holds phone, voice and university clips. Inspect an entry before selecting it: a recording may describe an older sequence. Clips accompany a real step or celebrate an observed accomplishment; they never prove it occurred.

For HTML, fill the arrival template's `WELCOME_POSTER`, `WELCOME_CAPTIONS` and `WELCOME_SOURCES` from the current entry. `WELCOME_SOURCES` is a list of native `<source>` elements: when `av1` is present, put it first with `type='video/webm; codecs="av01.0.05M.10,opus"'`, followed by `file` with `type="video/mp4"`. When `av1` is absent, include only the MP4 source. Do not also set `src` on the `<video>` itself: that overrides source selection. The browser selects a codec it can play, so older devices retain MP4 playback without a second player.

T3 supports remote MP4s on their own line as Markdown images; use `file` for that form. AV1 playback is qualified through native HTML video sources, not assumed for every Markdown embed. If embedding is unavailable link the actual recording and keep instructions readable.
