# verify/ — stencil verification harness

A single-file Python harness that runs 8 hand-curated diagram intents through any LLM and renders a side-by-side HTML preview so you can eyeball quality after changes to `SKILL.md`, `references/`, or `assets/snippets/`.

## What it does

1. Loads `SKILL.md` + all the references + the example snippets and concatenates them into one system prompt (mirroring what an agent would see when reading the skill on demand).
2. For each fixture, builds a user prompt with `kind`, `summary`, `caption`, `target_language`, optional `nodes` and `edges` hints.
3. Calls the configured LLM (OpenAI-compatible or Anthropic).
4. Validates the returned SVG against the design rules — viewBox 680, every `<text>` has `t`/`th`/`ts`, no rect or text out of bounds, no connector path missing `fill="none"`. On first failure, retries once with a corrective directive.
5. Writes every passing SVG to `verify/output/<name>.svg` and an `index.html` that previews all of them side-by-side with per-fixture stats (attempts, token usage, latency, soft issues).

Exit code is 0 if every fixture passed, 1 otherwise. The preview HTML regenerates either way.

## Fixtures

The 8 fixtures cover every diagram family in `SKILL.md` plus the language axes you're likely to hit:

| Name | Family | Language | What it tests |
|---|---|---|---|
| `en_flowchart_http` | Flowchart | English | Classic 4-step vertical flow, ASCII labels |
| `zh_flowchart_oauth` | Flowchart | Chinese | CJK width math, 4-node sequential |
| `en_comparison_rest_graphql` | Comparison | English | Two-column 3-row aligned comparison |
| `zh_comparison_sync_async` | Comparison | Chinese | Same structure with CJK in both columns |
| `en_structural_microservices` | Structural | English | Outer container + 3 inner peers + shared infra |
| `zh_structural_frontend_layers` | Structural | Chinese | Layered (ordered peers), tests "layered may use distinct ramps" |
| `en_illustrative_tcp` | Illustrative | English | Mechanism drawing (NOT flowchart), tests "don't chicken out into a flowchart" |
| `zh_mixed_nn_forward` | Flowchart | Mixed CN+EN | API names stay English, CN body text |

Add fixtures by editing the `FIXTURES` list in `run.py`. Each fixture is a `DiagramIntent` plus a one-line `notes` field that shows up in the preview.

## Usage

Three ways to point the harness at a model. The harness picks the dispatcher from env vars (or from the `--ollama` shortcut).

### Local model via Ollama (no API key, no network)

```bash
# Start Ollama in the background, then pull a model that can produce SVG.
ollama serve &
ollama pull qwen3.6:latest   # 36B Q4_K_M — strong open-weight model that handles long structured prompts

uv run --with openai python verify/run.py --ollama qwen3.6:latest
```

The `--ollama MODEL` flag sets `OPENAI_BASE_URL=http://localhost:11434/v1` and a placeholder `OPENAI_API_KEY` for you. Any Ollama-installed model works — use `ollama list` to see what's already pulled.

Caveat: smaller models (≤ 8B) often can't follow the design system's long structured prompt. If a 7B/8B model fails most fixtures, that's the model, not the skill. Try a 30B+ MoE or dense model.

### Any OpenAI-compatible endpoint

```bash
OPENAI_API_KEY=sk-... \
OPENAI_BASE_URL=https://api.deepseek.com/v1 \
OPENAI_MODEL=deepseek-chat \
    uv run --with openai python verify/run.py
```

Works for DeepSeek, Qwen DashScope, Groq, Together, or any other endpoint that speaks the OpenAI chat-completions API.

### Anthropic

```bash
ANTHROPIC_API_KEY=sk-ant-... \
ANTHROPIC_MODEL=claude-sonnet-4-5 \
    uv run --with anthropic python verify/run.py
```

### Subset of fixtures

```bash
uv run --with openai python verify/run.py --ollama qwen3.6:latest \
    --only en_flowchart_http,zh_comparison_sync_async
```

## When to use this

- After editing `SKILL.md` or any `references/*.md` — re-run the full set, eyeball the preview, check that previously-working fixtures still look good and previously-bad ones improved.
- Before testing a new model — run the suite against it, see if the skill carries over.
- As a regression gate when shipping skill changes — exit code 0 means every fixture at least passed validation. Visual quality still needs a human glance.

## What the harness deliberately doesn't test

- **Visual aesthetics.** The validator catches structural failures (out-of-bounds, missing classes, viewBox wrong). It can't tell you the diagram is ugly, the colors clash, or the layout is awkward. Open `index.html` and look.
- **Cost regressions.** Tokens are logged but not gated. If the prompt doubles in length, the harness will still report PASS — you'll see it in the stats line.
- **Streaming behavior.** All calls are non-streaming. If a model behaves differently mid-stream (some do), this harness won't catch it.

The harness is a *gate*, not a *judge*. The judge is you, eyeballing the preview.
