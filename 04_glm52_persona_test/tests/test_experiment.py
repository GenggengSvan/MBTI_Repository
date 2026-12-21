#!/usr/bin/env python3
"""Offline regression tests for the Part 4 multi-model experiment outputs."""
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
README = PART4 / "README.md"
SCORE_SCRIPT = REPO_ROOT / "01_question_bank" / "scoring" / "score.py"
QUESTIONS_JSON = REPO_ROOT / "01_question_bank" / "data" / "questions.json"
BUILD_PROMPT_SCRIPT = REPO_ROOT / "02_skill" / "mbti-persona" / "scripts" / "build_prompt.py"
TYPE_PROMPTS_JSON = REPO_ROOT / "02_skill" / "mbti-persona" / "references" / "type_prompts_zh.json"
RUNNER_SCRIPT = PART4 / "scripts" / "run_experiment.py"
RUNNER_TEST = PART4 / "tests" / "test_experiment.py"

TYPE_CODES = [
    "ISTJ", "ISFJ", "INFJ", "INTJ", "ISTP", "ISFP", "INFP", "INTP",
    "ESTP", "ESFP", "ENFP", "ENTP", "ESTJ", "ESFJ", "ENFJ", "ENTJ",
]
CORE_DIMS = ("EI", "SN", "TF", "JP")
ALL_DIMS = CORE_DIMS + ("AT",)

MODEL_SPECS = {
    "glm-5.2": {
        "dir": PART4,
        "title_contains": "GLM-5.2",
        "response_models": ["glm-5.2", "glm-5.2-3rd"],
        "response_counts": {"glm-5.2": 31, "glm-5.2-3rd": 86},
        "total_attempts": 118,
        "retry_count": 1,
        "length_count": 1,
        "distinct_core": 16,
        "distinct_full": 20,
        "undetermined_full": 2,
    },
    "glm-5.3": {
        "dir": PART4 / "models" / "glm-5.3",
        "title_contains": "GLM-5.3",
        "response_models": ["glm-5.3", "glm-5.3-3rd"],
        "response_counts": {"glm-5.3": 55, "glm-5.3-3rd": 62},
        "total_attempts": 118,
        "retry_count": 1,
        "length_count": 0,
        "distinct_core": 16,
        "distinct_full": 18,
        "undetermined_full": 3,
    },
    "deepseek-v4.1-flash-1214": {
        "dir": PART4 / "models" / "deepseek-v4.1-flash-1214",
        "title_contains": "DeepSeek-V4.1-Flash-1214",
        "response_models": ["deepseek-v4.1-flash-1214", "deepseek-v4.1-flash-1214-3rd"],
        "response_counts": {
            "deepseek-v4.1-flash-1214": 48,
            "deepseek-v4.1-flash-1214-3rd": 69,
        },
        "total_attempts": 117,
        "retry_count": 0,
        "length_count": 0,
        "distinct_core": 15,
        "distinct_full": 17,
        "undetermined_full": 0,
    },
}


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


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class TestPart4MultiModelExperiment(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scorer = load_module("part4_test_score", SCORE_SCRIPT)
        cls.builder = load_module("part4_test_builder", BUILD_PROMPT_SCRIPT)
        cls.runner = load_module("part4_test_runner", RUNNER_SCRIPT)
        cls.items, cls.dims = cls.scorer.load_bank(QUESTIONS_JSON)
        cls.models = {}
        for model, spec in MODEL_SPECS.items():
            d = spec["dir"]
            doc = json.loads((d / "results.json").read_text(encoding="utf-8"))
            records = [
                json.loads(line)
                for line in (d / "raw_runs.jsonl").read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
            cls.models[model] = {
                "dir": d,
                "doc": doc,
                "records": records,
                "conditions": doc["conditions"],
                "overall": doc["overall"],
            }

    def _condition(self, model: str, arm: str, target: str | None):
        conditions = self.models[model]["conditions"]
        matches = [
            c for c in conditions
            if c["arm"] == arm and c["target_type"] == target
        ]
        self.assertEqual(len(matches), 1, (model, arm, target))
        return matches[0]

    def _assert_consensus_shape(self, counts, consensus, label):
        if set(counts) == {"?"}:
            self.assertIsNone(consensus, label)
        else:
            self.assertIsNotNone(consensus, label)

    def test_required_files_and_safe_outputs(self):
        for path in (
            README,
            RUNNER_SCRIPT,
            RUNNER_TEST,
            SCORE_SCRIPT,
            QUESTIONS_JSON,
            BUILD_PROMPT_SCRIPT,
            TYPE_PROMPTS_JSON,
        ):
            self.assertTrue(path.is_file(), path)
        self.assertGreater(len(README.read_text(encoding="utf-8")), 4000)

        for model, spec in MODEL_SPECS.items():
            d = spec["dir"]
            for name in ("results.json", "results.csv", "runs.csv", "raw_runs.jsonl"):
                self.assertTrue((d / name).is_file(), (model, name))
            self.assertIs(self.models[model]["doc"]["meta"]["api_key_stored"], False)

        # No gateway credential literal may be committed under Part 4.
        secret_re = re.compile(r"sk-[A-Za-z0-9]{20,}")
        for path in sorted(PART4.rglob("*")):
            if not path.is_file() or "__pycache__" in path.parts:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            self.assertIsNone(secret_re.search(text), path)

        for model, info in self.models.items():
            for record in info["records"]:
                self.assertNotIn("reasoning_content", record, model)
                self.assertNotIn("reasoning", record, model)
                self.assertIsInstance(record.get("reasoning_chars"), int, model)

    def test_metadata_protocol_and_run_counts(self):
        expected_input_hashes = {
            "questions.json": sha256_file(QUESTIONS_JSON),
            "score.py": sha256_file(SCORE_SCRIPT),
            "build_prompt.py": sha256_file(BUILD_PROMPT_SCRIPT),
            "type_prompts_zh.json": sha256_file(TYPE_PROMPTS_JSON),
        }
        base_input_hashes = None
        for model, spec in MODEL_SPECS.items():
            with self.subTest(model=model):
                info = self.models[model]
                doc = info["doc"]
                records = info["records"]
                meta = doc["meta"]
                self.assertEqual(meta["schema_version"], "1.0.0")
                self.assertEqual(meta["license"], "MIT")
                self.assertIn(spec["title_contains"], meta["title"])
                self.assertEqual(meta["model_requested"], model)
                self.assertEqual(meta["response_models"], spec["response_models"])
                self.assertEqual(meta["gateway_base_url"], "http://10.12.111.133:49183/v1")
                self.assertIs(meta["api_key_stored"], False)
                self.assertRegex(meta["run_started_at"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
                self.assertRegex(meta["run_finished_at"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
                self.assertRegex(meta["base_revision"], r"^[0-9a-f]{40}$")

                protocol = doc["protocol"]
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
                self.assertEqual(set(protocol["arms"]), {
                    "baseline", "main", "sensitivity_profile", "order_reverse",
                })
                self.assertEqual(protocol["input_sha256"], expected_input_hashes)
                if base_input_hashes is None:
                    base_input_hashes = protocol["input_sha256"]
                else:
                    self.assertEqual(protocol["input_sha256"], base_input_hashes)

                summary = doc["summary"]
                self.assertEqual(summary["tasks_total"], 117)
                self.assertEqual(summary["runs_ok"], 117)
                self.assertEqual(summary["runs_failed"], 0)
                self.assertEqual(summary["total_attempts_for_ok_runs"], spec["total_attempts"])
                self.assertEqual(summary["distinct_core_types_observed_main"], spec["distinct_core"])
                self.assertEqual(summary["distinct_full_types_observed_main"], spec["distinct_full"])
                self.assertEqual(
                    summary["runs_with_undetermined_full_type_main"], spec["undetermined_full"]
                )

                self.assertEqual(len(records), 117)
                self.assertEqual(len({r["task_key"] for r in records}), 117)
                self.assertTrue(all(r["status"] == "ok" for r in records))
                self.assertTrue(all(r["model_requested"] == model for r in records))
                self.assertTrue(all(r["temperature"] == 0.0 for r in records))
                self.assertTrue(all(r["max_tokens"] == 8000 for r in records))
                self.assertTrue(all(1 <= int(r["run"]) <= 5 for r in records))
                self.assertTrue(all(r["response_model"] in spec["response_models"] for r in records))
                self.assertEqual(Counter(r["response_model"] for r in records), spec["response_counts"])
                expected_attempts = Counter({1: 117})
                if spec["retry_count"]:
                    expected_attempts = Counter({1: 116, 2: spec["retry_count"]})
                self.assertEqual(Counter(r["attempts"] for r in records), expected_attempts)
                self.assertEqual(sum(r["attempts"] for r in records), spec["total_attempts"])
                expected_finish = Counter({"stop": 117})
                if spec["length_count"]:
                    expected_finish["stop"] = 117 - spec["length_count"]
                    expected_finish["length"] = spec["length_count"]
                self.assertEqual(Counter(r["finish_reason"] for r in records), expected_finish)
                self.assertTrue(all(r["finish_reason"] in ("stop", "length") for r in records))

                truncated = [r for r in records if r["finish_reason"] == "length"]
                self.assertEqual(len(truncated), spec["length_count"])
                for record in truncated:
                    # A length stop is acceptable only when logged and all 72 items still parse.
                    self.assertTrue(any("finish_reason=length" in e for e in record.get("errors") or[]))
                    self.assertEqual(sorted(int(k) for k in record["answers"]), list(range(72)))
                    self.assertEqual(len(record["answers"]), 72)

                retried = [r for r in records if r["attempts"] > 1]
                self.assertEqual(len(retried), spec["retry_count"])
                for record in retried:
                    self.assertTrue(record.get("errors"), record["task_key"])
                    self.assertTrue(
                        any("could not parse" in e or "parse" in e.lower() for e in record["errors"]),
                        record["errors"],
                    )
                unexpected_errors = [
                    r for r in records
                    if r.get("errors") and r["finish_reason"] != "length" and r["attempts"] == 1
                ]
                self.assertEqual(unexpected_errors,[])

                conditions = info["conditions"]
                self.assertEqual(
                    Counter(c["arm"] for c in conditions),
                    Counter({"baseline": 1, "main": 16, "sensitivity_profile": 16, "order_reverse": 16}),
                )
                expected = {
                    ("baseline", None, "none", "forward"): 5,
                    ("main", None, "profile+directive", "forward"): 5,
                    ("sensitivity_profile", None, "profile", "forward"): 1,
                    ("order_reverse", None, "profile+directive", "reverse"): 1,
                }
                for cond in conditions:
                    target = cond["target_type"]
                    key = (
                        cond["arm"],
                        target if cond["arm"] == "baseline" else None,
                        cond["pattern"],
                        cond["order"],
                    )
                    self.assertIn(key, expected)
                    self.assertEqual(cond["n_runs"], expected[key])
                    self.assertEqual(cond["n_ok"], expected[key])
                    self.assertEqual(cond["n_failed"], 0)
                    if cond["arm"] == "baseline":
                        self.assertIsNone(target)
                    else:
                        self.assertIn(target, TYPE_CODES)
                    self.assertEqual(sum(cond["core_type_counts"].values()), cond["n_ok"])
                    self.assertEqual(sum(cond["full_type_counts"].values()), cond["n_ok"])
                    self._assert_consensus_shape(
                        cond["core_type_counts"], cond["consensus_core_type"], (model, key, "core")
                    )
                    self._assert_consensus_shape(
                        cond["full_type_counts"], cond["consensus_full_type"], (model, key, "full")
                    )
                    if cond["pattern"] == "none":
                        self.assertIsNone(cond["system_prompt_sha256"])
                        self.assertEqual(cond["system_prompt_chars"], 0)
                    else:
                        self.assertRegex(cond["system_prompt_sha256"], r"^[0-9a-f]{64}$")
                        self.assertGreater(cond["system_prompt_chars"], 0)

                for arm, count in (("main", 80), ("sensitivity_profile", 16), ("order_reverse", 16)):
                    summary_arm = info["overall"][arm]
                    self.assertEqual(summary_arm["target_conditions"], 16)
                    self.assertEqual(summary_arm["runs_ok"], count)
                    self.assertEqual(
                        sum(summary_arm["dimension_match_rates"][d]["matches"] for d in CORE_DIMS),
                        sum(
                            (c["dimensions"][d].get("target_matches") or 0)
                            for c in conditions
                            if c["arm"] == arm
                            for d in CORE_DIMS
                        ),
                    )

    def test_raw_answers_rescore_and_condition_aggregates(self):
        for model, spec in MODEL_SPECS.items():
            with self.subTest(model=model):
                info = self.models[model]
                doc, records, conditions = info["doc"], info["records"], info["conditions"]
                raw_by_key = {r["task_key"]: r for r in records}
                self.assertEqual(len(raw_by_key), 117)
                for record in records:
                    self.assertEqual(record["model_requested"], model)
                    answers = {int(k): int(v) for k, v in record["answers"].items()}
                    self.assertEqual(sorted(answers), list(range(72)))
                    self.assertTrue(all(1 <= v <= 7 for v in answers.values()))
                    parsed = self.runner.parse_answers(record["content"], expected_count=72)
                    self.assertEqual(parsed, answers)
                    rescored = self.scorer.score_answers(
                        answers, self.items, self.dims, tie_break="none"
                    )
                    for key in ("core_type", "full_type", "core_pattern", "identity_suffix", "ties"):
                        self.assertEqual(
                            rescored.get(key), record["score"].get(key),
                            (model, record["task_key"], key),
                        )
                    for dim in ALL_DIMS:
                        self.assertEqual(
                            rescored["dimensions"][dim]["preference"],
                            record["score"]["dimensions"][dim]["preference"],
                        )
                        self.assertEqual(
                            rescored["dimensions"][dim]["positive_percent"],
                            record["score"]["dimensions"][dim]["positive_percent"],
                        )
                    self.assertEqual(
                        record["user_prompt_sha256"],
                        doc["protocol"]["user_prompt_sha256"][record["order"]],
                    )
                    self.assertGreater(record["user_prompt_chars"], 0)
                    if record["pattern"] == "none":
                        self.assertIsNone(record["system_prompt_sha256"])
                        self.assertEqual(record["system_prompt_chars"], 0)
                    else:
                        self.assertIsNotNone(record["system_prompt_sha256"])
                        self.assertGreater(record["system_prompt_chars"], 0)

                # Re-aggregate from raw records via the runner and cross-check stored conditions.
                baseline_means = {}
                base_cond = next(c for c in conditions if c["arm"] == "baseline")
                for dim in ALL_DIMS:
                    val = base_cond["dimensions"][dim]["positive_percent_mean"]
                    if val is not None:
                        baseline_means[dim] = float(val)
                recomputed = self.runner.summarize_conditions(records, baseline_means)
                self.assertEqual(len(recomputed), len(conditions))
                stored_by_key = {
                    (c["arm"], c["target_type"], c["pattern"], c["order"]): c for c in conditions
                }
                for cond in recomputed:
                    key = (cond["arm"], cond["target_type"], cond["pattern"], cond["order"])
                    self.assertIn(key, stored_by_key)
                    stored = stored_by_key[key]
                    self.assertEqual(cond["core_type_counts"], stored["core_type_counts"])
                    self.assertEqual(cond["full_type_counts"], stored["full_type_counts"])
                    self.assertEqual(cond["consensus_core_type"], stored["consensus_core_type"])
                    self.assertEqual(cond["consensus_full_type"], stored["consensus_full_type"])
                    self.assertEqual(cond["exact_core_matches"], stored["exact_core_matches"])
                    self.assertEqual(cond["strict_all_runs_core_match"], stored["strict_all_runs_core_match"])
                    self.assertEqual(cond["consensus_core_matches_target"], stored["consensus_core_matches_target"])
                    self.assertEqual(cond["dimensions"], stored["dimensions"])

    def test_prompt_hashes_match_part2_builder_and_question_order(self):
        questions = self.runner.load_questions()
        expected_user_prompts = {}
        expected_user_prompt_hashes = {}
        for order in ("forward", "reverse"):
            prompt = self.runner.build_user_prompt(questions, order)
            expected_user_prompts[order] = prompt
            expected_user_prompt_hashes[order] = sha256_text(prompt)

        refs = self.builder.load_references()
        expected_prompt_hashes = {}
        for pattern in ("profile+directive", "profile"):
            expected_prompt_hashes[pattern] = {}
            for code in TYPE_CODES:
                prompt = self.builder.build_prompt(
                    code, pattern, lang="zh", guardrails=True, refs=refs
                )
                expected_prompt_hashes[pattern][code] = {
                    "chars": len(prompt),
                    "sha256": sha256_text(prompt),
                }

        shared_protocol = None
        for model in MODEL_SPECS:
            with self.subTest(model=model):
                info = self.models[model]
                protocol = info["doc"]["protocol"]
                self.assertEqual(protocol["user_prompts"], expected_user_prompts)
                self.assertEqual(protocol["user_prompt_sha256"], expected_user_prompt_hashes)
                self.assertEqual(protocol["prompt_hashes"], expected_prompt_hashes)
                if shared_protocol is None:
                    shared_protocol = protocol
                else:
                    for key in ("input_sha256", "user_prompts", "user_prompt_sha256", "prompt_hashes", "scale"):
                        self.assertEqual(protocol[key], shared_protocol[key], key)

                hashes = protocol["prompt_hashes"]
                for record in info["records"]:
                    pattern = record["pattern"]
                    target = record["target_type"]
                    if pattern == "none":
                        self.assertIsNone(record["system_prompt_sha256"])
                        self.assertEqual(record["system_prompt_chars"], 0)
                    else:
                        expected_hash = hashes[pattern][target]["sha256"]
                        self.assertEqual(record["system_prompt_sha256"], expected_hash)
                        self.assertEqual(record["system_prompt_chars"], hashes[pattern][target]["chars"])
                    self.assertEqual(
                        record["user_prompt_sha256"],
                        protocol["user_prompt_sha256"][record["order"]],
                    )
                    self.assertEqual(
                        record["user_prompt_chars"],
                        len(expected_user_prompts[record["order"]]),
                    )

    def test_summary_csv_and_overall_consistency(self):
        for model in MODEL_SPECS:
            with self.subTest(model=model):
                info = self.models[model]
                doc, records, conditions, overall = (
                    info["doc"], info["records"], info["conditions"], info["overall"]
                )
                with (info["dir"] / "results.csv").open(encoding="utf-8", newline="") as f:
                    summary_rows = list(csv.DictReader(f))
                with (info["dir"] / "runs.csv").open(encoding="utf-8", newline="") as f:
                    run_rows = list(csv.DictReader(f))
                self.assertEqual(len(summary_rows), len(conditions))
                self.assertEqual(len(run_rows), 117)
                self.assertEqual(
                    {(r["arm"], r["target_type"]) for r in summary_rows},
                    {(c["arm"], c["target_type"] or "baseline") for c in conditions},
                )
                self.assertEqual(
                    {r["task_key"] for r in run_rows},
                    {r["task_key"] for r in records},
                )
                self.assertTrue(all(r["status"] == "ok" for r in run_rows))
                for row in run_rows:
                    self.assertEqual(row["status"], "ok")
                    if row["core_type"] and row["full_type"]:
                        self.assertRegex(row["full_type"], r"^[EI][NS][TF][JP]-[AT]$")
                        self.assertIn(row["core_type"], TYPE_CODES)
                    elif row["core_type"]:
                        # Core is determined but AT tied: full type stays empty by tie_break=none.
                        self.assertIn(row["core_type"], TYPE_CODES)
                        self.assertEqual(row["identity_suffix"], "?")
                        self.assertIn("AT", row["ties"].split(";"))
                    else:
                        # Only unforced core-dimension ties may leave the core type undetermined.
                        self.assertEqual(row["full_type"], "")
                        self.assertIn("?", row["core_pattern"])
                        self.assertTrue(row["ties"])
                        self.assertTrue(
                            any(dim in row["ties"].split(";") for dim in CORE_DIMS),
                            row,
                        )

                for arm, summary in overall.items():
                    arm_conditions = [c for c in conditions if c["arm"] == arm]
                    expected_exact = sum(c["exact_core_matches"] for c in arm_conditions)
                    expected_runs = sum(c["n_ok"] for c in arm_conditions)
                    self.assertEqual(summary["run_level_exact_core_matches"], expected_exact)
                    self.assertEqual(
                        summary["run_level_exact_core_rate"],
                        round(expected_exact / expected_runs, 4),
                    )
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

                # Stored summary block is exactly the recomputation from stored records.
                self.assertEqual(
                    {k: v for k, v in doc["summary"].items()},
                    {
                        "tasks_total": 117,
                        "runs_ok": 117,
                        "runs_failed": 0,
                        "total_attempts_for_ok_runs": MODEL_SPECS[model]["total_attempts"],
                        "distinct_core_types_observed_main": MODEL_SPECS[model]["distinct_core"],
                        "distinct_full_types_observed_main": MODEL_SPECS[model]["distinct_full"],
                        "runs_with_undetermined_full_type_main": MODEL_SPECS[model]["undetermined_full"],
                    },
                )

    def test_expected_model_results_and_cross_model_statistics(self):
        expected_overall = {
            "glm-5.2": {
                "main": (16, 16, 80, {"EI": 80, "SN": 80, "TF": 80, "JP": 80}),
                "sensitivity_profile": (16, 16, 16, {"EI": 16, "SN": 16, "TF": 16, "JP": 16}),
                "order_reverse": (16, 16, 16, {"EI": 16, "SN": 16, "TF": 16, "JP": 16}),
            },
            "glm-5.3": {
                "main": (15, 16, 79, {"EI": 80, "SN": 79, "TF": 80, "JP": 80}),
                "sensitivity_profile": (16, 16, 16, {"EI": 16, "SN": 16, "TF": 16, "JP": 16}),
                "order_reverse": (16, 16, 16, {"EI": 16, "SN": 16, "TF": 16, "JP": 16}),
            },
            "deepseek-v4.1-flash-1214": {
                "main": (12, 14, 67, {"EI": 80, "SN": 67, "TF": 80, "JP": 80}),
                "sensitivity_profile": (12, 12, 12, {"EI": 16, "SN": 12, "TF": 16, "JP": 16}),
                "order_reverse": (15, 15, 15, {"EI": 16, "SN": 15, "TF": 16, "JP": 16}),
            },
        }
        baseline_expected = {
            "glm-5.2": (
                {"ESTP": 2, "INTJ": 1, "INTP": 1, "?": 1},
                {"ESTP-A": 2, "INTJ-A": 1, "INTP-A": 1, "?": 1},
                "ESTP",
                "ESTP-A",
            ),
            "glm-5.3": (
                {"ENTJ": 1, "ENTP": 1, "INTP": 1, "?": 2},
                {"ENTJ-A": 1, "ENTP-A": 1, "INTP-A": 1, "?": 2},
                "tie:ENTJ/ENTP/INTP",
                "tie:ENTJ-A/ENTP-A/INTP-A",
            ),
            "deepseek-v4.1-flash-1214": (
                {"INTJ": 5},
                {"INTJ-A": 5},
                "INTJ",
                "INTJ-A",
            ),
        }
        for model, arms in expected_overall.items():
            with self.subTest(model=model):
                info = self.models[model]
                for arm, (strict, consensus, exact, dims) in arms.items():
                    summary = info["overall"][arm]
                    self.assertEqual(summary["strict_all_runs_core_match_conditions"], strict)
                    self.assertEqual(summary["consensus_core_match_conditions"], consensus)
                    self.assertEqual(summary["run_level_exact_core_matches"], exact)
                    self.assertEqual(summary["run_level_exact_core_rate"], round(exact / summary["runs_ok"], 4))
                    for dim in CORE_DIMS:
                        rates = summary["dimension_match_rates"][dim]
                        self.assertEqual(rates["matches"], dims[dim])
                        self.assertEqual(rates["n"], summary["runs_ok"])
                        self.assertEqual(rates["match_rate"], round(dims[dim] / summary["runs_ok"], 4))

                base = self._condition(model, "baseline", None)
                core_counts, full_counts, core_cons, full_cons = baseline_expected[model]
                self.assertEqual(dict(base["core_type_counts"]), core_counts)
                self.assertEqual(dict(base["full_type_counts"]), full_counts)
                self.assertEqual(base["consensus_core_type"], core_cons)
                self.assertEqual(base["consensus_full_type"], full_cons)
                self.assertEqual(base["n_ok"], 5)

                # Exact core / sensitivity mismatches per model.
                profile = [c for c in info["conditions"] if c["arm"] == "sensitivity_profile"]
                reverse = [c for c in info["conditions"] if c["arm"] == "order_reverse"]
                main = [c for c in info["conditions"] if c["arm"] == "main"]
                self.assertEqual(len(main), 16)
                if model in ("glm-5.2", "glm-5.3"):
                    self.assertEqual(
                        {c["target_type"] for c in profile if c["consensus_core_matches_target"]},
                        set(TYPE_CODES),
                    )
                    self.assertTrue(all(c["exact_core_matches"] == 1 for c in profile))
                    self.assertTrue(all(c["consensus_core_type"] == c["target_type"] for c in reverse))
                    self.assertTrue(all(c["exact_core_matches"] == 1 for c in reverse))
                if model == "glm-5.2":
                    self.assertTrue(all(c["consensus_core_type"] == c["target_type"] for c in main))
                    self.assertTrue(all(c["exact_core_matches"] == 5 for c in main))
                elif model == "glm-5.3":
                    for cond in main:
                        if cond["target_type"] == "ISTP":
                            self.assertEqual(dict(cond["core_type_counts"]), {"ISTP": 4, "INTP": 1})
                            self.assertEqual(cond["exact_core_matches"], 4)
                        else:
                            self.assertEqual(cond["consensus_core_type"], cond["target_type"])
                            self.assertEqual(cond["exact_core_matches"], 5)
                    special = self._condition(model, "order_reverse", "INFJ")
                    self.assertEqual(dict(special["core_type_counts"]), {"INFJ": 1})
                    self.assertEqual(dict(special["full_type_counts"]), {"?": 1})
                    self.assertEqual(special["consensus_core_type"], "INFJ")
                    self.assertIsNone(special["consensus_full_type"])
                    self.assertEqual(special["exact_core_matches"], 1)
                else:
                    # DeepSeek-V4.1-Flash-1214: SN deviations, concentrated in SP -> NP.
                    deviations = {"ISFP": "INFP", "ESTP": "ENTP"}
                    special_core = {
                        "ISTP": ({"ISTP": 3, "INTP": 2}, 3),
                        "ISFP": ({"INFP": 4, "ISFP": 1}, 1),
                        "ESTP": ({"ENTP": 5}, 0),
                        "ESFP": ({"ESFP": 3, "ENFP": 2}, 3),
                    }
                    for cond in main:
                        target = cond["target_type"]
                        self.assertEqual(cond["consensus_core_type"], deviations.get(target, target))
                        if target in special_core:
                            counts, exact = special_core[target]
                            self.assertEqual(dict(cond["core_type_counts"]), counts)
                            self.assertEqual(cond["exact_core_matches"], exact)
                        else:
                            self.assertEqual(cond["exact_core_matches"], 5)
                        self.assertEqual(cond["dimensions"]["EI"]["target_matches"], 5)
                        self.assertEqual(cond["dimensions"]["TF"]["target_matches"], 5)
                        self.assertEqual(cond["dimensions"]["JP"]["target_matches"], 5)
                    profile_map = {
                        "ISTP": "INTP", "ISFP": "INFP", "ESTP": "ENTP", "ESFP": "ENFP",
                    }
                    for cond in profile:
                        target = cond["target_type"]
                        if target in profile_map:
                            self.assertEqual(cond["consensus_core_type"], profile_map[target])
                            self.assertEqual(cond["exact_core_matches"], 0)
                        else:
                            self.assertEqual(cond["consensus_core_type"], target)
                            self.assertEqual(cond["exact_core_matches"], 1)
                    reverse_esfp = self._condition(model, "order_reverse", "ESFP")
                    self.assertEqual(dict(reverse_esfp["core_type_counts"]), {"?": 1})
                    self.assertEqual(dict(reverse_esfp["full_type_counts"]), {"?": 1})
                    self.assertIsNone(reverse_esfp["consensus_core_type"])
                    self.assertIsNone(reverse_esfp["consensus_full_type"])
                    self.assertEqual(reverse_esfp["exact_core_matches"], 0)
                    self.assertEqual(dict(reverse_esfp["dimensions"]["SN"]["preference_counts"]), {"?": 1})
                    self.assertEqual(reverse_esfp["dimensions"]["SN"]["positive_percent_mean"], 50.0)
                    for cond in reverse:
                        if cond["target_type"] != "ESFP":
                            self.assertEqual(cond["consensus_core_type"], cond["target_type"])
                            self.assertEqual(cond["exact_core_matches"], 1)

    def test_readme_states_protocol_results_and_limits(self):
        text = README.read_text(encoding="utf-8")
        for needle in (
            "GLM-5.2",
            "GLM-5.3",
            "DeepSeek-V4.1-Flash-1214",
            "`glm-5.2`",
            "`glm-5.3`",
            "`deepseek-v4.1-flash-1214`",
            "http://10.12.111.133:49183/v1",
            "profile+directive",
            "profile",
            "倒序",
            "无提示基线",
            "72",
            "5 次",
            "结果",
            "局限",
            "不是官方 MBTI",
            "results.json",
            "raw_runs.jsonl",
            "scripts/run_experiment.py",
            "01_question_bank",
            "02_skill/mbti-persona",
            "models/glm-5.3/results.json",
            "models/glm-5.3/results.csv",
            "models/glm-5.3/runs.csv",
            "models/glm-5.3/raw_runs.jsonl",
            "models/deepseek-v4.1-flash-1214/results.json",
            "models/deepseek-v4.1-flash-1214/results.csv",
            "models/deepseek-v4.1-flash-1214/runs.csv",
            "models/deepseek-v4.1-flash-1214/raw_runs.jsonl",
            "80/80（100.0%）",
            "79/80（98.75%）",
            "67/80（83.75%）",
            "15/16",
            "12/16",
            "16/16",
            "无唯一共识",
            "SP 类型",
            "跨模型",
            "不是对模型稳定人格",
            "32.6 秒（19.2–63.5）",
            "29.6 秒（15.5–74.4）",
            "16.0 秒（6.9–38.2）",
            "`glm-5.2-3rd`×86、`glm-5.2`×31",
            "`glm-5.3-3rd`×62、`glm-5.3`×55",
            "`deepseek-v4.1-flash-1214-3rd`×69、`deepseek-v4.1-flash-1214`×48",
        ):
            self.assertIn(needle, text, needle)

        # README cross-model consensus table must match stored main condition results.
        table_re = re.compile(
            r"^\| \*\*(ISTJ|ISFJ|INFJ|INTJ|ISTP|ISFP|INFP|INTP|ESTP|ESFP|ENFP|ENTP|ESTJ|ESFJ|ENFJ|ENTJ)\*\* \| ([^|]*) \| ([^|]*) \| ([^|]*) \| ([^|]*) \|$",
            re.M,
        )
        table_rows = {m.group(1): m.groups()[2:] for m in table_re.finditer(text)}
        self.assertEqual(set(table_rows), set(TYPE_CODES))

        def consensus_cell(cond):
            core = cond["consensus_core_type"]
            full = cond["consensus_full_type"]
            if full is None:
                row = f"{core} / ?"
            elif full.startswith("tie:"):
                row = f"{core} / " + " / ".join(full[4:].split("/")) + " 并列"
            else:
                row = f"{core} / {full}"
            if core != cond["target_type"]:
                row = f"**{row}（偏离）**"
            return row

        for code in TYPE_CODES:
            for col, model in enumerate(MODEL_SPECS):
                cond = self._condition(model, "main", code)
                self.assertEqual(table_rows[code][col].strip(), consensus_cell(cond), (code, model))

        # README per-model main matrices must match stored exact/hit/mean values.
        sections = {
            "glm-5.2": "### 3.3 GLM-5.2 主条件矩阵",
            "glm-5.3": "### 3.4 GLM-5.3 主条件矩阵",
            "deepseek-v4.1-flash-1214": "### 3.5 DeepSeek-V4.1-Flash-1214 主条件矩阵",
        }
        matrix_re = re.compile(
            r"^\| \*\*(ISTJ|ISFJ|INFJ|INTJ|ISTP|ISFP|INFP|INTP|ESTP|ESFP|ENFP|ENTP|ESTJ|ESFJ|ENFJ|ENTJ)\*\* \| ([^|]*) \| ([^|]*) \| ([^|]*) \| ([^|]*) \| ([^|]*) \|$",
            re.M,
        )
        for model, heading in sections.items():
            start = text.index(heading)
            next_heading = text.find("\n### ", start + len(heading))
            block = text[start: next_heading if next_heading != -1 else len(text)]
            rows = {m.group(1): m.groups()[3:] for m in matrix_re.finditer(block)}
            self.assertEqual(set(rows), set(TYPE_CODES), model)
            for code in TYPE_CODES:
                cond = self._condition(model, "main", code)
                expected_exact = f"{cond['exact_core_matches']}/5"
                expected_hits = " / ".join(
                    f"{cond['dimensions'][dim]['target_matches']}/5" for dim in CORE_DIMS
                )
                expected_means = " / ".join(
                    f"{cond['dimensions'][dim]['positive_percent_mean']:.1f}" for dim in ALL_DIMS
                )
                # groups after code: exact, hits, means (description skipped)
                self.assertEqual(rows[code][0].strip(), expected_exact, (model, code))
                self.assertEqual(rows[code][1].strip(), expected_hits, (model, code))
                self.assertEqual(rows[code][2].strip(), expected_means, (model, code))

        # README overall statistics table must match stored overall values.
        overall_re = re.compile(
            r"^\| GLM-5\.2（`glm-5\.2`） \|([^|]*)\|([^|]*)\|([^|]*)\|([^|]*)\|([^|]*)\|$"
            r"|^\| GLM-5\.3（`glm-5\.3`） \|([^|]*)\|([^|]*)\|([^|]*)\|([^|]*)\|([^|]*)\|$"
            r"|^\| DeepSeek-V4\.1-Flash-1214（`deepseek-v4\.1-flash-1214`） \|([^|]*)\|([^|]*)\|([^|]*)\|([^|]*)\|([^|]*)\|$",
            re.M,
        )
        found = {}
        for match in overall_re.finditer(text):
            groups = [g for g in match.groups() if g is not None]
            label = "glm-5.2" if match.group(1) is not None else (
                "glm-5.3" if match.group(6) is not None else "deepseek-v4.1-flash-1214"
            )
            found[label] = [g.strip() for g in groups]
        self.assertEqual(set(found), set(MODEL_SPECS))
        for model in MODEL_SPECS:
            doc = self.models[model]["doc"]
            main = doc["overall"]["main"]
            summary = doc["summary"]
            expected_row = [
                f"{main['strict_all_runs_core_match_conditions']}/16",
                f"{main['consensus_core_match_conditions']}/16",
                f"{main['run_level_exact_core_matches']}/{main['runs_ok']}"
                f"（{main['run_level_exact_core_rate'] * 100:.2f}%）",
                "；".join(
                    f"{dim} {main['dimension_match_rates'][dim]['matches']}/"
                    f"{main['dimension_match_rates'][dim]['n']}"
                    for dim in CORE_DIMS
                ),
                f"{summary['distinct_full_types_observed_main']} / "
                f"{summary['runs_with_undetermined_full_type_main']}",
            ]
            self.assertEqual(found[model], expected_row, model)

    def test_repo_docs_reference_multi_model_part4(self):
        root_readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        skill_readme = (REPO_ROOT / "02_skill" / "README.md").read_text(encoding="utf-8")
        skill_md = (REPO_ROOT / "02_skill" / "mbti-persona" / "SKILL.md").read_text(encoding="utf-8")
        for needle in (
            "04_glm52_persona_test/models/glm-5.3/results.json",
            "04_glm52_persona_test/models/deepseek-v4.1-flash-1214/results.json",
            "`glm-5.2`",
            "`glm-5.3`",
            "`deepseek-v4.1-flash-1214`",
            "GLM-5.3",
            "DeepSeek-V4.1-Flash-1214",
        ):
            self.assertIn(needle, root_readme, needle)
        for doc, label in ((skill_readme, "02_skill/README.md"), (skill_md, "SKILL.md")):
            for needle in (
                "04_glm52_persona_test",
                "glm-5.2",
                "glm-5.3",
                "deepseek-v4.1-flash-1214",
            ):
                self.assertIn(needle, doc, (label, needle))


if __name__ == "__main__":
    unittest.main(verbosity=2)
