#!/usr/bin/env python3
"""Tests for Part 3 research findings: files, cards, links, boundaries, and JSON consistency."""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
PART3 = Path(__file__).resolve().parents[1]
PAPERS = PART3 / "papers"
FINDINGS = PART3 / "findings.json"
SOURCES_MD = REPO_ROOT / "02_skill" / "mbti-persona" / "references" / "sources.md"
PATTERNS_MD = REPO_ROOT / "02_skill" / "mbti-persona" / "references" / "prompt-patterns.md"

SOURCE_IDS = [f"S{i}" for i in range(1, 14)]
CORE_DOCS = (
    "personality-by-domain.md",
    "prompt-control-and-model-differences.md",
    "methodology-and-limitations.md",
)
CARD_HEADINGS = (
    "## 证据级别与题录",
    "## 研究设定",
    "## 关键结果（数值）",
    "## 人格/类型与任务表现",
    "## 提示控制与模型差异",
    "## 局限与不能推出什么",
    "## 关联与延伸阅读",
)
# id: (evidence_level, evidence_label, peer_reviewed, full_text_checked)
EXPECTED_EVIDENCE = {
    "S1": ("preprint_fulltext", "预印本全文", False, True),
    "S2": ("peer_reviewed_fulltext", "同行评审全文", True, True),
    "S3": ("preprint_fulltext", "预印本全文", False, True),
    "S4": ("peer_reviewed_fulltext", "同行评审全文", True, True),
    "S5": ("peer_reviewed_fulltext", "同行评审全文", True, True),
    "S6": ("peer_reviewed_fulltext", "同行评审全文", True, True),
    "S7": ("peer_reviewed_fulltext", "同行评审全文", True, True),
    "S8": ("peer_reviewed_fulltext", "同行评审全文", True, True),
    "S9": ("peer_reviewed_fulltext", "同行评审全文", True, True),
    "S10": ("preprint_fulltext", "预印本全文", False, True),
    "S11": ("peer_reviewed_fulltext", "同行评审全文", True, True),
    "S12": ("abstract_only", "摘要级（仅摘要）", True, False),
    "S13": ("extension_reading_assessment", "延伸阅读（测评系统，非提示控制证据）", False, True),
}
EVIDENCE_IDS = {
    "peer_reviewed_fulltext": "同行评审全文",
    "preprint_fulltext": "预印本全文",
    "abstract_only": "摘要级（仅摘要）",
    "extension_reading_assessment": "延伸阅读（测评系统，非提示控制证据）",
}
LINK_RE = re.compile(r"(?<!!)\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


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
    anchors = set(re.findall(r'<a\s+(?:id|name)="([^"]+)"', text))
    for line in text.splitlines():
        match = re.match(r"^(#{1,6})\s+(.*?)\s*$", line)
        if match:
            anchors.add(github_slug(match.group(2)))
    return anchors


def bracket_refs(text: str) -> set:
    return {int(value) for value in re.findall(r"\[S(\d+)\]", text)}


def mentioned_ids(text: str) -> set:
    bracket = bracket_refs(text)
    bare = {int(value) for value in re.findall(r"(?<![A-Za-z0-9])S(\d+)(?![0-9])", text)}
    return bracket | bare


class TestPart3Findings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = json.loads(FINDINGS.read_text(encoding="utf-8"))
        cls.json_text = json.dumps(cls.doc, ensure_ascii=False)
        cls.sources = {item["id"]: item for item in cls.doc["sources"]}
        cls.readme = (PART3 / "README.md").read_text(encoding="utf-8")
        cls.core = {
            name: (PART3 / name).read_text(encoding="utf-8") for name in CORE_DOCS
        }
        cls.cards = {
            sid: (PAPERS / f"{sid}.md").read_text(encoding="utf-8") for sid in SOURCE_IDS
        }
        cls.md_files = sorted(PART3.rglob("*.md"))
        cls.domain_rows = {row["id"]: row for row in cls.doc["domain_matrix"]}
        cls.control_rows = {
            row["id"]: row for row in cls.doc["prompt_control_matrix"]
        }

    def test_required_files_exist_and_are_substantial(self):
        for rel in (
            "README.md",
            "personality-by-domain.md",
            "prompt-control-and-model-differences.md",
            "methodology-and-limitations.md",
            "findings.json",
            "tests/test_findings.py",
        ):
            self.assertTrue((PART3 / rel).is_file(), rel)
        for sid in SOURCE_IDS:
            self.assertTrue((PAPERS / f"{sid}.md").is_file(), sid)
            self.assertGreater(len(self.cards[sid]), 500, sid)
        for name, text in self.core.items():
            self.assertGreater(len(text), 2000, name)
        self.assertGreaterEqual(len(self.md_files), 17)

    def test_json_schema_and_cross_references(self):
        for key in (
            "meta",
            "sources",
            "domain_matrix",
            "prompt_control_matrix",
            "type_rankings",
            "key_takeaways",
            "caveats",
            "special_handling",
            "update_policy",
        ):
            self.assertIn(key, self.doc, key)

        meta = self.doc["meta"]
        self.assertEqual(meta["schema_version"], "1.0.0")
        self.assertEqual(meta["license"], "MIT")
        self.assertIn("MBTI_Repository Contributors", meta["copyright"])
        self.assertEqual(meta["source_index"], "02_skill/mbti-persona/references/sources.md")
        for rel in meta["documents"].values():
            self.assertTrue((REPO_ROOT / rel).is_file(), rel)
        levels = {item["id"]: item["label"] for item in meta["evidence_levels"]}
        self.assertEqual(levels, EVIDENCE_IDS)
        for item in meta["evidence_levels"]:
            self.assertTrue(item["description"].strip(), item["id"])

        self.assertEqual([item["id"] for item in self.doc["sources"]], SOURCE_IDS)
        required_source_keys = {
            "id", "short_name", "title", "authors", "year", "venue", "venue_type",
            "peer_reviewed", "full_text_checked", "evidence_level", "evidence_label",
            "card", "source_anchor", "topics", "tasks", "models", "prompt_methods",
            "key_findings", "limitations", "in_prompt_control_matrix", "in_domain_matrix",
        }
        for sid in SOURCE_IDS:
            source = self.sources[sid]
            for key in required_source_keys:
                self.assertIn(key, source, (sid, key))
            level, label, peer, full = EXPECTED_EVIDENCE[sid]
            self.assertEqual(source["evidence_level"], level, sid)
            self.assertEqual(source["evidence_label"], label, sid)
            self.assertIs(source["peer_reviewed"], peer, sid)
            self.assertIs(source["full_text_checked"], full, sid)
            self.assertEqual(
                source["card"], f"03_research_findings/papers/{sid}.md", sid
            )
            self.assertEqual(
                source["source_anchor"],
                f"02_skill/mbti-persona/references/sources.md#{sid.lower()}",
                sid,
            )
            self.assertTrue(source["key_findings"], sid)
            self.assertTrue(source["limitations"], sid)
            if sid in {f"S{i}" for i in range(1, 12)}:
                self.assertIs(source["in_prompt_control_matrix"], True, sid)
                self.assertIs(source["in_domain_matrix"], True, sid)
            else:
                self.assertIs(source["in_prompt_control_matrix"], False, sid)
                self.assertIs(source["in_domain_matrix"], False, sid)

        valid_ids = set(SOURCE_IDS)
        allowed_patterns = {f"T{i}" for i in range(9)}
        self.assertEqual(len(self.doc["domain_matrix"]), 11)
        self.assertEqual(len(self.domain_rows), 11)
        for row in self.doc["domain_matrix"]:
            for key in (
                "id", "domain", "sources", "supported_tendency", "key_results",
                "caveats", "universal_best_type_supported",
            ):
                self.assertIn(key, row, row.get("id"))
            self.assertTrue(row["sources"], row["id"])
            self.assertTrue(set(row["sources"]) <= valid_ids, row["id"])
            self.assertIs(row["universal_best_type_supported"], False, row["id"])

        self.assertEqual(len(self.doc["prompt_control_matrix"]), 8)
        self.assertEqual(len(self.control_rows), 8)
        for row in self.doc["prompt_control_matrix"]:
            for key in (
                "id", "method", "t_patterns", "sources", "effect_summary",
                "boundary", "evidence_strength",
            ):
                self.assertIn(key, row, row.get("id"))
            self.assertTrue(row["sources"], row["id"])
            self.assertTrue(set(row["sources"]) <= valid_ids, row["id"])
            self.assertTrue(set(row["t_patterns"]) <= allowed_patterns, row["id"])
            for sid in row.get("background_sources",[]):
                self.assertIn(sid, valid_ids, row["id"])

        ranking = self.doc["type_rankings"]
        self.assertIs(ranking["universal_best_type_supported"], False)
        for item in ranking["conditional_observations"]:
            self.assertIn(item["source"], valid_ids)
        self.assertTrue(self.doc["key_takeaways"])
        self.assertTrue(self.doc["caveats"])
        self.assertEqual(
            self.doc["update_policy"]["test_commands"],
            [
                "python3 01_question_bank/tests/test_score.py",
                "python3 02_skill/mbti-persona/tests/test_skill.py",
                "python3 03_research_findings/tests/test_findings.py",
            ],
        )

    def test_cards_have_required_sections_and_evidence_labels(self):
        for sid in SOURCE_IDS:
            card = self.cards[sid]
            self.assertTrue(card.startswith(f"# [{sid}]"), sid)
            positions = [card.find(heading) for heading in CARD_HEADINGS]
            for heading, position in zip(CARD_HEADINGS, positions):
                self.assertGreaterEqual(position, 0, f"{sid}: missing {heading}")
            self.assertEqual(positions, sorted(positions), sid)
            label = self.sources[sid]["evidence_label"]
            self.assertIn(f"- **证据级别**：{label}", card, sid)
            self.assertIn(f"sources.md#{sid.lower()}", card, sid)

    def test_core_docs_cover_all_sources(self):
        for name, text in {"README.md": self.readme, **self.core}.items():
            missing = set(range(1, 14)) - mentioned_ids(text)
            self.assertFalse(missing, f"{name}: missing S{missing}")
            for sid in SOURCE_IDS:
                self.assertIn(f"papers/{sid}.md", self.readme, sid)
        allowed = set(range(1, 14))
        for name, text in self.core.items():
            extra = bracket_refs(text) - allowed
            self.assertFalse(extra, f"{name}: out-of-range citations {extra}")
        for sid, card in self.cards.items():
            extra = bracket_refs(card) - allowed
            self.assertFalse(extra, f"{sid}: out-of-range citations {extra}")
        # README's update instructions mention the next source id; core docs stay at S1-S13.
        self.assertTrue(bracket_refs(self.readme) <= set(range(1, 15)))
        self.assertIn("原创中文综合", self.readme)
        self.assertIn("MIT", self.doc["meta"]["license"])

    def test_s12_abstract_only_boundaries(self):
        card = self.cards["S12"]
        self.assertNotIn("%", card)
        self.assertNotIn("％", card)
        for needle in (
            "摘要级（仅摘要）",
            "未获取或未核查全文",
            "无可用数值",
            "不作推测",
            "one-shot",
        ):
            self.assertIn(needle, card)
        source = self.sources["S12"]
        self.assertIs(source["in_prompt_control_matrix"], False)
        self.assertIs(source["in_domain_matrix"], False)
        handling = self.doc["special_handling"]["S12"]
        self.assertIs(handling["full_text_obtained"], False)
        self.assertIs(handling["numeric_results_claimed"], False)
        self.assertIs(handling["in_prompt_control_matrix"], False)
        self.assertIs(handling["in_domain_matrix"], False)
        self.assertIs(handling["card_contains_percent_sign"], False)
        for row in self.doc["prompt_control_matrix"]:
            self.assertNotIn("S12", row["sources"], row["id"])
            # S12 may only appear as clearly non-numeric background.
            self.assertTrue(
                set(row.get("background_sources",[])) <= {"S12"}, row["id"]
            )
        for row in self.doc["domain_matrix"]:
            self.assertNotIn("S12", row["sources"], row["id"])
            self.assertNotIn("S12", row.get("extension_only_sources",[]), row["id"])
        self.assertNotIn("S12", json.dumps(self.doc["type_rankings"], ensure_ascii=False))

    def test_s13_extension_only_and_not_domain_or_control_evidence(self):
        card = self.cards["S13"]
        for needle in (
            "延伸阅读（测评系统，非提示控制证据）",
            "不把它纳入提示控制矩阵",
            "不研究领域任务表现",
            "不进入提示控制证据",
        ):
            self.assertIn(needle, card)
        source = self.sources["S13"]
        self.assertIs(source["in_prompt_control_matrix"], False)
        self.assertIs(source["in_domain_matrix"], False)
        handling = self.doc["special_handling"]["S13"]
        self.assertIs(handling["used_as_prompt_control_evidence"], False)
        self.assertIs(handling["in_prompt_control_matrix"], False)
        self.assertIs(handling["in_domain_matrix"], False)
        self.assertEqual(handling["domain_matrix_role"], "extension_only_sources")
        self.assertIs(handling["used_as_domain_evidence"], False)
        self.assertIs(handling["in_capability_ranking"], False)
        self.assertIs(handling["used_in_prompt_templates"], False)

        # S13 must never count as a domain source or a prompt-control source.
        for row in self.doc["prompt_control_matrix"]:
            self.assertNotIn("S13", row["sources"], row["id"])
            self.assertNotIn("S13", row.get("background_sources",[]), row["id"])
        for row in self.doc["domain_matrix"]:
            self.assertNotIn("S13", row["sources"], row["id"])
            if "extension_only_sources" in row:
                self.assertEqual(row["id"], "self_report_and_assessment")
                self.assertEqual(row["extension_only_sources"], ["S13"])
        self.assertNotIn("S13", json.dumps(self.doc["type_rankings"], ensure_ascii=False))

        self_report = self.domain_rows["self_report_and_assessment"]
        self.assertEqual(self_report["sources"], ["S9"])
        self.assertEqual(self_report["extension_only_sources"], ["S13"])
        self.assertIn("不计入领域证据", self_report["extension_note"])
        self.assertIn("不是领域能力排名或提示控制证据", self_report["extension_note"])
        self.assertIn("S9", self_report["supported_tendency"])
        self.assertNotIn("S13", self_report["supported_tendency"])
        for row_id, row in self.domain_rows.items():
            if row_id != "self_report_and_assessment":
                self.assertNotIn("extension_only_sources", row, row_id)

        # Prose matrices keep S13 out of the evidence tables, with an explicit extension note.
        domain_text = self.core["personality-by-domain.md"]
        match = re.search(r"## 2\. 领域矩阵（总表）(.*?)> \*\*延伸阅读", domain_text, re.S)
        self.assertIsNotNone(match)
        self.assertNotIn("S13", match.group(1))
        self.assertIn("extension_only_sources", domain_text)
        self.assertIn("不计入领域证据", domain_text)
        control_text = self.core["prompt-control-and-model-differences.md"]
        match = re.search(r"## 1\. 提示控制方式矩阵(.*?)## 2\.", control_text, re.S)
        self.assertIsNotNone(match)
        self.assertNotIn("S13", match.group(1))
        self.assertIn("不进入本页的控制证据矩阵", control_text)
        methodology_text = self.core["methodology-and-limitations.md"]
        self.assertIn("extension_only_sources", methodology_text)
        self.assertIn("S13 不进入提示控制矩阵", methodology_text)

        # MHC Table 4 values vs Table 5 contextual reporting must stay distinguished.
        for needle in (
            "Table 4",
            "Table 5",
            ".838",
            ".920",
            ".797",
            ".759",
            "84%/87%/86%/81%",
            "不能当作同一实验设置下的统一 ACC/F1 口径",
            "不是测评工具的临床/心理测量验证",
        ):
            self.assertIn(needle, card, needle)
        s13_findings = " ".join(source["key_findings"])
        for needle in (".838", ".920", ".797", ".759", "84%/87%/86%/81%", "Table 4", "Table 5"):
            self.assertIn(needle, s13_findings, needle)

    def test_s4_s5_s11_reconciliations_and_no_stale_claims(self):
        all_text = "\n".join(
            [self.json_text, self.readme, *self.core.values(), *self.cards.values()]
        )
        for stale in (
            "除 N 外",
            "几乎最强",
            "多数维度最强",
            "多数维度最好",
            "逐行核对为 4/7",
            "Table 4 仅 4/7",
            "−0.02 到 0.39",
            "-0.02 到 0.39",
            "0.02 到 0.39",
        ):
            self.assertNotIn(stale, all_text, stale)

        # S4: Table 4 5/7 under 74.9 vs 4/7 under 81.0; prose 3.8%-12.9% not reproducible.
        s4_limitations = " ".join(self.sources["S4"]["limitations"])
        for needle in (
            "74.9%",
            "81.0%",
            "5/7",
            "4/7",
            "3.8%–12.9%",
            "+0.7 至 +5.0 个百分点",
            "总体 −1.9 至 +5.0 个百分点",
            "+0.7 至 +2.8 个百分点",
            "总体 −1.9 至 +2.8 个百分点",
            "+6.3 至 +13.8 个百分点",
        ):
            self.assertIn(needle, s4_limitations, needle)
        for doc_text in (
            self.cards["S4"],
            self.core["personality-by-domain.md"],
            self.core["methodology-and-limitations.md"],
        ):
            for needle in (
                "74.9%",
                "81.0%",
                "5/7",
                "4/7",
                "3.8%–12.9%",
                "总体 −1.9 至 +5.0 个百分点",
                "总体 −1.9 至 +2.8 个百分点",
            ):
                self.assertIn(needle, doc_text, needle)
        self.assertIn("Table 4", self.domain_rows["code_generation"]["caveats"])
        self.assertIn("81.0%", self.domain_rows["code_generation"]["caveats"])

        # S5: PALETTE+Prompt is highest on all 8 dimensions for both Qwen and Mistral.
        s5_findings = " ".join(self.sources["S5"]["key_findings"])
        for needle in ("八维", "均为表中最高", ".826", ".823", "Mistral", "Qwen"):
            self.assertIn(needle, s5_findings, needle)
        self.assertIn(
            "PALETTE + Prompt 在两个模型的八维上均为表中最高",
            self.cards["S5"],
        )
        for doc_text in (
            self.cards["S5"],
            self.core["personality-by-domain.md"],
            self.core["prompt-control-and-model-differences.md"],
            self.readme,
        ):
            self.assertIn("八维", doc_text)
            self.assertIn(".826", doc_text)
            self.assertIn(".823", doc_text)
        empathic = self.domain_rows["empathic_dialogue_target_expression"]
        self.assertIn("八维", empathic["supported_tendency"])
        self.assertIn(".826", empathic["key_results"])
        self.assertIn(".823", empathic["key_results"])
        control = self.control_rows["parameter_editing_training"]
        self.assertIn("八维", control["effect_summary"])
        self.assertIn(".826", control["effect_summary"])
        self.assertIn(".823", control["effect_summary"])

        # S11: similarity correlations range from -0.28 to 0.39, with model attribution.
        s11_findings = " ".join(self.sources["S11"]["key_findings"])
        for needle in (
            "提示-问题相似度相关整体弱且不一致，范围 −0.28 到 0.39",
            "最高 0.39 在 Qwen2.5-7B",
            "最低 −0.28 在 Llama3-70B",
            "绝对值最小 −0.02 在 Qwen2.5-72B",
        ):
            self.assertIn(needle, s11_findings, needle)
        for needle in (
            "−0.28 到 0.39",
            "最高 0.39（Qwen2.5-7B）",
            "最低 −0.28（Llama3-70B）",
            "绝对值最小 −0.02（Qwen2.5-72B）",
        ):
            self.assertIn(needle, self.cards["S11"], needle)
        for needle in (
            "−0.28 到 0.39",
            "最高 0.39 在 Qwen2.5-7B",
            "最低 −0.28 在 Llama3-70B",
            "绝对值最小 −0.02 在 Qwen2.5-72B",
        ):
            self.assertIn(needle, self.core["personality-by-domain.md"], needle)
        self.assertIn(
            "−0.28 到 0.39", self.domain_rows["factual_qa"]["key_results"]
        )

    def test_relative_links_and_anchors_resolve(self):
        self.assertTrue(SOURCES_MD.is_file())
        self.assertTrue(PATTERNS_MD.is_file())
        source_anchors = anchors_for(SOURCES_MD)
        pattern_anchors = anchors_for(PATTERNS_MD)
        for i in range(1, 14):
            self.assertIn(f"s{i}", source_anchors)
        for i in range(9):
            self.assertIn(f"t{i}", pattern_anchors)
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
                where = md.relative_to(PART3)
                self.assertTrue(target_path.exists(), f"{where}: broken link target {target!r}")
                if fragment is not None:
                    self.assertTrue(target_path.is_file(), f"{where}: fragment on non-file {target!r}")
                    self.assertIn(
                        fragment,
                        anchors_for(target_path),
                        f"{where}: missing anchor #{fragment} in {target_path.name}",
                    )

    def test_part3_cross_links_present_in_repo_entry_docs(self):
        for rel in (
            "README.md",
            "THIRD_PARTY_NOTICES.md",
            "02_skill/README.md",
            "02_skill/mbti-persona/SKILL.md",
            "02_skill/mbti-persona/references/sources.md",
        ):
            text = (REPO_ROOT / rel).read_text(encoding="utf-8")
            self.assertIn("03_research_findings/README.md", text, rel)
            self.assertIn("第三部分", text, rel)

    def test_no_placeholder_tokens(self):
        tokens = [
            "TO" + "DO",
            "FIX" + "ME",
            "T" + "BD",
            "PLACE" + "HOLDER",
            "LOREM" + " IPSUM",
        ]
        files = list(PART3.rglob("*.md")) + [FINDINGS]
        for path in files:
            text = path.read_text(encoding="utf-8")
            for token in tokens:
                self.assertNotIn(token, text, f"{path.relative_to(PART3)} contains {token!r}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
