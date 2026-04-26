---
name: svg-tech-diagram
description: Generate professional SVG visuals for technical content and chat-style custom visual requests. Trigger when the user asks to show how a process works, asks what uploaded or tabular data shows, asks for help deciding between options, or asks to visualize a system or concept. Use flowcharts for process explanations, simple static SVG charts for small data summaries when SVG output fits, comparison diagrams for decisions, and structural or conceptual diagrams for systems and ideas. Diagram text defaults to English unless the user explicitly requests another language. The skill enforces a unified visual language (color ramps, typography, spacing, dark-mode support) so output looks consistent and professional across diagrams.
---

# SVG Technical Diagram Skill

A skill for generating clean, professional SVG diagrams for technical content. Output is a single self-contained `<svg>` element that renders inline in markdown, blog platforms, or any HTML context. All diagrams share a consistent visual language so a series of them feels like it came from one designer.

## When to use

Trigger on chat-style visual intents, even when the user does not say "diagram". Treat these as the canonical trigger examples:
- "Show me how this process works" -> create a flowchart.
- "What does the data show?" after a CSV/table/upload -> create a simple static SVG chart only when the data is small and a static visual is enough.
- "Help me decide between two different options" -> create a side-by-side comparison.
- "Visualize this system or concept" -> create a structural or conceptual diagram alongside a concise explanation.
- "Draw / diagram / illustrate / visualize X" where X is technical.
- Generating figures for a technical blog, README, doc, or presentation.

Do NOT use this skill for:
- Fully interactive charts, dashboards, filters, hover tooltips, or exploratory data analysis (use HTML, a charting library, or a richer artifact)
- Dense numerical charting where a plotting library would be clearer than hand-authored SVG
- Database ER diagrams (use mermaid `erDiagram`)
- Hand-drawn illustrations or logos
- UI mockups (different design language)

## Language default

Use English for all diagram text by default: titles, node labels, subtitles, captions, arrow labels, `<title>`, and `<desc>`. Use another language only when the user explicitly asks for it, such as "use Chinese", "用中文", or "make the diagram in Japanese".

## Quick decision: which diagram type?

Pick ONE based on the user's intent:

| Intent | Type | Layout |
|--------|------|--------|
| "Show me how this process works" / "What are the steps?" / "How does the request flow?" | **Flowchart** | Top-down or left-right boxes connected by arrows |
| "What's inside / how is X organized / show the architecture" | **Structural** | Outer container with nested regions |
| "Visualize this system or concept" / "How does X actually work?" | **Conceptual** or **Structural** | Spatial metaphor for mechanism, or nested regions for architecture |
| "Help me decide between two different options" / "Compare A and B" | **Comparison** | Two parallel columns with aligned rows |
| "What does the data show?" | **Static data visual** when simple; otherwise hand off | Small bar/line/scatter SVG with direct labels |

If the user says "diagram" without further hints, default to **flowchart** for processes and **structural** for systems. If the user asks for interaction, filtering, drill-down, or chart analysis beyond a small static visual, explain that the SVG skill is not the right renderer and use a charting/HTML workflow instead.

## The 5 unbreakable rules

These are the rules that, if violated, make output look amateur regardless of content quality:

1. **viewBox width MUST be 680**. Always `viewBox="0 0 680 H"` where H is computed from content. This width is the de-facto standard for inline diagrams in chat/blog contexts.
2. **Every `<text>` element MUST have a class** (`t`, `ts`, or `th`). Unclassed text inherits browser default and looks broken.
3. **Only TWO font sizes**: 14px for box titles/labels (`class="t"` or `"th"`), 12px for subtitles/captions (`class="ts"`). No 10px, no 16px in diagrams.
4. **Use color RAMPS, not arbitrary hex**. The 9 ramps in `references/color-system.md` cover every case. Same category = same ramp. Never invent your own colors.
5. **Dark mode is mandatory**. Every fill/stroke must work on both white and near-black backgrounds. Use the provided `c-{ramp}` CSS classes — they handle this automatically.

## Workflow

When the user requests a diagram:

### Step 1: Classify
Identify the diagram type from the table above. If ambiguous, ask one clarifying question — don't guess.

### Step 2: Plan the layout (BEFORE writing SVG)
Sketch in your head or in a comment:
- How many boxes/nodes?
- What are their English text labels, unless the user explicitly requested another language? Count the chars — see Step 4 width math.
- What's the longest label?
- Is it 1-line or 2-line content?

If you have **5+ boxes in a single horizontal row**, STOP — either wrap to 2 rows, shrink box width to ≤110px, or split into two diagrams. 4 boxes at full width is the maximum.

### Step 3: Compute box dimensions

For each box, before placing:

```
title_width    = title_chars × 8     (14px font, weight 500)
subtitle_width = subtitle_chars × 7  (12px font, weight 400)
box_width      = max(title_width, subtitle_width) + 24
box_height     = 44 (single line) | 56 (title + subtitle)
```

If your subtitle exceeds 5 words, shorten it. Long subtitles = box too wide = layout breaks.

### Step 4: Compute viewBox height

After placing the bottom-most element:
```
H = max(y + height) + 40
```
The +40 is bottom padding. Don't guess H — compute it.

### Step 5: Write the SVG

Use the snippets in `assets/snippets/`. Don't invent your own marker definitions or color schemes — copy the patterns.

### Step 6: Self-check

Before output, verify:
- [ ] viewBox is `0 0 680 H` (exactly 680 wide)
- [ ] Every `<text>` has class `t`, `ts`, or `th`
- [ ] No two boxes overlap (left.x + left.w + 20 ≤ right.x)
- [ ] No arrow crosses an unrelated box
- [ ] No `<rect>` extends past x=640 or y=H-40
- [ ] Connector `<path>` elements have `fill="none"`
- [ ] Connector strokes use `.stroke-main`, `.stroke-muted`, or literal hex — never `stroke="var(...)"`, which can disappear in PNG export
- [ ] One arrow marker `<defs>` at the top
- [ ] No emoji, no gradients, no drop-shadows, no `<style>` blocks beyond the required base CSS
- [ ] Diagram text is English unless the user explicitly requested another language

### Step 7: Render in Codex when available

When running inside Codex desktop and you create or update a local `.svg` file:
- Save the SVG to a sensible filename in the current workspace, unless the user requested a specific path.
- Use the Codex in-app browser to open the `file://` URL for that generated SVG.
- Prefer the Browser Use skill/plugin with the `iab` backend. Follow its `SKILL.md` before browser work.
- After navigation, verify the page title or URL and take a visible screenshot when the user asked to see the rendered result or when visual QA matters.
- If the in-app browser is unavailable, report that clearly and provide the generated SVG path instead.

## Output format

The SVG must be **self-contained** — paste-able into any HTML/markdown context:

```html
<svg width="100%" viewBox="0 0 680 H" role="img" xmlns="http://www.w3.org/2000/svg">
  <title>Short title for accessibility</title>
  <desc>One-sentence description for screen readers</desc>

  <!-- 1. defs: arrow marker (always required) + styles -->
  <defs>...</defs>
  <style>...</style>

  <!-- 2. content: boxes, arrows, labels -->
  ...
</svg>
```

The base CSS classes (`t`, `ts`, `th`, `c-*`) and arrow marker definition are in `assets/snippets/base-template.svg` — copy from there as your starting point.

## Codex delivery mode

If the user is working in Codex and asks to "show", "render", "open", "preview", or "generate" the diagram without specifying inline-only output, prefer this delivery:

1. Write a `.svg` file in the workspace.
2. Open it in the Codex in-app browser using the generated SVG file's `file://` URL.
3. Return the SVG file link and mention that it has been opened in the browser.

For chat platforms that render inline SVG reliably, you may also include the inline `<svg>` in the final answer, but the local file plus browser preview is the primary Codex workflow.

## Reference files

When you need more detail on a topic, read the corresponding file:

- **`references/color-system.md`** — All 9 color ramps with hex values, when to use which, text-on-color rules. **Read this every time** before placing the first colored element.
- **`references/typography.md`** — Font classes, text alignment math, character width calibration table.
- **`references/layout-rules.md`** — Spacing, alignment, viewBox math, common layout patterns.
- **`references/diagram-types.md`** — Detailed guide for each diagram type (flowchart / structural / conceptual / comparison) with examples.
- **`references/anti-patterns.md`** — Common mistakes and how to avoid them. **Read this if your first attempt looks off**.
- **`assets/snippets/`** — Copy-paste SVG building blocks: arrow markers, boxes, connectors, complete templates.

## Reading order for a fresh start

If this is your first time using the skill:
1. Read this SKILL.md (you're doing it)
2. Read `references/color-system.md` — colors are the most-used element
3. Skim `references/diagram-types.md` for the type you're drawing
4. Open `assets/snippets/base-template.svg` and copy as starting point
5. Use `references/anti-patterns.md` if something looks wrong

## Philosophy

**Why this skill exists**: AIs left to their own devices generate SVG diagrams that look like a 1995 PowerPoint — random colors, inconsistent fonts, overlapping boxes, no dark-mode support. This skill enforces a single visual language so a series of diagrams generated across multiple sessions and even different AIs all look like they came from one designer.

**Core principle**: Constraints enable quality. By restricting font sizes to two, colors to nine ramps, and the viewBox to a fixed width, the AI doesn't have to make those decisions — it can focus on getting the content and structure right.

**Anti-goal**: This is NOT a general SVG art skill. It produces clean, restrained, technical-content diagrams. If the user wants flashy illustrations, recommend they use a different tool.
