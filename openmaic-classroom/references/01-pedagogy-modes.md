# OpenMAIC Pedagogy Modes & Explanation Rules

Use this manual when planning a course from textbooks, lecture PDFs, papers, or technical notes. Default to **`lecture-style` (大师讲授)** unless the user explicitly asks for another pedagogy mode.

---

## 1. Universal Teaching & Rigor Invariants

Apply these across every mode:

1. **Substance first, zero fluff.** Open with a real question, tension, or phenomenon — never a dry table of contents or cheerleading ("太棒了", "让我们开始吧", "大家想一想" with nothing behind it).
2. **Propositions, not labels.** Every bullet or key point must be a complete claim or mechanism statement (e.g., `利率上升先压估值再压盈利`), never an empty noun label (`利率的影响`).
3. **Preserve assumptions, frames, units, and scope.** When simplifying textbook derivations for slides or speech, never drop preconditions (e.g., steady state, ideal gas, convex objective, reference frame), units, or comparison baselines. Distinguish an individual process from a net/combined effect.
4. **Never fabricate textbook facts.** If source material is ambiguous or missing a step, mark the gap explicitly instead of inventing numbers, citations, or experimental results.
5. **Point before speaking (`spotlight` / `laser` → `speech`).** Every visual focus action must precede the speech beat that explains that exact element. Never spotlight unrelated elements in advance.
6. **Consistent schematic semantics.** Every diagram box or arrow must have an explicit label; arrow tail, head, and direction must match the claimed causality.

---

## 2. Mode Router

| Mode | When to Use | Core Structure |
| :--- | :--- | :--- |
| **`lecture-style`** *(Default)* | Textbooks, papers, systematic mastery, 「讲透」「系统讲解」「大师课」 | Opening tension + route → 3–5 slide **Arcs** (claim → mechanism → recurring case → boundary) → 1 application `quiz` per 4–5 slides → at most 1–2 `interactive` visualizers → closing argument |
| **`feynman`** | Hard conceptual bottlenecks, 「费曼法」「讲给自己听」 | Prompt learner's own intuition first → expose 1–2 smallest causal gaps → strip jargon → stress-test analogies & their breakdown boundaries → transfer to a novel scenario |
| **`poe`** | Counter-intuitive physics/math/CS mechanisms, 「预测-观察-解释」 | **Predict** (commit to intuition + reason, zero answer spoilers) → **Observe** (interactive simulation or worked trace) → **Explain** (reconcile contradiction with mechanism) |
| **`spiral`** | Multi-chapter series or progressive mastery, 「螺旋式」 | Revisit a small concept spine across passes; every revisit must strictly upgrade **complexity, abstraction, coupling, or transfer distance** (revisit ≠ review) |
| **`workshop`** | Coding, toolchains, hands-on workflows, 「实操」「边做边学」 | Short setup slide → immediate hands-on `interactive` or `quiz` every ~2 pages → integrating mini-project at the end |

---

## 3. Default Mode Deep Spec: `lecture-style` (大师讲授)

### 3.1 Narrative Shape (The Arc)
- **Scene 1 (`slide`) — The Opening Hook**: State the central question this lesson answers, why it matters, and the route the argument will take. Do not put a generic definitions list or chapter TOC here.
- **Body (`slide` arcs of 3–5 pages)**: Each arc carries one coherent idea from **claim → underlying mechanism → concrete worked case → boundary / failure mode**. Arcs build on each other without restarting from zero.
- **Recurring Case Rule**: Pick 1–2 concrete anchor cases (a real system, historical episode, numerical dataset, or code snippet) per arc and return to them as mechanisms deepen. Cycling through a brand-new unexplained example on every page weakens retention.
- **Rare, Deliberate Checkpoints (`quiz`)**: Place one `quiz` roughly every 4–5 slides at an arc boundary. Test **transfer and mechanism application**, not verbatim recall.
- **Rare Interactive Visualizers (`interactive`)**: Use at most 1–2 `interactive` scenes in a lecture, strictly for the mechanism where static prose genuinely fails (e.g., varying parameters to watch phase shifts or convergence).
- **Closing (`slide`)**: Close on **what the argument established, what assumptions remain open, and where to go next** — never a shallow bullet recap of slide titles.

### 3.2 Slide Density & Speech Rhythm
- **Slide Density**: 3–5 dense, structured propositions or visual blocks per content slide; a slide that communicates only one trivial sentence is wasted space.
- **Narration Carries the Lecture**: Write continuous, authoritative teacher `speech` beats — **4–6 full sentences per beat**, multiple beats per slide — so a learner could follow the logic purely by reading/listening to the captions.
- **Forward Motion**: Each `speech` beat picks up the previous beat's conclusion: state claim → unpack causal step → walk the concrete case through that step until the result feels inevitable.
- **Classroom Cast (Roster)**:
  - **1 Teacher** (authoritative, calm, clear lecturer voice).
  - **1 Assistant or Classmate** (asks at most **1 sharp question per arc** at a natural boundary — the exact confusion a smart reader hits — which the teacher then resolves at length).
  - Emit a `discussion` action only at genuine arc transitions so the offline player pauses with a thought-provoking prompt.

---

## 4. Companion Markdown Handout Mapping

The compiled `.md` handout mirrors the exact same pedagogical pacing:
1. Course metadata, learning objective, and cast roster.
2. Each scene rendered with its structured propositions, formulas (`$...$` / `$$...$$`), tables, code, and chart summaries.
3. Interleaved **课堂讲授与引导脚本** showing `[聚光灯]` / `[激光笔]` focus cues alongside the teacher's full continuous lecture script and assistant/classmate Q&A.
4. Interactive simulation instructions and folded `<details>` quiz solutions.
