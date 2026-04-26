# Layout Rules

Spacing, alignment, and the math behind a diagram that doesn't visually break. Most "AI-generated diagram looks bad" failures trace to layout, not content.

## The viewBox

**Width is fixed at 680**. Always:
```html
<svg width="100%" viewBox="0 0 680 H" ...>
```

Why 680? It's the de-facto inline width for technical content (chat, blog, doc viewers). Diagrams wider than this either get clipped or shrunk awkwardly. Diagrams narrower waste horizontal space.

If your content is naturally narrow, **don't shrink the viewBox** — center the content within the 680 width. The font sizing math depends on 680 being the rendering width.

## Computing the height

**Don't guess H.** Compute it after placing the bottom-most element:

```
H = max(y + height) across all elements + 40
```

The `+40` is bottom padding. Without it, the last box hugs the diagram's bottom edge and looks cramped.

For text, use the baseline + 4px descent as the bottom edge:
```
text_bottom = y + 4    (since y is the baseline for default-aligned text)
```

## Safe area

Place all content within:
```
x:  40 ≤ x ≤ 640
y:  40 ≤ y ≤ H - 40
```

This leaves 40px margins on all sides. Boxes and arrows that extend past these bounds will look clipped.

## Spacing constants

Memorize these — they're used everywhere:

| Element | Value |
|---------|-------|
| Gap between sibling boxes (horizontal) | **20px minimum** |
| Gap between rows (vertical) | **30-40px** |
| Padding inside a box (text to edge) | **12px each side** (built into box_width formula) |
| Margin around the diagram (viewBox edge) | **40px** |
| Length of arrow before/after touching a box | **10px** (arrow stops 10px from edge) |

## Box dimensions (recap from typography.md)

| Box type | Height | Use |
|----------|--------|-----|
| Single-line | 44px | Just a title |
| Two-line | 56px | Title + subtitle |
| Tall (rare) | 80px+ | Multi-row content, e.g. listing 3-4 items |

Width is computed from text. Default width for short labels: **160-200px**. For decision diamonds or important nodes: **220px**.

## Horizontal layout patterns

### Pattern: 2 boxes in a row

```
viewBox width = 680
content width = 680 - 40 (left margin) - 40 (right margin) = 600
2 boxes + 1 gap = 600 → each box ≈ 290px
gap = 20

Box A: x=40,  width=290
Box B: x=350, width=290
```

### Pattern: 3 boxes in a row

```
3 boxes + 2 gaps (20px each) = 600
each box = (600 - 40) / 3 ≈ 186px

Box A: x=40,  width=186
Box B: x=246, width=186
Box C: x=452, width=186
```

### Pattern: 4 boxes in a row (the maximum!)

```
4 boxes + 3 gaps = 600
each box = (600 - 60) / 4 = 135px
That's tight — only short labels fit. Consider 2 rows of 2 instead.

Box A: x=40,  width=135
Box B: x=195, width=135
Box C: x=350, width=135
Box D: x=505, width=135
```

### Pattern: 5+ boxes — DON'T

If you have 5+ items in a row, use one of:
- **2 rows of 3 (or 3 + 2)** — vertical wrapping
- **Single column** — top-to-bottom flow
- **Split into two diagrams** — one overview + one detail

Cramming 5+ boxes into 600px gives you ≤108px each, which fits maybe 12 chars at 14px. That's not enough.

## Vertical layout patterns

### Pattern: Top-down flow (most common flowchart)

```
Top box:    y=40
Arrow:      y=84  → y=118  (down 34px)
Next box:   y=120
Arrow:      y=164 → y=198
Next box:   y=200
...

Spacing between boxes (top of next - bottom of prev) = ~36px
This gives ~10px clearance on each end of the arrow + arrow length itself.
```

### Pattern: Centered in viewBox horizontally

For a box of width W centered:
```
x = (680 - W) / 2
```

For the arrow connecting two centered boxes:
```
arrow_x = 340  (always — that's 680/2)
```

## Arrow rules

### Arrow markers

Always include the standard marker in `<defs>`:

```html
<defs>
  <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5"
          markerWidth="6" markerHeight="6" orient="auto-start-reverse">
    <path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke"
          stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
  </marker>
</defs>
```

The `context-stroke` keyword makes the arrowhead inherit the line's color — a green line gets a green arrowhead, a gray line gets a gray one. **No color mismatches.**

Use `.stroke-main` / `.stroke-muted` classes from the base template for neutral connectors. Do not write `stroke="var(--t)"` or `stroke="var(--s)"` on connectors; some SVG-to-PNG exporters drop those lines.

### Drawing arrows

```html
<!-- Straight arrow -->
<line x1="340" y1="84" x2="340" y2="118"
      class="stroke-main" stroke-width="1.5"
      marker-end="url(#arrow)"/>

<!-- L-shaped arrow (when straight would cross a box) -->
<path d="M 100 100 L 100 200 L 300 200"
      fill="none" class="stroke-main" stroke-width="1.5"
      marker-end="url(#arrow)"/>
```

**CRITICAL**: Connector `<path>` elements MUST have `fill="none"`. Without it, SVG renders the path as a filled black blob.

### Arrow stroke width

**1.5px** is the standard. Don't use 1px (looks weak) or 2px (looks heavy). Stroke for diagram borders is **0.5px** — thin and refined.

### Arrow paths must not cross unrelated boxes

If a straight arrow from A to B would pass through C (a box not involved in this arrow), route around with an L-bend:

```
WRONG:                     RIGHT:
  [A]                        [A] -.
    \                              |
     \-> [C]                      [C]
          \                        |
           [B]                    [B] <-'
```

Compute the bend coordinates explicitly. Don't rely on visual approximation.

### Arrow labels

Put labels in the BOX subtitle when possible. Floating labels on arrow midpoints crash with other elements and look amateur.

If you must label an arrow:
```html
<text class="ts" x="340" y="100" text-anchor="middle">forwards to</text>
<line x1="340" y1="105" x2="340" y2="140"
      class="stroke-main" stroke-width="1.5" marker-end="url(#arrow)"/>
```

Place the label slightly above the arrow's midpoint, with `text-anchor="middle"` centered on the arrow's x.

## Container/region pattern (structural diagrams)

For "things inside other things":

```html
<!-- Outer container: lightest fill, larger rx -->
<g class="c-gray">
  <rect x="40" y="40" width="600" height="300" rx="20" stroke-width="0.5"/>
  <text class="th" x="340" y="68" text-anchor="middle">Container name</text>
</g>

<!-- Inner regions: 20px padding inside container -->
<g class="c-purple">
  <rect x="60" y="100" width="280" height="220" rx="10" stroke-width="0.5"/>
  <text class="th" x="200" y="124" text-anchor="middle">Region A</text>
</g>

<g class="c-teal">
  <rect x="360" y="100" width="260" height="220" rx="10" stroke-width="0.5"/>
  <text class="th" x="490" y="124" text-anchor="middle">Region B</text>
</g>
```

**20px padding minimum** between container edge and inner regions. Don't let inner shapes touch outer shape edges.

## Border radius

| Use | Value | Effect |
|-----|-------|--------|
| Box / region | `rx="8"` | Subtle rounding, professional |
| Container (outer shell) | `rx="16"` to `rx="20"` | Softer, holds inner content |
| Pill / badge | `rx={height/2}` | Fully rounded ends |
| No rounding | `rx="0"` | For technical schematic look |

Never use single-side borders with rounded corners — `border-left + rounded` looks broken.

## Stroke widths

| Element | Width |
|---------|-------|
| Box border | **0.5px** |
| Arrow line | **1.5px** |
| Container outer shell | **0.5px** (or 1px if emphasizing) |
| Leader line (callout) | **0.5px dashed** |
| Highlight ring | **2px** |

## The "before final output" checklist

Before sending the SVG, verify each of these:

- [ ] viewBox width is exactly 680
- [ ] viewBox height = max bottom + 40
- [ ] No element extends past x=640 or below y=H-40
- [ ] No two unrelated boxes overlap
- [ ] No arrow line passes through a box that isn't its source or target
- [ ] Every `<path>` connector has `fill="none"`
- [ ] Every `<text>` has class `t`, `ts`, or `th`
- [ ] Every text inside a colored box has `dominant-baseline="central"` if vertically centered
- [ ] One `<defs>` block with the arrow marker (not multiple)
- [ ] No emoji, no gradients, no drop-shadows
- [ ] Labels are sentence case, no Title Case or ALL CAPS
- [ ] Subtitles ≤ 5 words

If any check fails, fix it before output.
