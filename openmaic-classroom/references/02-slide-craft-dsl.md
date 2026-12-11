# OpenMAIC Slide Craft & Standalone JSON DSL

This is the authoritative schema reference for authoring `classroom.json` so `scripts/build_classroom.py` compiles cleanly into OpenMAIC's precompiled offline player (`@openmaic/renderer` + `@openmaic/dsl`).

---

## 1. Top-Level `classroom.json` Schema

```jsonc
{
  "stage": {
    "name": "Course or Chapter Title",
    "description": "One-sentence summary of the argument and scope.",
    "language": "zh-CN",        // "zh-CN" or "en-US"
    "style": "lecture-style"    // lecture-style | feynman | poe | spiral | workshop
  },
  "agents": [
    {
      "name": "主讲教授",
      "role": "teacher",        // teacher | assistant | student
      "persona": "2-3 sentences describing lecturing tone and rigor.",
      "avatar": "👨‍🏫",
      "color": "#2563eb",
      "priority": 1
    },
    {
      "name": "思考助教",
      "role": "assistant",
      "persona": "Raises sharp boundary questions at arc transitions.",
      "avatar": "💡",
      "color": "#059669",
      "priority": 2
    }
  ],
  "scenes": [
    {
      "id": "scene_1",
      "title": "Opening Question",
      "type": "slide",          // slide | quiz | interactive | pbl
      "content": { ... },       // must match scene.type
      "actions": [ ... ]        // optional but required for guided lecture playback
    }
  ]
}
```

---

## 2. Slide Canvas & Design Law (`type: "slide"`)

- **Canvas coordinate space**: **`1000 × 562.5`** (16:9). Origin `(0, 0)` at top-left.
- **Safe area**: **`left ∈ [50, 950]`**, **`top ∈ [50, 512.5]`**, `left + width <= 950`, `top + height <= 512.5`.
- **Paint order**: `elements[]` paints bottom-to-top (`index 0` is behind later elements). Put background cards/shapes before text overlays.
- **Course visual consistency**: Pick one coherent palette (`backgroundColor`, `themeColors`, `fontColor`) and typography scale (Title `28–34px` bold, Section head `18–22px` bold, Body `14–17px`, Caption `12–13px`) and hold it steady across every slide.

```jsonc
"content": {
  "type": "slide",
  "schemaVersion": 1,
  "canvas": {
    "id": "slide_1",
    "viewportSize": 1000,
    "viewportRatio": 0.5625,
    "theme": {
      "backgroundColor": "#f8fafc",
      "themeColors": ["#1e3a8a", "#2563eb", "#0f766e", "#d97706", "#64748b"],
      "fontColor": "#0f172a",
      "fontName": "PingFang SC, Microsoft YaHei, sans-serif"
    },
    "background": { "type": "solid", "color": "#f8fafc" },
    "elements": [ ... ]
  }
}
```

---

## 3. Supported Slide Element Types

Every element needs a unique `id` across the slide (referenced by `spotlight`/`laser`). All `left`/`top`/`width`/`height` are in canvas design pixels.

### 3.1 `text` (Text & Inline/Display KaTeX Math)
```json
{
  "id": "el_title",
  "type": "text",
  "left": 60,
  "top": 52,
  "width": 880,
  "height": 54,
  "rotate": 0,
  "defaultFontName": "PingFang SC, Microsoft YaHei, sans-serif",
  "defaultColor": "#0f172a",
  "lineHeight": 1.35,
  "content": "<p style=\"font-size:28px;font-weight:bold;color:#0f172a;margin:0;\">Title with <span data-inline-math=\"E = mc^2\">E = mc^2</span></p>"
}
```
- Write `font-size` in **`px`** and **`font-weight: bold`** (literal `bold`) for HTML/PPTX compatibility.
- **Inline Math**: Always wrap formulas in `<span data-inline-math="LATEX">LATEX</span>`. Do not use `$...$` inside slide HTML — the renderer only typesets `data-inline-math` spans via KaTeX.
- Optional container styling: `fill` (`"#ffffff"`), `outline` (`{"style":"solid","width":1,"color":"#cbd5e1"}`), `vAlign` (`"top" | "middle" | "bottom"`).

### 3.2 `latex` (Standalone Block Formula — Auto-Normalized)
```json
{
  "id": "eq_bayes",
  "type": "latex",
  "left": 180,
  "top": 240,
  "width": 640,
  "height": 80,
  "rotate": 0,
  "latex": "P(A\\mid B) = \\frac{P(B\\mid A)P(A)}{P(B)}",
  "color": "#1e3a8a",
  "align": "center"
}
```
When `html` is omitted, `build_classroom.py` converts `latex` into a vertically centered `text` element (preserving `id`, geometry, `color`, and optional `fill`/`outline`) with an adaptive font size (`13–20px`) so formulas stay inside their box. Use raw `<` / `>` (never `&lt;` / `&gt;` HTML entities) inside `latex`, double-escape every JSON backslash (`\\forall`, `\\tfrac`), and split multi-line formulas with `\n`.

### 3.3 `shape` (Cards, Callout Boxes, Badges)
```json
{
  "id": "card_left",
  "type": "shape",
  "left": 60,
  "top": 130,
  "width": 420,
  "height": 340,
  "rotate": 0,
  "viewBox": [200, 200],
  "path": "M 0 12 Q 0 0 12 0 L 188 0 Q 200 0 200 12 L 200 188 Q 200 200 188 200 L 12 200 Q 0 200 0 188 Z",
  "fixedRatio": false,
  "fill": "#ffffff",
  "outline": { "style": "solid", "width": 1.5, "color": "#cbd5e1" },
  "text": {
    "content": "<p style=\"font-size:15px;margin:12px;\">Card text</p>",
    "defaultFontName": "PingFang SC, Microsoft YaHei, sans-serif",
    "defaultColor": "#1e293b",
    "align": "top"
  }
}
```
Rectangle shorthand `viewBox: [100, 100], path: "M 0 0 L 100 0 L 100 100 L 0 100 Z"` works for crisp panels.

### 3.4 `table`
```json
{
  "id": "tbl_compare",
  "type": "table",
  "left": 60,
  "top": 150,
  "width": 880,
  "height": 240,
  "rotate": 0,
  "colWidths": [0.28, 0.36, 0.36],
  "cellMinHeight": 42,
  "outline": { "style": "solid", "width": 1, "color": "#cbd5e1" },
  "theme": { "color": "#1e3a8a", "rowHeader": true, "rowFooter": false, "colHeader": false, "colFooter": false },
  "data": [
    [
      { "id": "c00", "colspan": 1, "rowspan": 1, "text": "Method", "style": { "bold": true, "color": "#ffffff", "backcolor": "#1e3a8a" } },
      { "id": "c01", "colspan": 1, "rowspan": 1, "text": "Condition", "style": { "bold": true, "color": "#ffffff", "backcolor": "#1e3a8a" } },
      { "id": "c02", "colspan": 1, "rowspan": 1, "text": "Complexity", "style": { "bold": true, "color": "#ffffff", "backcolor": "#1e3a8a" } }
    ],
    [
      { "id": "c10", "colspan": 1, "rowspan": 1, "text": "GD" },
      { "id": "c11", "colspan": 1, "rowspan": 1, "text": "Smooth convex" },
      { "id": "c12", "colspan": 1, "rowspan": 1, "text": "O(1/k)" }
    ]
  ]
}
```

Note: `build_classroom.py` automatically wraps bare table cell text in `<p style="margin:0;line-height:1.45;">...</p>` and adds `6px 10px` padding so inline text and `<span data-inline-math>` render horizontally inside OpenMAIC's flex-column table cells.

### 3.5 `code`
```json
{
  "id": "code_gd",
  "type": "code",
  "left": 510,
  "top": 140,
  "width": 430,
  "height": 290,
  "rotate": 0,
  "language": "python",
  "fileName": "gd.py",
  "fontSize": 14,
  "showLineNumbers": true,
  "lines": [
    { "id": "L1", "content": "for step in range(steps):" },
    { "id": "L2", "content": "    w = w - lr * grad(w)" }
  ]
}
```

### 3.6 `chart` (Rendered via Bundled ECharts)
```json
{
  "id": "chart_loss",
  "type": "chart",
  "left": 510,
  "top": 140,
  "width": 430,
  "height": 310,
  "rotate": 0,
  "chartType": "line",
  "themeColors": ["#2563eb", "#dc2626"],
  "textColor": "#334155",
  "lineColor": "#e2e8f0",
  "data": {
    "labels": ["Step 1", "Step 2", "Step 3", "Step 4"],
    "legends": ["lr=0.1", "lr=0.5"],
    "series": [[1.0, 0.52, 0.28, 0.15], [1.0, 0.30, 0.45, 0.85]]
  }
}
```
Supported `chartType`: `bar`, `column`, `line`, `pie`, `ring`, `area`, `radar`, `scatter`.

### 3.7 `line` (Connectors & Arrows — No `height` or `rotate`)
```json
{
  "id": "arrow_1",
  "type": "line",
  "left": 450,
  "top": 260,
  "width": 2,
  "start": [0, 0],
  "end": [80, 0],
  "style": "solid",
  "color": "#2563eb",
  "points": ["", "arrow"]
}
```

### 3.8 `image`
```json
{
  "id": "img_diagram",
  "type": "image",
  "left": 520,
  "top": 140,
  "width": 400,
  "height": 300,
  "rotate": 0,
  "fixedRatio": true,
  "src": "./assets/figure1.png"
}
```
Relative `src` paths are resolved relative to the input JSON file and automatically embedded as `data:` URIs.

---

## 4. `quiz` and `interactive` Scenes

### 4.1 `type: "quiz"`
`QuizScene` renders plain text + KaTeX math (**no Markdown `**bold**` syntax!**). `build_classroom.py` automatically upgrades inline `$...$` to `\(...\)` so short expressions like `$f(x)$` always render via KaTeX, and rejects unescaped JSON control characters (`\forall` written without double backslash).
```jsonc
"content": {
  "type": "quiz",
  "questions": [
    {
      "id": "q1",
      "type": "single",         // single | multiple | short_answer
      "question": "When $\\eta > 2/L$, what happens to gradient descent on an $L$-smooth function?",
      "options": [
        { "value": "A", "label": "Guaranteed monotonic decrease" },
        { "value": "B", "label": "Step overshoots the valley and may diverge" }
      ],
      "answer": ["B"],
      "analysis": "The quadratic upper bound becomes positive when $\\eta > 2/L$, causing oscillation or divergence.",
      "points": 1
    }
  ]
}
```

### 4.2 `type: "interactive"`
Self-contained HTML document run inside a sandboxed `srcdoc` iframe (`1280×720` logical viewport, scaled to fit):
```jsonc
"content": {
  "type": "interactive",
  "html": "<!doctype html><html>...</html>"
}
```
**Critical offline CSP rule**: Standalone HTML enforces `connect-src 'none'` and blocks external network scripts/styles. Every `<style>` and `<script>` inside `interactive` HTML **must be self-contained inline code or inline SVG/Canvas** — never `<script src="https://...">` or `fetch(...)`.

---

## 5. Playback `actions[]` Contract

Actions execute sequentially:
- `spotlight`: `{"id": "a1", "type": "spotlight", "elementId": "el_id", "dimOpacity": 0.45}` — dims everything else; fires immediately before the `speech` beat discussing `el_id`.
- `laser`: `{"id": "a2", "type": "laser", "elementId": "el_id", "color": "#ef4444"}` — transient emphasis.
- `speech`: `{"id": "a3", "type": "speech", "text": "..."}` — displays caption and paces reading time. Prefix assistant/classmate interjections with speaker name, e.g., `"【思考助教】为什么步长太大反而震荡？"`.
- `discussion`: `{"id": "a4", "type": "discussion", "topic": "思考：如果目标函数非凸，这个界还成立吗？"}` — shows discussion prompt card at an arc boundary.
