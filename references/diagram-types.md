# Diagram Types

Four families cover almost every technical diagram. Pick exactly one per SVG — don't mix families. If the user needs both intuition and reference, draw the intuition version first to build the mental model, then a separate reference version with prose between them.

## Reference vs Intuition: the basic split

Diagrams divide along **what the user is trying to do with them**:

**Reference family — "I need a map I can point at."**
Precision matters more than feeling. Boxes, labels, arrows, containment. The kind of diagram you'd find in documentation. The user wants accuracy and the ability to locate a specific piece.

- **Flowchart** — sequential steps, decision branches, request lifecycles, data transformations.
- **Structural diagram** — things inside other things (file systems, VPC/subnet/instance, the components of a transformer).

**Intuition family — "I want to feel how it works."**
The goal isn't a correct map, it's the right mental model. These should look nothing like a flowchart. The subject doesn't need a physical form — it needs a visual metaphor.

- **Illustrative diagram** — draw the mechanism itself. See `illustrative-diagrams.md` for the full module; this is where the skill earns its keep.

**Comparison** — a fifth pattern that sits outside the two families, used when the request is explicitly "A vs B" or "help me decide between these."

**ERDs** — a sixth case carved out entirely: use `mermaid.js erDiagram`, not hand-written SVG. See `../assets/snippets/mermaid-erd.html`.

## Route on the verb, not the noun

Same subject, different diagram depending on the verb in the user's request:

| User says | Type | What to draw |
|---|---|---|
| "how do LLMs work" | **Illustrative** | Token row, stacked layer slabs, attention threads glowing warm between selected token pairs |
| "transformer architecture" | Structural | Labelled boxes: embedding, attention heads, FFN, layer norm, residual |
| "how does attention work" | **Illustrative** | One query token, fan of lines to every key, line opacity = weight |
| "how does gradient descent work" | **Illustrative** | Contour surface, a ball, a trail of steps. Slider for learning rate if interactive |
| "what are the training steps" | Flowchart | Forward → loss → backward → update. Boxes and arrows |
| "how does TCP work" | **Illustrative** | Two endpoints, numbered packets in flight, an ACK returning |
| "TCP handshake sequence" | Flowchart | SYN → SYN-ACK → ACK. Three boxes |
| "how does a hash map work" | **Illustrative** | Key falling through a funnel into one of N buckets |
| "what's inside a process" | Structural | Container with stack, heap, code, data segments |
| "the database schema" / "show me the ERD" | **mermaid ERD** | `erDiagram` syntax — not SVG |
| "REST vs GraphQL" | Comparison | Two columns side-by-side, aligned rows |
| "what are the steps to deploy" | Flowchart | Sequential boxes, top-to-bottom |
| "explain X" / "I don't get X" | **Illustrative** | Default to illustrative for any "explain" verb |

**The illustrative route is the default for "how does X work."** Don't chicken out into a flowchart because flowcharts feel safer. If the user wanted steps, they'd have asked for steps.

## 1. Flowchart

**When**: sequential processes, decision branches, request lifecycles, "what happens when I click submit." Trigger phrases: *"walk me through"*, *"what are the steps"*, *"what's the flow"*.

**Layout**: boxes connected by directional arrows. Top-down (most common) or left-right.

### Pattern: Linear top-down

```
   [Step 1]      ← start: c-gray or c-blue
      ↓
   [Step 2]      ← processing: c-purple or c-teal
      ↓
   [Step 3]
      ↓
   [Done]        ← end: c-gray or c-green
```

Each box at `x = (680 - W) / 2` to center horizontally. Vertical spacing 36-40px between boxes (28-32px between bottom of one box and top of the next, leaving room for the arrow and its marker).

### Pattern: Decision branches

```
        [Check]
        /     \
   [Path A]  [Path B]
       ↓         ↓
     [End]    [End]
```

For a decision node, use a wider box (220px) with `c-amber` if it's a check (status semantic) or `c-blue` if neutral. Label the arrows with the condition: `class="ts"` text placed beside the arrow, not on top of it.

### Pattern: Loops

**Don't draw loops as rings.** Every spacing rule assumes Cartesian layout — a ring layout collides labels and arrows.

Either:
- Linear flow with a small `↻` glyph + caption: `<text>↻ returns to start</text>` at the bottom
- Arrow that exits the right side of the last box and re-enters the top of the first (an L-bend)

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

- **Maximum 6-8 boxes total.** More than that, split into two diagrams or use a structural overview.
- **No more than 4 boxes in a single horizontal row.** At 680px wide, 4 boxes leaves ~135px each — tight. 5+ in a row needs to wrap or reorient.
- **Keep all boxes the same height** when they hold the same content type. Mixed heights look chaotic.
- **Commit to one direction.** Top-down OR left-right. Mixing is the #1 way a flowchart starts looking like spaghetti.

## 2. Structural diagram

**When**: things inside other things — system architecture, container hierarchies, file systems, organizational structure. Trigger phrases: *"visualize this system"*, *"what's inside"*, *"how is X organized"*, *"where does Y live"*, *"show the architecture"*.

**Layout**: outer container holds inner regions. Up to 2-3 nesting levels.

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

- Outer container: `c-gray`, `rx="20"` (larger radius signals "this holds stuff").
- Inner regions: pick distinct ramps (e.g. `c-purple` and `c-teal`), `rx="10"`.
- 20px minimum gap between regions and 20px padding from container edges.

### Pattern: Container with stacked regions

For tiered architectures — Layer 3 on top, Layer 1 at bottom. Same ramp for the container, different ramps per layer.

### Pattern: External inputs / outputs

External elements sit OUTSIDE the container. Arrows cross the container boundary inward (input) or outward (output). External boxes use `c-gray` (they're "the world" — not part of the system being described).

### Coloring nested structures

Nested regions need distinct ramps — the `c-{ramp}` classes resolve to fixed fill/stroke stops, so the same class on parent and child gives identical fills and flattens the hierarchy.

**Pick a *related* ramp** for inner structures that are functionally similar to the parent (e.g. `c-green` for the library envelope, `c-teal` for the circulation desk inside — both cool greens). **Pick a *contrasting* ramp** for a region that does something functionally different (e.g. `c-amber` for the reading room — warm against the cool envelope). This keeps the diagram scannable: you can see at a glance which parts are related.

### Tips

- **Max 3 nesting levels.** At 680px width, deeper nesting becomes unreadable.
- **Don't draw flowchart-style box-and-arrow networks inside regions.** A region holds text labels (region name + short description) and maybe one or two sub-shapes — not a mini-flowchart. If you want flow + structure, draw two diagrams.
- **External labels are short** — one word or short phrase. Details go in prose around the diagram.

## 3. Illustrative diagram

See `illustrative-diagrams.md`. Read that file in full before drawing — illustrative diagrams intentionally break some of the rules that apply to reference diagrams (shapes are freeform, color encodes intensity not category, layering is encouraged).

## 4. Comparison

**When**: explicitly comparing two (or three) approaches — *"help me decide between"*, *"X vs Y"*, *"before vs after"*, *"approach A compared to B"*.

**Layout**: two parallel columns with aligned rows for direct row-by-row comparison.

### Pattern

```
┌─ Approach A ─────┐    ┌─ Approach B ─────┐
│                   │    │                   │
│  Aspect 1: …      │    │  Aspect 1: …      │
│  Aspect 2: …      │    │  Aspect 2: …      │
│  Aspect 3: …      │    │  Aspect 3: …      │
│                   │    │                   │
└───────────────────┘    └───────────────────┘
```

- Two outer containers, equal width (~290px each), 20px gap between (40px left margin + 290 + 20 + 290 + 40 right margin = 680).
- Use **contrasting ramps** to make the columns visually distinct: `c-purple` vs `c-teal`, or `c-blue` vs `c-amber`.
- **Inner rows align horizontally** — same y-coordinate for "Aspect 1" in both columns. The whole point of comparison is row-by-row diff; if rows don't align, it doesn't read.
- Header at top of each container with `class="th"`.

See `../assets/snippets/example-comparison.svg` for a complete working example.

### When to use

- Old approach vs new approach (GM vs GMP scheduler, REST vs GraphQL, sync vs async)
- Two algorithms with different tradeoffs
- Library A vs Library B
- Synchronous vs asynchronous

### When NOT to use

If the comparison has 4+ items, use a **table in the markdown**, not a comparison SVG. Comparison diagrams are for tight visual side-by-side; tables are for dense factual comparison across many axes.

## 5. Database schemas / ERDs — use mermaid, not SVG

Hand-placing entity-relationship diagrams in SVG fails the same way every time: a schema is a header plus N field rows plus typed columns plus crow's-foot connectors, and that's a **text-layout problem**, not a freeform-drawing problem. Mermaid's `erDiagram` does layout, cardinality, and connector routing for free.

ERDs are the only case where this skill uses mermaid. Everything else stays in SVG.

See `../assets/snippets/mermaid-erd.html` for the complete recipe: initialization block with theme variables that match this skill's design system, plus the post-render DOM cleanup that rounds the entity boxes and strips per-row borders so the output blends with the rest of the diagrams.

The same recipe works identically for `classDiagram` — swap the diagram source, initialization stays the same.

## 6. Static data visual (narrow use)

**When**: the user provides a small CSV/table and asks "what does this show?" — and the dataset is small enough (≤ 8 bars, ≤ 12 points) to label directly without legends.

If the chart needs hover, filtering, drill-down, or large data: **don't force it into static SVG**. Use a charting library (Chart.js, D3, etc.) in HTML instead.

Tips:
- Prefer direct labels over legends.
- Keep axes light with `.stroke-muted`.
- Use 1-2 color ramps. Data charts become noisy quickly.
- Mention the key takeaway in prose alongside the SVG.

## Cross-cutting tips

- **Diagram title** at `<text class="th">` y=32, x=340 (centered). One line, no subtitle. Optional — the diagram caption in the surrounding prose often does the job.
- **No more than 8 elements per diagram.** If you have 9+, split. Two clean diagrams always beat one dense one.
- **Promise only what you draw.** Don't write "click any node for details" if the diagram is static.
- **Always add prose between diagrams.** A series of SVGs without text between them is harder to follow than one well-described diagram.

## Diagnosis flowchart

When your output looks wrong, ask in this order:

1. Does the text look tiny? → check viewBox width is exactly 680.
2. Are colors fighting each other? → reduce to 2-3 ramps, group by category.
3. Is text overflowing boxes? → recompute box width from text length, accounting for CJK width if applicable.
4. Are arrows crossing through unrelated boxes? → route around with L-bends.
5. Is it weak in dark mode? → check no hardcoded colors, all `c-*` classes applied to groups.
6. Does it feel cramped? → check 40px padding around viewBox edges, 20px between siblings.

Most failures are one of these six. Start there.
