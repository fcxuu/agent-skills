---
name: openmaic-classroom
description: Transform textbooks, papers, lecture PDFs, or course notes into OpenMAIC-style lecture handouts and self-contained offline interactive HTML classrooms (bundled player, KaTeX math, ECharts, spotlight cues, quizzes, and interactive simulations) with zero server, zero database, and zero extra API keys. Use when the user asks to explain a textbook or make lecture handouts/slides in OpenMAIC's teaching style. Skip for general concept Q&A, live OpenMAIC server administration, or batch Obsidian vault building (keep strictly independent of obsidian-self-study).
---

# OpenMAIC Classroom & Lecture Handout Builder

## Non-Negotiable Invariants

1. **Zero-server, zero-DB, zero-extra-API-key:** Do not start Next.js, PostgreSQL, or call external OpenMAIC APIs. Your active agent writes `classroom.json`, and `scripts/build_classroom.py` (Python 3 stdlib only) compiles it into an offline HTML classroom + Markdown handout.
2. **Strict independence:** Never read, modify, or delegate to `obsidian-self-study` or any other sibling skill directory. Keep all generated outputs inside the user's requested target directory (never inside `$SKILL_DIR`).
3. **OpenMAIC pedagogy fidelity:** Default to `lecture-style` (大师讲授): open with tension and route (not a dry TOC), organize body slides into 3–5 page **Arcs** (claim -> mechanism -> recurring worked case -> boundary), write **proposition** key points rather than noun labels, carry the argument with continuous 4–6 sentence `speech` beats, keep assistant interjections rare and sharp (<= 1 per arc, zero cheerleading), and place application quizzes at arc seams.
4. **Rigor & honesty:** Preserve theorem preconditions, reference frames, units, and comparison bases. Never fabricate textbook derivations, numbers, or citations.
5. **Offline CSP safety:** Bundled standalone HTML enforces `connect-src 'none'`. Embed local images as relative paths (auto-inlined by the compiler) and keep `interactive` scene HTML 100% self-contained (zero external `<script src="http...">` or `<link href="http...">`).
6. **Validate before delivery:** Always run `validate` / `build` with `--strict` (or resolve every error/warning) and verify both output files exist before reporting completion.

## Path Contract

- **`SKILL_DIR`:** The directory containing this `SKILL.md`. Locate it via the loaded skill path (`~/.agents/skills/openmaic-classroom` or `~/.gemini/config/skills/openmaic-classroom`). Never assume `pwd == SKILL_DIR`, and never write outputs inside `$SKILL_DIR`.

## Stage-Gated References

Load references by stage instead of bulk-loading everything up front:

| Stage | When to Load | File (relative to `$SKILL_DIR`) |
| :--- | :--- | :--- |
| **1. Pedagogy Design** | Choosing mode & planning course Arcs | [references/01-pedagogy-modes.md](references/01-pedagogy-modes.md) |
| **2. Slide & Scene DSL** | Authoring `classroom.json` elements, math, charts, actions | [references/02-slide-craft-dsl.md](references/02-slide-craft-dsl.md) |
| **3. Pipeline & Build** | Running the full textbook-to-HTML/handout workflow | [references/03-html-and-handout-pipeline.md](references/03-html-and-handout-pipeline.md) |
| **Example Template** | First time authoring `classroom.json` | [templates/sample-classroom.json](templates/sample-classroom.json) |

## Quick Workflow

1. **Ingest & Slice:** Read the textbook/PDF/notes (slice large textbooks by chapter). Extract definitions + preconditions, core derivations, recurring worked examples, and figures.
2. **Plan Arcs (`01-pedagogy-modes.md`):** Pick `lecture-style` (default) or `feynman` / `poe` / `spiral` / `workshop`. Settle a single visual palette and 6–12 scene Arc plan.
3. **Author `classroom.json` (`02-slide-craft-dsl.md`):**
   - Canvas is `1000 x 562.5` with `50px` safe margins (`left >= 50`, `top >= 50`, `left + width <= 950`, `top + height <= 512.5`).
   - Inline slide math uses `<span data-inline-math="LATEX">LATEX</span>`; block `latex` elements omit `html` so `build_classroom.py` auto-converts them for KaTeX; quiz math uses `$...$` / `$$...$$`.
   - Every `spotlight`/`laser` action must precede the `speech` beat discussing that exact `elementId`.
4. **Validate & Compile (`scripts/build_classroom.py`):**

```bash
python3 "$SKILL_DIR/scripts/build_classroom.py" validate classroom.json --strict
python3 "$SKILL_DIR/scripts/build_classroom.py" build classroom.json \
  --out ./lesson.html \
  --handout ./lesson-handout.md \
  --lang zh-CN \
  --strict
```

5. **Deliver:** Report the compiled `.html` path (opens directly in any browser with no server) and `.md` handout path, scene count, pedagogy mode used, and any preserved assumptions or source gaps.
