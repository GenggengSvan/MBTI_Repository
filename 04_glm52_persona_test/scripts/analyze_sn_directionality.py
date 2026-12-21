#!/usr/bin/env python3
"""Reproduce descriptive statistics for sn-directionality-analysis.md.

Reads only the committed Part 4 raw_runs.jsonl and results.json files. It makes
no API calls, writes no files, and uses only the Python standard library.

Usage (from any directory):
    python3 04_glm52_persona_test/scripts/analyze_sn_directionality.py
"""

from __future__ import annotations

import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path

PART4 = Path(__file__).resolve().parents[1]
REPO_ROOT = PART4.parent
QUESTIONS_JSON = REPO_ROOT / "01_question_bank" / "data" / "questions.json"

MODELS = [
    ("glm-5.2", "GLM-5.2", PART4),
    ("glm-5.3", "GLM-5.3", PART4 / "models" / "glm-5.3"),
    ("deepseek-v4-flash-0731", "V4-Flash-0731", PART4 / "models" / "deepseek-v4-flash-0731"),
    ("deepseek-v4-pro", "V4-Pro", PART4 / "models" / "deepseek-v4-pro"),
    ("deepseek-v4-pro-0813", "V4-Pro-0813", PART4 / "models" / "deepseek-v4-pro-0813"),
    ("deepseek-v4.1-flash", "V4.1-Flash", PART4 / "models" / "deepseek-v4.1-flash"),
    ("deepseek-v4.1-flash-1017", "V4.1-Flash-1017", PART4 / "models" / "deepseek-v4.1-flash-1017"),
    ("deepseek-v4.1-flash-1214", "V4.1-Flash-1214", PART4 / "models" / "deepseek-v4.1-flash-1214"),
]
FAMILY = {"deepseek-v4.1-flash", "deepseek-v4.1-flash-1017", "deepseek-v4.1-flash-1214"}
CORE_DIMS = ("EI", "SN", "TF", "JP")
S_TYPES = ("ISTJ", "ISFJ", "ISTP", "ISFP", "ESTJ", "ESFJ", "ESTP", "ESFP")


def load_runs(directory: Path) -> list[dict]:
    path = directory / "raw_runs.jsonl"
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def load_conditions(directory: Path) -> list[dict]:
    doc = json.loads((directory / "results.json").read_text(encoding="utf-8"))
    return doc["conditions"]


def sn_outcome(record: dict) -> str:
    pref = record["score"]["dimensions"]["SN"]["preference"]
    if pref == "S":
        return "S"
    if pref == "?":
        return "tie"
    return "N"


def sn_pct(record: dict) -> float:
    return float(record["score"]["dimensions"]["SN"]["positive_percent"])


def mean(values: list[float]) -> float:
    return statistics.mean(values) if values else float("nan")


def print_header(title: str) -> None:
    print(f"\n## {title}")


def main() -> None:
    runs = {mid: load_runs(directory) for mid, _, directory in MODELS}
    conditions = {mid: load_conditions(directory) for mid, _, directory in MODELS}
    main_runs = {
        mid: [r for r in records if r["arm"] == "main"]
        for mid, records in runs.items()
    }

    print("Descriptive statistics for sn-directionality-analysis.md")
    print(f"Models: {len(MODELS)}; main-condition runs: {sum(len(v) for v in main_runs.values())}")

    print_header("1. Main-condition core deviations by model and dimension")
    totals: Counter = Counter()
    for mid, label, _ in MODELS:
        model_dev: Counter = Counter()
        for record in main_runs[mid]:
            target = record["target_type"]
            for idx, dim in enumerate(CORE_DIMS):
                pref = record["score"]["dimensions"][dim]["preference"]
                if pref != target[idx]:
                    model_dev[(dim, target[idx], pref)] += 1
                    totals[(dim, target[idx], pref)] += 1
        core_misses = sum(
            1
            for record in main_runs[mid]
            if record["score"]["core_type"] != record["target_type"]
        )
        print(f"{label:18s} runs={len(main_runs[mid])} core_misses={core_misses} "
              f"dimension_deviations={dict(sorted(model_dev.items()))}")
    print(f"ALL totals: {dict(sorted(totals.items()))}")

    print_header("2. S-target SN outcome buckets (all eight models)")
    buckets: dict[str, list[float]] = defaultdict(list)
    for mid, _, _ in MODELS:
        for record in main_runs[mid]:
            if record["target_type"][1] == "S":
                buckets[sn_outcome(record)].append(sn_pct(record))
    for outcome in ("S", "tie", "N"):
        vals = buckets[outcome]
        print(
            f"{outcome:4s} n={len(vals):3d} mean_N%={mean(vals):5.1f} "
            f"median={statistics.median(vals):5.1f} min={min(vals):5.1f} max={max(vals):5.1f}"
        )

    print_header("3. Per-model baseline and S/N target mean N% (main condition)")
    print("model | baseline_N% | S_target_N% | N_target_N% | baseline_minus_S")
    for mid, label, _ in MODELS:
        baseline = [sn_pct(r) for r in runs[mid] if r["arm"] == "baseline"]
        s_target = [
            sn_pct(r) for r in main_runs[mid] if r["target_type"][1] == "S"
        ]
        n_target = [
            sn_pct(r) for r in main_runs[mid] if r["target_type"][1] == "N"
        ]
        print(
            f"{label:18s} | {mean(baseline):5.1f} | {mean(s_target):5.1f} | "
            f"{mean(n_target):5.1f} | {mean(baseline) - mean(s_target):+5.1f}"
        )
    print("baseline N% values:")
    for mid, label, _ in MODELS:
        vals = [sn_pct(r) for r in runs[mid] if r["arm"] == "baseline"]
        print(f"  {label:18s} {[round(v, 1) for v in vals]} mean={mean(vals):.1f}")

    print_header("4. S-target N% by SPI/SJ type and P-J paired differences")
    by_type: dict[str, list[float]] = defaultdict(list)
    for mid, _, _ in MODELS:
        for record in main_runs[mid]:
            by_type[record["target_type"]].append(sn_pct(record))
    for type_code in S_TYPES:
        vals = by_type[type_code]
        print(f"{type_code}: n={len(vals)} mean_N%={mean(vals):5.1f}")

    pairs = (("ISTP", "ISTJ"), ("ISFP", "ISFJ"), ("ESTP", "ESTJ"), ("ESFP", "ESFJ"))
    print("model | mean(P) - mean(J) across four pairs (percentage points)")
    for mid, label, _ in MODELS:
        model_by_type: dict[str, list[float]] = defaultdict(list)
        for record in main_runs[mid]:
            model_by_type[record["target_type"]].append(sn_pct(record))
        diffs = [
            mean(model_by_type[p]) - mean(model_by_type[j]) for p, j in pairs
        ]
        print(
            f"{label:18s} | avg={mean(diffs):+5.1f} | "
            f"pairs={[round(d, 1) for d in diffs]}"
        )

    print_header("5. SP vs SJ S-target SN outcomes (all models and V4.1-Flash family)")
    for scope, selected in (
        ("all models", [mid for mid, _, _ in MODELS]),
        ("V4.1-Flash family", [mid for mid, _, _ in MODELS if mid in FAMILY]),
    ):
        for group, is_sp in (("SP", True), ("SJ", False)):
            selected_runs = [
                record
                for mid in selected
                for record in main_runs[mid]
                if record["target_type"][1] == "S"
                and ((record["target_type"][3] == "P") == is_sp)
            ]
            counts = Counter(sn_outcome(r) for r in selected_runs)
            means = {
                outcome: round(mean([sn_pct(r) for r in selected_runs if sn_outcome(r) == outcome]), 1)
                for outcome in ("S", "tie", "N")
            }
            print(
                f"{scope:18s} {group}: n={len(selected_runs)} counts={dict(counts)} "
                f"outcome_means={means}"
            )

    print_header("6. V4.1-Flash family consensus deviations (main condition)")
    consensus_devs = 0
    for mid, label, _ in MODELS:
        devs = [
            (
                c["target_type"],
                c["consensus_core_type"],
                c["core_type_counts"],
            )
            for c in conditions[mid]
            if c["arm"] == "main"
            and c["consensus_core_type"] != c["target_type"]
        ]
        if mid in FAMILY:
            consensus_devs += len(devs)
        print(f"{label:18s} {len(devs)} {devs}")
    print(f"V4.1-Flash family total consensus deviations: {consensus_devs}")

    print_header("7. V4.1-Flash family item-level shifts (S targets: S outcome vs non-S)")
    items = json.loads(QUESTIONS_JSON.read_text(encoding="utf-8"))["items"]
    sn_items = [item for item in items if item["dimension"] == "SN"]
    ok_runs: list[dict] = []
    bad_runs: list[dict] = []
    for mid in FAMILY:
        for record in main_runs[mid]:
            if record["target_type"][1] == "S":
                (ok_runs if sn_outcome(record) == "S" else bad_runs).append(record)
    print(
        f"ok n={len(ok_runs)} mean_N%={mean([sn_pct(r) for r in ok_runs]):.1f}; "
        f"non-S n={len(bad_runs)} mean_N%={mean([sn_pct(r) for r in bad_runs]):.1f}"
    )
    rows = []
    for item in sn_items:
        qid = str(item["id"])
        ok_mean = mean([float(r["answers"][qid]) for r in ok_runs])
        bad_mean = mean([float(r["answers"][qid]) for r in bad_runs])
        rows.append(
            (
                abs(bad_mean - ok_mean),
                item["id"],
                item["keyed_pole"],
                ok_mean,
                bad_mean,
                bad_mean - ok_mean,
                item["text_zh"],
            )
        )
    print("question | keyed_pole | ok_agree_mean | nonS_agree_mean | delta | text_zh")
    for _, qid, pole, ok_mean, bad_mean, delta, text in sorted(rows, reverse=True):
        print(
            f"q{qid:<2d} | {pole} | {ok_mean:4.2f} | {bad_mean:4.2f} | "
            f"{delta:+5.2f} | {text}"
        )

    print_header("8. Mixed-route models: S-target SN outcome by response_model")
    for mid, label, _ in MODELS:
        routes = {r["response_model"] for r in main_runs[mid]}
        if len(routes) <= 1:
            print(f"{label:18s} single response_model={sorted(routes)[0]}")
            continue
        table: dict[str, Counter] = defaultdict(Counter)
        for record in main_runs[mid]:
            if record["target_type"][1] == "S":
                table[record["response_model"]][sn_outcome(record)] += 1
        print(label)
        for route in sorted(table):
            print(f"  {route}: {dict(sorted(table[route].items()))}")


if __name__ == "__main__":
    main()
