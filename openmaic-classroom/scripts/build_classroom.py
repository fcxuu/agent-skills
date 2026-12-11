#!/usr/bin/env python3
"""OpenMAIC Classroom compiler, validator, and Markdown handout exporter.

Pure Python 3 standard library implementation. Compiles an authored
`classroom.json` into:
  1. A self-contained offline interactive OpenMAIC HTML classroom using the
     precompiled standalone-player assets in `assets/standalone-player/`.
  2. A companion Markdown lecture handout preserving OpenMAIC's narrative arcs,
     equations, tables, code blocks, spotlight cues, and folded quiz answers.
"""
from __future__ import annotations

import argparse
import base64
import copy
import html
import json
import mimetypes
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SKILL_DIR = Path(__file__).resolve().parents[1]
ASSETS_DIR = SKILL_DIR / "assets" / "standalone-player"

CANVAS_WIDTH = 1000.0
CANVAS_HEIGHT = 562.5
SAFE_MARGIN = 50.0

STANDALONE_MANIFEST_ELEMENT_ID = "openmaic-classroom"
STANDALONE_CONFIG_ELEMENT_ID = "openmaic-player-config"
STANDALONE_ROOT_ELEMENT_ID = "openmaic-player"
STANDALONE_FALLBACK_CLASS = "openmaic-fallback"

STANDALONE_HTML_CSP = "; ".join([
    "default-src 'none'",
    "script-src 'unsafe-inline' 'unsafe-eval' data: blob:",
    "style-src 'unsafe-inline' data:",
    "img-src data: blob:",
    "media-src data: blob:",
    "font-src data:",
    "frame-src data: blob:",
    "worker-src data: blob:",
    "connect-src 'none'",
    "object-src 'none'",
    "base-uri 'none'",
    "form-action 'none'",
])

FALLBACK_STYLE = (
    f"#{STANDALONE_ROOT_ELEMENT_ID}:empty{{display:none}}"
    ".openmaic-message{box-sizing:border-box;max-width:32rem;margin:2rem auto;padding:1rem 1.25rem;"
    "font:16px/1.5 system-ui,-apple-system,sans-serif;color:#334155;text-align:center}"
    f".{STANDALONE_FALLBACK_CLASS}{{opacity:0;animation:openmaic-fallback-in 0s 2s forwards}}"
    f".{STANDALONE_FALLBACK_CLASS}[data-failed]{{opacity:1;animation:none}}"
    "@keyframes openmaic-fallback-in{to{opacity:1}}"
)

PLAYER_STRINGS: dict[str, dict[str, str]] = {
    "zh-CN": {
        "previous": "上一页",
        "next": "下一页",
        "scenes": "场景",
        "fullscreen": "全屏",
        "exitFullscreen": "退出全屏",
        "emptyClassroom": "该课堂没有任何场景。",
        "unsupportedScene": "离线导出暂不支持此场景。",
        "interactiveTitle": "互动场景",
        "interactiveMoreBelow": "下方还有内容",
        "videoUnavailable": "离线导出不包含视频",
        "quizSubmit": "提交",
        "quizRetry": "重新作答",
        "quizScore": "得分",
        "quizCorrect": "正确",
        "quizIncorrect": "错误",
        "quizCorrectAnswer": "正确答案",
        "quizExplanation": "解析",
        "quizReferenceAnswer": "参考答案",
        "quizNoReferenceAnswer": "此题暂无参考答案。",
        "quizAnswerPlaceholder": "输入你的答案...",
        "quizMultipleHint": "可多选",
        "pblScenario": "情境",
        "pblGoal": "目标",
        "pblYourRole": "你的角色",
        "pblCharacters": "角色",
        "pblLearningObjective": "学习目标",
        "pblMilestones": "里程碑",
        "pblOnlineOnly": "与 AI 智能体协作完成项目仅在在线课堂中可用。",
        "pblContinueOnline": "在线继续此项目",
        "play": "播放",
        "pause": "暂停",
        "playbackStart": "播放课堂",
        "playbackContinue": "继续",
        "captions": "字幕",
        "discussionTitle": "讨论",
        "discussionContinueOnline": "在在线课堂中参与讨论",
        "discussionDismiss": "关闭",
        "linkedFilesUnavailable": "部分图片、旁白或视频无法加载。",
        "scriptRequired": "此课堂需要 JavaScript。请在已启用 JavaScript 的网页浏览器（如 Safari 或 Chrome）中打开此文件。",
        "startFailed": "此课堂无法启动。请尝试用其他网页浏览器（如 Safari 或 Chrome）打开此文件。",
    },
    "en-US": {
        "previous": "Previous",
        "next": "Next",
        "scenes": "Scenes",
        "fullscreen": "Fullscreen",
        "exitFullscreen": "Exit fullscreen",
        "emptyClassroom": "This classroom has no scenes.",
        "unsupportedScene": "This scene isn't available in the offline export.",
        "interactiveTitle": "Interactive scene",
        "interactiveMoreBelow": "More below",
        "videoUnavailable": "Video isn't included in the offline export",
        "quizSubmit": "Submit",
        "quizRetry": "Try again",
        "quizScore": "Score",
        "quizCorrect": "Correct",
        "quizIncorrect": "Incorrect",
        "quizCorrectAnswer": "Correct answer",
        "quizExplanation": "Explanation",
        "quizReferenceAnswer": "Reference answer",
        "quizNoReferenceAnswer": "No reference answer is available for this question.",
        "quizAnswerPlaceholder": "Type your answer...",
        "quizMultipleHint": "Select all that apply",
        "pblScenario": "Scenario",
        "pblGoal": "Goal",
        "pblYourRole": "Your role",
        "pblCharacters": "Characters",
        "pblLearningObjective": "Learning objective",
        "pblMilestones": "Milestones",
        "pblOnlineOnly": "Working through the project with AI agents is only available in the online classroom.",
        "pblContinueOnline": "Continue this project online",
        "play": "Play",
        "pause": "Pause",
        "playbackStart": "Play classroom",
        "playbackContinue": "Continue",
        "captions": "Captions",
        "discussionTitle": "Discussion",
        "discussionContinueOnline": "Discuss this in the online classroom",
        "discussionDismiss": "Close",
        "linkedFilesUnavailable": "Some images, narration or video couldn't be loaded.",
        "scriptRequired": "This classroom needs JavaScript. Open this file in a web browser with JavaScript enabled, such as Safari or Chrome.",
        "startFailed": "This classroom couldn't start. Try opening this file in another web browser, such as Safari or Chrome.",
    },
}

DEFAULT_THEME = {
    "backgroundColor": "#f8fafc",
    "themeColors": ["#1e3a8a", "#2563eb", "#0f766e", "#d97706", "#64748b"],
    "fontColor": "#0f172a",
    "fontName": "PingFang SC, Microsoft YaHei, sans-serif",
}

VALID_SCENE_TYPES = {"slide", "quiz", "interactive", "pbl"}
VALID_CHART_TYPES = {"bar", "column", "line", "pie", "ring", "area", "radar", "scatter"}
VALID_QUESTION_TYPES = {"single", "multiple", "short_answer"}
BAD_CONTROL_RE = re.compile(r"[\x07\x08\x0b\x0c\r]")
BAD_LATEX_TAB_RE = re.compile(r"[\x07\x08\t\x0b\x0c\r]")


def _check_control_chars(text: Any, where: str, errors: list[str], check_tab: bool = False) -> None:
    """Catch accidental single-backslash JSON escapes like \\forall (\\f) or \\text (\\t)."""
    if not isinstance(text, str):
        return
    pattern = BAD_LATEX_TAB_RE if check_tab else BAD_CONTROL_RE
    m = pattern.search(text)
    if m:
        code = ord(m.group(0))
        errors.append(
            f"{where} contains control char 0x{code:02x} (likely an unescaped single-backslash "
            f"LaTeX command in JSON such as \\forall, \\beta, \\rho, or \\text)."
        )


def _upgrade_quiz_inline_math(text: str) -> str:
    """Convert single-dollar $...$ to \\(...\\) so OpenMAIC's QuizScene always renders KaTeX."""
    if not text or "$" not in text:
        return text
    out: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        if text[i] == "\\" and i + 1 < n:
            out.append(text[i : i + 2])
            i += 2
            continue
        if text[i] == "$":
            if i + 1 < n and text[i + 1] == "$":
                end = text.find("$$", i + 2)
                if end != -1:
                    out.append(text[i : end + 2])
                    i = end + 2
                    continue
            else:
                # Find closing single $
                j = i + 1
                found = -1
                while j < n:
                    if text[j] == "\\" and j + 1 < n:
                        j += 2
                        continue
                    if text[j] == "$":
                        found = j
                        break
                    j += 1
                if found != -1:
                    inner = text[i + 1 : found].strip()
                    if inner:
                        out.append(f"\\({inner}\\)")
                    else:
                        out.append(text[i : found + 1])
                    i = found + 1
                    continue
        out.append(text[i])
        i += 1
    return "".join(out)


def serialize_json_for_html_script(value: Any) -> str:
    """Escape characters that could prematurely close or corrupt a <script> JSON block."""
    raw = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    return (
        raw.replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def assert_raw_text(payload: str, element: str, label: str) -> str:
    """Verify inline script/style payloads cannot break out of their HTML element."""
    if re.search(rf"</{element}", payload, re.IGNORECASE) or (
        element == "script" and "<!--" in payload
    ):
        raise ValueError(
            f"Standalone HTML: {label} contains a sequence that would end its <{element}>"
        )
    return payload


def resolve_image_to_data_uri(src: str, base_dir: Path | None) -> tuple[str, str | None]:
    """Convert a local image path to a data URI; pass existing data URIs through."""
    if not src or src.startswith("data:"):
        return src, None
    if src.startswith(("http://", "https://")):
        return src, f"external image URL {src!r} will be blocked by offline CSP (connect-src/img-src)"
    candidate = Path(src)
    if not candidate.is_absolute() and base_dir is not None:
        candidate = (base_dir / candidate).resolve()
    if not candidate.is_file():
        return src, f"local image file not found: {src!r}"
    mime, _ = mimetypes.guess_type(str(candidate))
    if not mime or not mime.startswith("image/"):
        mime = "image/png"
    b64 = base64.b64encode(candidate.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}", None


def validate_classroom(data: Any, base_dir: Path | None = None) -> dict[str, Any]:
    """Validate authored classroom JSON and return errors and warnings."""
    errors: list[str] = []
    warnings: list[str] = []

    if not isinstance(data, dict):
        return {"valid": False, "errors": ["Root JSON must be an object."], "warnings": []}

    stage = data.get("stage")
    if not isinstance(stage, dict) or not str(stage.get("name", "")).strip():
        errors.append("stage.name is required and must be a non-empty string.")

    scenes = data.get("scenes")
    if not isinstance(scenes, list) or len(scenes) == 0:
        errors.append("scenes must be a non-empty array.")
        scenes = []

    for idx, scene in enumerate(scenes):
        prefix = f"scenes[{idx}]"
        if not isinstance(scene, dict):
            errors.append(f"{prefix} must be an object.")
            continue

        stype = scene.get("type")
        if stype not in VALID_SCENE_TYPES:
            errors.append(f"{prefix}.type must be one of {sorted(VALID_SCENE_TYPES)}, got {stype!r}.")
            continue

        content = scene.get("content")
        if not isinstance(content, dict):
            errors.append(f"{prefix}.content must be an object.")
            continue
        if content.get("type") != stype:
            errors.append(
                f"{prefix}.content.type ({content.get('type')!r}) must match scene.type ({stype!r})."
            )

        element_ids: set[str] = set()
        if stype == "slide":
            canvas = content.get("canvas")
            if not isinstance(canvas, dict):
                errors.append(f"{prefix}.content.canvas must be an object.")
            else:
                bg = canvas.get("background")
                if isinstance(bg, dict) and bg.get("type") == "image":
                    bg_img = bg.get("image")
                    if isinstance(bg_img, dict) and bg_img.get("src"):
                        _, warn = resolve_image_to_data_uri(str(bg_img["src"]), base_dir)
                        if warn:
                            warnings.append(f"{prefix} background: {warn}")

                elements = canvas.get("elements")
                if not isinstance(elements, list) or len(elements) == 0:
                    warnings.append(f"{prefix}.content.canvas.elements is empty.")
                    elements = []

                for eidx, el in enumerate(elements):
                    ep = f"{prefix}.elements[{eidx}]"
                    if not isinstance(el, dict):
                        errors.append(f"{ep} must be an object.")
                        continue
                    eid = el.get("id")
                    if not isinstance(eid, str) or not eid.strip():
                        errors.append(f"{ep}.id is required.")
                    elif eid in element_ids:
                        errors.append(f"{ep}.id {eid!r} duplicates another element ID on this slide.")
                    else:
                        element_ids.add(eid)

                    etype = el.get("type")
                    if not etype:
                        errors.append(f"{ep}.type is required.")

                    left = el.get("left")
                    top = el.get("top")
                    if not isinstance(left, (int, float)) or not isinstance(top, (int, float)):
                        errors.append(f"{ep} requires numeric left and top.")
                    elif etype != "line":
                        w = el.get("width")
                        h = el.get("height")
                        if not isinstance(w, (int, float)) or not isinstance(h, (int, float)):
                            errors.append(f"{ep} requires numeric width and height.")
                        else:
                            if left < 0 or top < 0 or left + w > CANVAS_WIDTH or top + h > CANVAS_HEIGHT:
                                errors.append(
                                    f"{ep} ({eid}) exceeds 1000x562.5 canvas: "
                                    f"left={left}, top={top}, right={left + w}, bottom={top + h}."
                                )
                            elif (
                                left < SAFE_MARGIN
                                or top < SAFE_MARGIN
                                or left + w > CANVAS_WIDTH - SAFE_MARGIN
                                or top + h > CANVAS_HEIGHT - SAFE_MARGIN
                            ):
                                warnings.append(
                                    f"{ep} ({eid}) intrudes into the 50px safe margin."
                                )

                    if etype == "chart":
                        ctype = el.get("chartType")
                        if ctype not in VALID_CHART_TYPES:
                            errors.append(f"{ep}.chartType {ctype!r} is invalid.")
                        cdata = el.get("data")
                        if not isinstance(cdata, dict) or not isinstance(cdata.get("series"), list):
                            errors.append(f"{ep}.data.series must be a 2D array.")
                    elif etype == "table":
                        tdata = el.get("data")
                        if not isinstance(tdata, list) or len(tdata) == 0:
                            errors.append(f"{ep}.data must be a non-empty 2D cell array.")
                        else:
                            for r_i, row in enumerate(tdata):
                                if isinstance(row, list):
                                    for c_i, cell in enumerate(row):
                                        if isinstance(cell, dict):
                                            _check_control_chars(
                                                cell.get("text"), f"{ep}.data[{r_i}][{c_i}].text", errors
                                            )
                    elif etype == "text":
                        _check_control_chars(el.get("content"), f"{ep}.content", errors)
                    elif etype == "shape":
                        stext = el.get("text")
                        if isinstance(stext, dict):
                            _check_control_chars(stext.get("content"), f"{ep}.text.content", errors)
                    elif etype == "code":
                        lines = el.get("lines")
                        if not isinstance(lines, list):
                            errors.append(f"{ep}.lines must be an array.")
                    elif etype == "latex":
                        if not el.get("latex") and not el.get("html") and not el.get("path"):
                            errors.append(f"{ep} (latex) requires 'latex' or 'html'.")
                        ltx = el.get("latex")
                        if isinstance(ltx, str):
                            _check_control_chars(ltx, f"{ep}.latex", errors, check_tab=True)
                            if re.search(r"&(?:lt|gt|amp);", ltx):
                                errors.append(
                                    f"{ep}.latex must use raw '<' / '>' rather than HTML entities (&lt;/&gt;)."
                                )
                    elif etype == "image":
                        src = el.get("src")
                        if not src:
                            errors.append(f"{ep} (image) requires 'src'.")
                        else:
                            _, warn = resolve_image_to_data_uri(str(src), base_dir)
                            if warn:
                                warnings.append(f"{ep} ({eid}): {warn}")

        elif stype == "quiz":
            qs = content.get("questions")
            if not isinstance(qs, list) or len(qs) == 0:
                errors.append(f"{prefix}.content.questions must be a non-empty array.")
            else:
                for qidx, q in enumerate(qs):
                    qp = f"{prefix}.questions[{qidx}]"
                    if not isinstance(q, dict):
                        errors.append(f"{qp} must be an object.")
                        continue
                    qtype = q.get("type")
                    if qtype not in VALID_QUESTION_TYPES:
                        errors.append(f"{qp}.type {qtype!r} is invalid.")
                    qtext = str(q.get("question", ""))
                    if not qtext.strip():
                        errors.append(f"{qp}.question is required.")
                    _check_control_chars(qtext, f"{qp}.question", errors, check_tab=True)
                    if "**" in qtext:
                        warnings.append(f"{qp}.question contains literal '**' (QuizScene does not parse Markdown).")
                    _check_control_chars(q.get("analysis"), f"{qp}.analysis", errors, check_tab=True)
                    if isinstance(q.get("analysis"), str) and "**" in q["analysis"]:
                        warnings.append(f"{qp}.analysis contains literal '**' (QuizScene does not parse Markdown).")
                    if qtype in {"single", "multiple"}:
                        opts = q.get("options")
                        if not isinstance(opts, list) or len(opts) < 2:
                            errors.append(f"{qp}.options must have at least 2 options.")
                        elif isinstance(opts, list):
                            for oidx, opt in enumerate(opts):
                                if isinstance(opt, dict):
                                    lbl = opt.get("label", "")
                                    _check_control_chars(lbl, f"{qp}.options[{oidx}].label", errors, check_tab=True)
                                    if isinstance(lbl, str) and "**" in lbl:
                                        warnings.append(f"{qp}.options[{oidx}].label contains literal '**'.")

        elif stype == "interactive":
            ihtml = content.get("html")
            if not isinstance(ihtml, str) or not ihtml.strip():
                errors.append(f"{prefix}.content.html must be a non-empty HTML string.")
            else:
                if re.search(r"<script[^>]+src=['\"]https?://", ihtml, re.IGNORECASE) or re.search(
                    r"<link[^>]+href=['\"]https?://", ihtml, re.IGNORECASE
                ):
                    warnings.append(
                        f"{prefix}.content.html references external http(s) script/stylesheet, "
                        "which offline CSP will block."
                    )

        actions = scene.get("actions")
        if actions is None:
            warnings.append(f"{prefix}.actions is missing (playback will skip straight to timer).")
        elif not isinstance(actions, list):
            errors.append(f"{prefix}.actions must be an array.")
        else:
            for aidx, act in enumerate(actions):
                ap = f"{prefix}.actions[{aidx}]"
                if not isinstance(act, dict):
                    errors.append(f"{ap} must be an object.")
                    continue
                atype = act.get("type")
                if not atype:
                    errors.append(f"{ap}.type is required.")
                if atype in {"spotlight", "laser"}:
                    target_id = act.get("elementId")
                    if stype == "slide" and target_id not in element_ids:
                        errors.append(
                            f"{ap} ({atype}) references unknown elementId {target_id!r}."
                        )
                if atype == "speech":
                    _check_control_chars(act.get("text"), f"{ap}.text", errors)
                elif atype == "discussion":
                    _check_control_chars(act.get("topic"), f"{ap}.topic", errors)

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "scene_count": len(scenes),
    }


def _convert_latex_element(el: dict[str, Any], default_font: str) -> dict[str, Any]:
    """Convert a `type: latex` element without pre-rendered `html` into a KaTeX inline-math text box."""
    raw_src = str(el.get("latex", "")).strip()
    lines = [ln.strip() for ln in raw_src.splitlines() if ln.strip()] or [raw_src]
    align = el.get("align", "center")
    if align not in {"left", "center", "right"}:
        align = "center"
    color = str(el.get("color") or "#0f172a")
    width = float(el.get("width") or 400)
    height = float(el.get("height") or 100)

    vis_lens = [len(re.sub(r"\\[A-Za-z]+", "XX", ln)) for ln in lines]
    longest = max(vis_lens) if vis_lens else 20
    w_fit = (width - 28.0) / max(longest * 0.62, 1.0)
    h_fit = (height - 20.0) / max(len(lines) * 2.15, 1.0)
    font_px = int(max(13, min(20, w_fit, h_fit)))
    use_display = height >= 64 * len(lines) and longest <= 52

    paragraphs: list[str] = []
    for i, ln in enumerate(lines):
        formula = ln
        if use_display and not formula.startswith("\\displaystyle"):
            formula = f"\\displaystyle {formula}"
        escaped_attr = html.escape(formula, quote=True)
        escaped_body = html.escape(ln, quote=False)
        margin_top = "0" if i == 0 else "6px"
        paragraphs.append(
            f'<p style="text-align:{align};font-size:{font_px}px;line-height:1.45;'
            f'color:{html.escape(color, quote=True)};margin:{margin_top} 0 0 0;">'
            f'<span data-inline-math="{escaped_attr}">{escaped_body}</span></p>'
        )

    out: dict[str, Any] = {
        "id": el["id"],
        "type": "text",
        "left": el["left"],
        "top": el["top"],
        "width": el["width"],
        "height": el["height"],
        "rotate": el.get("rotate", 0),
        "defaultFontName": default_font,
        "defaultColor": color,
        "vAlign": "middle",
        "content": "".join(paragraphs),
    }
    if el.get("fill"):
        out["fill"] = el["fill"]
    if el.get("outline"):
        out["outline"] = el["outline"]
    return out


def normalize_classroom(
    raw: dict[str, Any], base_dir: Path | None = None, lang: str = "zh-CN"
) -> tuple[dict[str, Any], bool, bool]:
    """Normalize authored classroom JSON into OpenMAIC's ClassroomManifest shape."""
    data = copy.deepcopy(raw)
    now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
    raw_stage = data.get("stage", {})
    stage_lang = raw_stage.get("language") or lang

    manifest_stage: dict[str, Any] = {
        "name": raw_stage.get("name", "OpenMAIC Classroom"),
        "description": raw_stage.get("description", ""),
        "language": stage_lang,
        "style": raw_stage.get("style", "lecture-style"),
        "createdAt": raw_stage.get("createdAt", now_ms),
        "updatedAt": raw_stage.get("updatedAt", now_ms),
    }

    agents: list[dict[str, Any]] = []
    for i, ag in enumerate(data.get("agents", [])):
        agents.append({
            "name": ag.get("name", f"Agent {i + 1}"),
            "role": ag.get("role", "assistant"),
            "persona": ag.get("persona", ""),
            "avatar": ag.get("avatar", "🎓"),
            "color": ag.get("color", "#2563eb"),
            "priority": ag.get("priority", i + 1),
        })

    has_math = False
    has_charts = False
    norm_scenes: list[dict[str, Any]] = []

    for idx, scene in enumerate(data.get("scenes", [])):
        stype = scene["type"]
        content = copy.deepcopy(scene["content"])

        if stype == "slide":
            canvas = content.setdefault("canvas", {})
            canvas.setdefault("id", f"slide_{idx + 1}")
            canvas.setdefault("viewportSize", 1000)
            canvas.setdefault("viewportRatio", 0.5625)
            theme = canvas.setdefault("theme", copy.deepcopy(DEFAULT_THEME))
            default_font = theme.get("fontName", DEFAULT_THEME["fontName"])
            canvas.setdefault("background", {"type": "solid", "color": theme.get("backgroundColor", "#f8fafc")})

            bg = canvas.get("background")
            if isinstance(bg, dict) and bg.get("type") == "image":
                bg_img = bg.get("image")
                if isinstance(bg_img, dict) and bg_img.get("src"):
                    resolved_bg, _ = resolve_image_to_data_uri(str(bg_img["src"]), base_dir)
                    bg_img["src"] = resolved_bg

            norm_elements: list[dict[str, Any]] = []
            for el in canvas.get("elements", []):
                etype = el.get("type")
                if etype != "line":
                    el.setdefault("rotate", 0)
                if etype == "latex":
                    has_math = True
                    if not el.get("html") and not (el.get("path") and el.get("viewBox")):
                        el = _convert_latex_element(el, default_font)
                elif etype == "text":
                    el.setdefault("defaultFontName", default_font)
                    el.setdefault("defaultColor", theme.get("fontColor", "#0f172a"))
                    if "data-inline-math" in str(el.get("content", "")):
                        has_math = True
                elif etype == "shape":
                    el.setdefault("fixedRatio", False)
                    el.setdefault("fill", "#ffffff")
                    if isinstance(el.get("text"), dict):
                        el["text"].setdefault("defaultFontName", default_font)
                        el["text"].setdefault("defaultColor", theme.get("fontColor", "#0f172a"))
                        el["text"].setdefault("align", "middle")
                        if "data-inline-math" in str(el["text"].get("content", "")):
                            has_math = True
                elif etype == "table":
                    el.setdefault("outline", {"style": "solid", "width": 1, "color": "#cbd5e1"})
                    el.setdefault("cellMinHeight", 38)
                    for r_idx, row in enumerate(el.get("data", [])):
                        for c_idx, cell in enumerate(row):
                            cell.setdefault("id", f"cell_{r_idx}_{c_idx}")
                            cell.setdefault("colspan", 1)
                            cell.setdefault("rowspan", 1)
                            cell_text = str(cell.get("text", ""))
                            if "data-inline-math" in cell_text:
                                has_math = True
                            # StaticTable renders `.slide-renderer-cell-text` as flex-column;
                            # wrap bare inline HTML in a single <p> so inline math stays horizontal.
                            stripped = cell_text.lstrip()
                            if stripped and not stripped.startswith(("<p", "<div")):
                                cell_text = f'<p style="margin:0;line-height:1.45;">{cell_text}</p>'
                            cell["text"] = cell_text
                            cell.setdefault("padding", "6px 10px")
                elif etype == "code":
                    el.setdefault("showLineNumbers", True)
                    el.setdefault("fontSize", 14)
                    norm_lines = []
                    for l_idx, line in enumerate(el.get("lines", [])):
                        if isinstance(line, str):
                            norm_lines.append({"id": f"L{l_idx + 1}", "content": line})
                        else:
                            line.setdefault("id", f"L{l_idx + 1}")
                            line.setdefault("content", "")
                            norm_lines.append(line)
                    el["lines"] = norm_lines
                elif etype == "chart":
                    has_charts = True
                    el.setdefault("themeColors", theme.get("themeColors", DEFAULT_THEME["themeColors"]))
                elif etype == "image":
                    el.setdefault("fixedRatio", True)
                    resolved_img, _ = resolve_image_to_data_uri(str(el.get("src", "")), base_dir)
                    el["src"] = resolved_img
                elif etype == "line":
                    el.setdefault("style", "solid")
                    el.setdefault("color", "#334155")
                    el.setdefault("points", ["", ""])
                    el.setdefault("width", 2)

                norm_elements.append(el)
            canvas["elements"] = norm_elements
            content.setdefault("schemaVersion", 1)

        elif stype == "quiz":
            for q_idx, q in enumerate(content.get("questions", [])):
                q.setdefault("id", f"q_{idx + 1}_{q_idx + 1}")
                q.setdefault("points", 1)
                if isinstance(q.get("question"), str):
                    q["question"] = _upgrade_quiz_inline_math(q["question"])
                if isinstance(q.get("analysis"), str):
                    q["analysis"] = _upgrade_quiz_inline_math(q["analysis"])
                for opt in q.get("options", []):
                    if isinstance(opt.get("label"), str):
                        opt["label"] = _upgrade_quiz_inline_math(opt["label"])
                for field_val in (
                    str(q.get("question", "")),
                    str(q.get("analysis", "")),
                    *(str(opt.get("label", "")) for opt in q.get("options", [])),
                ):
                    if "$" in field_val or "\\(" in field_val or "\\[" in field_val:
                        has_math = True

        norm_actions = []
        for a_idx, act in enumerate(scene.get("actions") or []):
            a_copy = copy.deepcopy(act)
            a_copy.setdefault("id", f"act_{idx + 1}_{a_idx + 1}")
            norm_actions.append(a_copy)

        norm_scenes.append({
            "type": stype,
            "title": scene.get("title", f"Scene {idx + 1}"),
            "order": idx + 1,
            "content": content,
            "actions": norm_actions,
        })

    manifest = {
        "formatVersion": 1,
        "exportedAt": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "appVersion": "openmaic-classroom-skill/1.0.0",
        "stage": manifest_stage,
        "agents": agents,
        "scenes": norm_scenes,
        "mediaIndex": {},
    }
    return manifest, has_math, has_charts


def assemble_standalone_html(
    manifest: dict[str, Any],
    *,
    lang: str = "zh-CN",
    has_math: bool = False,
    has_charts: bool = False,
) -> str:
    """Assemble a self-contained single-file OpenMAIC standalone HTML document."""
    player_js = (ASSETS_DIR / "player.min.js").read_text(encoding="utf-8")
    player_css = (ASSETS_DIR / "player.min.css").read_text(encoding="utf-8")

    extra_styles: list[str] = []
    if has_math:
        extra_styles.append((ASSETS_DIR / "katex-fonts.min.css").read_text(encoding="utf-8"))

    extra_scripts: list[str] = []
    if has_charts:
        extra_scripts.append((ASSETS_DIR / "player-charts.min.js").read_text(encoding="utf-8"))

    strings = PLAYER_STRINGS.get(lang, PLAYER_STRINGS["zh-CN"])
    config = {"strings": strings}
    title = manifest.get("stage", {}).get("name") or "Classroom"

    style_tags = "\n".join(
        f"<style>{assert_raw_text(css, 'style', f'style sheet {i + 1}')}</style>"
        for i, css in enumerate([player_css, *extra_styles])
    )
    fallback_text = html.escape(strings["scriptRequired"], quote=False)
    fallback_failed = html.escape(strings["startFailed"], quote=True)
    fallback_root = (
        f'<p class="openmaic-message {STANDALONE_FALLBACK_CLASS}" '
        f'data-testid="script-fallback" data-failed-text="{fallback_failed}">{fallback_text}</p>'
    )
    extra_script_tags = "\n".join(
        f"<script>{assert_raw_text(js, 'script', f'script {i + 1}')}</script>"
        for i, js in enumerate(extra_scripts)
    )

    parts = [
        "<!doctype html>",
        f'<html lang="{html.escape(lang, quote=True)}">',
        "<head>",
        '<meta charset="utf-8">',
        f'<meta http-equiv="Content-Security-Policy" content="{STANDALONE_HTML_CSP}">',
        '<meta name="referrer" content="no-referrer">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        '<meta name="generator" content="OpenMAIC">',
        f"<title>{html.escape(title, quote=False)}</title>",
        style_tags,
        f"<style>{FALLBACK_STYLE}</style>",
        f"<noscript><style>.{STANDALONE_FALLBACK_CLASS}{{display:none}}</style></noscript>",
        "</head>",
        "<body>",
        f'<div id="{STANDALONE_ROOT_ELEMENT_ID}"></div>',
        f'<script type="application/json" id="{STANDALONE_MANIFEST_ELEMENT_ID}">{serialize_json_for_html_script(manifest)}</script>',
        f'<script type="application/json" id="{STANDALONE_CONFIG_ELEMENT_ID}">{serialize_json_for_html_script(config)}</script>',
        fallback_root,
        f'<noscript><p class="openmaic-message">{fallback_text}</p></noscript>',
    ]
    if extra_script_tags:
        parts.append(extra_script_tags)
    parts.extend([
        f"<script>{assert_raw_text(player_js, 'script', 'player script')}</script>",
        "</body>",
        "</html>",
    ])
    return "\n".join(parts) + "\n"


def _html_to_markdown_text(raw_html: str) -> str:
    """Convert slide element HTML into clean Markdown while restoring KaTeX inline math."""
    if not raw_html:
        return ""

    def _replace_math(match: re.Match[str]) -> str:
        latex = html.unescape(match.group(1)).strip()
        if latex.startswith("\\displaystyle "):
            inner = latex[len("\\displaystyle "):].strip()
            return f"$$\n{inner}\n$$"
        return f"${latex}$"

    text = re.sub(
        r'<span\b[^>]*data-inline-math="([^"]*)"[^>]*>.*?</span>',
        _replace_math,
        raw_html,
        flags=re.DOTALL | re.IGNORECASE,
    )
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"</li>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"<li[^>]*>", "- ", text, flags=re.IGNORECASE)
    text = re.sub(r"</(p|div|h[1-6])>", "\n\n", text, flags=re.IGNORECASE)
    text = re.sub(r"<(strong|b)[^>]*>(.*?)</\1>", r"**\2**", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<(em|i)[^>]*>(.*?)</\1>", r"*\2*", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    lines = [line.rstrip() for line in text.splitlines()]
    collapsed = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()
    return collapsed


def render_handout_markdown(raw: dict[str, Any]) -> str:
    """Generate a structured companion Markdown lecture handout from classroom JSON."""
    stage = raw.get("stage", {})
    title = stage.get("name", "OpenMAIC 讲义")
    desc = stage.get("description", "")
    style = stage.get("style", "lecture-style")
    agents = raw.get("agents", [])
    scenes = raw.get("scenes", [])

    out: list[str] = [f"# {title}", ""]
    if desc:
        out.extend([f"> {desc}", ""])
    out.append(f"- **教学模式**：`{style}`")
    out.append(f"- **课时节数**：{len(scenes)} 节")
    if agents:
        cast = "、".join(f"{a.get('avatar', '')} {a.get('name', '')}（{a.get('role', '')}）".strip() for a in agents)
        out.append(f"- **课堂角色**：{cast}")
    out.extend(["", "---", ""])

    for idx, scene in enumerate(scenes, start=1):
        stype = scene.get("type", "slide")
        stitle = scene.get("title", f"第 {idx} 节")
        content = scene.get("content", {})
        out.append(f"## {idx}. {stitle} `[{stype}]`")
        out.append("")

        if stype == "slide":
            elements = content.get("canvas", {}).get("elements", [])
            for el in elements:
                etype = el.get("type")
                eid = el.get("id", "")
                if etype == "text":
                    md = _html_to_markdown_text(str(el.get("content", "")))
                    if md:
                        out.extend([md, ""])
                elif etype == "shape":
                    stext = el.get("text")
                    if isinstance(stext, dict):
                        md = _html_to_markdown_text(str(stext.get("content", "")))
                        if md:
                            quoted = "\n".join(f"> {ln}" if ln else ">" for ln in md.splitlines())
                            out.extend([quoted, ""])
                elif etype == "latex":
                    ltx_lines = [ln.strip() for ln in str(el.get("latex", "")).splitlines() if ln.strip()]
                    if ltx_lines:
                        for ln in ltx_lines:
                            out.extend(["$$", ln, "$$", ""])
                elif etype == "table":
                    rows = el.get("data", [])
                    if rows:
                        for r_i, row in enumerate(rows):
                            cells = [_html_to_markdown_text(str(c.get("text", ""))).replace("\n", " ") for c in row]
                            out.append("| " + " | ".join(cells) + " |")
                            if r_i == 0:
                                out.append("| " + " | ".join(["---"] * len(cells)) + " |")
                        out.append("")
                elif etype == "code":
                    lang_tag = el.get("language", "")
                    fname = el.get("fileName")
                    if fname:
                        out.append(f"**代码：`{fname}`**")
                    out.append(f"```{lang_tag}")
                    for line in el.get("lines", []):
                        out.append(line if isinstance(line, str) else str(line.get("content", "")))
                    out.extend(["```", ""])
                elif etype == "chart":
                    cdata = el.get("data", {})
                    labels = cdata.get("labels", [])
                    legends = cdata.get("legends", [])
                    series = cdata.get("series", [])
                    out.append(f"**图表（{el.get('chartType', 'chart')} · `{eid}`）**")
                    if labels and legends and series:
                        out.append("| 指标 | " + " | ".join(str(x) for x in labels) + " |")
                        out.append("| --- | " + " | ".join(["---"] * len(labels)) + " |")
                        for s_i, s_vals in enumerate(series):
                            lname = legends[s_i] if s_i < len(legends) else f"Series {s_i + 1}"
                            out.append(f"| {lname} | " + " | ".join(str(v) for v in s_vals) + " |")
                        out.append("")
                elif etype == "image":
                    out.append(f"![{eid}]({el.get('src', '')})")
                    out.append("")

        elif stype == "quiz":
            for q_i, q in enumerate(content.get("questions", []), start=1):
                out.append(f"### 随堂检验 {q_i}（{q.get('type', 'single')}）")
                out.append("")
                out.append(str(q.get("question", "")))
                out.append("")
                for opt in q.get("options", []):
                    out.append(f"- **{opt.get('value', '')}.** {opt.get('label', '')}")
                if q.get("options"):
                    out.append("")
                ans = ", ".join(q.get("answer") or []) or "开放作答"
                analysis = q.get("analysis") or "无额外解析。"
                out.extend([
                    "<details>",
                    "<summary>参考答案与解析</summary>",
                    "",
                    f"- **答案**：{ans}",
                    f"- **解析**：{analysis}",
                    "",
                    "</details>",
                    "",
                ])

        elif stype == "interactive":
            out.extend([
                "> **交互演示场景**：请在配套生成的离线 HTML 课堂中打开本节，直接调节参数观察动态变化。",
                "",
            ])

        actions = scene.get("actions") or []
        if actions:
            out.append("### 课堂讲授与引导脚本")
            out.append("")
            pending_cue: list[str] = []
            for act in actions:
                atype = act.get("type")
                if atype == "spotlight":
                    pending_cue.append(f"聚光灯：`{act.get('elementId', '')}`")
                elif atype == "laser":
                    pending_cue.append(f"激光笔：`{act.get('elementId', '')}`")
                elif atype == "speech":
                    cue_str = f"〔{'；'.join(pending_cue)}〕 " if pending_cue else ""
                    pending_cue.clear()
                    text = str(act.get("text", "")).strip()
                    if text:
                        out.append(f"- {cue_str}{text}")
                elif atype == "discussion":
                    pending_cue.clear()
                    topic = str(act.get("topic", "")).strip()
                    if topic:
                        out.append(f"- **〔课堂讨论〕** {topic}")
            if pending_cue:
                out.append(f"- 〔{'；'.join(pending_cue)}〕")
            out.append("")

        out.extend(["---", ""])

    return "\n".join(out).rstrip() + "\n"


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate and compile OpenMAIC classroom JSON into offline HTML and Markdown handouts."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_val = sub.add_parser("validate", help="Validate classroom JSON structure, geometry, and spotlight IDs.")
    p_val.add_argument("input", help="Path to classroom.json")
    p_val.add_argument("--json", action="store_true", help="Emit JSON report")
    p_val.add_argument("--strict", action="store_true", help="Treat warnings as failures")

    p_build = sub.add_parser("build", help="Compile classroom JSON into a single-file offline HTML classroom.")
    p_build.add_argument("input", help="Path to classroom.json")
    p_build.add_argument("--out", required=True, help="Output HTML path")
    p_build.add_argument("--handout", help="Optional companion Markdown handout output path")
    p_build.add_argument("--lang", default="zh-CN", choices=["zh-CN", "en-US"], help="Player UI language")
    p_build.add_argument("--strict", action="store_true", help="Abort build if warnings are present")

    p_handout = sub.add_parser("handout", help="Export companion Markdown lecture handout from classroom JSON.")
    p_handout.add_argument("input", help="Path to classroom.json")
    p_handout.add_argument("--out", required=True, help="Output Markdown path")

    args = parser.parse_args(argv)
    in_path = Path(args.input).resolve()
    if not in_path.is_file():
        print(f"Error: input file not found: {in_path}", file=sys.stderr)
        return 1

    data = _load_json(in_path)

    if args.command == "validate":
        report = validate_classroom(data, base_dir=in_path.parent)
        passed = report["valid"] and (not args.strict or len(report["warnings"]) == 0)
        if args.json:
            print(json.dumps({**report, "passed": passed}, ensure_ascii=False, indent=2))
        else:
            for e in report["errors"]:
                print(f"ERROR: {e}")
            for w in report["warnings"]:
                print(f"WARN: {w}")
            status = "PASS" if passed else "FAIL"
            print(
                f"{status}: {report['scene_count']} scenes, "
                f"{len(report['errors'])} errors, {len(report['warnings'])} warnings"
            )
        return 0 if passed else 1

    if args.command == "build":
        report = validate_classroom(data, base_dir=in_path.parent)
        if not report["valid"] or (args.strict and report["warnings"]):
            for e in report["errors"]:
                print(f"ERROR: {e}", file=sys.stderr)
            for w in report["warnings"]:
                print(f"WARN: {w}", file=sys.stderr)
            return 1

        manifest, has_math, has_charts = normalize_classroom(
            data, base_dir=in_path.parent, lang=args.lang
        )
        html_doc = assemble_standalone_html(
            manifest, lang=args.lang, has_math=has_math, has_charts=has_charts
        )
        out_path = Path(args.out).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(html_doc, encoding="utf-8")

        summary = (
            f"Built offline HTML classroom -> {out_path} "
            f"(scenes={len(manifest['scenes'])}, math={has_math}, charts={has_charts})"
        )
        if args.handout:
            md_path = Path(args.handout).resolve()
            md_path.parent.mkdir(parents=True, exist_ok=True)
            md_path.write_text(render_handout_markdown(data), encoding="utf-8")
            summary += f"\nBuilt Markdown handout -> {md_path}"
        print(summary)
        return 0

    if args.command == "handout":
        md_path = Path(args.out).resolve()
        md_path.parent.mkdir(parents=True, exist_ok=True)
        md_path.write_text(render_handout_markdown(data), encoding="utf-8")
        print(f"Built Markdown handout -> {md_path}")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
