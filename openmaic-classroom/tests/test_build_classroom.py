"""Unit tests for openmaic-classroom compiler, validator, and handout exporter."""
from __future__ import annotations

import base64
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = SKILL_DIR / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import build_classroom as bc  # noqa: E402


EXPECTED_STRING_KEYS = {
    "previous",
    "next",
    "scenes",
    "fullscreen",
    "exitFullscreen",
    "emptyClassroom",
    "unsupportedScene",
    "interactiveTitle",
    "interactiveMoreBelow",
    "videoUnavailable",
    "quizSubmit",
    "quizRetry",
    "quizScore",
    "quizCorrect",
    "quizIncorrect",
    "quizCorrectAnswer",
    "quizExplanation",
    "quizReferenceAnswer",
    "quizNoReferenceAnswer",
    "quizAnswerPlaceholder",
    "quizMultipleHint",
    "pblScenario",
    "pblGoal",
    "pblYourRole",
    "pblCharacters",
    "pblLearningObjective",
    "pblMilestones",
    "pblOnlineOnly",
    "pblContinueOnline",
    "play",
    "pause",
    "playbackStart",
    "playbackContinue",
    "captions",
    "discussionTitle",
    "discussionContinueOnline",
    "discussionDismiss",
    "linkedFilesUnavailable",
    "scriptRequired",
    "startFailed",
}


class BuildClassroomTests(unittest.TestCase):
    def setUp(self) -> None:
        self.sample_path = SKILL_DIR / "templates" / "sample-classroom.json"
        self.sample_data = json.loads(self.sample_path.read_text(encoding="utf-8"))

    def test_validate_sample_classroom_passes(self) -> None:
        report = bc.validate_classroom(self.sample_data, base_dir=self.sample_path.parent)
        self.assertTrue(report["valid"], msg=f"Unexpected errors: {report['errors']}")
        self.assertEqual(report["errors"], [])
        self.assertEqual(report["warnings"], [])
        self.assertEqual(report["scene_count"], 4)

    def test_validate_catches_broken_spotlight_and_quiz_errors(self) -> None:
        broken = copy.deepcopy(self.sample_data)
        broken["scenes"][0]["actions"].append(
            {"id": "bad_spot", "type": "spotlight", "elementId": "nonexistent_id"}
        )
        broken["scenes"][3]["content"]["questions"][0]["options"] = [
            {"value": "A", "label": "Only one"}
        ]
        broken["scenes"].append({"id": "bad_scene", "type": "unknown", "content": {"type": "unknown"}})

        report = bc.validate_classroom(broken)
        self.assertFalse(report["valid"])
        joined = "\n".join(report["errors"])
        self.assertIn("nonexistent_id", joined)
        self.assertIn("at least 2 options", joined)
        self.assertIn("unknown", joined)

    def test_build_full_sample_html_and_script_escaping(self) -> None:
        data = copy.deepcopy(self.sample_data)
        data["scenes"][0]["actions"][1]["text"] += " 测试闭合标签 </script> <!-- comment"
        manifest, has_math, has_charts = bc.normalize_classroom(data, lang="zh-CN")
        self.assertTrue(has_math)
        self.assertTrue(has_charts)

        html_out = bc.assemble_standalone_html(
            manifest, lang="zh-CN", has_math=has_math, has_charts=has_charts
        )
        self.assertIn('id="openmaic-player"', html_out)
        self.assertIn('id="openmaic-classroom"', html_out)
        self.assertIn('id="openmaic-player-config"', html_out)
        self.assertIn("Content-Security-Policy", html_out)
        self.assertIn("data:font/woff2;base64", html_out)  # katex-fonts.min.css included
        self.assertIn("https://github.com/ecomfe/zrender", html_out)  # player-charts.min.js included
        self.assertIn("\\u003c/script\\u003e", html_out)

    def test_latex_element_auto_converts_preserving_id(self) -> None:
        manifest, has_math, _ = bc.normalize_classroom(self.sample_data, lang="zh-CN")
        self.assertTrue(has_math)
        scene2_elements = manifest["scenes"][1]["content"]["canvas"]["elements"]
        eq_el = next(el for el in scene2_elements if el["id"] == "s2_eq")
        self.assertEqual(eq_el["type"], "text")
        self.assertIn("data-inline-math=", eq_el["content"])
        self.assertIn("\\frac{L\\eta}{2}", eq_el["content"])

    def test_plain_text_slide_omits_charts_and_math_fonts(self) -> None:
        plain = {
            "stage": {"name": "Plain Deck", "language": "en-US"},
            "scenes": [
                {
                    "id": "s1",
                    "title": "Intro",
                    "type": "slide",
                    "content": {
                        "type": "slide",
                        "canvas": {
                            "id": "c1",
                            "elements": [
                                {
                                    "id": "t1",
                                    "type": "text",
                                    "left": 60,
                                    "top": 60,
                                    "width": 800,
                                    "height": 80,
                                    "content": "<p>Hello world</p>",
                                }
                            ],
                        },
                    },
                    "actions": [{"id": "a1", "type": "speech", "text": "Welcome."}],
                }
            ],
        }
        manifest, has_math, has_charts = bc.normalize_classroom(plain, lang="en-US")
        self.assertFalse(has_math)
        self.assertFalse(has_charts)
        html_out = bc.assemble_standalone_html(
            manifest, lang="en-US", has_math=has_math, has_charts=has_charts
        )
        self.assertNotIn("https://github.com/ecomfe/zrender", html_out)
        self.assertNotIn("data:font/woff2;base64", html_out)

    def test_local_image_inlined_as_data_uri(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            img_path = tmp_dir / "dot.png"
            # 1x1 transparent PNG
            png_bytes = base64.b64decode(
                "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII="
            )
            img_path.write_bytes(png_bytes)

            deck = {
                "stage": {"name": "Image Deck"},
                "scenes": [
                    {
                        "id": "s1",
                        "title": "Diagram",
                        "type": "slide",
                        "content": {
                            "type": "slide",
                            "canvas": {
                                "id": "c1",
                                "elements": [
                                    {
                                        "id": "img1",
                                        "type": "image",
                                        "left": 100,
                                        "top": 100,
                                        "width": 200,
                                        "height": 200,
                                        "src": "dot.png",
                                    }
                                ],
                            },
                        },
                        "actions": [],
                    }
                ],
            }
            report = bc.validate_classroom(deck, base_dir=tmp_dir)
            self.assertTrue(report["valid"])
            self.assertEqual(report["warnings"], [])
            manifest, _, _ = bc.normalize_classroom(deck, base_dir=tmp_dir)
            src_out = manifest["scenes"][0]["content"]["canvas"]["elements"][0]["src"]
            self.assertTrue(src_out.startswith("data:image/png;base64,"))

    def test_handout_markdown_restores_math_and_scripts(self) -> None:
        md = bc.render_handout_markdown(self.sample_data)
        self.assertIn("# 为什么梯度下降的步长不能太大", md)
        self.assertIn("$f(x)=\\tfrac{1}{2}Lx^2$", md)
        self.assertIn("$$", md)
        self.assertIn("〔聚光灯：`s1_title`〕", md)
        self.assertIn("<details>", md)
        self.assertIn("<summary>参考答案与解析</summary>", md)

    def test_player_string_catalogs_complete(self) -> None:
        for locale in ("zh-CN", "en-US"):
            keys = set(bc.PLAYER_STRINGS[locale].keys())
            self.assertEqual(keys, EXPECTED_STRING_KEYS, msg=f"Locale {locale} mismatch")

    def test_validate_catches_control_chars_html_entities_and_quiz_markdown(self) -> None:
        bad = copy.deepcopy(self.sample_data)
        bad["scenes"][1]["content"]["canvas"]["elements"][1]["latex"] = "x &lt; 1"
        bad["scenes"][3]["content"]["questions"][0]["question"] = "请判断**正确**选项 (\x0corall x)"
        report = bc.validate_classroom(bad)
        self.assertFalse(report["valid"])
        err_text = "\n".join(report["errors"])
        warn_text = "\n".join(report["warnings"])
        self.assertIn("&lt;/&gt;", err_text)
        self.assertIn("control char 0x0c", err_text)
        self.assertIn("literal '**'", warn_text)

    def test_table_cell_wrapping_and_quiz_math_upgrade(self) -> None:
        deck = {
            "stage": {"name": "Table & Quiz"},
            "scenes": [
                {
                    "id": "s1",
                    "title": "Table",
                    "type": "slide",
                    "content": {
                        "type": "slide",
                        "canvas": {
                            "id": "c1",
                            "elements": [
                                {
                                    "id": "tbl1",
                                    "type": "table",
                                    "left": 60,
                                    "top": 60,
                                    "width": 600,
                                    "height": 140,
                                    "colWidths": [0.5, 0.5],
                                    "data": [
                                        [
                                            {"text": "列1"},
                                            {"text": '值 <span data-inline-math="f(x)">f(x)</span>'},
                                        ]
                                    ],
                                }
                            ],
                        },
                    },
                    "actions": [],
                },
                {
                    "id": "s2",
                    "title": "Quiz",
                    "type": "quiz",
                    "content": {
                        "type": "quiz",
                        "questions": [
                            {
                                "id": "q1",
                                "type": "single",
                                "question": "若 $f(x)$ 连续且 $$\\int_0^1 f(x)dx = 1$$",
                                "options": [
                                    {"value": "A", "label": "$F(x)$ 连续"},
                                    {"value": "B", "label": "$P(X=x)=0$"},
                                ],
                                "answer": ["A"],
                                "analysis": "因 $f$ 连续。",
                            }
                        ],
                    },
                    "actions": [],
                },
            ],
        }
        manifest, has_math, _ = bc.normalize_classroom(deck)
        self.assertTrue(has_math)
        cell = manifest["scenes"][0]["content"]["canvas"]["elements"][0]["data"][0][1]
        self.assertTrue(cell["text"].startswith('<p style="margin:0;line-height:1.45;">'))
        self.assertEqual(cell["padding"], "6px 10px")

        q = manifest["scenes"][1]["content"]["questions"][0]
        self.assertIn("\\(f(x)\\)", q["question"])
        self.assertIn("$$\\int_0^1 f(x)dx = 1$$", q["question"])
        self.assertEqual(q["options"][0]["label"], "\\(F(x)\\) 连续")
        self.assertEqual(q["analysis"], "因 \\(f\\) 连续。")

    def test_multiline_latex_splits_with_adaptive_font(self) -> None:
        el = {
            "id": "eq_multi",
            "type": "latex",
            "left": 60,
            "top": 120,
            "width": 440,
            "height": 120,
            "latex": "A = B\nC = D + E + F",
            "fill": "#ffffff",
        }
        converted = bc._convert_latex_element(el, "sans-serif")
        self.assertEqual(converted["type"], "text")
        self.assertEqual(converted["fill"], "#ffffff")
        self.assertEqual(converted["content"].count("<p "), 2)
        self.assertRegex(converted["content"], r"font-size:(1[3-9]|20)px")


if __name__ == "__main__":
    unittest.main()
