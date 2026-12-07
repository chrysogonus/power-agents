# Slide markup

`source.html` holds only slides: one `<section class="slide LAYOUT">` per slide,
in order. Each has a headline (`<h1>` on the title slide, `<h2>` elsewhere), its
content in `<div class="body">`, and the speaker notes in `<aside class="notes">`.
Images are paths relative to `source.html`; the build embeds them. Use only the
classes below: the house style in `assets/shell.html` sets every colour, size,
and space.

## title

The opening slide states the deck's message. The line below names the occasion
and date, never "Presentation about …".

```html
<section class="slide title">
  <h1>Wir empfehlen, den Online-Antrag im März in zwei Bezirken zu testen</h1>
  <div class="body"><p>Amtsleitung Wohngeld · 12. Januar 2027</p></div>
  <aside class="notes">Kernaussage zuerst: …</aside>
</section>
```

## statement

The headline alone carries the slide. Optionally one short line beneath it.

```html
<section class="slide statement">
  <h2>Zwei von drei Anträgen kommen unvollständig an</h2>
  <aside class="notes">…</aside>
</section>
```

## number

One figure, and one line saying what it means. `<small>` for a unit.

```html
<section class="slide number">
  <h2>Jeder unvollständige Antrag kostet das Amt eine Woche</h2>
  <div class="body">
    <div class="figure">7 <small>Tage</small></div>
    <p>Rückfrage per Brief, Antwort abwarten, erneut prüfen.</p>
  </div>
  <aside class="notes">…</aside>
</section>
```

## visual

A chart, diagram, or screenshot across the full width. `figcaption` is optional;
use `<p class="source">` for an external data source.

```html
<section class="slide visual">
  <h2>Die meisten Rückfragen betreffen nur drei Felder</h2>
  <div class="body">
    <figure>
      <svg viewBox="0 0 1500 520" role="img" aria-label="Rückfragen nach Feld">
        <text x="0" y="60" font-size="30">Einkommen</text>
        <rect class="bar accent" x="420" y="22" width="980" height="56"/>
        <text x="1410" y="60" font-size="30">48 %</text>
        <text x="0" y="180" font-size="30">Miete</text>
        <rect class="bar" x="420" y="142" width="460" height="56"/>
        <text x="890" y="180" font-size="30">22 %</text>
      </svg>
    </figure>
  </div>
  <aside class="notes">…</aside>
</section>
```

A screenshot with a marked spot; `spot` is positioned in percent of the image:

```html
<figure>
  <div class="shot">
    <img src="images/antrag.png" alt="Antragsformular, Schritt Einkommen">
    <span class="spot" style="left: 12%; top: 40%; width: 46%; height: 14%"></span>
  </div>
</figure>
```

## split

At most three short points on the left, one visual on the right.

```html
<section class="slide split">
  <h2>Das Formular fragt nur noch, was das Amt nicht schon weiß</h2>
  <div class="body">
    <ul>
      <li>Adresse aus dem Melderegister</li>
      <li>Einkommen aus dem letzten Bescheid</li>
    </ul>
    <figure><img src="images/vorausgefuellt.png" alt="Vorausgefülltes Formular"></figure>
  </div>
  <aside class="notes">…</aside>
</section>
```

## compare

Before and after, side by side. The `after` side gets the accent label.

```html
<section class="slide compare">
  <h2>Der Antrag dauert zehn statt vierzig Minuten</h2>
  <div class="body">
    <div class="side"><h3>Bisher</h3><p>Papierformular, 14 Seiten, Nachweise per Post</p></div>
    <div class="side after"><h3>Jetzt</h3><p>Online in 6 Schritten, Nachweise als Foto</p></div>
  </div>
  <aside class="notes">…</aside>
</section>
```

## steps

Only for a real sequence, at most five steps; the numbers come from the style.

```html
<section class="slide steps">
  <h2>Ein Antrag braucht jetzt drei Schritte</h2>
  <div class="body">
    <ol><li>Angaben prüfen</li><li>Nachweise fotografieren</li><li>Absenden</li></ol>
  </div>
  <aside class="notes">…</aside>
</section>
```

## ask

The last main slide: the decision or next step, on the accent colour.

```html
<section class="slide ask">
  <h2>Wir bitten heute um Ihre Zustimmung zum Test ab März</h2>
  <div class="body">
    <ul><li>Zwei Bezirke, drei Monate</li><li>Auswertung im Juni</li></ul>
  </div>
  <aside class="notes">…</aside>
</section>
```

## appendix

Backup for questions, after the ask; numbered A1, A2. Smaller type is allowed,
the 24px minimum still holds. Tables live here or on `visual` slides.

```html
<section class="slide appendix">
  <h2>Datenquellen und Annahmen</h2>
  <div class="body">
    <table>
      <thead><tr><th>Zahl</th><th>Quelle</th></tr></thead>
      <tbody><tr><td>1.200 Anträge/Monat</td><td>Statistik Bezirksamt 2026</td></tr></tbody>
    </table>
  </div>
</section>
```

## Status labels

In progress decks: `<span class="status ok">im Plan</span>`, `status warn`,
`status risk`, always with the word, never colour alone.
