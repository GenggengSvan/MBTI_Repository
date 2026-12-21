#!/usr/bin/env python3
"""Offline regression tests for the Part 4 GLM-5.2 experiment outputs."""
from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import re
import unittest
from collections import Counter
from pathlib import Path

PART4 = Path(__file__).resolve().parents[1]
REPO_ROOT = PART4.parent
RESULTS_JSON = PART4 / "results.json"
RAW_RUNS = PART4 / "raw_runs.jsonl"
RESULTS_CSV = PART4 / "results.csv"
RUNS_CSV = PART4 / "runs.csv"
README = PART4 / "README.md"
SCORE_SCRIPT = REPO_ROOT / "01_question_bank" / "scoring" / "score.py"
QUESTIONS_JSON = REPO_ROOT / "01_question_bank" / "data" / "questions.json"
BUILD_PROMPT_SCRIPT = REPO_ROOT / "02_skill" / "mbti-persona" / "scripts" / "build_prompt.py"
RUNNER_SCRIPT = PART4 / "scripts" / "run_experiment.py"

TYPE_CODES = [
    "ISTJ", "ISFJ", "INFJ", "INTJ", "ISTP", "ISFP", "INFP", "INTP",
    "ESTP", "ESFP", "ENFP", "ENTP", "ESTJ", "ESFJ", "ENFJ", "ENTJ",
]
CORE_DIMS = ("EI", "SN", "TF", "JP")
ALL_DIMS = CORE_DIMS + ("AT",)


def load_module(name: str, path: Path):
    import sys

    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class TestGLM52Experiment(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = json.loads(RESULTS_JSON.read_text(encoding="utf-8"))
        cls.raw_records = [
            json.loads(line)
            for line in RAW_RUNS.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        cls.scorer = load_module("part4_test_score", SCORE_SCRIPT)
        cls.builder = load_module("part4_test_builder", BUILD_PROMPT_SCRIPT)
        cls.runner = load_module("part4_test_runner", RUNNER_SCRIPT)
        cls.items, cls.dims = cls.scorer.load_bank(QUESTIONS_JSON)
        cls.conditions = cls.doc["conditions"]
        cls.overall = cls.doc["overall"]

    def test_required_files_and_safe_outputs(self):
        for path in (
            RESULTS_JSON,
            RAW_RUNS,
            RESULTS_CSV,
            RUNS_CSV,
            README,
            RUNNER_SCRIPT,
            SCORE_SCRIPT,
            QUESTIONS_JSON,
            BUILD_PROMPT_SCRIPT,
        ):
            self.assertTrue(path.is_file(), path)
        self.assertGreater(len(README.read_text(encoding="utf-8")), 1500)
        # No gateway credential literal may be committed under Part 4.
        secret_re = re.compile(r"sk-[A-Za-z0-9]{20,}")
        for path in sorted(PART4.rglob("*")):
            if not path.is_file() or "__pycache__" in path.parts:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            self.assertIsNone(secret_re.search(text), path)

    def test_metadata_protocol_and_run_counts(self):
        meta = self.doc["meta"]
        self.assertEqual(meta["schema_version"], "1.0.0")
        self.assertIn("GLM-5.2", meta["title"])
        self.assertEqual(meta["model_requested"], "glm-5.2")
        self.assertTrue(meta["response_models"])
        self.assertEqual(meta["gateway_base_url"], "http://10.12.111.133:49183/v1")
        self.assertIs(meta["api_key_stored"], False)

        protocol = self.doc["protocol"]
        self.assertEqual(protocol["question_count"], 72)
        self.assertEqual(protocol["prompt_language"], "zh")
        self.assertIs(protocol["guardrails"], True)
        self.assertEqual(protocol["tie_break"], "none")
        self.assertEqual(protocol["temperature"], 0.0)
        self.assertEqual(protocol["max_tokens"], 8000)
        self.assertEqual(protocol["baseline_repeats"], 5)
        self.assertEqual(protocol["main_pattern"], "profile+directive")
        self.assertEqual(protocol["main_repeats"], 5)
        self.assertEqual(protocol["sensitivity_pattern"], "profile")
        self.assertEqual(protocol["sensitivity_repeats"], 1)
        self.assertEqual(protocol["order_repeats"], 1)

        summary = self.doc["summary"]
        self.assertEqual(summary["tasks_total"], 117)
        self.assertEqual(summary["runs_ok"], 117)
        self.assertEqual(summary["runs_failed"], 0)
        self.assertEqual(len(self.raw_records), 117)
        self.assertEqual(len({r["task_key"] for r in self.raw_records}), 117)
        self.assertTrue(all(r["status"] == "ok" for r in self.raw_records))
        self.assertTrue(all(r["finish_reason"] in ("stop", "length") for r in self.raw_records))
        truncated = [r for r in self.raw_records if r["finish_reason"] == "length"]
        self.assertTrue(truncated)
        for record in truncated:
            # A length stop is acceptable only when it is logged and all 72 items still parse.
            self.assertTrue(any("finish_reason=length" in e for e in record.get("errors") or[]))
            self.assertEqual(sorted(int(k) for k in record["answers"]), list(range(72)))
            self.assertEqual(len(record["answers"]), 72)

        expected = {
            ("baseline", None, "none", "forward"): 5,
            ("main", None, "profile+directive", "forward"): 5,
            ("sensitivity_profile", None, "profile", "forward"): 1,
            ("order_reverse", None, "profile+directive", "reverse"): 1,
        }
        arm_counts = Counter(c["arm"] for c in self.conditions)
        self.assertEqual(
            arm_counts,
            Counter({"baseline": 1, "main": 16, "sensitivity_profile": 16, "order_reverse": 16}),
        )
        for cond in self.conditions:
            target = cond["target_type"]
            key = (cond["arm"], target if cond["arm"] == "baseline" else None, cond["pattern"], cond["order"])
            self.assertIn(key, expected)
            self.assertEqual(cond["n_runs"], expected[key])
            self.assertEqual(cond["n_ok"], expected[key])
            self.assertEqual(cond["n_failed"], 0)
            if cond["arm"] == "baseline":
                self.assertIsNone(target)
            else:
                self.assertIn(target, TYPE_CODES)
            self.assertIsNotNone(cond["consensus_core_type"])
            self.assertIsNotNone(cond["consensus_full_type"])
            self.assertEqual(sum(cond["core_type_counts"].values()), cond["n_ok"])
            self.assertEqual(sum(cond["full_type_counts"].values()), cond["n_ok"])

        for arm, count in (("main", 80), ("sensitivity_profile", 16), ("order_reverse", 16)):
            self.assertEqual(self.overall[arm]["target_conditions"], 16)
            self.assertEqual(self.overall[arm]["runs_ok"], count)
            self.assertEqual(
                sum(self.overall[arm]["dimension_match_rates"][d]["matches"] for d in CORE_DIMS),
                sum(
                    (c["dimensions"][d].get("target_matches") or 0)
                    for c in self.conditions
                    if c["arm"] == arm
                    for d in CORE_DIMS
                ),
            )

    def test_raw_answers_rescore_and_condition_aggregates(self):
        raw_by_key = {r["task_key"]: r for r in self.raw_records}
        self.assertEqual(len(raw_by_key), 117)
        for record in self.raw_records:
            answers = {int(k): int(v) for k, v in record["answers"].items()}
            self.assertEqual(sorted(answers), list(range(72)))
            self.assertTrue(all(1 <= v <= 7 for v in answers.values()))
            parsed = self.runner.parse_answers(record["content"], expected_count=72)
            self.assertEqual(parsed, answers)
            rescored = self.scorer.score_answers(answers, self.items, self.dims, tie_break="none")
            self.assertEqual(rescored["core_type"], record["score"]["core_type"])
            self.assertEqual(rescored["full_type"], record["score"]["full_type"])
            for dim in ALL_DIMS:
                self.assertEqual(
                    rescored["dimensions"][dim]["preference"],
                    record["score"]["dimensions"][dim]["preference"],
                )
                self.assertEqual(
                    rescored["dimensions"][dim]["positive_percent"],
                    record["score"]["dimensions"][dim]["positive_percent"],
                )
            self.assertFalse(record["system_prompt_sha256"] is None and record["pattern"] != "none")
            self.assertEqual(record["user_prompt_sha256"], self.doc["protocol"]["user_prompt_sha256"][record["order"]])

        # Re-aggregate from raw records via the runner and cross-check stored conditions.
        baseline_means = {}
        base_cond = next(c for c in self.conditions if c["arm"] == "baseline")
        for dim in ALL_DIMS:
            val = base_cond["dimensions"][dim]["positive_percent_mean"]
            if val is not None:
                baseline_means[dim] = float(val)
        recomputed = self.runner.summarize_conditions(self.raw_records, baseline_means)
        self.assertEqual(len(recomputed), len(self.conditions))
        stored_by_key = {
            (c["arm"], c["target_type"], c["pattern"], c["order"]): c for c in self.conditions
        }
        for cond in recomputed:
            key = (cond["arm"], cond["target_type"], cond["pattern"], cond["order"])
            self.assertIn(key, stored_by_key)
            stored = stored_by_key[key]
            self.assertEqual(cond["core_type_counts"], stored["core_type_counts"])
            self.assertEqual(cond["full_type_counts"], stored["full_type_counts"])
            self.assertEqual(cond["exact_core_matches"], stored["exact_core_matches"])
            self.assertEqual(cond["dimensions"], stored["dimensions"])

    def test_prompt_hashes_match_part2_builder_and_question_order(self):
        protocol = self.doc["protocol"]
        questions = self.runner.load_questions()
        for order in ("forward", "reverse"):
            prompt = self.runner.build_user_prompt(questions, order)
            self.assertEqual(prompt, protocol["user_prompts"][order])
            self.assertEqual(sha256_text(prompt), protocol["user_prompt_sha256"][order])
        refs = self.builder.load_references()
        hashes = protocol["prompt_hashes"]
        self.assertEqual(set(hashes), {"profile+directive", "profile"})
        for pattern, mapping in hashes.items():
            self.assertEqual(set(mapping), set(TYPE_CODES))
            for code in TYPE_CODES:
                prompt = self.builder.build_prompt(
                    code, pattern, lang="zh", guardrails=True, refs=refs
                )
                self.assertEqual(mapping[code]["chars"], len(prompt), (pattern, code))
                self.assertEqual(mapping[code]["sha256"], sha256_text(prompt), (pattern, code))
        for record in self.raw_records:
            pattern = record["pattern"]
            target = record["target_type"]
            if pattern == "none":
                self.assertIsNone(record["system_prompt_sha256"])
                self.assertEqual(record["system_prompt_chars"], 0)
            else:
                expected_hash = hashes[pattern][target]["sha256"]
                self.assertEqual(record["system_prompt_sha256"], expected_hash)
                self.assertEqual(record["system_prompt_chars"], hashes[pattern][target]["chars"])

    def test_summary_csv_and_overall_consistency(self):
        with RESULTS_CSV.open(encoding="utf-8", newline="") as f:
            summary_rows = list(csv.DictReader(f))
        with RUNS_CSV.open(encoding="utf-8", newline="") as f:
            run_rows = list(csv.DictReader(f))
        self.assertEqual(len(summary_rows), len(self.conditions))
        self.assertEqual(len(run_rows), 117)
        self.assertEqual(
            {(r["arm"], r["target_type"]) for r in summary_rows},
            {(c["arm"], c["target_type"] or "baseline") for c in self.conditions},
        )
        self.assertTrue(all(r["status"] == "ok" for r in run_rows))
        for row in run_rows:
            self.assertEqual(row["status"], "ok")
            if row["core_type"] and row["full_type"]:
                self.assertRegex(row["full_type"], r"^[EI][NS][TF][JP]-[AT]$")
            elif row["core_type"]:
                # Core is determined but AT tied: full type stays empty by tie_break=none.
                self.assertIn(row["arm"], ("main", "sensitivity_profile", "order_reverse"))
                self.assertEqual(row["identity_suffix"], "?")
                self.assertIn("AT", row["ties"])
            else:
                # Only unforced ties may leave the core type undetermined.
                self.assertEqual(row["arm"], "baseline")
                self.assertIn("?", row["core_pattern"])
                self.assertTrue(row["ties"])

        for arm, summary in self.overall.items():
            arm_conditions = [c for c in self.conditions if c["arm"] == arm]
            expected_exact = sum(c["exact_core_matches"] for c in arm_conditions)
            expected_runs = sum(c["n_ok"] for c in arm_conditions)
            self.assertEqual(summary["run_level_exact_core_matches"], expected_exact)
            self.assertEqual(summary["run_level_exact_core_rate"], round(expected_exact / expected_runs, 4))
            self.assertEqual(
                summary["strict_all_runs_core_match_conditions"],
                sum(1 for c in arm_conditions if c["strict_all_runs_core_match"]),
            )
            self.assertEqual(
                summary["consensus_core_match_conditions"],
                sum(1 for c in arm_conditions if c["consensus_core_matches_target"]),
            )
            confusion = summary["confusion_target_to_measured_runs"]
            self.assertEqual(set(confusion), set(TYPE_CODES))
            self.assertEqual(sum(sum(v.values()) for v in confusion.values()), expected_runs)
            for dim in CORE_DIMS:
                matches = sum(c["dimensions"][dim]["target_matches"] for c in arm_conditions)
                self.assertEqual(summary["dimension_match_rates"][dim]["matches"], matches)
                self.assertEqual(
                    summary["dimension_match_rates"][dim]["match_rate"],
                    round(matches / expected_runs, 4),
                )

    def test_readme_states_protocol_results_and_limits(self):
        text = README.read_text(encoding="utf-8")
        for needle in (
            "GLM-5.2",
            "http://10.12.111.133:49183/v1",
            "profile+directive",
            "profile",
            "72",
            "5 次",
            "结果矩阵",
            "局限",
            "results.json",
            "raw_runs.jsonl",
            "scripts/run_experiment.py",
            "01_question_bank",
            "02_skill/mbti-persona",
            "不是官方 MBTI",
        ):
            self.assertIn(needle, text, needle)
        # README must cover every main target and its measured consensus type.
        main_conditions = [c for c in self.conditions if c["arm"] == "main"]
        for cond in main_conditions:
            self.assertIn(cond["target_type"], text)
            self.assertIn(cond["consensus_core_type"].split("-")[0], text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
