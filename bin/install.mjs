#!/usr/bin/env node
/**
 * Stencil install script.
 *
 * One-liner (no clone, no npm install):
 *
 *   npx -y github:catundercar/stencil              # → ~/.claude/skills/stencil/
 *   npx -y github:catundercar/stencil codex        # → ~/.codex/skills/stencil/
 *   npx -y github:catundercar/stencil cursor       # → ./.cursor/rules/stencil.mdc
 *   npx -y github:catundercar/stencil all          # → all three
 *
 * Flags:
 *   --force           overwrite existing install
 *   --dest <PATH>     custom destination (claude/codex modes only)
 *   --help            print help and exit
 *
 * Notes on each target:
 *   claude   Multi-file skill directory. Claude Code auto-discovers via SKILL.md frontmatter.
 *   codex    Same multi-file layout as claude. If Codex's path differs on your install,
 *            re-run with --dest.
 *   cursor   Concatenates SKILL.md + all references into a single .mdc rule with
 *            `alwaysApply: false`, so Cursor only loads it when the agent decides it's
 *            relevant. Project-scoped — run from your project root.
 */

import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const SKILL_ROOT = path.resolve(SCRIPT_DIR, "..");
const SKILL_NAME = "stencil";

// Files / directories bundled into a multi-file install (claude, codex).
// Intentionally omits: bin/, package.json, verify/, index.html, .github/, .git/.
const SKILL_FILES = ["SKILL.md", "README.md", "references", "assets", "examples"];

// References inlined into the single-file Cursor .mdc rule.
// Order matters — SKILL.md sets context, then references, then snippets.
const CURSOR_BUNDLE = [
  "SKILL.md",
  "references/color-system.md",
  "references/typography.md",
  "references/layout-rules.md",
  "references/diagram-types.md",
  "references/illustrative-diagrams.md",
  "references/anti-patterns.md",
];

const TARGETS = {
  claude: {
    label: "Claude Code",
    dest: () => path.join(os.homedir(), ".claude", "skills", SKILL_NAME),
    mode: "dir",
  },
  codex: {
    label: "Codex",
    dest: () => path.join(os.homedir(), ".codex", "skills", SKILL_NAME),
    mode: "dir",
  },
  cursor: {
    label: "Cursor (project rules)",
    dest: () => path.join(process.cwd(), ".cursor", "rules", `${SKILL_NAME}.mdc`),
    mode: "cursor",
  },
};

function printHelp() {
  console.log(
    [
      "Usage: npx -y github:catundercar/stencil [target] [flags]",
      "",
      "Targets:",
      "  claude   (default)  install to ~/.claude/skills/stencil/",
      "  codex               install to ~/.codex/skills/stencil/",
      "  cursor              install to ./.cursor/rules/stencil.mdc (project-scoped)",
      "  all                 install to all three above",
      "",
      "Flags:",
      "  --force             overwrite existing install at the destination",
      "  --dest <PATH>       custom destination for claude/codex (one target only)",
      "  --help              print this message",
      "",
      "Examples:",
      "  npx -y github:catundercar/stencil",
      "  npx -y github:catundercar/stencil cursor",
      "  npx -y github:catundercar/stencil all --force",
      "  npx -y github:catundercar/stencil claude --dest ~/work/skills/stencil",
    ].join("\n")
  );
}

function parseArgs(argv) {
  let target = "claude";
  let force = false;
  let dest = null;
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--help" || a === "-h") {
      printHelp();
      process.exit(0);
    } else if (a === "--force") {
      force = true;
    } else if (a === "--dest") {
      dest = argv[++i];
      if (!dest) {
        console.error("✗ --dest requires a path argument");
        process.exit(2);
      }
    } else if (a.startsWith("--")) {
      console.error(`✗ Unknown flag: ${a}`);
      process.exit(2);
    } else if (a in TARGETS || a === "all") {
      target = a;
    } else {
      console.error(`✗ Unknown target: ${a}. Valid: claude | codex | cursor | all`);
      process.exit(2);
    }
  }
  if (dest && (target === "cursor" || target === "all")) {
    console.error("✗ --dest is only meaningful for claude or codex (single dir-mode target)");
    process.exit(2);
  }
  return { target, force, dest };
}

function copyDirRecursive(src, dst) {
  fs.mkdirSync(dst, { recursive: true });
  for (const entry of fs.readdirSync(src, { withFileTypes: true })) {
    const s = path.join(src, entry.name);
    const d = path.join(dst, entry.name);
    if (entry.isDirectory()) copyDirRecursive(s, d);
    else fs.copyFileSync(s, d);
  }
}

function installDir(destDir, force) {
  if (fs.existsSync(destDir)) {
    if (!force) {
      console.error(`  ✗ ${destDir} already exists (re-run with --force to overwrite)`);
      return false;
    }
    fs.rmSync(destDir, { recursive: true, force: true });
  }
  fs.mkdirSync(destDir, { recursive: true });
  for (const item of SKILL_FILES) {
    const src = path.join(SKILL_ROOT, item);
    if (!fs.existsSync(src)) continue;
    const dst = path.join(destDir, item);
    if (fs.statSync(src).isDirectory()) copyDirRecursive(src, dst);
    else fs.copyFileSync(src, dst);
  }
  return true;
}

function installCursorRule(destFile, force) {
  if (fs.existsSync(destFile) && !force) {
    console.error(`  ✗ ${destFile} already exists (re-run with --force to overwrite)`);
    return false;
  }
  fs.mkdirSync(path.dirname(destFile), { recursive: true });

  const header =
    "---\n" +
    'description: Stencil — generate clean technical SVG diagrams from a constrained design system. ' +
    'Trigger on chat-style visual intents: "show how this process works" (flowchart), "what\'s the architecture of X" (structural), "how does X actually work / explain X" (illustrative), "compare A vs B" (comparison), or "show me the ERD" (mermaid carve-out).\n' +
    "globs:\n" +
    "alwaysApply: false\n" +
    "---\n";

  const parts = [header];
  for (const file of CURSOR_BUNDLE) {
    const p = path.join(SKILL_ROOT, file);
    if (!fs.existsSync(p)) continue;
    parts.push(`\n<!-- ============ ${file} ============ -->\n\n`);
    parts.push(stripFrontmatter(fs.readFileSync(p, "utf8")).trimEnd());
    parts.push("\n");
  }
  fs.writeFileSync(destFile, parts.join(""));
  return true;
}

// Drop a leading YAML frontmatter block (`---\n...---\n`) if present.
// The Cursor .mdc wrapper has its own frontmatter; nested ones would parse
// as horizontal rules + leak the skill's internal `name:` / `description:`.
function stripFrontmatter(text) {
  if (!text.startsWith("---\n")) return text;
  const end = text.indexOf("\n---\n", 4);
  if (end === -1) return text;
  return text.slice(end + 5);
}

function runOne(targetKey, { force, dest }) {
  const t = TARGETS[targetKey];
  const destPath = dest ?? t.dest();
  console.log(`→ ${t.label}: ${destPath}`);
  const ok = t.mode === "dir" ? installDir(destPath, force) : installCursorRule(destPath, force);
  if (ok) console.log(`  ✓ installed`);
  return ok;
}

function main() {
  const { target, force, dest } = parseArgs(process.argv.slice(2));
  console.log(`stencil (source: ${SKILL_ROOT})\n`);
  const keys = target === "all" ? Object.keys(TARGETS) : [target];
  let okCount = 0;
  for (const k of keys) {
    if (runOne(k, { force, dest })) okCount++;
  }
  console.log(`\ndone — ${okCount}/${keys.length} target(s) installed`);
  process.exit(okCount === keys.length ? 0 : 1);
}

main();
