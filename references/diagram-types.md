# Diagram Types

Four diagram types cover most technical visuals. The trigger model follows these chat-style requests:

| User asks | Output |
|-----------|--------|
| "Show me how this process works" | Flowchart |
| Uploads a CSV/table and asks "What does the data show?" | Static data visual if small; otherwise use a charting/HTML workflow |
| "Help me decide between two different options" | Comparison diagram |
| "Visualize this system or concept" | Structural or conceptual diagram |

Pick one visual direction; don't mix diagram families in a single SVG.

## 1. Flowchart

**When**: Sequential process, decision branches, request lifecycles, "what happens when X".
**Trigger phrases**: "show me how this process works", "walk through", "step by step", "what's the flow", "show me the process".
**Layout**: Boxes connected by directional arrows. Top-down or left-right.

### Pattern: Linear top-down (most common)

```
   [Step 1]      ← start: c-gray or c-blue
      ↓
   [Step 2]      ← processing: c-purple or c-teal
      ↓
   [Step 3]
      ↓
   [Done]        ← end: c-gray or c-green
```

Each box at x = (680 - W) / 2 to center horizontally. Vertical spacing 36-40px between boxes.

### Pattern: Decision branches

```
        [Check]
        /     \
   [Path A]  [Path B]
       ↓         ↓
     [End]    [End]
```

For decisions, use a wider box (220px) with `c-amber` if it's a check, or just `c-blue` if it's neutral. Label the arrows with the condition: `class="ts"` text on the side of the arrow.

### Pattern: Loops / cycles

**Don't draw cycles as rings** — every spacing rule assumes Cartesian layout. A ring layout will have labels and arrows colliding with each other.

Instead:
- Linear flow with a small `↻` glyph + caption: `<text>↻ returns to start</text>`
- Or arrow that exits the right side of the last box and re-enters the top of the first

### Pattern: Fan-out / fan-in

```
        [Source]
       /   |   \
  [W1]  [W2]  [W3]
       \   |   /
        [Sink]
```

Workers all the same color (they're peers). Source/sink in `c-gray`.

### Tips

- **Maximum 6-8 boxes**. More than that, split into two diagrams.
- **No more than 4 boxes in a horizontal row**.
- **Keep all boxes the same height** when they have the same content type. Mixed heights look chaotic.
- **One direction**. Don't mix top-down and left-right in the same diagram.

## 2. Structural diagram

**When**: Things inside other things — system architecture, container hierarchies, file systems, organizational structure.
**Trigger phrases**: "visualize this system", "what's inside", "how is X organized", "show the architecture", "where does Y live".
**Layout**: Outer container holds inner regions. Up to 2-3 nesting levels.

### Pattern: Container with side-by-side regions

```
┌─────────────── Outer container ───────────────┐
│                                                │
│   ┌─ Region A ─┐    ┌─ Region B ─┐            │
│   │            │    │            │            │
│   │            │    │            │            │
│   └────────────┘    └────────────┘            │
│                                                │
└────────────────────────────────────────────────┘
```

- Outer container: `c-gray` with `rx="20"`, large.
- Inner regions: pick distinct ramps (e.g., `c-purple` and `c-teal`) with `rx="10"`.
- 20px minimum gap between regions and 20px padding from container edges.

### Pattern: Container with stacked regions

```
┌─ System ──────────────────────────────────┐
│                                            │
│   ┌─ Layer 3 ─────────────────────────┐  │
│   │ Application                       │  │
│   └───────────────────────────────────┘  │
│   ┌─ Layer 2 ─────────────────────────┐  │
│   │ Logic                             │  │
│   └───────────────────────────────────┘  │
│   ┌─ Layer 1 ─────────────────────────┐  │
│   │ Storage                           │  │
│   └───────────────────────────────────┘  │
│                                            │
└────────────────────────────────────────────┘
```

For tiered architectures, layers as horizontal bands inside the container. Same ramp for the container, different ramps per layer.

### Pattern: External inputs/outputs

External elements sit OUTSIDE the container. Arrows cross the container boundary:

```
[Input] → ┌─ System ──────┐ → [Output]
          │  ...          │
          └───────────────┘
```

External boxes use `c-gray` (they're "the world", not part of the system being described). Arrows have `marker-end="url(#arrow)"`.

### Tips

- **No more than 3 nesting levels.** At 680px width, deeper nesting becomes unreadable.
- **Match nesting visually with color stops.** Outer container = lightest stop (50). Inner regions = same ramp's 100/200 stops, OR distinct ramps for semantically different regions.
- **Don't draw flowchart-style boxes inside regions.** A region holds text and maybe one or two sub-shapes — not a mini-flowchart.

## 3. Conceptual diagram

**When**: Building intuition for an abstract mechanism — algorithms, data structures, ML concepts, physics.
**Trigger phrases**: "visualize this concept", "how does X actually work", "explain X", "give me an intuition for X", "I don't get X".
**Layout**: Spatial metaphor — draw the *mechanism*, not boxes describing it.

### Examples

| Concept | Drawing |
|---------|---------|
| Hash table | Items "falling" into N buckets via a funnel |
| Attention | Token row with weight-scaled lines fanning to one query token |
| Gradient descent | Contour surface with a ball and trail of steps |
| Call stack | Vertical stack of frames, top frame highlighted |
| TCP handshake | Two endpoints with numbered packets in flight |
| Pointer | Variable box with an arrow pointing to a memory cell |

### What changes from flowchart/structural rules

- **Shapes are freeform**: use `<path>`, `<ellipse>`, `<circle>`, `<polygon>`, not just rounded rects.
- **Layout follows the subject's geometry**, not a grid.
- **Color encodes intensity**: warm = active/heat/important, cool = passive/calm/secondary.
- **Layering and overlap are encouraged** — for shapes (not text labels). A pipe entering a tank, lines fanning through layers, etc.
- **One gradient is allowed** (the only place gradients are OK) — for showing a *continuous* physical property like temperature, pressure, attention weight. Single `<linearGradient>` between two stops of the same ramp.

### Label placement (critical)

Labels go OUTSIDE the drawn object with thin leader lines (`class="stroke-muted"`, `stroke-dasharray="2 2"`, 0.5px). Pick ONE side (usually right) and put all labels there — at 680px wide you don't have room for label columns on both sides.

```html
<line x1="280" y1="160" x2="468" y2="160"
      class="stroke-muted" stroke-width="0.5" stroke-dasharray="2 2"/>
<text class="ts" x="476" y="164">Label here</text>
```

### When NOT to use conceptual

If the user is asking for **reference** (component list, architecture diagram for documentation), use structural. If they want **steps** (process walkthrough), use flowchart.

The conceptual diagram is for the moment of "oh, *that's* what it's doing." Don't reach for it just because the topic is technical.

## 4. Comparison diagram

**When**: Showing two (or three) approaches side by side — "help me decide between two different options", "X vs Y", "before vs after", "approach A compared to approach B".
**Layout**: Two parallel columns with aligned rows for direct comparison.

### Pattern

```
┌─ Approach A ─────┐    ┌─ Approach B ─────┐
│                   │    │                   │
│  Aspect 1: ...    │    │  Aspect 1: ...    │
│  Aspect 2: ...    │    │  Aspect 2: ...    │
│  Aspect 3: ...    │    │  Aspect 3: ...    │
│                   │    │                   │
└───────────────────┘    └───────────────────┘
```

- Two outer containers, equal width (~290px each), 20px gap between.
- Use **contrasting ramps** to make the columns visually distinct: `c-purple` vs `c-teal`, or `c-blue` vs `c-amber`.
- Inner rows should align horizontally — same y-coordinate for "aspect 1" in both columns.
- Header at top of each container with `class="th"`.

### When to use

- Old approach vs new approach (e.g., "GM vs GMP scheduler")
- Two algorithms with different tradeoffs
- Library A vs Library B
- Synchronous vs asynchronous

### When NOT to use

If the comparison has 4+ items, use a **table** in the markdown instead. Comparison diagrams are for visual side-by-side; tables are for dense factual comparison.

## 5. Static data visual (limited)

**When**: The user provides a small CSV/table or summarized data and asks "what does the data show?" or "chart this data".
**Layout**: Simple bar, line, or scatter SVG with direct labels.

Use this path only when:
- The dataset is small enough to label directly (about 8 bars, 12 points, or fewer).
- The user wants a static visual in docs/chat.
- The chart does not need hover states, filters, zooming, or drill-down.

If the user asks for an interactive chart, dashboard, exploratory analysis, or a large CSV, do not force it into this SVG skill. Use a charting library, notebook, or HTML artifact instead.

### Tips

- Prefer direct labels over legends.
- Keep axes light with `.stroke-muted`.
- Use 1-2 color ramps. Data charts become noisy quickly.
- Mention the key takeaway in prose alongside the SVG.

## Type selection cheat sheet

If the user says... → use this type:

| User's words | Type |
|--------------|------|
| "show me how this process works" | Flowchart |
| "show me how X works" | Flowchart (process) or Conceptual (mechanism) |
| "what does the data show?" | Static data visual if small; otherwise charting/HTML workflow |
| "help me decide between two different options" | Comparison |
| "visualize this system or concept" | Structural (system) or Conceptual (idea/mechanism) |
| "the steps of X" | Flowchart |
| "the architecture of X" | Structural |
| "what's inside X" | Structural |
| "explain X" / "give me intuition for X" | Conceptual |
| "X vs Y" / "compare X and Y" | Comparison |
| "the lifecycle of X" | Flowchart |
| "draw X" (no modifier) | Most likely Flowchart; ask if unclear |

When in doubt, ask one quick question: *"Is this about the steps/flow, or about how things are organized?"*

## Cross-cutting tips

- **Title above the diagram**: a single `<text class="th">` at y=32, centered (x=340). One line, no subtitle.
- **No more than 8 elements per diagram**. If you have 9+, split into two diagrams.
- **Promise only what you draw**. Don't write "click any node for details" if the diagram isn't interactive.
- **Read `anti-patterns.md`** if your output looks off — most failures are well-known and listed there.
