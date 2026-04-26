# Typography Reference

The diagram system uses **two font sizes total**. Period. This constraint forces clean visual hierarchy and prevents the "every label is a different size" anti-pattern.

## The two sizes

| Class | Size | Weight | Purpose | When to use |
|-------|------|--------|---------|-------------|
| `t` | 14px | 400 (regular) | Primary label | Generic body text in a box |
| `th` | 14px | 500 (medium) | **Title / heading** | Box titles, section headers, important labels |
| `ts` | 12px | 400 (regular) | **Subtitle / caption** | Box subtitles, descriptions, arrow labels |

**There is no 11px, no 16px, no bold-bold (700).** If you feel you need a third size, you don't — restructure the content.

## Class definitions (already in base template)

```css
.t  { font-family: -apple-system, sans-serif; font-size: 14px; font-weight: 400; fill: var(--t); }
.th { font-family: -apple-system, sans-serif; font-size: 14px; font-weight: 500; fill: var(--t); }
.ts { font-family: -apple-system, sans-serif; font-size: 12px; font-weight: 400; fill: var(--s); }
```

## Character width calibration

SVG `<text>` does NOT auto-wrap. You must compute width before placing text in a box. Use these averages for the default sans-serif font:

| Class | Avg char width | Use formula |
|-------|---------------|-------------|
| `th` (14px medium) | ~8px | `width ≈ chars × 8` |
| `t`  (14px regular) | ~7.5px | `width ≈ chars × 7.5` |
| `ts` (12px regular) | ~7px | `width ≈ chars × 7` |

### Empirical examples

```
"Authentication Service"    22 chars × 8  = 176px   (th, 14px medium)
"Background Job Processor"  24 chars × 8  = 192px
"forwards request to"       19 chars × 7  = 133px   (ts, 12px regular)
"Detects and validates..."  37 chars × 7.5 = 278px  (t, 14px regular)
```

### Special characters take MORE space

Subscripts/superscripts, math symbols (∑ ∫ √), and CJK characters render WIDER than plain Latin. For labels with these, **add 30-50% to your width estimate**:

```
"C₆H₁₂O₆"      8 chars × 8 = 64px → reality ~85px (subscripts)
"データベース"   6 chars × 8 = 48px → reality ~96px (CJK 2x)
```

## Box sizing formula

For a box with title + subtitle:

```
title_width    = title_chars    × 8
subtitle_width = subtitle_chars × 7

box_width  = max(title_width, subtitle_width) + 24    // 12px padding each side
box_height = 56                                        // standard 2-line box
```

For a single-line box (title only):
```
box_width  = title_chars × 8 + 24
box_height = 44                                        // standard 1-line box
```

## Vertical text positioning

This is the #1 alignment mistake. SVG `<text>` y-coordinate refers to the **baseline** by default, NOT the center. To center text vertically in a box:

```html
<!-- WRONG: text appears at top of box -->
<text x="100" y="40" text-anchor="middle">Label</text>

<!-- RIGHT: explicit centering -->
<text x="100" y="40" text-anchor="middle" dominant-baseline="central">Label</text>
```

For a rect at (x, y, w, h) with centered text:
```
text_x = x + w/2
text_y = y + h/2
text-anchor="middle"
dominant-baseline="central"
```

For a 2-line box (title + subtitle) at (x, y, w, 56):
```
title_y    = y + 22       (1/3 from top)
subtitle_y = y + 40       (2/3 from top)
```

## Sentence case, always

- ✗ "Authentication Service" (Title Case)
- ✗ "AUTHENTICATION SERVICE" (ALL CAPS)
- ✓ "Authentication service" (sentence case)

This applies to ALL text in diagrams — box labels, subtitles, headers, arrow annotations. The only acceptable capitals are proper nouns (HTTP, SQL, AWS, JSON, etc.) and acronyms.

## What to put in subtitles

Subtitles add **at most 5 words** of context. If you need more, the box is wrong — promote the detail to its own node, or move it to prose outside the diagram.

Good subtitles:
- "Lock-free hot path"
- "Pulls half from global"
- "Mutex protected"

Bad subtitles (too long):
- "This component handles authentication via JWT tokens with refresh"
- "Shared global queue protected by a mutex with batch transfer logic"

If you can't compress, drop the subtitle.

## Multi-line text in SVG

`<text>` does not wrap. To break across lines, use explicit `<tspan>`:

```html
<text class="th" x="100" y="40" text-anchor="middle">
  <tspan x="100" dy="0">Line one</tspan>
  <tspan x="100" dy="1.2em">Line two</tspan>
</text>
```

But honestly: **if you need multi-line text, your label is too long**. Shorten it.

## The 11px floor

Do not go below 11px font size. Below that, text becomes unreadable on standard displays, especially in dark mode. If you can't fit the text at 12px, the box is too small or the label is too long.
