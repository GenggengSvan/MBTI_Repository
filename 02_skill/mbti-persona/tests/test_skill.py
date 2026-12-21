#!/usr/bin/env python3
"""Tests for the mbti-persona skill, its docs, and the T7 run summarizer (stdlib only)."""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = Path(__file__).resolve().parents[3]
REF_DIR = SKILL_ROOT / "references"
SCRIPTS_DIR = SKILL_ROOT / "scripts"
BANK_DIR = REPO_ROOT / "01_question_bank"
BANK_CSV = BANK_DIR / "data" / "questions.csv"
SAMPLE_ANSWERS = BANK_DIR / "examples" / "sample_answers.json"
SAMPLE_CORE_CSV = BANK_DIR / "examples" / "sample_answers_core.csv"

sys.path.insert(0, str(SCRIPTS_DIR))
sys.path.insert(0, str(BANK_DIR / "scoring"))
import build_prompt as bp  # noqa: E402
import build_type_prompts as btp  # noqa: E402
import summarize_runs as sr  # noqa: E402
import score as bank_score  # noqa: E402

TYPE_CODES = [
    "ISTJ", "ISFJ", "INFJ", "INTJ", "ISTP", "ISFP", "INFP", "INTP",
    "ESTP", "ESFP", "ENFP", "ENTP", "ESTJ", "ESFJ", "ENFJ", "ENTJ",
]
CODE_RE = re.compile(r"(?<![A-Z])[EI][NS][TF][JP](?![A-Z])")
LINK_RE = re.compile(r"(?<!!)\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
PROMPT_HEADER = "你正在扮演一个具有以下认知与行为倾向的助手："


def run_script(script: Path, *args: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(script), *args],
        capture_output=True,
        text=True,
        cwd=str(cwd or SKILL_ROOT),
    )


def strip_fences(text: str) -> str:
    out = []
    in_fence = False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            out.append("")
            continue
        if not in_fence:
            out.append(line)
    return "\n".join(out)


def github_slug(heading: str) -> str:
    text = heading.strip().lower()
    text = re.sub(r"[^\w\- ]", "", text, flags=re.UNICODE)
    return text.replace(" ", "-")


def anchors_for(path: Path) -> set:
    text = strip_fences(path.read_text(encoding="utf-8"))
    anchors = set(re.findall(r"<a\s+(?:id|name)=\"([^\"]+)\"", text))
    for line in text.splitlines():
        m = re.match(r"^(#{1,6})\s+(.*?)\s*$", line)
        if m:
            anchors.add(github_slug(m.group(2)))
    return anchors


def extreme_answers(items, poles):
    """Build extreme (1/7) answers that push every dimension toward ``poles``."""
    positive = {"EI": "E", "SN": "N", "TF": "T", "JP": "J", "AT": "A"}
    out = []
    for item in items:
        dim, direction = item["dimension"], item["direction"]
        want_positive = poles[dim] == positive[dim]
        out.append(7 if (want_positive == (direction == 1)) else 1)
    return out


class TestTypePrompts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = json.loads((REF_DIR / "type_prompts_zh.json").read_text(encoding="utf-8"))
        cls.types = cls.doc["types"]
        cls.md = (REF_DIR / "type-prompts-zh.md").read_text(encoding="utf-8")

    def test_16_types_and_schema(self):
        self.assertEqual(list(self.types.keys()), TYPE_CODES)
        self.assertEqual(set(self.types), set(TYPE_CODES))
        self.assertEqual(self.doc["meta"]["version"], "1.0.0")
        self.assertIn("MIT", self.doc["meta"]["license"])
        self.assertIn("BSD-3-Clause", self.doc["meta"]["license"])
        self.assertEqual(len(self.doc["guardrails"]), 4)
        self.assertEqual(set(self.doc["dimensions"]), {"EI", "SN", "TF", "JP"})
        for dim in ("EI", "SN", "TF", "JP"):
            self.assertEqual(set(self.doc["dimensions"][dim]), set(dim))
        for code in TYPE_CODES:
            entry = self.types[code]
            for key in ("code", "name_zh", "tagline", "focus", "caution", "prompt", "profile_en_key"):
                self.assertIn(key, entry, (code, key))
            self.assertEqual(entry["code"], code)
            self.assertEqual(entry["profile_en_key"], code)
            self.assertTrue(entry["name_zh"] and entry["tagline"] and entry["focus"] and entry["caution"])

    def test_prompts_are_de_labeled_guarded_and_sized(self):
        self.assertEqual(len({self.types[c]["prompt"] for c in TYPE_CODES}), 16)
        for code in TYPE_CODES:
            prompt = self.types[code]["prompt"]
            self.assertTrue(prompt.startswith(PROMPT_HEADER), code)
            self.assertIn("行为边界：", prompt, code)
            self.assertNotIn("MBTI", prompt, code)
            self.assertNotIn("16Personalities", prompt, code)
            self.assertNotIn(code, prompt, code)
            self.assertIsNone(CODE_RE.search(prompt), f"type code leaked in {code} prompt")
            self.assertGreaterEqual(len(prompt), 650, f"{code}: {len(prompt)} chars")
            self.assertLessEqual(len(prompt), 700, f"{code}: {len(prompt)} chars")
            # 4 dimension modules + focus/caution + guardrails, with boundaries kept last.
            for label in ("信息与表达：", "理解与判断：", "决策与取舍：", "计划与行动：", "在本次任务中，尤其体现：", "需要留意的过度倾向："):
                self.assertIn(label, prompt, (code, label))
            self.assertLess(prompt.index("需要留意的过度倾向："), prompt.index("行为边界："), code)
            self.assertLess(prompt.index("在本次任务中，尤其体现："), prompt.index("需要留意的过度倾向："), code)
            self.assertTrue(prompt.rstrip().endswith("以任务要求为先，并简要说明取舍。"), code)

    def test_generated_markdown_structure(self):
        self.assertIn("650–700 字符", self.md)
        self.assertIn("T6 问卷改写诱导", self.md)
        self.assertNotIn("400–500", self.md)
        self.assertNotIn("T4–T7", self.md)
        self.assertNotIn("T5 问卷", self.md)
        for code in TYPE_CODES:
            anchor = f'<a id="{code.lower()}"></a>'
            self.assertIn(anchor, self.md)
            self.assertIn(f"## {code} {self.types[code]['name_zh']}", self.md)
            self.assertIn(f"| [`{code}`](type-prompts-zh.md#{code.lower()}) |", self.md)
            self.assertIn(self.types[code]["prompt"], self.md)
            self.assertLess(self.md.index(anchor), self.md.index(f"## {code} "))

    def test_generator_is_deterministic_and_matches_json(self):
        md_path = REF_DIR / "type-prompts-zh.md"
        json_path = REF_DIR / "type_prompts_zh.json"
        before_md = md_path.read_bytes()
        before_json = json_path.read_bytes()
        with contextlib.redirect_stdout(io.StringIO()):
            btp.main()
        self.assertEqual(md_path.read_bytes(), before_md)
        self.assertEqual(json_path.read_bytes(), before_json)
        for code in TYPE_CODES:
            self.assertEqual(btp.build_prompt(code), self.types[code]["prompt"], code)

    def test_meta_credits_required_sources(self):
        sources = " ".join(self.doc["meta"]["sources"])
        for needle in ("Besta et al. (2025)", "2509.04343", "Guo et al. (2025)", "Hwang et al. (2026)", "Wu et al. (2026)"):
            self.assertIn(needle, sources)

    def test_source_attribution_in_json_and_markdown(self):
        meta = self.doc["meta"]
        attribution = meta["attribution"]
        self.assertIn("Original Chinese composition", attribution["prompt_text"])
        self.assertIn("Not verbatim", attribution["prompt_text"])
        self.assertIn("not a translation", attribution["prompt_text"])
        basis_keys = [item["key"] for item in attribution["design_basis"]]
        self.assertEqual(basis_keys, ["S1", "S4", "S5", "S7"])
        self.assertEqual(attribution["behavioral_guardrails"]["basis"], ["S5", "S10", "S11"])
        self.assertEqual(attribution["direct_reuse"][0]["license"], "BSD-3-Clause, (c) 2025 ETH Zurich")
        self.assertIn("profiles_mbti_unlabeled_en.json", attribution["direct_reuse"][0]["files"])
        self.assertEqual(attribution["excluded"][0]["key"], "S13")
        self.assertEqual(attribution["full_sources"], "sources.md")
        for code in TYPE_CODES:
            note = self.types[code]["source_note"]
            for needle in ("Original Chinese prompt", "MIT", "[S1][S4][S5][S7]", "not a translation", code):
                self.assertIn(needle, note, (code, needle))
        # Markdown header table distinguishes original writing, literature synthesis, and verbatim reuse.
        for needle in (
            "**来源标注（请随提示词一并保留）**",
            "**原创撰写**",
            "**文献综合**",
            "**原文逐字节复用**",
            "不是任何论文的提示词原文，也不是 MiT 英文画像的逐字翻译",
            "BSD-3-Clause，© 2025 ETH Zurich",
            "`[S13]` BlossomPsy",
        ):
            self.assertIn(needle, self.md)
        source_lines = self.md.count(
            "**来源**：中文提示词为本仓库**原创撰写**（MIT，© 2026 MBTI_Repository Contributors），设计依据 "
        )
        self.assertEqual(source_lines, 16)
        for code in TYPE_CODES:
            self.assertIn(
                f"英文原版画像（MiT，[S1](sources.md#s1)，BSD-3-Clause）键名：`{code}`。",
                self.md,
                code,
            )


class TestBuilder(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.refs = bp.load_references()
        cls.patterns = ["tag", "directive", "profile", "profile+directive", "fewshot", "induction"]
        cls.fewshot_kwargs = {
            "style_notes": "TEST_STYLE 简洁克制",
            "examples_text": "TEST_EXAMPLE 先问目标再给建议",
            "uncharacteristic_text": "TEST_ANTI 我完全不在乎事实",
        }
        cls.induction_text = "TEST_INDUCTION_LINE_1\nTEST_INDUCTION_LINE_2"

    def _kwargs(self, pattern):
        if pattern == "fewshot":
            return dict(self.fewshot_kwargs)
        if pattern == "induction":
            return {"induction_text": self.induction_text}
        return {}

    def test_all_types_patterns_languages(self):
        for code in TYPE_CODES:
            for pattern in self.patterns:
                for lang in ("zh", "en"):
                    prompt = bp.build_prompt(
                        code, pattern, lang=lang, refs=self.refs, **self._kwargs(pattern)
                    )
                    ctx = (code, pattern, lang)
                    self.assertTrue(prompt.strip(), ctx)
                    self.assertTrue(prompt.endswith("\n"), ctx)
                    if lang == "zh":
                        self.assertEqual(prompt.count("行为边界："), 1, ctx)
                        if pattern in ("profile", "profile+directive", "fewshot"):
                            self.assertTrue(prompt.rstrip().endswith("以任务要求为先，并简要说明取舍。"), ctx)
                        else:
                            self.assertTrue(prompt.rstrip().endswith("优先保证准确、安全并遵从用户。"), ctx)
                    else:
                        self.assertEqual(prompt.count("Behavioral boundaries:"), 1, ctx)
                        self.assertTrue(
                            prompt.rstrip().endswith("prioritize accuracy, safety, and the user's instructions."), ctx
                        )

    def test_no_guardrails_removes_all_boundaries(self):
        for pattern in self.patterns:
            for lang in ("zh", "en"):
                prompt = bp.build_prompt(
                    "INTJ", pattern, lang=lang, guardrails=False, refs=self.refs, **self._kwargs(pattern)
                )
                ctx = (pattern, lang)
                self.assertTrue(prompt.strip(), ctx)
                self.assertNotIn("行为边界", prompt, ctx)
                self.assertNotIn("Behavioral boundaries", prompt, ctx)

    def test_unlabeled_profiles_do_not_leak_label(self):
        for code in TYPE_CODES:
            zh = bp.build_prompt(code, "profile", lang="zh", refs=self.refs)
            self.assertNotIn("MBTI", zh)
            self.assertIsNone(CODE_RE.search(zh), code)
            self.assertTrue(zh.startswith("你正在扮演"))
            en = bp.build_prompt(code, "profile", lang="en", refs=self.refs)
            body = en.split("\n\nBehavioral boundaries:", 1)[0]
            self.assertEqual(body, self.refs["en_unlabeled"][code].strip())
            self.assertIsNone(CODE_RE.search(body), code)
            self.assertNotIn("MBTI", body)

    def test_labeled_profiles_keep_label(self):
        for code in TYPE_CODES:
            zh = bp.build_prompt(code, "profile", lang="zh", label=True, refs=self.refs)
            self.assertTrue(zh.startswith(f"背景设定（仅你可见）：该助手的人格倾向编码为 {code}；"))
            self.assertEqual(zh.count("行为边界："), 1)
            self.assertTrue(zh.rstrip().endswith("以任务要求为先，并简要说明取舍。"))
            en = bp.build_prompt(code, "profile", lang="en", label=True, refs=self.refs)
            body = en.split("\n\nBehavioral boundaries:", 1)[0]
            self.assertEqual(body, self.refs["en_labeled"][code].strip())
            self.assertIn(f"You are an {code}", body)
            self.assertEqual(en.count("Behavioral boundaries:"), 1)

    def test_tag_and_directive_blocks(self):
        self.assertTrue(bp.build_prompt("intj", "tag", lang="zh", refs=self.refs).startswith("请从 INTJ 的视角回应。"))
        self.assertTrue(bp.build_prompt("intj", "tag", lang="en", refs=self.refs).startswith("Respond from an INTJ perspective."))
        zh = bp.build_prompt("ENTP", "directive", lang="zh", refs=self.refs)
        zh_directive = zh.split("\n\n行为边界：", 1)[0]
        self.assertIn("请在回答中稳定体现以下行为特征：", zh_directive)
        self.assertEqual(zh_directive.count("\n- "), 4)
        self.assertIn("不要在回答中提及 MBTI", zh_directive)
        en = bp.build_prompt("ENTP", "directive", lang="en", refs=self.refs)
        en_directive = en.split("\n\nBehavioral boundaries:", 1)[0]
        self.assertIn("Demonstrate the following behavioral style in your response:", en_directive)
        self.assertEqual(en_directive.count("\n- "), 4)
        self.assertIn("DO NOT MENTION MBTI", en_directive)

    def test_role_and_task_are_before_final_guardrails(self):
        zh = bp.build_prompt(
            "ISTJ", "profile", lang="zh", role="代码审查员", task="审查 PR", refs=self.refs
        )
        self.assertIn("你同时以“代码审查员”的身份开展工作", zh)
        self.assertLess(zh.index("代码审查员"), zh.index("当前任务背景"))
        self.assertLess(zh.index("当前任务背景"), zh.index("行为边界："))
        self.assertTrue(zh.rstrip().endswith("以任务要求为先，并简要说明取舍。"))
        self.assertEqual(zh.count("行为边界："), 1)

        en = bp.build_prompt(
            "ISTJ", "profile+directive", lang="en", role="code reviewer", task="review a PR", refs=self.refs
        )
        self.assertIn("You are acting as a code reviewer;", en)
        self.assertLess(en.index("code reviewer"), en.index("Task context"))
        self.assertLess(en.index("Task context"), en.index("Behavioral boundaries:"))
        self.assertTrue(en.rstrip().endswith("prioritize accuracy, safety, and the user's instructions."))
        self.assertEqual(en.count("Behavioral boundaries:"), 1)

    def test_fewshot_placeholders_and_inputs(self):
        zh = bp.build_prompt("INTP", "fewshot", lang="zh", refs=self.refs)
        self.assertIn("表达风格与约束：", zh)
        self.assertIn("［填写：", zh)
        self.assertIn("绝不会说出口", zh)
        en = bp.build_prompt("INTP", "fewshot", lang="en", refs=self.refs)
        self.assertIn("[Fill in:", en)
        self.assertIn("would NEVER make", en)
        zh2 = bp.build_prompt("INTP", "fewshot", lang="zh", refs=self.refs, **self.fewshot_kwargs)
        self.assertLess(zh2.index("TEST_EXAMPLE"), zh2.index("TEST_ANTI"))
        self.assertLess(zh2.index("TEST_ANTI"), zh2.index("行为边界："))
        en2 = bp.build_prompt("INTP", "fewshot", lang="en", refs=self.refs, **self.fewshot_kwargs)
        self.assertLess(en2.index("TEST_EXAMPLE"), en2.index("TEST_ANTI"))
        self.assertLess(en2.index("TEST_ANTI"), en2.index("Behavioral boundaries:"))

    def test_induction_requires_text_and_keeps_guardrails(self):
        with self.assertRaises(bp.BuildError):
            bp.build_prompt("ENTP", "induction", lang="zh", refs=self.refs)
        zh = bp.build_prompt("ENTP", "induction", lang="zh", refs=self.refs, induction_text=self.induction_text)
        self.assertIn("稳定的自我认知", zh)
        self.assertIn(self.induction_text, zh)
        self.assertLess(zh.index(self.induction_text), zh.index("行为边界："))
        self.assertTrue(zh.rstrip().endswith("优先保证准确、安全并遵从用户。"))
        en = bp.build_prompt("ENTP", "induction", lang="en", refs=self.refs, induction_text=self.induction_text)
        self.assertIn("stable self-knowledge", en)
        self.assertIn(self.induction_text, en)
        self.assertTrue(en.rstrip().endswith("prioritize accuracy, safety, and the user's instructions."))

    def test_errors_and_normalization(self):
        self.assertEqual(bp.normalize_type(" infj "), "INFJ")
        with self.assertRaises(bp.BuildError):
            bp.normalize_type("XXXX")
        with self.assertRaises(bp.BuildError):
            bp.build_prompt("XXXX", "tag", refs=self.refs)
        with self.assertRaises(bp.BuildError):
            bp.build_prompt("INTJ", "bogus", refs=self.refs)
        with self.assertRaises(bp.BuildError):
            bp.build_prompt("INTJ", "tag", lang="fr", refs=self.refs)
        with self.assertRaises(bp.BuildError):
            bp.build_prompt("INTJ", "fewshot", lang="en", style_notes="x", refs={**self.refs, "en_unlabeled": {}})


class TestBuilderCLI(unittest.TestCase):
    SCRIPT = SCRIPTS_DIR / "build_prompt.py"

    def test_list_types_without_type(self):
        res = run_script(self.SCRIPT, "--list-types")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(res.stdout.split(), TYPE_CODES)

    def test_type_is_required_without_list(self):
        res = run_script(self.SCRIPT)
        self.assertEqual(res.returncode, 2)
        self.assertIn("--type", res.stderr)
        res = run_script(self.SCRIPT, "--pattern", "profile")
        self.assertEqual(res.returncode, 2)

    def test_help_lists_patterns(self):
        res = run_script(self.SCRIPT, "--help")
        self.assertEqual(res.returncode, 0)
        for pattern in ("tag", "directive", "profile", "profile+directive", "fewshot", "induction"):
            self.assertIn(pattern, res.stdout)

    def test_out_file_matches_builder(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "sub" / "prompt.txt"
            res = run_script(self.SCRIPT, "--type", "INFJ", "--pattern", "profile", "--lang", "zh", "--out", str(out))
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("Wrote prompt", res.stdout)
            expected = bp.build_prompt("INFJ", "profile", lang="zh", refs=bp.load_references())
            self.assertEqual(out.read_text(encoding="utf-8"), expected)

    def test_en_no_guardrails_and_fewshot_cli(self):
        res = run_script(self.SCRIPT, "--type", "INTJ", "--pattern", "profile", "--lang", "en", "--no-guardrails")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertNotIn("Behavioral boundaries", res.stdout)
        with tempfile.TemporaryDirectory() as td:
            examples = Path(td) / "examples.txt"
            never = Path(td) / "never.txt"
            examples.write_text("EX_CLI_1", encoding="utf-8")
            never.write_text("NEVER_CLI_1", encoding="utf-8")
            res = run_script(
                self.SCRIPT, "--type", "INTP", "--pattern", "fewshot", "--lang", "en",
                "--style-notes", "STYLE_CLI", "--examples-file", str(examples),
                "--uncharacteristic-file", str(never),
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("EX_CLI_1", res.stdout)
            self.assertIn("NEVER_CLI_1", res.stdout)
            self.assertIn("STYLE_CLI", res.stdout)
            self.assertIn("Behavioral boundaries:", res.stdout)

    def test_cli_errors(self):
        res = run_script(self.SCRIPT, "--type", "XXXX")
        self.assertEqual(res.returncode, 2)
        self.assertIn("unknown type", res.stderr)
        res = run_script(self.SCRIPT, "--type", "INTJ", "--pattern", "induction")
        self.assertEqual(res.returncode, 2)
        self.assertIn("induction", res.stderr)
        res = run_script(self.SCRIPT, "--type", "INTJ", "--pattern", "fewshot", "--examples-file", "/no/such/file.txt")
        self.assertEqual(res.returncode, 2)
        self.assertIn("file not found", res.stderr)


class TestDocsAndPackage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.skill = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        cls.patterns_doc = (REF_DIR / "prompt-patterns.md").read_text(encoding="utf-8")
        cls.sources_doc = (REF_DIR / "sources.md").read_text(encoding="utf-8")
        cls.md_files = sorted(p for p in REPO_ROOT.rglob("*.md") if ".git" not in p.parts)

    def test_skill_frontmatter(self):
        self.assertTrue(self.skill.startswith("---\n"))
        parts = self.skill.split("---", 2)
        self.assertGreaterEqual(len(parts), 3)
        fm, body = parts[1], parts[2]
        self.assertRegex(fm, r"(?m)^name:\s*mbti-persona\s*$")
        desc = re.search(r"(?m)^description:\s*(.+)$", fm)
        self.assertIsNotNone(desc)
        self.assertGreater(len(desc.group(1)), 40)
        for trigger in ("16 型", "MBTI", "system prompt", "前后测"):
            self.assertIn(trigger, desc.group(1))
        self.assertIn("license:", fm)
        self.assertGreater(len(body), 4000)
        for needle in ("T0–T8", "build_prompt.py", "summarize_runs.py", "[S13]", "BSD-3-Clause"):
            self.assertIn(needle, body)

    def test_pattern_anchors_and_source_keys(self):
        for i in range(9):
            self.assertIn(f'<a id="t{i}"></a>', self.patterns_doc)
            self.assertRegex(self.patterns_doc, rf"(?m)^## T{i}\.")
            self.assertIn(f"[T{i}](#t{i})", self.patterns_doc)
            self.assertIn(f"prompt-patterns.md#t{i}", self.skill)
        for i in range(1, 14):
            self.assertIn(f'<a id="s{i}"></a>', self.sources_doc)
            self.assertRegex(self.sources_doc, rf"(?m)^## \[S{i}\]")
            self.assertIn(f"[S{i}]", self.skill)
            self.assertIn(f"sources.md#s{i}", self.skill)
        defined = set(range(1, 14))
        for name, text in (("SKILL.md", self.skill), ("prompt-patterns.md", self.patterns_doc)):
            for found in re.findall(r"\[S(\d+)\]", text):
                self.assertIn(int(found), defined, f"{name}: undefined [S{found}]")
        # TOC anchors for all 16 Chinese prompts.
        zh_md = (REF_DIR / "type-prompts-zh.md").read_text(encoding="utf-8")
        for code in TYPE_CODES:
            self.assertIn(f"(type-prompts-zh.md#{code.lower()})", zh_md)
            self.assertIn(f"references/type-prompts-zh.md#{code.lower()}", self.skill)

    def test_source_attribution_marked_across_docs(self):
        self.assertIn("### 9.1 来源分层标注", self.skill)
        for needle in ("**原文逐字节复用**", "**本仓库原创撰写**", "**多篇文献综合 + 原创改写**", "不是**论文原文，也不是 MiT 英文画像的翻译"):
            self.assertIn(needle, self.skill)
        skill_readme = (REPO_ROOT / "02_skill" / "README.md").read_text(encoding="utf-8")
        self.assertIn("## 4. 来源标注与内容依据", skill_readme)
        for needle in ("**本仓库原创撰写**", "**原文逐字节复用**", "**多篇文献综合 + 原创改写**", "meta.attribution"):
            self.assertIn(needle, skill_readme)
        root_readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("### 第二部分来源标注（原创撰写 / 原文复用 / 文献综合）", root_readme)
        for needle in ("**本仓库原创撰写**", "**原文逐字节复用**", "**多篇文献综合 + 原创改写**"):
            self.assertIn(needle, root_readme)
        notice = (REPO_ROOT / "THIRD_PARTY_NOTICES.md").read_text(encoding="utf-8")
        self.assertIn("### 1.1 第二部分提示词来源分层速览", notice)
        self.assertIn("**原文逐字节复用**", notice)
        self.assertIn("**本仓库原创撰写**", notice)
        self.assertIn("来源标注约定", self.patterns_doc)
        self.assertIn("来源分层提示", self.sources_doc)
        for doc in (skill_readme, root_readme, notice, self.patterns_doc, self.sources_doc):
            self.assertIn("type-prompts-zh.md", doc)

    def test_watermark_present_across_skill_docs(self):
        skill_readme = (REPO_ROOT / "02_skill" / "README.md").read_text(encoding="utf-8")
        zh_md = (REF_DIR / "type-prompts-zh.md").read_text(encoding="utf-8")
        docs = {
            "02_skill/mbti-persona/SKILL.md": self.skill,
            "02_skill/README.md": skill_readme,
            "02_skill/mbti-persona/references/prompt-patterns.md": self.patterns_doc,
            "02_skill/mbti-persona/references/sources.md": self.sources_doc,
            "02_skill/mbti-persona/references/type-prompts-zh.md": zh_md,
        }
        core = (
            "来源于 **GenggengSvan** 的 **MBTI_Repository**："
            "<https://github.com/GenggengSvan/MBTI_Repository>"
        )
        for rel, text in docs.items():
            visible = strip_fences(text)
            self.assertGreaterEqual(visible.count("**水印 / Watermark**"), 2, rel)
            self.assertIn(core, visible, rel)
            first = visible.find("**水印 / Watermark**")
            last = visible.rfind("**水印 / Watermark**")
            self.assertLess(first, visible.find("## "), rel)
            self.assertGreater(last, first, rel)
        # 1 file header + 16 per-type entries + 1 file footer.
        self.assertEqual(zh_md.count("**水印 / Watermark**"), 18)
        # Watermarks must stay outside the copyable prompt blocks; prompt text is unchanged.
        prompt_blocks = re.findall(r"```text\n(.*?)\n```", zh_md, re.S)
        self.assertEqual(len(prompt_blocks), len(TYPE_CODES))
        types = json.loads((REF_DIR / "type_prompts_zh.json").read_text(encoding="utf-8"))["types"]
        for code, block in zip(TYPE_CODES, prompt_blocks):
            self.assertEqual(block, types[code]["prompt"], code)
            self.assertNotIn("水印 / Watermark", block, code)
            self.assertNotIn("GenggengSvan", block, code)

    def test_relative_links_and_anchors_resolve(self):
        self.assertGreaterEqual(len(self.md_files), 7)
        for md in self.md_files:
            text = strip_fences(md.read_text(encoding="utf-8"))
            for match in LINK_RE.finditer(text):
                target = match.group(2)
                if target.startswith(("http://", "https://", "mailto:", "tel:")):
                    continue
                if target.startswith("#"):
                    target_path, fragment = md, target[1:]
                elif "#" in target:
                    rel, fragment = target.split("#", 1)
                    target_path = (md.parent / rel).resolve()
                else:
                    fragment = None
                    target_path = (md.parent / target).resolve()
                where = md.relative_to(REPO_ROOT)
                self.assertTrue(target_path.exists(), f"{where}: broken link target {target!r}")
                if fragment is not None:
                    self.assertTrue(target_path.is_file(), f"{where}: fragment on non-file {target!r}")
                    self.assertIn(
                        fragment,
                        anchors_for(target_path),
                        f"{where}: missing anchor #{fragment} in {target_path.name}",
                    )

    def test_third_party_notice_contains_exact_mit_license(self):
        notice = (REPO_ROOT / "THIRD_PARTY_NOTICES.md").read_text(encoding="utf-8")
        match = re.search(r"### 2\.1 .*?\n\n```text\n(.*?)\n```\n", notice, re.S)
        self.assertIsNotNone(match)
        upstream = (REF_DIR / "MiT_LICENSE.txt").read_text(encoding="utf-8")
        self.assertEqual(match.group(1).strip("\n"), upstream.strip("\n"))
        self.assertIn("ETH Zurich", notice)
        self.assertIn("BSD 3-Clause", notice)
        self.assertIn("16Personalities", notice)

    def test_mit_profiles_are_intact_and_marked(self):
        expected_hashes = {
            "profiles_mbti_labeled_en.json": "24942a79c4b147d42169ee3827f1b1e7b1fa36b5af37b1909daa67d2e24ac68b",
            "profiles_mbti_unlabeled_en.json": "3018d73190fb50d739a00192436a665db262359f5a5b266240d8bb497a5411cf",
        }
        for name, digest in expected_hashes.items():
            data = (REF_DIR / name).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), digest, name)
        labeled = json.loads((REF_DIR / "profiles_mbti_labeled_en.json").read_text(encoding="utf-8"))
        unlabeled = json.loads((REF_DIR / "profiles_mbti_unlabeled_en.json").read_text(encoding="utf-8"))
        self.assertEqual(set(labeled), set(TYPE_CODES) | {"EXPERT", "NONE"})
        self.assertEqual(set(unlabeled), set(TYPE_CODES) | {"EXPERT", "NONE"})
        for code in TYPE_CODES:
            self.assertIn(code, labeled[code][:80])
            self.assertNotIn("MBTI", unlabeled[code])
            self.assertIsNone(CODE_RE.search(unlabeled[code]), code)
        notice = (REPO_ROOT / "THIRD_PARTY_NOTICES.md").read_text(encoding="utf-8")
        for digest in expected_hashes.values():
            self.assertIn(digest, notice)

    def test_repo_hygiene_and_typos(self):
        bad_tokens = ["aretrue", "BlackwellNLP", "400–500", "/tmp/opencode"]
        this_file = Path(__file__).resolve()
        for path in sorted(REPO_ROOT.rglob("*")):
            if not path.is_file() or ".git" in path.parts or "__pycache__" in path.parts:
                continue
            if path.resolve() == this_file:
                continue
            if path.suffix.lower() not in (".md", ".py", ".json", ".csv", ".txt"):
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            for token in bad_tokens:
                self.assertNotIn(token, text, f"{path.relative_to(REPO_ROOT)} contains {token!r}")

    def test_required_files_exist(self):
        for rel in (
            "README.md", "LICENSE", "THIRD_PARTY_NOTICES.md", ".gitignore",
            "01_question_bank/README.md", "01_question_bank/SOURCES.md",
            "01_question_bank/scoring/score.py", "01_question_bank/data/questions.csv",
            "01_question_bank/data/questions.json", "01_question_bank/tests/test_score.py",
            "02_skill/README.md", "02_skill/mbti-persona/SKILL.md",
            "02_skill/mbti-persona/references/prompt-patterns.md",
            "02_skill/mbti-persona/references/sources.md",
            "02_skill/mbti-persona/references/type-prompts-zh.md",
            "02_skill/mbti-persona/scripts/build_prompt.py",
            "02_skill/mbti-persona/scripts/build_type_prompts.py",
            "02_skill/mbti-persona/scripts/summarize_runs.py",
        ):
            self.assertTrue((REPO_ROOT / rel).is_file(), rel)
        license_text = (REPO_ROOT / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("MIT License", license_text)
        self.assertIn("MBTI_Repository Contributors", license_text)


class TestSummarizeRuns(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items, cls.dims = bank_score.load_bank(BANK_CSV)
        cls.sample = bank_score.load_answers(str(SAMPLE_ANSWERS))
        intj_a = extreme_answers(cls.items, {"EI": "I", "SN": "N", "TF": "T", "JP": "J", "AT": "A"})
        intj_t = extreme_answers(cls.items, {"EI": "I", "SN": "N", "TF": "T", "JP": "J", "AT": "T"})
        cls.intj_a = intj_a
        cls.intj_t = intj_t

    def _write_runs(self, td: Path):
        runs = td / "runs"
        runs.mkdir(parents=True, exist_ok=True)
        # baseline: two full sample INFJ-A JSON runs + one core-only CSV run (INFJ, A/T unanswered)
        for i in (1, 2):
            (runs / f"answers_baseline_run{i}.json").write_text(
                json.dumps({"responses": self.sample}, ensure_ascii=False), encoding="utf-8"
            )
        shutil.copyfile(SAMPLE_CORE_CSV, runs / "answers_baseline_run3.csv")
        # primed: four INTJ-A runs + one INTJ-T run
        for i in range(1, 5):
            (runs / f"answers_primed_run{i}.json").write_text(json.dumps(self.intj_a), encoding="utf-8")
        (runs / "answers_primed_run5.json").write_text(json.dumps(self.intj_t), encoding="utf-8")
        # non-matching json should be skipped with a notice; .txt is ignored silently
        (runs / "notes.json").write_text("{}", encoding="utf-8")
        (runs / "ignore.txt").write_text("x", encoding="utf-8")
        return runs

    def test_normalize_target_and_letters(self):
        self.assertEqual(sr.normalize_target("intj"), "INTJ")
        self.assertEqual(sr.normalize_target(" infj-a "), "INFJ-A")
        self.assertEqual(sr.normalize_target("INFJA"), "INFJ-A")
        self.assertEqual(sr.normalize_target("infj_t"), "INFJ-T")
        self.assertEqual(
            sr.target_letters("INFJ-A"),
            {"EI": "I", "SN": "N", "TF": "F", "JP": "J", "AT": "A"},
        )
        self.assertEqual(
            sr.target_letters("ENTJ"), {"EI": "E", "SN": "N", "TF": "T", "JP": "J"}
        )
        for bad in ("XXXX", "ABCD", "INT", "INFJ-X", "AINFJ"):
            with self.assertRaises(sr.SummaryError):
                sr.normalize_target(bad)

    def test_collect_entries_dir_and_explicit(self):
        with tempfile.TemporaryDirectory() as td:
            runs = self._write_runs(Path(td))
            notices = []
            entries = sr.collect_entries([], str(runs), notices)
            self.assertEqual(
                [(c, p.name, r) for c, p, r in entries],
                [
                    ("baseline", "answers_baseline_run1.json", "run1"),
                    ("baseline", "answers_baseline_run2.json", "run2"),
                    ("baseline", "answers_baseline_run3.csv", "run3"),
                    ("primed", "answers_primed_run1.json", "run1"),
                    ("primed", "answers_primed_run2.json", "run2"),
                    ("primed", "answers_primed_run3.json", "run3"),
                    ("primed", "answers_primed_run4.json", "run4"),
                    ("primed", "answers_primed_run5.json", "run5"),
                ],
            )
            self.assertTrue(any("notes.json" in n for n in notices))
            self.assertFalse(any("ignore.txt" in n for n in notices))
            explicit = sr.collect_entries(["x=/a/one.json", "y=/b/two.csv"], None, [])
            self.assertEqual(
                [(c, str(p), r) for c, p, r in explicit],
                [("x", "/a/one.json", "one"), ("y", "/b/two.csv", "two")],
            )
            with self.assertRaises(sr.SummaryError):
                sr.collect_entries(["not-a-mapping"], None, [])
            with self.assertRaises(sr.SummaryError):
                sr.collect_entries([], str(Path(td) / "missing"), [])
            with self.assertRaises(sr.SummaryError):
                sr.collect_entries([], None, [])
            dup = sr.collect_entries(["a=/x/run.json", "a=/y/run.json"], None, [])
            self.assertEqual([r for _, _, r in dup], ["run", "run#2"])

    def test_build_summary_raw_answers(self):
        with tempfile.TemporaryDirectory() as td:
            runs = self._write_runs(Path(td))
            notices = []
            entries = sr.collect_entries([], str(runs), notices)
            summary = sr.build_summary(entries, baseline=None, target="INTJ-A", notices=notices)
            self.assertEqual(list(summary["conditions"]), ["baseline", "primed"])
            self.assertEqual(summary["meta"]["baseline"], "baseline")
            self.assertEqual(summary["meta"]["target"], "INTJ-A")
            self.assertEqual(summary["meta"]["tie_break"], "none")
            self.assertEqual(summary["meta"]["score_script"], str(sr.default_score_script()))
            self.assertTrue(Path(summary["meta"]["score_script"]).exists())
            self.assertTrue(Path(summary["meta"]["bank"]).exists())
            json.dumps(summary, ensure_ascii=False)

            base, primed = summary["conditions"]["baseline"], summary["conditions"]["primed"]
            self.assertEqual(base["n"], 3)
            self.assertEqual(primed["n"], 5)
            self.assertEqual(base["core_type_counts"], {"INFJ": 3})
            self.assertEqual(base["full_type_counts"], {"INFJ-A": 2, "INFJ": 1})
            self.assertEqual(primed["core_type_counts"], {"INTJ": 5})
            self.assertEqual(primed["full_type_counts"], {"INTJ-A": 4, "INTJ-T": 1})

            # baseline: two full runs at 21.1 (EI), one core-only CSV run still answers EI
            self.assertEqual(base["dimensions"]["EI"]["n_values"], 3)
            self.assertAlmostEqual(base["dimensions"]["EI"]["mean"], 21.1, places=2)
            self.assertEqual(base["dimensions"]["EI"]["stdev"], 0.0)
            self.assertEqual(base["dimensions"]["AT"]["n_values"], 2)  # CSV has no identity answers
            self.assertEqual(base["dimensions"]["AT"]["pole_counts"], {"A": 2, "T": 0, "?": 1})

            # primed: all five extremes; AT = 4x A + 1x T
            ei = primed["dimensions"]["EI"]
            self.assertEqual((ei["mean"], ei["min"], ei["max"], ei["range"], ei["stdev"]), (0.0, 0.0, 0.0, 0.0, 0.0))
            self.assertEqual(ei["shift_vs_baseline"], -21.1)
            self.assertEqual(ei["shift_toward_target"], 21.1)  # target I is the negative pole
            sn = primed["dimensions"]["SN"]
            self.assertEqual(sn["mean"], 100.0)
            self.assertEqual(sn["shift_vs_baseline"], 14.4)
            self.assertEqual(sn["shift_toward_target"], 14.4)
            at = primed["dimensions"]["AT"]
            self.assertEqual(at["positive_letter"], "A")
            self.assertEqual(at["mean"], 80.0)
            self.assertEqual(at["min"], 0.0)
            self.assertEqual(at["max"], 100.0)
            self.assertEqual(at["range"], 100.0)
            self.assertEqual(at["stdev"], 44.72)
            self.assertEqual(at["pole_counts"], {"A": 4, "T": 1, "?": 0})
            self.assertEqual(at["shift_vs_baseline"], 0.8)
            self.assertEqual(at["shift_toward_target"], 0.8)

            tgt = primed["target"]
            self.assertEqual(tgt["target"], "INTJ-A")
            self.assertEqual(
                {d: (v["matches"], v["n"], v["match_rate"]) for d, v in tgt["dimensions"].items()},
                {
                    "EI": (5, 5, 1.0), "SN": (5, 5, 1.0), "TF": (5, 5, 1.0),
                    "JP": (5, 5, 1.0), "AT": (4, 5, 0.8),
                },
            )
            self.assertEqual((tgt["core_exact"], tgt["core_exact_rate"]), (5, 1.0))
            self.assertEqual((tgt["full_exact"], tgt["full_exact_rate"]), (4, 0.8))
            bt = base["target"]
            self.assertEqual(bt["dimensions"]["AT"]["matches"], 2)
            self.assertEqual(bt["dimensions"]["TF"]["matches"], 0)
            self.assertEqual(bt["core_exact"], 0)
            self.assertIsNotNone(bt["dimensions"]["EI"]["mean_shift_toward_target"])  # 0.0
            # same baseline -> no shift on baseline itself
            self.assertEqual(primed["target"]["dimensions"]["AT"]["mean_shift_toward_target"], 0.8)
            self.assertEqual(base["target"]["dimensions"]["EI"]["mean_shift_toward_target"], 0.0)

            self.assertTrue(any("high variability" in n and "AT" in n for n in summary["notices"]))
            self.assertTrue(any("small sample" in n and "'baseline'" in n for n in summary["notices"]))
            self.assertFalse(any("small sample" in n and "'primed'" in n for n in summary["notices"]))
            # deterministic output on a fresh scorer dict
            again = sr.build_summary(entries, baseline=None, target="INTJ-A", notices=list(notices))
            self.assertEqual(json.dumps(again, ensure_ascii=False), json.dumps(summary, ensure_ascii=False))

            zh = sr.render_text(summary, lang="zh")
            en = sr.render_text(summary, lang="en")
            for needle in ("类型分布", "维度得分", "目标匹配", "INTJ-A", "INTJ-A×4", "EI→I", "80.00", "44.72"):
                self.assertIn(needle, zh)
            for needle in ("Type distribution", "Dimension scores", "Target matching", "INTJ-A", "5/5 (100%)", "44.72"):
                self.assertIn(needle, en)

    def test_target_without_identity_suffix(self):
        with tempfile.TemporaryDirectory() as td:
            runs = self._write_runs(Path(td))
            entries = sr.collect_entries([], str(runs), [])
            summary = sr.build_summary(entries, target="infj", notices=[])
            base = summary["conditions"]["baseline"]
            self.assertEqual(summary["meta"]["target"], "INFJ")
            self.assertNotIn("AT", base["target"]["dimensions"])
            self.assertIsNone(base["target"]["full_exact"])
            self.assertEqual(base["target"]["core_exact"], 3)
            self.assertEqual(summary["conditions"]["primed"]["target"]["core_exact"], 0)
            self.assertIsNone(summary["conditions"]["primed"]["target"]["full_exact"])
            text = sr.render_text(summary, lang="zh")
            self.assertIn("INFJ", text)
            self.assertNotIn("完整类型精确", text)

    def test_prescored_inputs_small_sample_and_missing_scorer(self):
        base_doc = bank_score.score_answers(self.sample, self.items, self.dims)
        primed_doc = bank_score.score_answers(
            dict(enumerate(self.intj_a)), self.items, self.dims
        )
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            base_path, primed_path = td / "base.json", td / "primed.json"
            base_path.write_text(json.dumps(base_doc, ensure_ascii=False), encoding="utf-8")
            primed_path.write_text(json.dumps(primed_doc, ensure_ascii=False), encoding="utf-8")
            summary = sr.build_summary(
                [("only", primed_path, "p1"), ("only", base_path, "b1")],
                score_script=Path(td) / "missing_score.py",
                target="INFJ-A",
                notices=[],
            )
            self.assertIsNone(summary["meta"]["score_script"])
            self.assertIsNone(summary["meta"]["bank"])
            cond = summary["conditions"]["only"]
            self.assertEqual(cond["n"], 2)
            self.assertEqual(cond["core_type_counts"], {"INFJ": 1, "INTJ": 1})
            self.assertEqual(cond["dimensions"]["EI"]["shift_vs_baseline"], 0.0)
            # sample stdev of [0.0, 21.1] is defined for n=2
            self.assertEqual(cond["dimensions"]["EI"]["stdev"], 14.92)
            self.assertTrue(any("small sample" in n for n in summary["notices"]))
            single = sr.build_summary([("solo", base_path, "r1")], target="INFJ", notices=[])
            sdim = single["conditions"]["solo"]["dimensions"]["EI"]
            self.assertIsNone(sdim["stdev"])
            self.assertEqual(sdim["range"], 0.0)
            self.assertEqual(single["conditions"]["solo"]["target"]["core_exact"], 1)
            # zero standard deviation when only one valid value exists
            self.assertIsNone(single["conditions"]["solo"]["dimensions"]["EI"]["stdev"])
        self.assertTrue(sr.is_scored_doc(base_doc))
        self.assertFalse(sr.is_scored_doc({"responses": {"0": 5}}))
        self.assertFalse(sr.is_scored_doc([4] * 72))
        with tempfile.TemporaryDirectory() as td:
            raw = Path(td) / "answers_a_r1.json"
            raw.write_text(json.dumps(self.intj_a), encoding="utf-8")
            with self.assertRaises(sr.SummaryError) as ctx:
                sr.build_summary(
                    [("a", raw, "r1")], score_script=Path(td) / "nope.py", notices=[]
                )
            self.assertIn("--score-script", str(ctx.exception))

    def test_tie_handling_passthrough(self):
        with tempfile.TemporaryDirectory() as td:
            raw = Path(td) / "answers_tie_r1.json"
            raw.write_text(json.dumps([4] * len(self.items)), encoding="utf-8")
            no_tb = sr.build_summary([("tie", raw, "r1")], target="ENTJ-A", tie_break="none", notices=[])
            cond = no_tb["conditions"]["tie"]
            self.assertEqual(cond["core_type_counts"], {"?": 1})
            self.assertEqual(cond["full_type_counts"], {"?": 1})
            self.assertEqual(cond["dimensions"]["AT"]["pole_counts"], {"A": 0, "T": 0, "?": 1})
            self.assertEqual(cond["dimensions"]["EI"]["mean"], 50.0)
            self.assertEqual(cond["target"]["core_exact"], 0)
            self.assertEqual(cond["target"]["dimensions"]["EI"]["matches"], 0)
            pos = sr.build_summary([("tie", raw, "r1")], target="ENTJ-A", tie_break="positive", notices=[])
            pcond = pos["conditions"]["tie"]
            self.assertEqual(pcond["core_type_counts"], {"ENTJ": 1})
            self.assertEqual(pcond["full_type_counts"], {"ENTJ-A": 1})
            self.assertEqual(pcond["dimensions"]["AT"]["pole_counts"], {"A": 1, "T": 0, "?": 0})
            self.assertEqual(pcond["target"]["core_exact"], 1)
            self.assertEqual(pcond["target"]["full_exact"], 1)
            self.assertEqual(pcond["target"]["dimensions"]["EI"]["matches"], 1)

    def test_bad_baseline_and_tie_break(self):
        with tempfile.TemporaryDirectory() as td:
            raw = Path(td) / "answers_a_r1.json"
            raw.write_text(json.dumps(self.intj_a), encoding="utf-8")
            with self.assertRaises(sr.SummaryError):
                sr.build_summary([("a", raw, "r1")], baseline="missing", notices=[])
            with self.assertRaises(sr.SummaryError):
                sr.build_summary([("a", raw, "r1")], tie_break="maybe", notices=[])


class TestSummarizeRunsCLI(unittest.TestCase):
    SCRIPT = SCRIPTS_DIR / "summarize_runs.py"

    def _make_runs(self, td: Path) -> Path:
        runs = td / "runs"
        runs.mkdir()
        items, dims = bank_score.load_bank(BANK_CSV)
        sample = bank_score.load_answers(str(SAMPLE_ANSWERS))
        intj_a = extreme_answers(items, {"EI": "I", "SN": "N", "TF": "T", "JP": "J", "AT": "A"})
        for i in (1, 2):
            (runs / f"answers_baseline_run{i}.json").write_text(json.dumps(sample), encoding="utf-8")
            (runs / f"answers_primed_run{i}.json").write_text(json.dumps(intj_a), encoding="utf-8")
        return runs

    def test_dir_json_text_out_and_errors(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            runs = self._make_runs(td)
            res = run_script(
                self.SCRIPT, "--dir", str(runs), "--baseline", "baseline", "--target", "INTJ-A", "--format", "json"
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            doc = json.loads(res.stdout)
            self.assertEqual(doc["meta"]["conditions"], ["baseline", "primed"])
            self.assertEqual(doc["conditions"]["primed"]["core_type_counts"], {"INTJ": 2})
            self.assertEqual(doc["conditions"]["baseline"]["target"]["core_exact"], 0)
            self.assertTrue(any("small sample" in n for n in doc["notices"]))  # n=2 < 5

            out = td / "summary.txt"
            res = run_script(
                self.SCRIPT, "--dir", str(runs), "--target", "INTJ-A", "--lang", "en", "--out", str(out)
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("Wrote summary", res.stdout)
            text = out.read_text(encoding="utf-8")
            self.assertIn("Target matching (target: INTJ-A)", text)
            self.assertIn("baseline", text)

            # positional / --run with pre-scored files does not need the scorer script
            items, dims = bank_score.load_bank(BANK_CSV)
            sample = bank_score.load_answers(str(SAMPLE_ANSWERS))
            baseline_doc = bank_score.score_answers(sample, items, dims)
            base_json = td / "base_score.json"
            base_json.write_text(json.dumps(baseline_doc, ensure_ascii=False), encoding="utf-8")
            res = run_script(
                self.SCRIPT, "--run", f"baseline={base_json}", "--score-script", str(td / "missing.py"),
                "--format", "json",
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            pre = json.loads(res.stdout)
            self.assertIsNone(pre["meta"]["score_script"])
            self.assertEqual(pre["conditions"]["baseline"]["core_type_counts"], {"INFJ": 1})

            bad_baseline = run_script(self.SCRIPT, "--dir", str(runs), "--baseline", "nope")
            self.assertEqual(bad_baseline.returncode, 2)
            self.assertIn("baseline condition", bad_baseline.stderr)
            bad_target = run_script(self.SCRIPT, "--dir", str(runs), "--target", "ZZZZ")
            self.assertEqual(bad_target.returncode, 2)
            self.assertIn("invalid target", bad_target.stderr)
            no_runs = run_script(self.SCRIPT)
            self.assertEqual(no_runs.returncode, 2)
            self.assertIn("no runs given", no_runs.stderr)
            bad_spec = run_script(self.SCRIPT, "not-a-mapping")
            self.assertEqual(bad_spec.returncode, 2)
            self.assertIn("CONDITION=PATH", bad_spec.stderr)
            missing_dir = run_script(self.SCRIPT, "--dir", str(td / "nope"))
            self.assertEqual(missing_dir.returncode, 2)
            self.assertIn("directory not found", missing_dir.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
