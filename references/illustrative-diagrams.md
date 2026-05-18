# Illustrative Diagrams

For building *intuition*. The subject might be physical (a water heater, a lung, an engine) or completely abstract (attention, recursion, gradient descent, a hash table). What matters is that a **spatial drawing conveys the mechanism better than labelled boxes would**.

These are the diagrams that make someone go "oh, *that's* what it's doing." When the user wants to understand rather than reference, this is the type. It's the most ambitious diagram family in this skill, the one that earns the skill its keep, and the one that asks the most of the model's spatial reasoning.

## When to reach for illustrative

Trigger phrases:
- *"How does X actually work"*
- *"Explain X"*
- *"I don't get X"*
- *"Give me intuition for X"*
- *"What's going on with X"*
- *"Walk me through how X happens"*

When in doubt: if the request contains *"how does X work"* and the user hasn't asked for *steps* or *components*, default to illustrative. Don't drop to a flowchart because it feels safer — the user wanted understanding, and flowcharts answer a different question.

## When NOT to use illustrative

- The user is asking for a *reference* — "what are the components of X" wants labelled boxes (structural diagram).
- The user wants *steps* — "walk me through our CI pipeline" wants sequential boxes (flowchart).
- The metaphor would be arbitrary rather than revealing. Drawing "the cloud" as a cloud shape or "microservices" as little houses doesn't teach anything about how they work. If the drawing doesn't make the *mechanism* clearer, don't draw it.

The fidelity test: **a good illustrative diagram works with the labels removed**. If your drawing is purely shapes labelled with words and the spatial arrangement carries no information, you've drawn a flowchart with rounded corners.

## Two flavors, same rules

### Physical subjects — draw a stylized version of the thing

Cross-sections, cutaways, schematics. You're drawing the subject in simplified form.

- A water heater is a tank with a burner underneath and a thermostat on the side.
- A lung is a branching tree of bronchi inside a cavity.
- A piston engine is a cylinder with a piston inside, valves at the top, a crankshaft below.
- A nuclear reactor is a vessel with fuel rods, control rods sliding in and out, coolant flowing.

The drawing is recognizable but stripped of detail. Recognizable silhouette beats accurate contour — if you're carefully tracing an outline, you're overshooting.

### Abstract subjects — draw a spatial metaphor

For things without a physical form, you're *inventing a shape*. The shape doesn't have to exist in reality — it has to make the mechanism obvious.

- A **transformer** is a stack of horizontal slabs (layers) with a bright thread of attention connecting tokens across them.
- A **hash function** is a funnel that scatters items into a row of buckets.
- The **call stack** is literally a stack of frames growing and shrinking.
- **Embeddings** are dots clustering in space — semantic neighbors cluster together.
- **TCP** is two people passing numbered envelopes back and forth.
- **Gradient descent** is a ball rolling down a contour surface, leaving a trail.
- **Attention** is one query token at the bottom and lines fanning to every other token, with line opacity proportional to weight.

The metaphor *is* the explanation. If you find yourself reaching for "and over here we have a box labelled 'attention head'", you've slipped back into structural.

## What changes from flowchart / structural rules

Illustrative diagrams **intentionally relax** several universal rules that apply to reference diagrams. Read these carefully — applying flowchart rules to an illustrative diagram is one of the most common failure modes.

### Shapes are freeform

Use `<path>`, `<ellipse>`, `<circle>`, `<polygon>`, and curved lines to represent real forms. You are **not limited to rounded rects**.

- A water tank is a tall rect with a rounded bottom — or a single `<path>` with curved corners.
- A heart valve is a pair of curved paths.
- A circuit trace is a thin polyline.
- A neuron is a circle with dendrite-paths fanning out.
- A wave is a sine `<path>`.

The 5 unbreakable rules still apply (viewBox 680, text classes, two font sizes, ramp classes, dark mode), but `rx="8"` rectangles are no longer your only tool.

### Layout follows the subject's geometry, not a grid

If the thing is tall and narrow (a water heater, a thermometer), the diagram is tall and narrow within the 680px width. If it's wide and flat (a PCB, a geological cross-section), it's wide. Let the subject dictate proportions. You can still place leader-line labels in the spare margin, but the central object's shape comes first.

### Color encodes intensity, not category

This is the biggest single difference from reference diagrams.

In flowcharts, color encodes role (input/processing/output). In illustrative diagrams, **color encodes intensity** along a meaningful axis — heat, energy, attention weight, concentration, density.

- For physical subjects: warm ramps (`c-amber`, `c-coral`, `c-red`) = heat / energy / pressure. Cool ramps (`c-blue`, `c-teal`) = cold / calm / resting. `c-gray` = inert structure.
- For abstract subjects: warm = active / high-weight / attended-to. Cool or gray = dormant / low-weight / ignored.

A user should be able to glance at the diagram and see *where the action is* without reading a single label.

### Layering and overlap are encouraged — for shapes

Unlike flowcharts where boxes must never overlap, illustrative diagrams **layer shapes for depth**:

- A pipe entering a tank — the pipe path passes behind the tank wall.
- Attention lines fanning through multiple stacked layers — lines cross layer boundaries.
- Insulation wrapping a chamber — outer shape behind, chamber shape in front.

Use z-ordering deliberately (elements later in source render on top). What you cannot overlap: **text labels**.

### Text never overlaps strokes

The overlap permission is for shapes only. Every label needs **8px of clear air** between its baseline / cap-height and the nearest stroke.

Don't solve label collision with a background rect — solve it by **placing the text somewhere else**. Labels go in the quiet regions:

- Above the drawing.
- Below it.
- In the margin with a leader line connecting to the relevant part.
- In the gap between two fans of lines.

If there's no quiet region, the drawing is too dense — remove something or split into two diagrams.

### Small shape-based indicators are allowed

When they communicate physical state, simple shape primitives are OK:

- Triangles for flames.
- Circles for bubbles, particles, or droplets.
- Wavy lines for steam, heat radiation, or sound.
- Parallel short lines for vibration.

These aren't decoration — they tell the user what's happening physically. Keep them simple: basic SVG primitives, never detailed illustrations and never emoji.

### One `<linearGradient>` per diagram is permitted

This is **the only place** in this skill where gradients are allowed. Use one for showing a *continuous* physical property across a region:

- Temperature stratification in a water tank (cold blue at bottom, hot amber at top).
- Pressure drop along a pipe.
- Concentration falling away from a source.
- Attention intensity across a token row.

Rules:
- A single `<linearGradient>`, never radial.
- Exactly two stops, both from the same color ramp.
- No multi-stop fades, no gradient-as-aesthetic.

If two stacked flat-fill rects communicate the same idea, do that instead — gradients are last resort.

### Animation is permitted for interactive HTML versions

When delivering as inline HTML rather than pure SVG, CSS `@keyframes` are allowed. Animate only `transform` and `opacity`. Keep loops under ~2 seconds. Wrap every animation in `@media (prefers-reduced-motion: no-preference)` so motion is opt-out by default.

Animations should show how the system **behaves**:
- Convection currents rotating.
- Attention threads brightening in sequence.
- A ball rolling down a contour.
- Particles drifting through a chamber.

Never animate for the sake of motion. No physics engines or heavy libraries — vanilla CSS only.

### Prefer interactive over static when there's a control to expose

A static cross-section is a good answer; a cross-section the user can **operate** is a great one.

Decision rule: **if the real-world system has a control, give the diagram that control.**

- A water heater has a thermostat → give the user a slider that shifts the hot/cold boundary, and a toggle that fires the burner and animates convection.
- An LLM has input tokens → let the user click one and watch the attention weights re-fan.
- A cache has a hit rate → let them drag it and watch latency change.
- Gradient descent has a learning rate → slider that shows the ball overshooting or crawling.

Reach for HTML with inline SVG first when there's a control. Fall back to static SVG only when there's genuinely nothing to twiddle.

## Label placement

Illustrative diagrams put more emphasis on label placement than reference diagrams, because the main object's shape carries the meaning and labels shouldn't crowd it.

- Place labels **outside** the drawn object with a thin **leader line** (`stroke-width="0.5"`, `stroke-dasharray="2 2"`, class `stroke-muted`) pointing to the relevant part.
- For large internal zones (temperature regions in a tank, named sections of a transformer slab), labels can sit inside if there's ample clear space — minimum 20px from any edge.
- **Pick ONE side for external labels and put them all there.** At 680px width you don't have room for label columns on both sides. Reserve at least 140px of horizontal margin on the label side.
- Default to right-side labels with `text-anchor="start"` — `text-anchor="end"` on the left has a nasty failure mode where multi-line callouts extend past `x=0` and clip without warning.
- Use `class="ts"` (12px) for callouts and `class="th"` (14px medium) for major component names.

```svg
<!-- leader line dashing to a feature -->
<line x1="280" y1="160" x2="468" y2="160"
      class="stroke-muted" stroke-width="0.5" stroke-dasharray="2 2"/>
<text class="ts" x="476" y="164" text-anchor="start">Heating element</text>
```

## Composition approach

A reliable build order:

1. **Silhouette first.** The largest shape — the main subject's outline — centered or proportioned to the viewBox.
2. **Internal structure.** Chambers, pipes, membranes, mechanical parts, layer slabs, token rows. Build inside the silhouette.
3. **External connections.** Pipes entering / exiting, arrows showing flow direction, inputs and outputs.
4. **State indicators.** Color fills showing temperature / pressure / concentration / weight. Small animated elements showing movement.
5. **Labels last.** With leader lines, on one side, in the spare margin.

If at any step you find yourself crowding the diagram, stop and remove rather than rearranging.

## Examples worth keeping in mind

| Concept | Illustrative drawing |
|---|---|
| Hash table | Items falling through a funnel into N labelled buckets |
| Attention (transformer) | Token row at bottom, one query token highlighted, weight-scaled lines fanning to every other token |
| Gradient descent | Contour surface (concentric ovals), a ball at one position, a trail of steps |
| Call stack | Vertical stack of frames, top frame highlighted as the active one |
| TCP handshake | Two endpoints with numbered envelopes in flight, ACK returning |
| Pointer | Variable box with an arrow pointing to a memory cell elsewhere |
| Embedding space | Cloud of dots in 2D, with semantic neighbors clustered |
| Backpropagation | Same layer stack as forward pass, but gradient arrows running backward, each layer accumulating |
| MapReduce | Input split into chunks, chunks distributed to workers (small dots), worker outputs converging to a reducer |
| Cache | Two boxes (cache, backing store), arrow with timer, hit/miss labels with relative speeds |

When you draw one of these, the user should immediately understand the mechanism — and ideally point at the diagram and say "ah, *that's* what attention is doing."

## Fidelity ceiling

These are **schematics, not illustrations**. Every shape should read at a glance. If a `<path>` needs more than ~6 segments to draw, simplify it. A tank is a rounded rect, not a Bézier portrait of a tank. A flame is three triangles, not a fire. **Recognizable silhouette beats accurate contour every time.**

If you find yourself carefully tracing an outline, you're overshooting. Stop, simplify, and move on.

## Sanity-check questions before output

- Does the spatial arrangement carry meaning, or am I just drawing boxes with rounded corners?
- Could I remove every label and still recognize what's being drawn?
- Is color doing work (encoding intensity) or just decoration?
- Are labels safely in margins with leader lines, not piled on top of shapes?
- If there's a real-world control, did I expose it (HTML+slider) or did I default to static?

If you answered "no" to the first two, you've drawn a structural diagram with extra steps. Reroute.
