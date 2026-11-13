# Lessons from the B-side pane

What went wrong with mascots in the `/soundtrack` pane itself, with the
symptom, the cause and the fix. The drawing lessons, which apply to any
mascot, are in `LESSONS.md` beside this file.

## What worked

- **Pixel art at 4 px per cell** matches the pane's retro look (mono text,
  colored dividers).
- **Re-reading the mascot when the pane opens**, so editing an SVG needs a
  pane reopen, not a plugin reload.
- **The studio before the pane**: all four moods dance side by side in the
  browser pane, so the user can judge motion without switching music.

## What didn't

### A frozen mascot
- Seen: the mascot is drawn and colored by the vibe but never moves.
- Why: Windows had "Animation effects" off (Settings → Accessibility → Visual
  effects). The Desktop app reports that as `prefers-reduced-motion`, and the
  mascot's reduced-motion rule stopped every animation.
- Check: `SystemParametersInfo(0x1042)` (SPI_GETCLIENTAREAANIMATION) returns
  false. In PowerShell:
  `Add-Type -Namespace W -Name U -MemberDefinition '[DllImport("user32.dll")] public static extern bool SystemParametersInfo(uint a, uint b, ref bool c, uint d);'; $on=$false; [void][W.U]::SystemParametersInfo(0x1042,0,[ref]$on,0); $on`
- Fix: the plugin option `motion: always` adds `motion-always` to the root,
  and every mascot scopes its rule as `svg:not(.motion-always) *`. Keep the
  default (`auto`) respecting the OS setting.

### A stale mascot after editing the SVG
- Seen: "it still shows the old one" after `/reload-plugins`.
- Why: the mod read the mascot once at session start, and `/reload-plugins`
  only restarts a mod whose code changed. Only the SVG had changed.
- Fix: `/soundtrack pane` re-reads the file on every open.

### The mascot sleeping while music plays
- Seen: sleep mood with a track clearly playing, right after a reload.
- Why: B-side stops polling in idle sessions (no turn in 10 minutes). A
  reload resets the activity clock, and slash commands are not turns.
- Fix: an open pane counts as activity, and `/soundtrack` polls at once.

### Fixed pane size
- Seen: blurry, uneven pixels for a 32-cell mascot.
- Why: the pane forced 80 px, 2.5 px per cell.
- Fix: the pane uses the mascot's own `width`/`height`: a whole multiple of
  the grid.

### The terminal's invisible Svg
- Seen: the terminal pane showed an empty box instead of the kaomoji.
- Why: the terminal's element table includes an `Svg` that draws nothing.
- Fix: check `e.surface !== 'terminal'` (done in the pane's code).

### A terminal mascot that filled the pane
- Seen: "mascot takes so much space": a 32×32 mascot drawn two pixels a
  cell is 32 columns by 16 rows, most of a terminal side pane.
- Why: a terminal cell holds at most two square pixels (`▀` with a text and
  a background color), so the only way to make it smaller is fewer pixels.
- Fix: the terminal caps the mascot at 10 rows and shrinks taller ones by
  whole factors, each block as its most common color (the darker on a tie,
  so outlines and eyes survive). Halved, a 32×32 character keeps its
  silhouette and colors; fine hair strands get busy. The user liked the
  result's own charm: don't chase more detail there.

## Environment notes (Windows, Desktop app)

- `/config` is not available in the Desktop app: plugin options go in
  `~/.claude/settings.json` under `pluginConfigs["b-side@<marketplace>"].options`, the key as
  `enabledPlugins` names it.
- Mod render errors are not in the Desktop app's logs. If a pane goes blank,
  reproduce it with `claude plugin test` and real data before guessing.
- Desktop text cuts long lines at the end: put the important part first.
