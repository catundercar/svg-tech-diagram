---
name: stencil
description: Generate professional SVG diagrams for technical content. Trigger on chat-style visual intents — "show me how this process works", "what's the architecture of X", "explain how X actually works", "compare A vs B", "draw / diagram / illustrate / visualize X technical" — even when the user doesn't say "diagram". Four diagram families covered (flowchart, structural, illustrative, comparison) plus a mermaid carve-out for database ERDs. Output is a single self-contained `<svg>` element (or an HTML block for ERDs) that drops into any markdown / chat / docs context. The skill enforces a unified design system — 9 color ramps, two font sizes, fixed viewBox, automatic dark mode — so a series of diagrams from different sessions feels like one designer made them.
---

# Stencil

A skill for generating clean technical diagrams that share one visual language. The name comes from the constraint mode: you don't get to pick fonts, colors, or layouts freely — you pick from a small set of templated choices, and the result is uniform across diagrams.

## When to use

Trigger on **chat-style visual intent**, not just the literal word "diagram":

- *"Show me how this process works"* / *"walk me through"* → flowchart
- *"What's the architecture of X"* / *"how is X organized"* / *"what's inside X"* → structural
- *"How does X actually work"* / *"explain X"* / *"I don't get X"* / *"give me intuition for X"* → illustrative
- *"Help me decide between A and B"* / *"A vs B"* → comparison
- *"Draw the database schema"* / *"show me the ERD"* → mermaid ERD (carve-out, see below)
- Generating a figure for a doc, blog post, README, presentation

**Route on the verb, not the noun.** Same subject, different diagram depending on intent:

| User says | Type | Why |
|---|---|---|
| "how do LLMs work" | Illustrative | Wants intuition, not a labelled box list |
| "transformer architecture" | Structural | Wants the labelled box list |
| "how does TCP work" | Illustrative | Wants the mechanism |
| "TCP handshake sequence" | Flowchart | Wants the steps |
| "how does gradient descent work" | Illustrative | Wants the picture |
| "what are the training steps" | Flowchart | Wants the order |
| "draw the database schema" | mermaid ERD | Layout is the hard part |

The full routing table lives in `references/diagram-types.md`.

## Do NOT use this skill for

- Fully interactive charts, dashboards, filters, hover tooltips, or exploratory data analysis — use HTML + a charting library
- Dense numerical charting where a plotting library is the right tool — use Chart.js or D3 in HTML
- Hand-drawn illustrations or logos — different design language
- UI mockups, forms, dashboards — different rule set

## The 5 unbreakable rules

If these are violated, output looks amateur regardless of content quality:

1. **viewBox width is 680**. Always `viewBox="0 0 680 H"` where H is computed from content. Mobile fallback: 380. Never invent a custom width.
2. **Every `<text>` has class `t`, `th`, or `ts`**. Unclassed text inherits browser default and looks broken in either mode.
3. **Only two font sizes**: 14px (`t` regular / `th` medium) for box titles and labels, 12px (`ts` regular) for subtitles. No 10px, no 16px in diagrams.
4. **Use the 9 color ramps**, never arbitrary hex on shapes. Same category gets the same ramp. Maximum 3 ramps per diagram.
5. **Dark mode is mandatory.** Use the provided `c-{ramp}` classes — they switch automatically. Never hardcode `fill="black"` or `fill="#333"` on text.

## Two checks that catch most failures

Run these mentally before writing each box and each arrow:

- **Arrow intersection check.** Before drawing any `<line>` or `<path>`, mentally trace its coordinates against every box already placed. If the line crosses a rect that isn't its source or target, it will visibly slash through it — use an L-shaped `<path>` to route around. This applies to labels too.
- **Box width from longest label.** Before sizing a `<rect>`, compute `rect_width = max(title_chars × 8, subtitle_chars × 7) + 24`. A box that "looks big enough" almost certainly isn't. Pad generously. CJK characters need `× 14` and `× 12` instead — see `references/typography.md`.

Most "AI-generated diagram looks bad" failures trace to one of these two. Check them first.

## Workflow

1. **Classify**. Pick exactly one diagram family from the routing table. If ambiguous, ask one clarifying question. Don't mix families in one SVG.
2. **Plan layout** before writing any tag. How many nodes? What are the labels? Count characters in the longest label. Pick the ramp categories. Read the relevant module below.
3. **Compute box dimensions** with the formula in rule 2 of the two checks.
4. **Compute viewBox height** from `max(y + height) + 40`. Never guess H.
5. **Write the SVG**, copying from `assets/snippets/base-template.svg`. Don't invent your own `<defs>` or color blocks.
6. **Self-check** against the checklist in `references/layout-rules.md`. Run the two failure-catch rules above.
7. **Output** a single self-contained `<svg>` element. No prose around it inside the tool call.

## Modules — load on demand

This skill ships as a top-level overview plus reference files loaded only when needed. The current file is the overview. Read the matching reference before drawing:

- **Drawing any diagram** → `references/color-system.md` (which ramps for what), then `references/layout-rules.md` (spacing, alignment, viewBox math).
- **Flowchart or structural** → `references/diagram-types.md` (patterns for each, when to use which).
- **Illustrative diagram** → `references/illustrative-diagrams.md`. **Read this in full** — illustrative is the hardest and highest-value type, with rules that intentionally relax some of the universal rules above.
- **Database schema / ERD** → `assets/snippets/mermaid-erd.html`. ERDs are the only case where this skill uses mermaid; they require the post-render DOM cleanup recipe in that file.
- **Output looks off** → `references/anti-patterns.md`. Most failures are well-known and listed there.

Always start from `assets/snippets/base-template.svg` and `assets/snippets/example-*.svg` rather than typing tags from scratch. Copy the structure, fill in your content.

## Language default

Use English for all diagram text by default — titles, labels, subtitles, captions, `<title>`, `<desc>`. Switch to another language only when the user explicitly asks ("use Chinese" / "用中文" / "make it in Japanese"). When using CJK, recompute box widths with the wider character math from `references/typography.md` — underestimating CJK width is the #1 cause of text overflowing its box.

## Codex / Claude Code delivery mode

When you're running in a context where you can write files and open a browser (Codex Desktop, Claude Code):

1. Save the SVG to a `.svg` file in the workspace.
2. Open it via `file://` in the in-app browser so the user sees the rendered output, not the source.
3. Return the file path along with the inline SVG so the user can re-open or commit it.

For chat platforms that render inline SVG reliably (most modern markdown renderers, Anthropic/OpenAI artifacts), inline output is enough — but the file-on-disk variant is preferred when the option exists.

## Output format

```html
<svg width="100%" viewBox="0 0 680 H" role="img" xmlns="http://www.w3.org/2000/svg">
  <title>Accessibility-friendly short title</title>
  <desc>One-sentence description for screen readers.</desc>

  <defs>
    <!-- arrow marker, always required -->
  </defs>

  <style>
    <!-- color ramp + text class definitions; copy from base-template.svg verbatim -->
  </style>

  <!-- diagram content: <g class="c-*"> groups of <rect>+<text>, <line>/<path> connectors, leader lines -->
</svg>
```

Single self-contained element. No external CSS or JS dependencies. Paste-able into any HTML or markdown context.

## Philosophy

**Constraints enable quality.** By restricting font sizes to two, colors to nine ramps, and viewBox to a fixed width, the model isn't making aesthetic decisions — it's making content decisions. The visual language is a stencil; what changes is what you stamp through it.

**The illustrative type is the crown.** When a user asks "how does X actually work," the right answer is rarely a flowchart. It's a *picture of the mechanism* — a funnel scattering items into buckets for a hash table, a fanned set of weight lines for attention, a contour surface with a ball rolling down for gradient descent. Reach for illustrative when the user wants understanding, not reference. See `references/illustrative-diagrams.md`.

**Anti-goal**: this is not a general SVG art skill. It produces restrained technical diagrams, not flashy illustrations. If the user wants logos, art, or hand-drawn aesthetics, recommend a different tool.
