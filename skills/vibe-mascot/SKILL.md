---
name: vibe-mascot
description: "Make, edit or fix an animated pixel-art mascot for the B-side /soundtrack pane (an SVG in ~/.claude/vibe/mascots/ that dances in four moods). Any kind of mascot, whether a character, an animal, an object or a creature. Use when someone asks for a new mascot, wants an existing one to look or move differently, wants to hand-edit a mascot's pixels or watch it dance in a browser, or reports a mascot that is frozen, stale, misdrawn or leaves trails."
---

# Making a B-side mascot

A B-side mascot is a pixel-mascot sprite whose states are the pane's four
moods. This skill is the B-side layer: the pane's contract, where the files
go and how to select a mascot. Drawing follows the general pixel-mascot
skill, copied here as `KIT.md` with its kit in `scripts/` (`<kit>` below).

Read, in this order, before drawing anything:

1. this file (the B-side contract and the substitutions below);
2. `KIT.md`, the drawing workflow;
3. `LESSONS.md`, the kit's lessons, and `PANE_LESSONS.md`, the pane's.

## Where things go

The plugin's own folder is replaced on every update, so nothing the user
makes goes there:

| What | Where |
| --- | --- |
| The mascot SVG the pane loads | `~/.claude/vibe/mascots/<name>.svg` (`%USERPROFILE%\.claude\vibe\mascots\`) |
| Its builder and hand edits | `~/.claude/vibe/mascot-src/make_<name>.py`, `<name>_overrides.json` |
| The kit (`<kit>`) | this skill's `scripts/` folder, inside the installed plugin |

These replace KIT.md's "Where things go": don't ask the user for a folder.

## The contract (what the pane does, what the SVG must do)

The pane replaces the first `<svg` of the file with
`<svg class="<mood>[ motion-always]" style="--beat:<s>s;--vibe:<hex>"`.

| On the root      | Values                                                                 |
| ---------------- | ---------------------------------------------------------------------- |
| mood class       | `m-bounce` (most music), `m-sway` (calm), `m-bang` (aggressive), `m-sleep` (silence) |
| `motion-always`  | present when the user set the plugin option `motion` to `always`        |
| `--beat`         | seconds per beat: bounce 0.5, sway 0.75, bang 0.35 (BPM is not known)  |
| `--vibe`         | the current vibe's color as hex                                        |

So the SVG must:

1. Leave the root's `class` and `style` empty: call `s.svg(...)` without
   `state=`. The four moods are the states; style each with
   `.m-<mood> .part{...}`.
2. Put every color in a CSS class inside its own `<style>`. `var(--vibe)` works
   only in CSS; `fill="var(--vibe)"` as an attribute is ignored. Give effects
   and one accent the vibe color.
3. Time motion from the beat: `var(--beat,.5s)`, with each mood's value as
   the fallback.
4. Scope reduced motion so the user's opt-out works:
   `@media (prefers-reduced-motion:reduce){svg:not(.motion-always) *{animation:none!important}}`
5. Have a `<title>` (used as alt text) and no `<script>`, no `on…=`, no
   external images, fonts or links. It runs in a script-less sandboxed frame.
6. Stay under 131,072 characters (the pane's hard limit). 20-35 KB is normal.
7. Set its own drawn size with `width`/`height` on the root, a whole multiple
   of the grid: 20 cells at 80 px, 32 cells at 128 px (4 px per cell).
8. Stay inside what the terminal pane can read (MASCOTS.md, "In the
   terminal"): it redraws the SVG as half-block cells itself, so motion is
   `steps(1)` translates in whole px and opacity blinks; rotation, scaling
   and easing show only as the resting pose there. The kit's builders
   already write that subset. Over 20 pixels tall, the terminal draws the
   mascot at half size.

The mood comes from how the track feels, which Haiku judges once per track
whatever its genre: aggressive (angry, loud, distorted, shouted; grunge can
be, a metal ballad isn't) → `m-bang`; calm → `m-sway`; any other music →
`m-bounce`; nothing playing → `m-sleep`. `m-bang` means intense, not
"headbang": a custom mascot may show whatever it likes per mood (one
character mascot shows a gloomy face in silence instead of sleeping).

## Following KIT.md for B-side

- **States**: always the four moods above; don't ask the user for states.
  When the default for a mood doesn't suit the character, ask what fits.
- **Template**: `<kit>/example_mascot.py` here is B-side's Miso (the default
  mascot, `mascots/miso.svg`, in headphones, four moods). Copy it, not the
  general one KIT.md describes. `<kit>/example_charmap.py` is Bop, the 20×20
  mascot drawn from character maps, for simple shapes.
- **Build, preview, studio**: as in KIT.md, with the paths above:
  ```bash
  cd ~/.claude/vibe/mascot-src
  PYTHONPATH=<kit> python make_<name>.py ../mascots/<name>.svg
  python <kit>/preview.py ../mascots/<name>.svg sheet.png
  python <kit>/studio/server.py --svg ../mascots/<name>.svg --build make_<name>.py
  ```
  `<kit>/profile.json` makes the preview and the studio show the four moods
  in pane order (bounce, sway, bang, sleep) with their beats, adds the vibe
  color buttons, forces motion on, and keeps a builder-less mascot's edits in
  `~/.claude/vibe/studio/<name>/`. To look at one mood up close, pass
  `--states m-bang` to the preview.
- **Hand it over** (instead of KIT.md's last step): the file is already in
  `~/.claude/vibe/mascots/` (the pane looks there first, then in the
  plugin's own `mascots/`, then falls back to Miso). The plugin option
  `mascot` names it (without `.svg`). In the Desktop app, where `/config` is
  unavailable, that is `~/.claude/settings.json`:
  ```json
  "pluginConfigs": { "b-side@<marketplace>": { "options": { "mascot": "<name>" } } }
  ```
  with the key as it appears under `enabledPlugins` in the same file
  (`b-side@b-side` for an install from GitHub). Ask before editing the
  user's settings. After changing the option, the user runs
  `/reload-plugins`. After editing only the SVG, reopening `/soundtrack pane`
  is enough: the pane re-reads the file on every open.
- **Check it live**: ask the user to open the pane while music plays and
  confirm the motion, in the desktop app and, if they use one, a terminal
  session. If nothing moves at all, see "Frozen mascot" in PANE_LESSONS.md
  before touching the art.

## Files in this skill

| File | What it is |
| --- | --- |
| `KIT.md`, `LESSONS.md` | The general pixel-mascot skill and its lessons (vendored). |
| `PANE_LESSONS.md` | Lessons specific to the B-side pane. |
| `KIT_VERSION` | The pixel-mascot commit the vendored files come from. |
| `scripts/pixelkit.py`, `pixel_overrides.py`, `preview.py`, `studio/` | The kit (vendored). |
| `scripts/profile.json` | B-side's moods, beats and vibe swatches for the preview and studio. |
| `scripts/example_mascot.py` | Miso, B-side's default mascot (`mascots/miso.svg`); the template to copy. Rebuild that SVG after editing it. |
| `scripts/example_charmap.py` | Bop, the other shipped mascot, 20×20, from character maps. |

The vendored files come from
[pixel-mascot](https://github.com/cheeseburgerhere/pixel-mascot), the source
of truth: change them there and refresh with `tools/sync_kit.py` (README,
"Working on it"), never here. `MASCOTS.md` at the plugin's root is the
user-facing version of the contract, for people drawing a mascot by hand.
