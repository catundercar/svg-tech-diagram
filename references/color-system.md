# Color System

The diagram uses 9 color ramps, each with 7 stops from lightest (50) to darkest (900). All colors auto-adapt to dark mode through CSS classes — never hardcode hex values for text or main shapes.

## The 9 ramps

| Class | Use for | 50 | 100 | 200 | 400 | 600 | 800 | 900 |
|-------|---------|----|----|----|----|----|----|----|
| `c-purple` | Generic category A, "process" steps | #EEEDFE | #CECBF6 | #AFA9EC | #7F77DD | #534AB7 | #3C3489 | #26215C |
| `c-teal` | Generic category B, "data" / "compute" | #E1F5EE | #9FE1CB | #5DCAA5 | #1D9E75 | #0F6E56 | #085041 | #04342C |
| `c-coral` | Generic category C, "external" / "input" | #FAECE7 | #F5C4B3 | #F0997B | #D85A30 | #993C1D | #712B13 | #4A1B0C |
| `c-pink` | Generic category D | #FBEAF0 | #F4C0D1 | #ED93B1 | #D4537E | #993556 | #72243E | #4B1528 |
| `c-gray` | Neutral, structural, start/end nodes | #F1EFE8 | #D3D1C7 | #B4B2A9 | #888780 | #5F5E5A | #444441 | #2C2C2A |
| `c-blue` | **Reserved**: informational / "default" semantic | #E6F1FB | #B5D4F4 | #85B7EB | #378ADD | #185FA5 | #0C447C | #042C53 |
| `c-green` | **Reserved**: success / "ok" semantic | #EAF3DE | #C0DD97 | #97C459 | #639922 | #3B6D11 | #27500A | #173404 |
| `c-amber` | **Reserved**: warning / "in progress" semantic | #FAEEDA | #FAC775 | #EF9F27 | #BA7517 | #854F0B | #633806 | #412402 |
| `c-red` | **Reserved**: error / "danger" semantic | #FCEBEB | #F7C1C1 | #F09595 | #E24B4A | #A32D2D | #791F1F | #501313 |

## Color assignment rules

### Rule 1: Color encodes meaning, not sequence
**WRONG**: Cycle through colors like a rainbow (step 1 = blue, step 2 = amber, step 3 = red).
**RIGHT**: Group by category — all "input" boxes one color, all "processing" boxes another.

### Rule 2: Prefer purple/teal/coral/pink for general categories
Reserve blue/green/amber/red for cases where the box genuinely represents an informational/success/warning/error concept. Those colors carry strong UI semantics — using `c-red` for a generic node will read as "error" even if you meant something else.

Exception: in conceptual/illustrative diagrams that map to physical properties (warm = energy, cool = calm), use blue/red/amber freely.

### Rule 3: Use 2-3 ramps per diagram, not 6+
A diagram with `c-gray + c-purple + c-teal` is cleaner than one using every ramp. More colors = more visual noise. If you find yourself reaching for a 4th ramp, ask whether two of your existing categories can merge.

### Rule 4: Gray for neutral
Start nodes, end nodes, generic "process" steps, container shells — use `c-gray`. It quietly recedes and lets the colored boxes carry the meaning.

## Applying colors in SVG

The `c-{ramp}` classes set fill, stroke, and text color all at once, with automatic dark-mode adaptation. Apply them to a `<g>` wrapper or directly to a shape:

```html
<!-- Method 1: wrapping group (preferred for box + text combinations) -->
<g class="c-purple">
  <rect x="40" y="40" width="160" height="44" rx="8" stroke-width="0.5"/>
  <text class="th" x="120" y="62" text-anchor="middle" dominant-baseline="central">My step</text>
</g>

<!-- Method 2: directly on shape (when text is separate) -->
<rect class="c-blue" x="40" y="40" width="160" height="44" rx="8" stroke-width="0.5"/>
```

**IMPORTANT — never apply `c-*` to `<path>` elements**. Paths don't pick up the ramp fill. For colored connector lines, use inline `stroke="#..."` with a mid-ramp hex (the 600 stop works in both light and dark modes).

## Text on colored backgrounds

This is where most AIs get it wrong. The rule:

- **Light mode**: fill = 50 stop, stroke = 600 stop, **title text = 800 stop, subtitle text = 600 stop**
- **Dark mode**: fill = 800 stop, stroke = 200 stop, **title text = 100 stop, subtitle text = 200 stop**

When you use the `c-{ramp}` class on a `<g>`, child text elements with class `t` / `ts` / `th` automatically pick up the right colors. **Never hardcode `fill="black"` or `fill="#333"` on text inside a colored box** — invisible in dark mode.

### Why title and subtitle MUST be different stops

Same stop for both reads flat — the weight difference alone (500 vs 400) isn't enough contrast. The 200-stop gap between 800 and 600 (or 100 and 200) creates the hierarchy your eye needs to scan the box.

## CSS variable shortcuts

The base template provides shortcuts for non-ramp colors:

| Shortcut | Purpose | Light value | Dark value |
|----------|---------|-------------|------------|
| `var(--t)` | Primary text fill | near-black | near-white |
| `var(--s)` | Secondary text fill | gray-600 | gray-300 |
| `.stroke-main` | Default arrow and connector stroke | near-black | near-white |
| `.stroke-muted` | Leader lines and muted connector strokes | gray-600 | gray-300 |
| `.fill-main` | Non-text primary fill for small helper shapes | near-black | near-white |
| `.fill-muted` | Non-text muted fill for small helper shapes | gray-600 | gray-300 |
| `var(--bg)` | Diagram background (transparent for inline) | white | near-black |
| `var(--border)` | Default border color | gray-200 | gray-700 |

Use `.stroke-main` and `.stroke-muted` for non-categorical connector lines. Use `.fill-main` and `.fill-muted` for small helper shapes such as leader-line dots. Do not put `var(--t)` or `var(--s)` directly in a `stroke` or `fill` attribute; some SVG-to-PNG exporters drop those elements. For colored connector lines, use inline `stroke="#..."` with the ramp's 600 stop.

## Pattern: status color mapping

If your diagram represents states with semantic meaning, this mapping is safe:

| Concept | Ramp |
|---------|------|
| Default / Info / Initial state | `c-blue` |
| Success / Done / Healthy | `c-green` |
| Warning / In Progress / Pending | `c-amber` |
| Error / Failed / Critical | `c-red` |
| Neutral / Idle / Disabled | `c-gray` |

For non-semantic categories (just "type A vs type B"), use `c-purple`, `c-teal`, `c-coral`, `c-pink` in that priority order.

## Quick mental model

When picking a color, ask:
1. **Is this a state with UI semantics?** (info/success/warning/error) → use the reserved ramp.
2. **Is this neutral/structural?** → `c-gray`.
3. **Otherwise**, you have a category — pick from `c-purple` / `c-teal` / `c-coral` / `c-pink` based on which categories are already used. The order doesn't matter, just be consistent within one diagram.

That decision should take 5 seconds. If you're agonizing over it, you're overthinking — pick purple and move on.
