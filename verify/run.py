"""Stencil verification harness.

Runs hand-curated diagram intents through any chat LLM (via the
OpenAI-compatible API or the Anthropic SDK), validates the produced SVG
against the skill's design rules, and writes a side-by-side preview so
you can eyeball quality after prompt / rule changes.

The harness is single-file and dependency-light on purpose — drop it into
any environment, point it at a model, and you have a regression test for
"does this skill still produce good diagrams against this model".

Usage
-----

    # Against a local Ollama model (no API key needed)
    uv run --with openai python verify/run.py --ollama qwen3.6:latest

    # Against any OpenAI-compatible endpoint
    OPENAI_API_KEY=sk-... \\
    OPENAI_BASE_URL=https://api.deepseek.com/v1 \\
    OPENAI_MODEL=deepseek-chat \\
        uv run --with openai python verify/run.py

    # Against Anthropic
    ANTHROPIC_API_KEY=sk-ant-... \\
    ANTHROPIC_MODEL=claude-sonnet-4-5 \\
        uv run --with anthropic python verify/run.py

    # Subset of fixtures
    uv run --with openai python verify/run.py --only en_flowchart_http,zh_comparison_sync_async

The harness reads `SKILL.md` + the relevant references at startup, builds
a system prompt mirroring how the skill is intended to be used, calls the
model once per fixture, validates the SVG, and writes:

  verify/output/<fixture_name>.svg     — the raw SVG returned
  verify/output/index.html             — side-by-side preview with stats

Exit code is 0 if every fixture passed validation, 1 otherwise. The
preview is regenerated either way so visual review is always possible.
"""

from __future__ import annotations

import argparse
import asyncio
import html
import json
import os
import re
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal


# ---------------------------------------------------------------------------
# Diagram intent — the input language for verification
# ---------------------------------------------------------------------------

DiagramKind = Literal["flowchart", "structural", "illustrative", "comparison"]


@dataclass
class NodeHint:
    label: str
    subtitle: str | None = None
    role: str | None = None


@dataclass
class EdgeHint:
    from_: str
    to: str
    label: str | None = None


@dataclass
class DiagramIntent:
    kind: DiagramKind
    summary: str
    caption: str
    target_language: str = "en"
    lesson_title: str = ""
    nodes: list[NodeHint] = field(default_factory=list)
    edges: list[EdgeHint] = field(default_factory=list)


@dataclass
class Fixture:
    name: str
    intent: DiagramIntent
    notes: str


# ---------------------------------------------------------------------------
# Fixtures — 8 hand-curated, cover all families + CN/EN/mixed labels
# ---------------------------------------------------------------------------

FIXTURES: list[Fixture] = [
    Fixture(
        name="en_flowchart_http",
        notes="Classic 4-step flowchart, ASCII labels.",
        intent=DiagramIntent(
            kind="flowchart",
            summary=(
                "An HTTP request travels from the client through a load balancer "
                "to an app server, then queries a database, and the response flows "
                "back the same way."
            ),
            caption="HTTP request lifecycle",
            target_language="en",
            lesson_title="How HTTP requests reach your server",
            nodes=[
                NodeHint("Client", "Sends HTTP request", "external"),
                NodeHint("Load balancer", "Routes to healthy node", "infrastructure"),
                NodeHint("App server", "Handles business logic", "processing"),
                NodeHint("Database", "Reads / writes record", "storage"),
            ],
            edges=[
                EdgeHint("Client", "Load balancer"),
                EdgeHint("Load balancer", "App server"),
                EdgeHint("App server", "Database"),
            ],
        ),
    ),
    Fixture(
        name="zh_flowchart_oauth",
        notes="Chinese labels — tests CJK width math.",
        intent=DiagramIntent(
            kind="flowchart",
            summary=(
                "OAuth 2.0 授权码模式:用户先登录授权服务器,授权服务器返回授权码,"
                "客户端拿授权码换访问令牌,然后用令牌访问资源服务器。"
            ),
            caption="OAuth 授权码流程",
            target_language="zh-CN",
            lesson_title="OAuth 2.0 授权码模式",
            nodes=[
                NodeHint("用户", "发起登录"),
                NodeHint("授权服务器", "返回授权码"),
                NodeHint("客户端", "换取访问令牌"),
                NodeHint("资源服务器", "校验令牌后返回数据"),
            ],
            edges=[
                EdgeHint("用户", "授权服务器"),
                EdgeHint("授权服务器", "客户端"),
                EdgeHint("客户端", "资源服务器"),
            ],
        ),
    ),
    Fixture(
        name="en_comparison_rest_graphql",
        notes="Two-column comparison with aligned aspect rows.",
        intent=DiagramIntent(
            kind="comparison",
            summary=(
                "REST returns fixed payloads per endpoint while GraphQL lets the "
                "client pick fields. REST is easy to cache via HTTP; GraphQL is "
                "harder to cache but avoids over-fetching."
            ),
            caption="REST vs GraphQL",
            target_language="en",
            lesson_title="Choosing between REST and GraphQL",
            nodes=[
                NodeHint("REST", "Fixed endpoints"),
                NodeHint("GraphQL", "Client-shaped queries"),
            ],
        ),
    ),
    Fixture(
        name="zh_comparison_sync_async",
        notes="Chinese comparison — CJK in both columns.",
        intent=DiagramIntent(
            kind="comparison",
            summary=(
                "同步调用每一步必须等上一步返回才能继续,代码读起来直白但容易因 I/O "
                "阻塞浪费 CPU。异步调用把等待让给事件循环,吞吐高但调用栈更难追踪。"
            ),
            caption="同步 vs 异步",
            target_language="zh-CN",
            lesson_title="同步与异步的取舍",
            nodes=[
                NodeHint("同步", "阻塞等待结果"),
                NodeHint("异步", "让出 CPU 等回调"),
            ],
        ),
    ),
    Fixture(
        name="en_structural_microservices",
        notes="Container with 3 inner regions plus shared infrastructure.",
        intent=DiagramIntent(
            kind="structural",
            summary=(
                "Behind an API gateway sit three services: auth, orders, and "
                "inventory. They share a common message bus and a Postgres cluster."
            ),
            caption="A small e-commerce backend",
            target_language="en",
            lesson_title="Microservice architecture overview",
            nodes=[
                NodeHint("API gateway", role="container"),
                NodeHint("Auth service", role="service"),
                NodeHint("Orders service", role="service"),
                NodeHint("Inventory service", role="service"),
                NodeHint("Message bus", role="infrastructure"),
                NodeHint("Postgres cluster", role="infrastructure"),
            ],
        ),
    ),
    Fixture(
        name="zh_structural_frontend_layers",
        notes="Chinese structural diagram with 3 ordered layers.",
        intent=DiagramIntent(
            kind="structural",
            summary=(
                "前端应用通常分三层:视图层负责渲染 UI;状态层管理应用数据和派生状态;"
                "服务层封装与后端 API 的交互。"
            ),
            caption="前端三层架构",
            target_language="zh-CN",
            lesson_title="前端架构分层",
            nodes=[
                NodeHint("视图层", "组件渲染"),
                NodeHint("状态层", "数据与派生状态"),
                NodeHint("服务层", "API 封装"),
            ],
        ),
    ),
    Fixture(
        name="en_illustrative_tcp",
        notes="Illustrative mechanism diagram (NOT a flowchart) for TCP handshake.",
        intent=DiagramIntent(
            kind="illustrative",
            summary=(
                "A TCP three-way handshake: client sends SYN, server replies "
                "SYN+ACK, client confirms with ACK. After that the connection is "
                "established and either side may send data. Draw it as two "
                "endpoints exchanging numbered envelopes, not as a flowchart."
            ),
            caption="TCP three-way handshake",
            target_language="en",
            lesson_title="How TCP connections are established",
        ),
    ),
    Fixture(
        name="zh_mixed_nn_forward",
        notes="Mixed CN + EN technical terms (API names stay in English).",
        intent=DiagramIntent(
            kind="flowchart",
            summary=(
                "神经网络前向传播:输入张量 X 经过 Linear 层得到激活,再经过 ReLU 非线性,"
                "最后经过 Softmax 转成概率分布。"
            ),
            caption="前向传播过程",
            target_language="zh-CN",
            lesson_title="神经网络前向传播",
            nodes=[
                NodeHint("输入 X", "形状 [B, D]"),
                NodeHint("Linear 层", "W·X + b"),
                NodeHint("ReLU 激活", "非线性变换"),
                NodeHint("Softmax 输出", "概率分布"),
            ],
            edges=[
                EdgeHint("输入 X", "Linear 层"),
                EdgeHint("Linear 层", "ReLU 激活"),
                EdgeHint("ReLU 激活", "Softmax 输出"),
            ],
        ),
    ),
]


# ---------------------------------------------------------------------------
# Prompt assembly — load the skill files and present them as the model would
# see them when reading SKILL.md + the relevant reference.
# ---------------------------------------------------------------------------

SKILL_ROOT = Path(__file__).resolve().parent.parent


def _read(path: str) -> str:
    return (SKILL_ROOT / path).read_text(encoding="utf-8")


def build_system_prompt() -> str:
    """Inline SKILL.md + the references a generator would load on demand.

    The verification harness doesn't ask the model to choose which
    references to load — we inline everything that's plausibly relevant
    so a single-shot call has the full context. In production use, the
    runtime (Claude Code, Codex) would load these on demand.
    """
    parts = [
        _read("SKILL.md"),
        "\n\n# --- references/color-system.md ---\n",
        _read("references/color-system.md"),
        "\n\n# --- references/layout-rules.md ---\n",
        _read("references/layout-rules.md"),
        "\n\n# --- references/typography.md ---\n",
        _read("references/typography.md"),
        "\n\n# --- references/diagram-types.md ---\n",
        _read("references/diagram-types.md"),
        "\n\n# --- references/illustrative-diagrams.md ---\n",
        _read("references/illustrative-diagrams.md"),
        "\n\n# --- references/anti-patterns.md ---\n",
        _read("references/anti-patterns.md"),
        "\n\n# --- assets/snippets/base-template.svg ---\n```svg\n",
        _read("assets/snippets/base-template.svg"),
        "\n```\n",
        "\n\n# --- assets/snippets/example-comparison.svg ---\n```svg\n",
        _read("assets/snippets/example-comparison.svg"),
        "\n```\n",
    ]
    return "".join(parts)


_RETRY_DIRECTIVE = (
    "IMPORTANT: your previous SVG output failed validation. Re-emit the SVG, "
    'ensuring: viewBox starts with "0 0 680 "; every `<text>` carries class '
    "`t` / `th` / `ts`; every connector `<path>` has `fill=\"none\"`; no rect "
    "extends past x=640 or below y=H-40; no `<text>` element has x outside "
    "[40, 640]. Output ONLY the SVG element, no prose, no markdown fences."
)


def build_user_prompt(intent: DiagramIntent) -> str:
    nodes_json = json.dumps(
        [
            {k: v for k, v in [("label", n.label), ("subtitle", n.subtitle), ("role", n.role)] if v is not None}
            for n in intent.nodes
        ],
        ensure_ascii=False,
    )
    edges_json = json.dumps(
        [{"from": e.from_, "to": e.to, **({"label": e.label} if e.label else {})} for e in intent.edges],
        ensure_ascii=False,
    )

    return (
        f"Lesson title: {intent.lesson_title or '(none)'}\n"
        f"Target language: {intent.target_language}\n"
        f"Diagram kind: {intent.kind}\n"
        f"Caption: {intent.caption}\n\n"
        f"Summary (what to visualize):\n{intent.summary}\n\n"
        f"Node hints (advisory, may be empty — you may rename / merge / drop / add):\n{nodes_json}\n\n"
        f"Edge hints (advisory):\n{edges_json}\n\n"
        "Produce ONE self-contained `<svg>` element following the design system. "
        "Output ONLY the SVG, no prose, no markdown fences."
    )


# ---------------------------------------------------------------------------
# SVG validator — mirrors the rules in SKILL.md.
# ---------------------------------------------------------------------------

_SVG_OPEN_RE = re.compile(r"<svg\b[^>]*>", re.IGNORECASE)
_VIEWBOX_RE = re.compile(r'viewBox\s*=\s*"\s*0\s+0\s+680\s+(\d+(?:\.\d+)?)\s*"')
_TEXT_RE = re.compile(r"<text\b([^>]*)>", re.IGNORECASE | re.DOTALL)
_CLASS_ATTR_RE = re.compile(r'class\s*=\s*"([^"]+)"')
_X_ATTR_RE = re.compile(r'\bx\s*=\s*"(-?\d+(?:\.\d+)?)"')
_RECT_RE = re.compile(
    r'<rect\b[^>]*?\bx\s*=\s*"(-?\d+(?:\.\d+)?)"[^>]*?\by\s*=\s*"(-?\d+(?:\.\d+)?)"'
    r'[^>]*?\bwidth\s*=\s*"(\d+(?:\.\d+)?)"[^>]*?\bheight\s*=\s*"(\d+(?:\.\d+)?)"',
    re.IGNORECASE | re.DOTALL,
)
_CONNECTOR_PATH_RE = re.compile(
    r'<path\b([^>]*\bstroke-width\s*=[^>]*)>',
    re.IGNORECASE | re.DOTALL,
)

_ALLOWED_TEXT_CLASSES = {"t", "th", "ts"}


class ValidationFailed(Exception):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


def extract_svg(text: str) -> str | None:
    if not text:
        return None
    cleaned = text.strip()
    if cleaned.startswith("```"):
        fence_end = cleaned.find("\n")
        if fence_end != -1:
            cleaned = cleaned[fence_end + 1 :]
        closing = cleaned.rfind("```")
        if closing != -1:
            cleaned = cleaned[:closing]
        cleaned = cleaned.strip()

    open_match = _SVG_OPEN_RE.search(cleaned)
    if not open_match:
        return None
    start = open_match.start()
    close_idx = cleaned.lower().rfind("</svg>")
    if close_idx == -1:
        return None
    return cleaned[start : close_idx + len("</svg>")]


def validate(text: str) -> tuple[str, list[str]]:
    """Return `(svg, soft_issues)` or raise ValidationFailed."""
    svg = extract_svg(text)
    if svg is None:
        raise ValidationFailed("no_svg_element", "The response did not contain an `<svg>...</svg>` element.")

    vb = _VIEWBOX_RE.search(svg)
    if not vb:
        raise ValidationFailed("bad_viewbox", 'The svg element must have viewBox="0 0 680 H".')
    height = float(vb.group(1))
    if height <= 0 or height > 4000:
        raise ValidationFailed("bad_viewbox_height", f"viewBox height {height} is out of plausible range.")

    soft: list[str] = []
    unclassed = 0
    bad_class = 0
    text_oob = 0
    text_oob_examples: list[str] = []
    for m in _TEXT_RE.finditer(svg):
        attrs = m.group(1)
        cls = _CLASS_ATTR_RE.search(attrs)
        if not cls:
            unclassed += 1
            continue
        classes = set(cls.group(1).split())
        if not classes.intersection(_ALLOWED_TEXT_CLASSES):
            bad_class += 1
        xm = _X_ATTR_RE.search(attrs)
        if xm:
            x = float(xm.group(1))
            if x < 40 or x > 640:
                text_oob += 1
                if len(text_oob_examples) < 3:
                    text_oob_examples.append(f"x={x}")

    if unclassed > 0:
        raise ValidationFailed(
            "unclassed_text",
            f"{unclassed} <text> element(s) have no class. Every <text> needs t/th/ts.",
        )
    if text_oob > 0:
        raise ValidationFailed(
            "text_out_of_bounds",
            f"{text_oob} <text> element(s) have x outside [40, 640] ({', '.join(text_oob_examples)}).",
        )
    if bad_class > 0:
        soft.append(f"{bad_class} <text> element(s) have a class but none of t/th/ts.")

    rect_oob = 0
    for rm in _RECT_RE.finditer(svg):
        x = float(rm.group(1))
        y = float(rm.group(2))
        w = float(rm.group(3))
        h = float(rm.group(4))
        if x < 0 or y < 0 or x + w > 680 or y + h > height:
            rect_oob += 1
    if rect_oob > 0:
        raise ValidationFailed(
            "rect_out_of_bounds",
            f"{rect_oob} <rect> element(s) extend outside the safe area.",
        )

    filled_paths = 0
    for pm in _CONNECTOR_PATH_RE.finditer(svg):
        attrs = pm.group(1)
        if re.search(r'fill\s*=\s*"\s*none\s*"', attrs, re.IGNORECASE):
            continue
        filled_paths += 1
    if filled_paths > 0:
        raise ValidationFailed(
            "connector_path_not_filled_none",
            f"{filled_paths} <path> connector(s) lack fill=\"none\".",
        )

    return svg, soft


# ---------------------------------------------------------------------------
# LLM client — supports OpenAI-compatible endpoints + Anthropic, both via
# their official SDKs. The SDK import is lazy so neither becomes a hard
# dependency when the user only needs one of them.
# ---------------------------------------------------------------------------


async def _call_openai(system: str, user: str, model: str) -> tuple[str, int, int]:
    from openai import AsyncOpenAI  # type: ignore[import-not-found]

    client = AsyncOpenAI(api_key=os.environ["OPENAI_API_KEY"], base_url=os.environ.get("OPENAI_BASE_URL"))
    resp = await client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        max_tokens=16000,
        temperature=0.2,
    )
    text = resp.choices[0].message.content or ""
    usage = resp.usage
    return text, (usage.prompt_tokens if usage else 0), (usage.completion_tokens if usage else 0)


async def _call_anthropic(system: str, user: str, model: str) -> tuple[str, int, int]:
    from anthropic import AsyncAnthropic  # type: ignore[import-not-found]

    client = AsyncAnthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    msg = await client.messages.create(
        model=model,
        max_tokens=16000,
        system=system,
        messages=[{"role": "user", "content": user}],
    )
    text = "".join(b.text for b in msg.content if b.type == "text")
    return text, msg.usage.input_tokens, msg.usage.output_tokens


async def call_model(system: str, user: str) -> tuple[str, int, int]:
    if os.environ.get("ANTHROPIC_API_KEY"):
        model = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-5")
        return await _call_anthropic(system, user, model)
    if os.environ.get("OPENAI_API_KEY"):
        model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
        return await _call_openai(system, user, model)
    raise SystemExit(
        "No LLM credentials in env. Set OPENAI_API_KEY (+ OPENAI_BASE_URL / OPENAI_MODEL) "
        "or ANTHROPIC_API_KEY (+ ANTHROPIC_MODEL)."
    )


# ---------------------------------------------------------------------------
# Run loop
# ---------------------------------------------------------------------------


@dataclass
class RunRecord:
    fixture: Fixture
    ok: bool
    svg: str = ""
    error: str | None = None
    soft: list[str] = field(default_factory=list)
    attempts: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    elapsed_ms: float = 0.0


async def run_one(system: str, fixture: Fixture) -> RunRecord:
    user = build_user_prompt(fixture.intent)
    started = time.perf_counter()

    in_total = 0
    out_total = 0
    last_text = ""
    last_error: str | None = None

    for attempt in (1, 2):
        try:
            text, ti, to = await call_model(system, user if attempt == 1 else user + "\n\n" + _RETRY_DIRECTIVE)
        except Exception as exc:  # noqa: BLE001
            return RunRecord(
                fixture=fixture,
                ok=False,
                error=f"{type(exc).__name__}: {exc}",
                attempts=attempt,
                elapsed_ms=(time.perf_counter() - started) * 1000,
            )
        in_total += ti
        out_total += to
        last_text = text
        try:
            svg, soft = validate(text)
        except ValidationFailed as exc:
            last_error = f"{exc.code}: {exc}"
            continue
        return RunRecord(
            fixture=fixture,
            ok=True,
            svg=svg,
            soft=soft,
            attempts=attempt,
            input_tokens=in_total,
            output_tokens=out_total,
            elapsed_ms=(time.perf_counter() - started) * 1000,
        )

    return RunRecord(
        fixture=fixture,
        ok=False,
        error=last_error,
        attempts=2,
        input_tokens=in_total,
        output_tokens=out_total,
        elapsed_ms=(time.perf_counter() - started) * 1000,
    )


def render_index(records: list[RunRecord], model: str) -> str:
    rows: list[str] = []
    for r in records:
        color = "#3B6D11" if r.ok else "#A32D2D"
        text = "PASS" if r.ok else "FAIL"
        body = r.svg if r.svg else f"<pre class='err'>{html.escape(r.error or 'no output')}</pre>"
        soft_html = ""
        if r.soft:
            soft_html = (
                "<ul class='issues'>"
                + "".join(f"<li>{html.escape(s)}</li>" for s in r.soft)
                + "</ul>"
            )
        rows.append(f"""
        <section class="card">
          <header>
            <h2>{html.escape(r.fixture.name)}</h2>
            <span class="status" style="color:{color}">{text}</span>
          </header>
          <p class="meta">
            kind=<b>{html.escape(r.fixture.intent.kind)}</b> ·
            lang=<b>{html.escape(r.fixture.intent.target_language)}</b> ·
            attempts={r.attempts} ·
            in/out={r.input_tokens}/{r.output_tokens} ·
            {r.elapsed_ms:.0f} ms
          </p>
          <p class="notes">{html.escape(r.fixture.notes)}</p>
          <div class="preview">{body}</div>
          {soft_html}
        </section>
        """)

    passed = sum(1 for r in records if r.ok)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>stencil verify — {html.escape(model)}</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background:#FAFAF7; color:#1f2937; max-width:880px; margin:32px auto; padding:0 24px; }}
  h1 {{ font-size:24px; }}
  .summary {{ background:#fff; border:1px solid #e5e7eb; border-radius:12px; padding:16px 20px; margin-bottom:24px; }}
  .card {{ background:#fff; border:1px solid #e5e7eb; border-radius:12px; padding:20px; margin-bottom:24px; }}
  .card header {{ display:flex; align-items:center; justify-content:space-between; margin-bottom:6px; }}
  .card h2 {{ font-size:16px; margin:0; }}
  .status {{ font-size:12px; font-weight:600; }}
  .meta {{ font-size:12px; color:#6b7280; margin:0 0 4px; }}
  .notes {{ font-size:13px; color:#4b5563; margin:0 0 14px; }}
  .preview {{ border:1px dashed #d1d5db; border-radius:8px; padding:16px; background:#fff; overflow-x:auto; }}
  .preview svg {{ max-width:100%; height:auto; display:block; margin:0 auto; }}
  .issues {{ font-size:12px; color:#92400e; background:#fffbeb; border:1px solid #fde68a; border-radius:6px; padding:8px 14px; margin-top:12px; }}
  .err {{ font-family: ui-monospace, monospace; color:#a32d2d; white-space:pre-wrap; }}
  @media (prefers-color-scheme: dark) {{
    body {{ background:#0f172a; color:#e2e8f0; }}
    .summary, .card {{ background:#1e293b; border-color:#334155; }}
    .meta {{ color:#94a3b8; }} .notes {{ color:#cbd5e1; }}
    .preview {{ background:#0b1120; border-color:#334155; }}
    .issues {{ background:#451a03; color:#fcd34d; border-color:#92400e; }}
  }}
</style>
</head>
<body>
  <h1>stencil verify</h1>
  <div class="summary">
    <div>Model: <b>{html.escape(model)}</b></div>
    <div>Fixtures: {len(records)} · Pass: {passed} · Fail: {len(records) - passed}</div>
  </div>
  {''.join(rows)}
</body>
</html>
"""


async def main_async(args: argparse.Namespace) -> int:
    selected = FIXTURES
    if args.only:
        wanted = set(args.only.split(","))
        selected = [f for f in FIXTURES if f.name in wanted]
        if not selected:
            print(f"[error] no fixtures match: {args.only}", file=sys.stderr)
            print("Available: " + ", ".join(f.name for f in FIXTURES), file=sys.stderr)
            return 2

    out_dir = SKILL_ROOT / "verify" / "output"
    out_dir.mkdir(parents=True, exist_ok=True)

    model = os.environ.get("ANTHROPIC_MODEL") or os.environ.get("OPENAI_MODEL") or "(unknown)"
    print(f"[info] model: {model}")
    print(f"[info] {len(selected)} fixture(s) → {out_dir}")

    system = build_system_prompt()
    print(f"[info] system prompt: {len(system)} chars")

    wall_started = time.perf_counter()

    def _emit(fx: Fixture, rec: RunRecord) -> None:
        if rec.ok:
            (out_dir / f"{fx.name}.svg").write_text(rec.svg, encoding="utf-8")
            soft = f" ({len(rec.soft)} soft)" if rec.soft else ""
            print(
                f"[done] {fx.name:30s} PASS  attempts={rec.attempts}  "
                f"in/out={rec.input_tokens}/{rec.output_tokens}  "
                f"{rec.elapsed_ms:.0f}ms{soft}"
            )
        else:
            print(f"[done] {fx.name:30s} FAIL  {rec.error}")

    records: list[RunRecord] = []
    if args.parallel:
        print(f"[info] firing {len(selected)} fixtures concurrently")

        async def _runner(fx: Fixture) -> RunRecord:
            rec = await run_one(system, fx)
            _emit(fx, rec)
            return rec

        records = await asyncio.gather(*[_runner(fx) for fx in selected])
    else:
        for fx in selected:
            print(f"[run] {fx.name} … ", end="", flush=True)
            rec = await run_one(system, fx)
            records.append(rec)
            if rec.ok:
                (out_dir / f"{fx.name}.svg").write_text(rec.svg, encoding="utf-8")
                soft = f" ({len(rec.soft)} soft)" if rec.soft else ""
                print(
                    f"PASS  attempts={rec.attempts}  "
                    f"in/out={rec.input_tokens}/{rec.output_tokens}  "
                    f"{rec.elapsed_ms:.0f}ms{soft}"
                )
            else:
                print(f"FAIL  {rec.error}")

    wall_elapsed = time.perf_counter() - wall_started

    index = out_dir / "index.html"
    index.write_text(render_index(records, model), encoding="utf-8")
    passed = sum(1 for r in records if r.ok)
    sum_inference_ms = sum(r.elapsed_ms for r in records)
    print(
        f"\n[done] {passed}/{len(records)} passed · "
        f"wall {wall_elapsed:.0f}s · sum-of-inference {sum_inference_ms/1000:.0f}s "
        f"({'parallel speedup ~' + f'{sum_inference_ms / 1000 / wall_elapsed:.2f}x' if args.parallel else 'sequential'})"
    )
    print(f"[done] preview: file://{index}")
    return 0 if passed == len(records) else 1


_DEFAULT_OLLAMA_BASE_URL = "http://localhost:11434/v1"


def _apply_ollama_flag(model: str) -> None:
    """Wire env vars so `_call_openai` hits a local Ollama instance.

    Ollama's API server speaks the OpenAI chat-completions protocol at
    /v1/chat/completions but doesn't check the API key — any non-empty
    string works. We set placeholders only if the user hasn't already
    set them explicitly.
    """
    os.environ.setdefault("OPENAI_API_KEY", "ollama")
    os.environ.setdefault("OPENAI_BASE_URL", _DEFAULT_OLLAMA_BASE_URL)
    os.environ["OPENAI_MODEL"] = model
    # Clear any Anthropic creds so the dispatcher picks the OpenAI path.
    os.environ.pop("ANTHROPIC_API_KEY", None)


def main() -> int:
    p = argparse.ArgumentParser(description="stencil verification harness")
    p.add_argument("--only", default=None, help="Comma-separated fixture names")
    p.add_argument(
        "--ollama",
        metavar="MODEL",
        default=None,
        help=(
            "Run against a local Ollama instance (default base URL "
            f"{_DEFAULT_OLLAMA_BASE_URL}). MODEL is the Ollama model tag, "
            "e.g. 'qwen3.6:latest' or 'llama3.1:8b'."
        ),
    )
    p.add_argument(
        "--parallel",
        action="store_true",
        help=(
            "Fire all selected fixtures concurrently via asyncio.gather. "
            "Requires the LLM server to support concurrent requests "
            "(set OLLAMA_NUM_PARALLEL>=N for Ollama before starting `ollama serve`)."
        ),
    )
    args = p.parse_args()
    if args.ollama:
        _apply_ollama_flag(args.ollama)
    return asyncio.run(main_async(args))


if __name__ == "__main__":
    raise SystemExit(main())
