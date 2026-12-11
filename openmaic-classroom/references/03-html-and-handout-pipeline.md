# Textbook-to-Classroom & Handout Pipeline

Follow this 5-phase workflow when turning a textbook, paper, PDF, or lecture deck into an OpenMAIC-style lecture handout and offline interactive classroom.

---

## Phase 1: Ingest Source Material

1. **Inspect scope**: If the input is a large textbook or multi-chapter PDF, slice by chapter or logical section rather than cramming a whole book into one 15-minute deck. Ask the user which chapter/topic to cover if ambiguous, or handle one self-contained chapter at a time.
2. **Extract core skeleton**: List the exact definitions, theorems + preconditions, derivations, worked examples, figures, and exercises from the source. Never invent derivations or numerical results absent from the material.
3. **Prepare local figures (optional)**: If extracting diagrams/figures from a textbook PDF, save them next to your build workspace (e.g., `./figures/fig1.png`) and reference them via relative `src` in `image` elements so `build_classroom.py` embeds them as offline `data:` URIs.

---

## Phase 2: Select Pedagogy Mode & Settle the Course Plan

Load `references/01-pedagogy-modes.md`. Unless requested otherwise, choose **`lecture-style`**.

Draft a brief mental/conversational course plan before writing JSON:
- **Central Question**: What problem does this chapter solve?
- **Arc Breakdown** (typically 6–12 scenes for a focused chapter/section):
  - Scene 1 (`slide`): Hook + central question + route.
  - Arc 1 (`3–4 slides`): Claim → mechanism → concrete worked case.
  - Seam (`quiz`): 1–2 application questions testing the Arc 1 mechanism.
  - Arc 2 (`3–4 slides` + optional 1 `interactive` simulation): Deepening / boundary / failure mode on the same anchor case.
  - Closing (`slide`): Argument synthesis + open extensions.
- **Visual System**: Fix one background, palette, font scale, and layout rhythm across all slides.

---

## Phase 3: Author `classroom.json`

Load `references/02-slide-craft-dsl.md` and `templates/sample-classroom.json`.

Authoring checklist:
- **Every slide has `actions`**: Alternate `spotlight`/`laser` with rich, continuous 4–6 sentence `speech` beats.
- **Math syntax**:
  - Inside `text`, `shape.text`, or `table` HTML: use `<span data-inline-math="LATEX">LATEX</span>`.
  - Standalone block formulas: use `type: "latex"` (omitting `html` lets `build_classroom.py` auto-render via bundled KaTeX) or centered `text` with `\displaystyle`.
  - Inside `quiz` (`question`, `options[].label`, `analysis`): use standard `$...$` / `$$...$$`.
- **Interactive scenes**: Write clean 1280×720 responsive inline HTML/CSS/JS using SVG or Canvas — zero external CDN links (`http://`/`https://` `<script>`/`<link>` tags are blocked by offline CSP).
- **No overlapping geometry**: Check `left + width <= 950` and `top + height <= 512.5` for all non-line elements, and ensure stacked cards/text boxes leave >= 12px vertical/horizontal breathing room.

---

## Phase 4: Validate & Compile

Run the stdlib compiler (`$SKILL_DIR` is the directory containing `SKILL.md`):

```bash
# 1. Validate structure, bounds, spotlight IDs, and offline CSP safety
python3 "$SKILL_DIR/scripts/build_classroom.py" validate classroom.json --strict

# 2. Build both the single-file offline HTML classroom and the Markdown lecture handout
python3 "$SKILL_DIR/scripts/build_classroom.py" build classroom.json \
  --out ./output/lesson.html \
  --handout ./output/lesson-handout.md \
  --lang zh-CN \
  --strict
```

Use `--lang en-US` for English courses. You can also regenerate only the handout at any time:

```bash
python3 "$SKILL_DIR/scripts/build_classroom.py" handout classroom.json --out ./output/lesson-handout.md
```

---

## Phase 5: Inspect & Deliver

1. Verify `validate` / `build` exited `0` with zero errors (and resolve any warnings about out-of-bounds geometry, unreferenced elements, or external URLs).
2. Confirm both artifacts exist on disk:
   - Offline interactive classroom: `<output>.html` (open directly in Safari/Chrome/Edge with zero server needed; supports keyboard arrows, Space/play narration captions, spotlight focus, interactive widgets, and auto-graded quizzes).
   - Companion lecture handout: `<handout>.md` (structured notes + full continuous lecture script + folded quiz solutions).
3. Report the exact output file paths, scene count, and any textbook gaps or assumptions explicitly preserved.
