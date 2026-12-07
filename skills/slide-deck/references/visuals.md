# Visuals that prove the headline

Each main slide has at most one visual (two on a `compare` slide), and its job is
to prove the headline. Choose by the kind of claim:

| The headline claims | Show |
| --- | --- |
| a single magnitude ("jeder dritte Antrag …") | one big number (`number` layout) |
| a change ("von 14 auf 3 Tage") | before and after (`compare`), or two bars |
| a comparison between a few things | horizontal bar chart |
| a development over time | a line or a few bars per period, one series highlighted |
| how parts work together | a diagram of at most five boxes |
| what the product looks like or does | a real screenshot with one marked spot |
| a sequence people go through | `steps`, only when the order is real |
| a few separate facts | at most three short points, no visual |

When no visual proves the claim better than the sentence, use a `statement`
slide: the headline alone, large.

## Charts (inline SVG)

- Horizontal bars for comparisons; labels sit directly at the bars, so no legend
  and no axis lines are needed. Values are written at the end of each bar.
- One bar or line in the accent colour (`class="bar accent"`): the one the
  headline is about. Everything else uses `class="bar"` (grey).
- At most six categories. Fewer is clearer.
- Start bars at zero. Round the numbers as in the text.
- Text in charts is at least 26px at full slide size: with a `viewBox` the same
  width as the drawing area (for example `viewBox="0 0 1500 600"` in a full-width
  figure), `font-size="28"` stays 28px. The checker measures this.
- State the source below the chart in a `<p class="source">` when the data
  comes from outside the project.

## Diagrams (inline SVG)

- At most five boxes (`rect class="box"`), each named in the audience's words
  ("Antragsformular", "Sachbearbeitung"), never service or table names.
- One highlighted box (`class="box accent"`, its label `class="on-accent"`) for
  the part the headline is about.
- Connectors are plain lines or arrows (`class="link"`); the reading direction
  is left to right or top to bottom.

## Screenshots

- Real screenshots only: from the user, from a running app via `agent-browser`
  when it is installed and the app runs locally, or from existing project docs.
  A drawn imitation of an interface is never a substitute; without a real one,
  choose another visual.
- Crop to the part that proves the headline; a whole browser window shows
  everything and therefore nothing.
- Mark the one spot to look at with a `spot` frame (see `layouts.md`).
- Use realistic, non-personal example data; check screenshots for real names,
  addresses, or IDs before using them.

## Never

Icons above text in rows of cards, stock photos, illustrations of people at
laptops, emoji, gradients, shadows, glows, decorative shapes, logos as filler,
numbered markers (01 / 02 / 03) on things that are not a sequence, and any
second accent colour. The house style is fixed in `assets/shell.html`; slides
use its classes instead of their own colours or fonts.
