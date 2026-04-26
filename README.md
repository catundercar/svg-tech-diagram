# SVG Technical Diagram Skill

A portable skill for generating professional, consistent SVG visuals in technical content. Designed to be **AI-agnostic** — works with Claude (via Claude Code skills), Cursor, Cline, Continue, custom GPT agents, or any LLM-powered tool.

Project page: https://catundercar.github.io/svg-tech-diagram/

## What this gives you

When any AI uses this skill, output SVG diagrams will have:

- ✅ **Consistent visual language** — same color ramps, fonts, and spacing across all diagrams from any AI
- ✅ **Automatic dark mode** — every diagram works in both light and dark themes
- ✅ **Predictable layout** — fixed 680px viewBox, computed dimensions, no overflowing text
- ✅ **Self-contained** — single `<svg>` element, no external CSS or JS dependencies
- ✅ **English by default** — diagram text is English unless the user explicitly asks for another language
- ✅ **No obvious AI artifacts** — no rainbow colors, no random fonts, no overlapping boxes

## Skill structure

```
svg-tech-diagram/
├── SKILL.md                    # Main entry point — AI reads this first
├── README.md                   # This file (for humans)
├── examples/                   # Complete diagrams covering each major diagram type
│   ├── comparison-rest-graphql.svg / .png
│   ├── conceptual-tcp-handshake.svg / .png
│   ├── flowchart-dns-resolution.svg / .png
│   └── structural-edge-service.svg / .png
├── references/                 # Detailed guides, loaded as needed
│   ├── color-system.md         # 9 color ramps + usage rules
│   ├── typography.md           # 2 font sizes + char-width math
│   ├── layout-rules.md         # Spacing, viewBox, alignment
│   ├── diagram-types.md        # Visual trigger mapping + diagram types
│   └── anti-patterns.md        # Common mistakes — read when stuck
└── assets/
    └── snippets/
        ├── base-template.svg   # Starting-point SVG with all CSS classes
        ├── components.md       # Copy-paste box / arrow / container snippets
        ├── example-flowchart.svg
        └── example-structural.svg
```

## Examples

These examples are complete self-contained SVGs generated with the skill.
PNG previews are committed because some Markdown viewers block local SVG image rendering.

### Flowchart

![DNS resolution flow](examples/flowchart-dns-resolution.png)

[SVG source](examples/flowchart-dns-resolution.svg)

### Structural

![Edge service architecture](examples/structural-edge-service.png)

[SVG source](examples/structural-edge-service.svg)

### Conceptual

![TCP three-way handshake](examples/conceptual-tcp-handshake.png)

[SVG source](examples/conceptual-tcp-handshake.svg)

### Comparison

![REST and GraphQL comparison](examples/comparison-rest-graphql.png)

[SVG source](examples/comparison-rest-graphql.svg)

## Integration guides

### Option 1: Codex

Place this folder where Codex can read it, then ask Codex to use the skill when drawing a technical diagram. In Codex desktop, the skill prefers writing a local `.svg` file and opening it in the in-app browser with a `file://` URL so the result is rendered immediately.

When exporting PNGs with `rsvg-convert`, use a background color if the target viewer does not handle transparent PNGs well:

```bash
rsvg-convert examples/flowchart-dns-resolution.svg -w 1360 -b white -o flowchart-dns-resolution.png
```

The skill uses `.stroke-main` and `.stroke-muted` classes for connector lines. Avoid `stroke="var(...)"` on lines and paths; some SVG-to-PNG exporters drop those strokes.

### Option 2: Anthropic Claude (skills feature)

If you're using Claude through a system that supports the [Skills feature](https://docs.claude.com/en/docs/agents/skills) (Claude.ai, Claude API, or Claude Code), drop the entire `svg-tech-diagram/` folder into the skills directory. Claude auto-discovers it via the `description` in SKILL.md frontmatter.

### Option 3: Cursor / Cline / Continue (rules-based AI)

These tools read project-level instructions. Two ways:

**A) Reference the skill in your project's instruction file**:
```markdown
<!-- .cursorrules or .clinerules or similar -->
When generating SVG diagrams for technical content, read and follow
the rules in svg-tech-diagram/SKILL.md, including the references it
points to. Always start from svg-tech-diagram/assets/snippets/base-template.svg.
```

**B) Inline the SKILL.md content** into your project rules — paste the body of SKILL.md (without the YAML frontmatter) directly into your `.cursorrules`. Bulkier but works without filesystem access.

### Option 4: Custom GPT / agent platforms

For platforms where you upload reference files (OpenAI Custom GPTs, Claude Projects, etc.):

1. Upload all files in `svg-tech-diagram/` as knowledge/reference files
2. In the system prompt, add:

```
You have access to a knowledge base for generating SVG technical diagrams.
When the user asks to show how a process works, asks what uploaded data shows,
asks for help deciding between options, asks to visualize a system/concept, or
explicitly requests a diagram/illustration/flowchart, follow these steps:

1. Read SKILL.md for the workflow and 5 unbreakable rules
2. Read references/color-system.md before placing colored elements
3. Use assets/snippets/base-template.svg as your starting point
4. Refer to references/anti-patterns.md if your output looks off

Output a single self-contained <svg> element, ready to embed.
```

### Option 5: API-based agents (LangChain, CrewAI, etc.)

Treat the files as a retrieval source. Index them with embeddings, retrieve based on the user's diagram request, and inject the relevant chunks into the prompt context. The files are written in plain markdown and are retrieval-friendly.

## How an AI uses this skill (example flow)

When a user says "show me how this process works", a well-instructed AI:

1. **Reads SKILL.md** → identifies this as a flowchart request
2. **Reads references/color-system.md** → picks 2-3 ramps for the categories (e.g., `c-blue` for client, `c-purple` for auth server, `c-gray` for resources)
3. **Reads references/diagram-types.md** (flowchart section) → confirms top-down layout, ≤8 boxes
4. **Plans English labels** → unless the user explicitly requested another language
5. **Plans box dimensions** → counts characters in each label, computes box widths
6. **Copies base-template.svg** → fills in content
7. **Self-checks** against the checklist in layout-rules.md
8. **Outputs** the final SVG

This takes the AI from "guessing what looks good" to "applying a designed system". Output quality becomes consistent.

## Customization

If your project needs brand colors or different conventions, modify `references/color-system.md` and `assets/snippets/base-template.svg`. The rest of the skill is generic enough to work unchanged.

If you only want certain diagram types (e.g., your project never needs conceptual illustrations), you can delete those sections from `references/diagram-types.md` to reduce context load.

## Verifying it works

Test with these prompt triggers:

1. *"Show me how this process works."*
2. Upload a small CSV/table and ask: *"What does the data show?"*
3. *"Help me decide between two different options."*
4. *"Visualize this system or concept."*

A correctly-using AI should produce a flowchart, a limited static data visual or charting handoff, a side-by-side comparison, or a structural/conceptual diagram. SVG outputs should have:
- viewBox `0 0 680 H`
- Consistent ramp colors (not random hex)
- All text using `t`/`ts`/`th` classes
- English text by default unless another language was requested
- Dark-mode CSS rules included
- Connector strokes using `.stroke-main`, `.stroke-muted`, or literal ramp hex values
- No overlapping boxes or arrows-through-content

If output is missing any of these, the AI is ignoring the skill — usually because the skill files weren't loaded into context. Check your integration.

## License & attribution

This skill distills design principles from Anthropic's internal `visualize` tool guidance, adapted for portable distribution. Free to use, modify, and redistribute. Attribution appreciated but not required.

## Feedback

If you encounter cases where the skill produces poor output, the most likely culprits are:

1. The AI didn't actually read the reference files (check your integration)
2. A common case isn't covered by the snippets (consider adding one)
3. The user's request needs an interactive chart or dashboard, which should use a charting/HTML workflow instead of this static SVG skill

Improvements should usually go into `references/anti-patterns.md` (so future AIs avoid the same mistake) or `assets/snippets/components.md` (so future AIs have a ready-made solution).
