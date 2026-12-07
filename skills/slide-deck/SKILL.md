---
name: slide-deck
description: Use when the user wants a presentation or slide deck about a plan, a feature, or a repository for a non-technical audience, such as management, customers, or public-authority staff. Builds one self-contained HTML deck with speaker notes, written in plain language, and checks every slide in a real browser. For public-facing web pages use design-taste-frontend; for app screens and dashboards use frontend-design.
metadata:
  evaluation-status: unmeasured
---

## Scope and integration

Apply this skill to the requested target and task. User instructions and project
conventions take precedence; loading it does not authorize commits, pushes,
publishing, or unrelated changes.

A deck is an argument for people who will never read the code. Every slide makes
one claim the audience cares about and shows the evidence for it. The leading
test for every sentence, number, and picture is **purpose**: what does the
audience know, believe, or do because it is there? Whatever fails the test goes.

Paths below are relative to this skill's directory.

## 1. Brief

Ask one batched round of at most four questions, each with your recommended
answer, and skip whatever the user already said:

- **Audience**: who sits in the room, and what they care about (money, time,
  risk, their staff, citizens).
- **Purpose**: get a decision, explain what was built, or report progress, and
  the one thing the audience should do or remember afterwards.
- **Language**: German or English; for German, _Sie_ or _du_.
- **Time slot**: default ten minutes, which means 6–10 main slides.

Done when audience, purpose with its one outcome, language, and slot are known.

## 2. Gather facts

Read the source: the plan file, a research document (`docs/research/`), the
feature's code, or the repository. Collect, with where each came from:

- the problem as the people affected experience it;
- what changes, for whom, and when;
- numbers: people affected, time, money, dates, before and after;
- risks and open decisions.

Facts come only from sources. A number the story needs but the sources lack
becomes a question to the user; leave it out until they answer. Done when every
claim you intend to make has a source or a pending question.

## 3. Ghost deck

Before any HTML, write the **ghost deck**: the one-sentence message of the whole
deck, then the headline of every slide in order. Each headline is a full
sentence that states a claim (at most two lines), and read alone, the headlines
tell the whole story. Take the arc for the purpose from
[`references/story.md`](references/story.md) and the wording rules from
[`references/writing.md`](references/writing.md).

Show the ghost deck to the user and wait for their corrections, unless they told
you to go straight through. Done when the user accepted the headlines.

## 4. Design each slide

For every headline choose the one piece of evidence that proves it, using
[`references/visuals.md`](references/visuals.md): a big number, a before and
after, a simple chart, a diagram of at most five boxes, a real screenshot with
one marked spot, or at most three short points. Write what you will say in the
speaker notes: the notes carry the explanation, the slide carries the claim and
its proof. Technical backing goes into the notes or into appendix slides after
the closing slide.

Done when every main slide has a headline, one piece of evidence, and notes.

## 5. Build

Create the deck folder: follow the project's location for presentations if it
has one; otherwise use `docs/decks/<slug>/`, next to the plan or research the deck
comes from, or under the folder the session started in. Put images in
`images/` inside it. Write `source.html` with one `<section>` per slide, using the
markup in [`references/layouts.md`](references/layouts.md), then build:

```bash
python3 scripts/deck.py build docs/decks/<slug>/source.html -o docs/decks/<slug>.html --lang de
```

The build embeds the font and every image, so the deck works offline on any
laptop; it refuses remote URLs. Edit `source.html` and rebuild for every change.
The built file is the deliverable.

## 6. Check

```bash
python3 scripts/deck.py check docs/decks/<slug>.html --shots <scratch-dir>/shots
```

The check fails on overflowing slides, headlines over two lines, text under
24px, more than 40 words besides the headline, missing notes or alt text, more
than one visual, filler phrases, emoji, remote resources, and a deck that does
not end on an `ask` slide. It saves one 1920×1080 screenshot per slide. Put the
screenshots in a scratch directory outside the repository.

Fix every failure, then look at every screenshot and judge each slide as the
audience will see it:

- Apply the purpose test; merge or cut slides that fail it.
- Remove one more element from any slide that feels busy.
- Confirm the eye lands first on what the headline claims.

If no browser is available, the check says the rendered rules were skipped; tell
the user, and ask them to open the deck and page through it. Done when the
check passes and you have looked at every screenshot after your last change.

## 7. Report

Give the user:

- the deck's absolute path, and the source folder;
- the headlines in order;
- every assumption or open number they should confirm;
- how to present: open the file in a browser, `f` for full screen, arrow keys or
  a presenter clicker to move, `n` for the speaker notes, and print to PDF (one
  slide per page) to send it.

Nothing is committed; the user decides whether the deck belongs in the
repository.
