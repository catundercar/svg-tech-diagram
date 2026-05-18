# Anti-Patterns

The mistakes AI tends to make when generating SVG diagrams. Read this if your output looks "off" but you can't pinpoint why.

## 1. The rainbow trap

**Symptom**: Every box is a different color. Looks like a child's drawing.

**Cause**: AI defaults to "use a color from each step" instead of grouping by category.

**Fix**: Group boxes by what they ARE, not by sequence. All "input" boxes one color, all "processing" another. Use 2-3 colors max per diagram. See `color-system.md` Rule 1.

## 2. Tiny shrunken text

**Symptom**: Text in boxes is barely readable.

**Cause**: AI shrinks the viewBox to fit narrow content (e.g., `viewBox="0 0 400 H"`), then with `width="100%"` the browser scales the diagram up — including the text. But CSS pixels for the text were calibrated assuming 1:1 rendering.

**Fix**: viewBox width MUST be 680. If content is narrow, center it within the 680 width — don't shrink the viewBox.

## 3. Black text on dark mode

**Symptom**: In dark mode, text inside colored boxes disappears or is barely visible.

**Cause**: Hardcoded `fill="black"` or `fill="#333"` on text elements.

**Fix**: Always use class names (`t`, `ts`, `th`). When text is inside a `<g class="c-purple">` group, the classes auto-pick the right color for both modes. Never hardcode colors on text.

## 4. Filled connector paths

**Symptom**: A curved arrow renders as a huge black blob covering half the diagram.

**Cause**: SVG `<path>` defaults to `fill="black"`. A curved path without `fill="none"` becomes a filled shape, not a line.

**Fix**: EVERY `<path>` used as a line/connector MUST have `fill="none"`:

```html
<path d="M 100 100 L 200 200" fill="none" class="stroke-main" stroke-width="1.5"/>
```

Only set `fill` on shapes meant to be filled (rects, circles, polygons).

## 5. Arrow through unrelated box

**Symptom**: An arrow from A to B visibly crosses through C in the middle.

**Cause**: AI computed straight-line coordinates without checking what's between them.

**Fix**: Before drawing a line, mentally check: does this line's path cross any rect that isn't its source or target? If yes, route around with an L-bend:

```html
<path d="M 100 100 L 100 250 L 400 250 L 400 300"
      fill="none" class="stroke-main" stroke-width="1.5"
      marker-end="url(#arrow)"/>
```

## 6. Text overflowing box

**Symptom**: Label visibly extends past box edges.

**Cause**: AI didn't compute box width from text length.

**Fix**: Compute before drawing:
```
box_width = max(title_chars × 8, subtitle_chars × 7) + 24
```
If the label needs 200px and the box is 160px, the text overflows. Either widen the box or shorten the label.

## 7. Title and subtitle same color/weight

**Symptom**: Box title and subtitle blur together — no visual hierarchy.

**Cause**: Both text elements have the same class, OR title uses `class="t"` (regular) instead of `class="th"` (medium).

**Fix**: Title gets `class="th"` (14px medium), subtitle gets `class="ts"` (12px regular). Inside a `c-{ramp}` group, classes also auto-pick different color stops (800 vs 600 in light mode), giving the contrast your eye needs.

## 8. Arrow head color mismatch

**Symptom**: Green line ends in a black arrowhead, or arrowhead is invisible against dark background.

**Cause**: Arrow marker `<path>` has hardcoded `stroke="black"` instead of `stroke="context-stroke"`.

**Fix**: Use `context-stroke` in the marker definition (it's in the base template):

```html
<marker id="arrow" ...>
  <path d="M2 1L8 5L2 9" fill="none" stroke="context-stroke" stroke-width="1.5"/>
</marker>
```

## 9. No bottom padding (cramped feel)

**Symptom**: The last element of the diagram is jammed against the bottom edge.

**Cause**: AI set viewBox height to exactly the bottom of the last element.

**Fix**: ALWAYS add 40px padding:
```
H = max(y + height) + 40
```

Same for top: place first element at y=40 minimum, never y=0.

## 10. Centered text appearing at top

**Symptom**: Text in a centered position appears at the top edge of the box, not the middle.

**Cause**: SVG `<text>` y-coordinate is the BASELINE by default, not the center. Without `dominant-baseline="central"`, y=40 places the baseline at 40, so the actual text body sits above it.

**Fix**: For centered text in a box, always:
```html
<text x="..." y="..." text-anchor="middle" dominant-baseline="central">...</text>
```

Both `text-anchor="middle"` (horizontal) and `dominant-baseline="central"` (vertical) are needed.

## 11. ALL CAPS or Title Case labels

**Symptom**: "AUTHENTICATION SERVICE" or "Authentication Service" in the diagram.

**Cause**: AI thinks technical labels look "more official" capitalized.

**Fix**: Sentence case, always. "Authentication service". Acronyms keep their capitals (HTTP, SQL, AWS).

## 12. Too many boxes per row

**Symptom**: 5+ boxes in a single horizontal row, each crammed with overflow text.

**Cause**: AI tried to fit a 5-7 item list horizontally.

**Fix**: 4 boxes per row is the maximum at 680 width. For 5+: wrap to 2 rows, switch to vertical layout, or split into two diagrams.

## 13. Decorative emoji or icons in boxes

**Symptom**: 🚀 ☁️ 💾 in box labels.

**Cause**: AI thinks emojis make diagrams "friendlier".

**Fix**: NO emoji, NO icons, NO decorative symbols inside boxes. Boxes are text-only. The exception is conceptual diagrams where simple shapes (triangles for flames, circles for particles) communicate physical state — but never emoji.

## 14. Multiple `<defs>` blocks

**Symptom**: Multiple definitions of the arrow marker scattered through the SVG.

**Cause**: AI added a defs block each time it added an arrow.

**Fix**: ONE `<defs>` block at the top of the SVG containing all reusable definitions. Reference them by ID elsewhere.

## 15. Inline `<style>` with color overrides

**Symptom**: Custom CSS like `.my-box { fill: #6B5BC9; }` instead of using the ramp classes.

**Cause**: AI invented its own colors instead of using the ramp system.

**Fix**: Use `c-purple`, `c-teal`, etc. The ramps cover every needed case. If you genuinely need a custom color for a one-off (like a brand color), use inline `fill="#..."` and accept that it won't auto-adapt to dark mode.

## 16. Floating text labels with no anchor

**Symptom**: Labels in empty space, not associated with any box, unclear what they refer to.

**Cause**: AI tried to add explanatory text without committing to box layout.

**Fix**: Every text element belongs to: (a) a box title, (b) a box subtitle, (c) an arrow label between two clear endpoints, or (d) a leader line connecting to a specific element. Never just float text in space.

## 17. Drop shadows / gradients / glow effects

**Symptom**: Boxes have soft shadows or gradient fills.

**Cause**: AI imitating "modern" UI design.

**Fix**: NO `filter="drop-shadow(...)"`, NO multi-stop gradients, NO `box-shadow`. Flat fills only. The one allowed gradient is in conceptual diagrams for showing a continuous physical property — and even then, single `<linearGradient>` between two stops of the same ramp.

## 18. Mixed direction flow

**Symptom**: Some arrows go down, some go right, no consistent flow direction.

**Cause**: AI placed boxes wherever they fit without committing to a direction.

**Fix**: Pick top-down OR left-right and stick with it for the whole diagram. The only exception is specific patterns (decision branches, fan-out) where divergence is the point.

## 19. Promised features that aren't there

**Symptom**: Caption says "click any node to learn more" but the diagram is static SVG.

**Cause**: AI describing what could be done rather than what's there.

**Fix**: Describe only what's actually rendered. Don't promise interactivity in static SVG.

## 20. Single-side rounded borders

**Symptom**: Box has `border-left` accent with `border-radius: 8px` — the rounded corner connects to nothing.

**Cause**: Mixing CSS UI patterns into SVG diagrams.

**Fix**: SVG rects either have all four corners rounded or none. No partial rounding.

## 21. CJK character width underestimated

**Symptom**: A box labelled in Chinese / Japanese / Korean visibly overflows its `<rect>`, even though the character count was modest.

**Cause**: CJK characters render roughly twice as wide as Latin characters at the same font size. The default formula `width = chars × 8` (for 14px medium) assumes Latin. A 6-character Chinese label like `"用户认证流程"` actually needs ~14px per character → ~84px, not 48px.

**Fix**: When `target_language` is Chinese / Japanese / Korean — or any label is mixed CN/EN — use:

```
title_width    = (ASCII chars × 8)  + (CJK chars × 14)
subtitle_width = (ASCII chars × 7)  + (CJK chars × 12)
```

API names (`OAuth`, `JSON`, `Redis`) stay Latin and use the Latin formula. Mixed labels add the two contributions.

## 22. `text-anchor="end"` leftward bleed

**Symptom**: Right-aligned labels at the left margin (e.g. state callouts beside a vertical lifeline) clip on the left edge of the viewBox. The visible text starts in the middle of a word.

**Cause**: `text-anchor="end"` makes the `x` attribute the END of the text — the text extends LEFTWARD from `x`. A 10-character label at `x=40` ends at `x=40` and starts at roughly `x=-40`, which is outside the viewBox.

**Fix**: Either flip to `text-anchor="start"` and place labels on the right margin instead (the default for callouts), or move `x` rightward to leave room: for a 100px-wide label use `x ≥ 140`. If you must use left-side `text-anchor="end"` labels, compute the leftmost point and verify it's ≥ 40.

## 23. Forcing peers into the same ramp loses hierarchy

**Symptom**: A layered architecture (view → state → service) has all three layers in the same color. The diagram is "correct" by the anti-rainbow rule but you can no longer tell the layers apart at a glance.

**Cause**: Over-application of "peer nodes share a ramp." Layered structures are *ordered peers* — they're peers in role but not in tier. The hierarchy needs to be visible.

**Fix**: Layered / tiered structures may use **2-3 distinct ramps** to make the layers scannable. This is not rainbow trap — the colors are encoding tier identity. Apply different ramps when you genuinely want the reader to perceive levels (L1/L2/L3, view/state/service, ingest/compute/serve). Reserve the "peers share a ramp" rule for unordered peers (three sibling services, four equivalent worker nodes).

## 24. Status colors used as decoration

**Symptom**: A "Message bus" box is `c-amber`, a "Postgres cluster" box is `c-coral`, a "View layer" box is `c-blue`. None of these things carry status meaning, but they're colored as if they do — and the reader subconsciously reads "warning", "danger", "info" where none was intended.

**Cause**: The model reaching for variety and picking `c-amber` / `c-red` / `c-blue` / `c-green` as if they were generic categories. They aren't — they're UI status colors.

**Fix**: Generic non-status nodes come from `c-purple`, `c-teal`, `c-coral`, `c-pink`, with `c-gray` for neutral. Use `c-blue` / `c-green` / `c-amber` / `c-red` only when the node literally represents info / success / warning / error. If you want a third category color and you've already used `c-purple` and `c-teal`, pick `c-coral` or `c-pink`, not `c-amber`.

## 25. Illustrative drawing reverts to boxes

**Symptom**: Asked for "how does attention work", the model produces rounded rectangles labelled "Query", "Key", "Value", "Output" with arrows between them. Technically correct, but the user wanted to *understand* attention, not see its components listed.

**Cause**: Defaulting to flowchart / structural shape vocabulary even when the request was for intuition. Reaching for rounded rects because they're safe.

**Fix**: For "how does X work" / "explain X" / "I don't get X" / "give me intuition for X", reach for illustrative — freeform shapes, spatial metaphors, color encoding intensity. A row of tokens with a fan of weight-scaled lines tells the attention story; four labelled boxes do not. See `illustrative-diagrams.md`. If your "explanation" diagram has only labelled rectangles, you've drawn the wrong type.

## Quick diagnosis flowchart

If your output looks wrong, ask in this order:

1. **Does the text look tiny?** → Check viewBox width is 680.
2. **Are colors fighting each other?** → Reduce to 2-3 ramps, group by category.
3. **Is text falling outside boxes?** → Compute box width from text length.
4. **Are arrows crossing through stuff?** → Use L-bends to route around.
5. **Does it look weak in dark mode?** → Check no hardcoded colors, all classes applied.
6. **Does it feel cramped?** → Check 40px padding around viewBox edges, 20px between siblings.

Most failures are one of these. Start there.
