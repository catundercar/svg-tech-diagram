# Component Snippets

Copy-paste building blocks for common diagram elements. All assume the base template's CSS classes are loaded (`c-*` ramps, `t`/`ts`/`th` text classes, arrow marker).

## Single-line box (44px tall)

For quick labels with no subtitle.

```html
<g class="c-purple">
  <rect x="240" y="60" width="200" height="44" rx="8" stroke-width="0.5"/>
  <text class="th" x="340" y="82" text-anchor="middle" dominant-baseline="central">Box label</text>
</g>
```

Replace `c-purple` with any ramp. Vertical center: y = box_y + height/2 = 60 + 22 = 82.

## Two-line box (56px tall)

The most common box type — title + subtitle.

```html
<g class="c-teal">
  <rect x="240" y="60" width="200" height="56" rx="8" stroke-width="0.5"/>
  <text class="th" x="340" y="80" text-anchor="middle" dominant-baseline="central">Title</text>
  <text class="ts" x="340" y="100" text-anchor="middle" dominant-baseline="central">Subtitle ≤5 words</text>
</g>
```

Title at y = box_y + 20 (top third). Subtitle at y = box_y + 40 (bottom third).

## Tall multi-line box (80px+)

For boxes listing 3-4 short items. Don't make boxes taller than 100px.

```html
<g class="c-blue">
  <rect x="200" y="60" width="280" height="100" rx="8" stroke-width="0.5"/>
  <text class="th" x="340" y="84" text-anchor="middle" dominant-baseline="central">Section title</text>
  <text class="ts" x="340" y="108" text-anchor="middle" dominant-baseline="central">First item</text>
  <text class="ts" x="340" y="128" text-anchor="middle" dominant-baseline="central">Second item</text>
  <text class="ts" x="340" y="148" text-anchor="middle" dominant-baseline="central">Third item</text>
</g>
```

20px line spacing between subtitle items.

## Decision diamond (use sparingly)

Honestly, prefer a regular box with a question subtitle — diamonds are visually noisy. But if you must:

```html
<g class="c-amber">
  <polygon points="340,60 440,110 340,160 240,110" stroke-width="0.5"/>
  <text class="th" x="340" y="110" text-anchor="middle" dominant-baseline="central">Decision?</text>
</g>
```

Note: text inside diamonds doesn't get auto-themed because polygons aren't in our CSS selector. Add `class="fill-main"` if needed.

## Straight arrow (vertical)

```html
<line x1="340" y1="118" x2="340" y2="158"
      class="stroke-main" stroke-width="1.5" marker-end="url(#arrow)"/>
```

10px gap from each box edge: source box ends at y=116, arrow starts at y=118; target box starts at y=160, arrow ends at y=158.

## Straight arrow (horizontal)

```html
<line x1="240" y1="100" x2="280" y2="100"
      class="stroke-main" stroke-width="1.5" marker-end="url(#arrow)"/>
```

## L-bend arrow (avoid crossing other elements)

```html
<path d="M 100 100 L 100 200 L 300 200"
      fill="none" class="stroke-main" stroke-width="1.5"
      stroke-linecap="round" stroke-linejoin="round"
      marker-end="url(#arrow)"/>
```

`fill="none"` is REQUIRED. `stroke-linejoin="round"` makes the corner clean.

## Curved arrow (gentle bend)

```html
<path d="M 100 100 Q 200 100 200 200"
      fill="none" class="stroke-main" stroke-width="1.5"
      marker-end="url(#arrow)"/>
```

Q control point creates a quadratic Bezier. Use only when the geometry calls for it (e.g., feedback loops curving back).

## Arrow with label

```html
<text class="ts" x="340" y="100" text-anchor="middle">forwards to</text>
<line x1="340" y1="108" x2="340" y2="148"
      class="stroke-main" stroke-width="1.5" marker-end="url(#arrow)"/>
```

Label goes ABOVE the arrow's start, with `class="ts"` (12px). Don't put labels on the arrow midpoint — they collide with everything.

## Container with regions (structural)

```html
<!-- Outer container -->
<g class="c-gray">
  <rect x="40" y="40" width="600" height="280" rx="20" stroke-width="0.5"/>
  <text class="th" x="340" y="68" text-anchor="middle">Container name</text>
</g>

<!-- Inner region A -->
<g class="c-purple">
  <rect x="60" y="100" width="280" height="200" rx="10" stroke-width="0.5"/>
  <text class="th" x="200" y="124" text-anchor="middle">Region A</text>
  <text class="ts" x="200" y="144" text-anchor="middle">Description</text>
</g>

<!-- Inner region B -->
<g class="c-teal">
  <rect x="360" y="100" width="260" height="200" rx="10" stroke-width="0.5"/>
  <text class="th" x="490" y="124" text-anchor="middle">Region B</text>
  <text class="ts" x="490" y="144" text-anchor="middle">Description</text>
</g>
```

20px padding between container's inside edge and inner regions. Container has larger `rx="20"`, inner regions have `rx="10"`.

## Leader line + side label (conceptual diagrams)

For labeling parts of a drawn shape without putting text on top:

```html
<line x1="280" y1="160" x2="468" y2="160"
      class="stroke-muted" stroke-width="0.5" stroke-dasharray="2 2"/>
<circle class="fill-muted" cx="280" cy="160" r="2"/>
<text class="ts" x="476" y="164">Component name</text>
```

Dashed leader line (`stroke-dasharray="2 2"`), small dot at the anchor point, label to the right.

## Title above diagram

```html
<text class="th" x="340" y="32" text-anchor="middle">Diagram title</text>
```

Always at y=32 (8px from top of viewBox), centered. One line, no subtitle. Diagram content starts at y=60+.

## Highlight ring (focus an element)

```html
<rect x="237" y="57" width="206" height="62" rx="10"
      fill="none" stroke="#D85A30" stroke-width="2"/>
```

A 2px-wide ring 3px outside the box edges (box at x=240,y=60,w=200,h=56). Use a mid-ramp hex (here `#D85A30` = coral 400) for visibility in both modes.

## Group of 3 horizontal boxes (template)

```html
<!-- 3 boxes evenly spaced, full width -->
<g class="c-purple">
  <rect x="40" y="60" width="186" height="56" rx="8" stroke-width="0.5"/>
  <text class="th" x="133" y="80" text-anchor="middle" dominant-baseline="central">Box A</text>
  <text class="ts" x="133" y="100" text-anchor="middle" dominant-baseline="central">Subtitle</text>
</g>
<g class="c-teal">
  <rect x="246" y="60" width="186" height="56" rx="8" stroke-width="0.5"/>
  <text class="th" x="339" y="80" text-anchor="middle" dominant-baseline="central">Box B</text>
  <text class="ts" x="339" y="100" text-anchor="middle" dominant-baseline="central">Subtitle</text>
</g>
<g class="c-coral">
  <rect x="452" y="60" width="186" height="56" rx="8" stroke-width="0.5"/>
  <text class="th" x="545" y="80" text-anchor="middle" dominant-baseline="central">Box C</text>
  <text class="ts" x="545" y="100" text-anchor="middle" dominant-baseline="central">Subtitle</text>
</g>
```

Math: total width 600 = 3×186 + 2×20 (gaps) = 558 + 42 = 600. ✓

Box centers: 40+93=133, 246+93=339, 452+93=545.

## Group of 4 horizontal boxes (template — tight!)

```html
<g class="c-gray">
  <rect x="40" y="60" width="135" height="44" rx="8" stroke-width="0.5"/>
  <text class="th" x="107" y="82" text-anchor="middle" dominant-baseline="central">Item 1</text>
</g>
<g class="c-gray">
  <rect x="195" y="60" width="135" height="44" rx="8" stroke-width="0.5"/>
  <text class="th" x="262" y="82" text-anchor="middle" dominant-baseline="central">Item 2</text>
</g>
<g class="c-gray">
  <rect x="350" y="60" width="135" height="44" rx="8" stroke-width="0.5"/>
  <text class="th" x="417" y="82" text-anchor="middle" dominant-baseline="central">Item 3</text>
</g>
<g class="c-gray">
  <rect x="505" y="60" width="135" height="44" rx="8" stroke-width="0.5"/>
  <text class="th" x="572" y="82" text-anchor="middle" dominant-baseline="central">Item 4</text>
</g>
```

Math: 4×135 + 3×20 = 540 + 60 = 600. ✓ At 135px width, you can fit ~16 chars at 14px medium.

## Vertical column (top-down flow)

```html
<g class="c-blue">
  <rect x="240" y="60" width="200" height="56" rx="8" stroke-width="0.5"/>
  <text class="th" x="340" y="80" text-anchor="middle" dominant-baseline="central">Step 1</text>
  <text class="ts" x="340" y="100" text-anchor="middle" dominant-baseline="central">Description</text>
</g>
<line x1="340" y1="118" x2="340" y2="148"
      class="stroke-main" stroke-width="1.5" marker-end="url(#arrow)"/>

<g class="c-blue">
  <rect x="240" y="150" width="200" height="56" rx="8" stroke-width="0.5"/>
  <text class="th" x="340" y="170" text-anchor="middle" dominant-baseline="central">Step 2</text>
  <text class="ts" x="340" y="190" text-anchor="middle" dominant-baseline="central">Description</text>
</g>
<line x1="340" y1="208" x2="340" y2="238"
      class="stroke-main" stroke-width="1.5" marker-end="url(#arrow)"/>

<g class="c-blue">
  <rect x="240" y="240" width="200" height="56" rx="8" stroke-width="0.5"/>
  <text class="th" x="340" y="260" text-anchor="middle" dominant-baseline="central">Step 3</text>
  <text class="ts" x="340" y="280" text-anchor="middle" dominant-baseline="central">Description</text>
</g>
```

Pattern: box height 56 + 30 gap (arrow + spacing) = 86px stride. For N boxes:
```
total_height = N × 56 + (N-1) × 30 = 86N - 30
viewBox H   = 60 (top margin) + total_height + 40 (bottom)
            = 86N + 70
```

For 3 boxes: H = 86×3 + 70 = 328. Round up to 340.
