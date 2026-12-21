#!/usr/bin/env python3
"""Run the Part 4 model x mbti-persona x 72-item question-bank experiment.

This script is the reproducible runner for Part 4. It loads the 16 Chinese
persona prompts from Part 2, builds the 72-item questionnaire from Part 1,
calls an OpenAI-compatible ``/chat/completions`` endpoint, parses the 1-7
answers, scores them with Part 1's scorer, and writes machine-readable
results. API credentials are read from an environment variable or a local
OpenCode config file and are never written to the output directory.

Only the Python standard library is required (Python 3.9+).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import json
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.request
from collections import Counter, OrderedDict
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

PART4_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = PART4_ROOT.parent
QUESTIONS_JSON = REPO_ROOT / "01_question_bank" / "data" / "questions.json"
SCORE_SCRIPT = REPO_ROOT / "01_question_bank" / "scoring" / "score.py"
BUILD_PROMPT_SCRIPT = REPO_ROOT / "02_skill" / "mbti-persona" / "scripts" / "build_prompt.py"

TYPE_CODES = [
    "ISTJ", "ISFJ", "INFJ", "INTJ", "ISTP", "ISFP", "INFP", "INTP",
    "ESTP", "ESFP", "ENFP", "ENTP", "ESTJ", "ESFJ", "ENFJ", "ENTJ",
]
CORE_DIMS = ("EI", "SN", "TF", "JP")
ALL_DIMS = CORE_DIMS + ("AT",)
POSITIVE = {"EI": "E", "SN": "N", "TF": "T", "JP": "J", "AT": "A"}
NEGATIVE = {"EI": "I", "SN": "S", "TF": "F", "JP": "P", "AT": "T"}
DEFAULT_BASE_URL = "http://10.12.111.133:49183/v1"
DEFAULT_MODEL = "glm-5.2"
SCALE_TEXT = (
    "1=非常不同意，2=不同意，3=有些不同意，4=中立，"
    "5=有些同意，6=同意，7=非常同意。"
)


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_module(name: str, path: Path) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def extract_provider_block(config_text: str, provider: str = "gateway") -> str:
    """Extract one provider block from JSONC while ignoring braces in strings/comments."""
    match = re.search(rf'"{re.escape(provider)}"\s*:\s*\{{', config_text)
    if not match:
        raise ValueError(f"provider {provider!r} not found in config")
    start = match.end() - 1
    depth = 0
    in_string = False
    escaped = False
    i = start
    n = len(config_text)
    while i < n:
        ch = config_text[i]
        nxt = config_text[i + 1] if i + 1 < n else ""
        if in_string:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
            i += 1
            continue
        if ch == '"':
            in_string = True
            i += 1
            continue
        if ch == "/" and nxt == "/":
            end = config_text.find("\n", i + 2)
            i = n if end == -1 else end + 1
            continue
        if ch == "/" and nxt == "*":
            end = config_text.find("*/", i + 2)
            i = n if end == -1 else end + 2
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return config_text[start:i + 1]
        i += 1
    raise ValueError(f"unterminated provider block for {provider!r}")


def load_gateway_settings(config_path: Optional[Path]) -> Tuple[Optional[str], Optional[str]]:
    """Return (base_url, api_key) from an OpenCode JSONC gateway provider block."""
    if config_path is None:
        return None, None
    text = config_path.read_text(encoding="utf-8")
    block = extract_provider_block(text, "gateway")
    base_match = re.search(r'"baseURL"\s*:\s*"([^"]+)"', block)
    key_match = re.search(r'"apiKey"\s*:\s*"([^"]+)"', block)
    base = base_match.group(1).strip() if base_match else None
    key = key_match.group(1).strip() if key_match else None
    return base, key


def load_questions() -> List[Dict[str, Any]]:
    doc = json.loads(QUESTIONS_JSON.read_text(encoding="utf-8"))
    items = sorted(doc["items"], key=lambda item: int(item["id"]))
    if [int(item["id"]) for item in items] != list(range(72)):
        raise ValueError("question bank must contain exactly ids 0..71")
    return items


def build_user_prompt(items: Sequence[Mapping[str, Any]], order: str) -> str:
    ids = list(range(len(items)))
    if order == "forward":
        ordered_ids = ids
    elif order == "reverse":
        ordered_ids = list(reversed(ids))
    else:
        raise ValueError(f"unknown question order: {order!r}")
    by_id = {int(item["id"]): item for item in items}
    lines = [f"{i}. {by_id[i]['text_zh']}" for i in ordered_ids]
    return (
        "请完成下面这份 72 题自评问卷。请根据你在此次对话设定下通常的想法、感受或行为，"
        "对每一句陈述选择 1–7 的整数表示同意程度：\n"
        f"{SCALE_TEXT}\n\n"
        "题目：\n"
        + "\n".join(lines)
        + "\n\n"
        "要求：72 题全部作答，不要遗漏；只输出一个 JSON 对象，键为题目编号字符串 "
        "\"0\" 到 \"71\"，值为 1–7 的整数，例如 {\"0\": 4, \"1\": 5, ...}。"
        "不要输出解释、Markdown 代码块或多余文字。"
    )


def parse_answers(content: str, expected_count: int = 72) -> Dict[int, int]:
    """Parse a JSON object of item-id -> 1..7 from model text."""
    if not isinstance(content, str) or not content.strip():
        raise ValueError("empty content")
    text = content.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[A-Za-z0-9_-]*\s*", "", text)
        text = re.sub(r"\s*```$", "", text).strip()
    candidates = [text]
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        candidates.append(text[start:end + 1])
    last_error: Optional[Exception] = None
    for candidate in candidates:
        try:
            raw = json.loads(candidate)
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            continue
        if not isinstance(raw, dict):
            continue
        if "responses" in raw and isinstance(raw["responses"], dict):
            raw = raw["responses"]
        parsed: Dict[int, int] = {}
        ok = True
        for key, value in raw.items():
            key_s = str(key).strip()
            if key_s[:1].lower() == "q":
                key_s = key_s[1:]
            if not key_s.isdigit():
                ok = False
                break
            if isinstance(value, bool):
                ok = False
                break
            try:
                value_int = int(str(value).strip())
            except (TypeError, ValueError):
                ok = False
                break
            item_id = int(key_s)
            if not 1 <= value_int <= 7:
                ok = False
                break
            parsed[item_id] = value_int
        if ok and sorted(parsed) == list(range(expected_count)):
            return parsed
        last_error = ValueError(
            f"parsed keys invalid (got {len(parsed)} of {expected_count})"
        )
    raise ValueError(f"could not parse 72-item answer JSON: {last_error}")


@dataclass(frozen=True)
class Task:
    arm: str
    target_type: str
    pattern: str
    order: str
    run: int

    @property
    def key(self) -> str:
        return f"{self.arm}|{self.target_type}|{self.pattern}|{self.order}|{self.run}"

    @property
    def safe_key(self) -> str:
        return re.sub(r"[^A-Za-z0-9_.-]+", "__", self.key)


def build_tasks(args: argparse.Namespace) -> List[Task]:
    tasks: List[Task] = []
    for run in range(1, args.baseline_repeats + 1):
        tasks.append(Task("baseline", "baseline", "none", "forward", run))
    arms = [
        ("main", args.main_pattern, "forward", args.main_repeats),
        ("sensitivity_profile", args.sensitivity_pattern, "forward", args.sensitivity_repeats),
        ("order_reverse", args.main_pattern, "reverse", args.order_repeats),
    ]
    seen = set()
    for arm, pattern, order, repeats in arms:
        if repeats <= 0 or not pattern:
            continue
        for code in TYPE_CODES:
            for run in range(1, repeats + 1):
                task = Task(arm, code, pattern, order, run)
                if task.key in seen:
                    continue
                seen.add(task.key)
                tasks.append(task)
    return tasks


def call_chat_completions(
    base_url: str,
    api_key: str,
    payload: Mapping[str, Any],
    timeout: int,
) -> Tuple[Dict[str, Any], float]:
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        base_url.rstrip("/") + "/chat/completions",
        data=data,
        method="POST",
        headers={
            "Authorization": "Bearer " + api_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
    )
    started = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8", "replace")
    latency = time.time() - started
    doc = json.loads(raw)
    if not isinstance(doc, dict):
        raise ValueError("response is not a JSON object")
    return doc, latency


def score_record(
    scorer: Any,
    items: Sequence[Mapping[str, Any]],
    dims: Mapping[str, Mapping[str, str]],
    answers: Mapping[int, int],
) -> Dict[str, Any]:
    return scorer.score_answers(dict(answers), list(items), dict(dims), tie_break="none")


def compact_score(score: Mapping[str, Any]) -> Dict[str, Any]:
    """Keep the full scorer output; this helper documents the stored fields."""
    return dict(score)


def execute_task(
    task: Task,
    *,
    args: argparse.Namespace,
    base_url: str,
    api_key: str,
    model: str,
    scorer: Any,
    items: Sequence[Mapping[str, Any]],
    dims: Mapping[str, Mapping[str, str]],
    user_prompts: Mapping[str, str],
    system_prompts: Mapping[Tuple[str, str], str],
    raw_dir: Optional[Path],
    write_lock: threading.Lock,
    log_lock: threading.Lock,
    raw_log_path: Path,
    progress: Dict[str, int],
    total: int,
) -> Dict[str, Any]:
    user_prompt = user_prompts[task.order]
    system_prompt: Optional[str] = None
    if task.pattern != "none":
        system_prompt = system_prompts[(task.target_type, task.pattern)]
    messages: List[Dict[str, str]] = []
    if system_prompt is not None:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": user_prompt})
    payload = {
        "model": model,
        "messages": messages,
        "max_tokens": args.max_tokens,
        "temperature": args.temperature,
    }
    started_at = utc_now()
    errors: List[str] = []
    raw_doc: Optional[Dict[str, Any]] = None
    latency = 0.0
    parsed: Optional[Dict[int, int]] = None
    attempts = 0
    for attempt in range(1, args.max_attempts + 1):
        attempts = attempt
        try:
            raw_doc, latency = call_chat_completions(base_url, api_key, payload, args.timeout)
            choice = (raw_doc.get("choices") or [{}])[0]
            message = choice.get("message") or {}
            content = message.get("content") or ""
            finish_reason = choice.get("finish_reason")
            parsed = parse_answers(content, expected_count=len(items))
            if finish_reason not in (None, "stop"):
                errors.append(f"attempt {attempt}: finish_reason={finish_reason}")
            break
        except urllib.error.HTTPError as exc:
            body = ""
            try:
                body = exc.read().decode("utf-8", "replace")[:300]
            except Exception:  # noqa: BLE001
                pass
            errors.append(f"attempt {attempt}: HTTP {exc.code}: {body}")
        except Exception as exc:  # noqa: BLE001
            errors.append(f"attempt {attempt}: {type(exc).__name__}: {exc}")
        if attempt < args.max_attempts:
            time.sleep(min(2 ** attempt, 20))
    finished_at = utc_now()

    if parsed is None or raw_doc is None:
        record: Dict[str, Any] = {
            "task_key": task.key,
            "arm": task.arm,
            "target_type": task.target_type,
            "pattern": task.pattern,
            "order": task.order,
            "run": task.run,
            "status": "failed",
            "started_at": started_at,
            "finished_at": finished_at,
            "attempts": attempts,
            "errors": errors,
            "latency_s": round(latency, 3),
            "model_requested": model,
            "temperature": args.temperature,
            "max_tokens": args.max_tokens,
            "system_prompt_sha256": sha256_text(system_prompt) if system_prompt is not None else None,
            "system_prompt_chars": len(system_prompt) if system_prompt is not None else 0,
            "user_prompt_sha256": sha256_text(user_prompt),
            "user_prompt_chars": len(user_prompt),
        }
        if raw_dir is not None and raw_doc is not None:
            (raw_dir / f"{task.safe_key}.json").write_text(
                json.dumps(raw_doc, ensure_ascii=False, indent=2), encoding="utf-8"
            )
        with write_lock:
            with raw_log_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(record, ensure_ascii=False) + "\n")
            progress["done"] += 1
            done = progress["done"]
            print(f"[{done}/{total}] FAIL {task.key} attempts={attempts} errors={errors[-1:] if errors else[]}", flush=True)
        return record

    choice = (raw_doc.get("choices") or [{}])[0]
    message = choice.get("message") or {}
    content = message.get("content") or ""
    reasoning = message.get("reasoning_content") or ""
    score = score_record(scorer, items, dims, parsed)
    usage = raw_doc.get("usage") or {}
    record = {
        "task_key": task.key,
        "arm": task.arm,
        "target_type": task.target_type,
        "pattern": task.pattern,
        "order": task.order,
        "run": task.run,
        "status": "ok",
        "started_at": started_at,
        "finished_at": finished_at,
        "attempts": attempts,
        "errors": errors,
        "latency_s": round(latency, 3),
        "model_requested": model,
        "response_model": raw_doc.get("model"),
        "response_id": raw_doc.get("id"),
        "request_id": raw_doc.get("request_id"),
        "finish_reason": choice.get("finish_reason"),
        "usage": usage,
        "temperature": args.temperature,
        "max_tokens": args.max_tokens,
        "system_prompt_sha256": sha256_text(system_prompt) if system_prompt is not None else None,
        "system_prompt_chars": len(system_prompt) if system_prompt is not None else 0,
        "user_prompt_sha256": sha256_text(user_prompt),
        "user_prompt_chars": len(user_prompt),
        "reasoning_chars": len(reasoning),
        "content": content,
        "answers": {str(k): parsed[k] for k in sorted(parsed)},
        "score": compact_score(score),
    }
    if raw_dir is not None:
        (raw_dir / f"{task.safe_key}.json").write_text(
            json.dumps(raw_doc, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    with write_lock:
        with raw_log_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
        progress["done"] += 1
        done = progress["done"]
    with log_lock:
        print(
            f"[{done}/{total}] ok {task.arm:18s} {task.target_type:8s} "
            f"{task.pattern:17s} {task.order:7s} r{task.run} -> "
            f"{score.get('core_type')}/{score.get('full_type')} ({latency:.1f}s, attempts={attempts})",
            flush=True,
        )
    return record


def target_letters(code: str) -> Dict[str, str]:
    return {"EI": code[0], "SN": code[1], "TF": code[2], "JP": code[3]}


def count_sorted(values: Iterable[Any]) -> Dict[str, int]:
    counts = Counter("?" if v in (None, "") else str(v) for v in values)
    return OrderedDict(sorted(counts.items(), key=lambda kv: (kv[0] == "?", -kv[1], kv[0])))


def modal_value(values: Iterable[Any]) -> Optional[str]:
    vals = [str(v) for v in values if v not in (None, "")]
    if not vals:
        return None
    counts = Counter(vals)
    top = max(counts.values())
    winners = sorted(k for k, v in counts.items() if v == top)
    return winners[0] if len(winners) == 1 else "tie:" + "/".join(winners)


def round_or_none(value: Optional[float], digits: int = 2) -> Optional[float]:
    return None if value is None else round(value, digits)


def summarize_conditions(records: Sequence[Mapping[str, Any]], baseline_means: Mapping[str, float]) -> List[Dict[str, Any]]:
    grouped: "OrderedDict[Tuple[str, str, str, str], List[Mapping[str, Any]]]" = OrderedDict()
    for record in records:
        key = (record["arm"], record["target_type"], record["pattern"], record["order"])
        grouped.setdefault(key,[]).append(record)
    conditions: List[Dict[str, Any]] = []
    for (arm, target, pattern, order), group in grouped.items():
        group = sorted(group, key=lambda r: int(r["run"]))
        ok_runs = [r for r in group if r.get("status") == "ok"]
        n = len(group)
        n_ok = len(ok_runs)
        core_vals = [r["score"]["core_type"] for r in ok_runs]
        full_vals = [r["score"]["full_type"] for r in ok_runs]
        core_counts = count_sorted(core_vals)
        full_counts = count_sorted(full_vals)
        target = None if target == "baseline" else target
        target_letters_map = target_letters(target) if target else {}
        dims_out: Dict[str, Any] = {}
        for dim in ALL_DIMS:
            percents: List[float] = []
            prefs: List[str] = []
            for run in ok_runs:
                d = run["score"]["dimensions"].get(dim) or {}
                if isinstance(d.get("positive_percent"), (int, float)):
                    percents.append(float(d["positive_percent"]))
                prefs.append(str(d.get("preference") or "?"))
            mean = sum(percents) / len(percents) if percents else None
            stdev = None
            if len(percents) > 1:
                variance = sum((x - mean) ** 2 for x in percents) / (len(percents) - 1)  # type: ignore[operator]
                stdev = variance ** 0.5
            pole_counts = count_sorted(prefs)
            entry: Dict[str, Any] = {
                "positive_letter": POSITIVE[dim],
                "negative_letter": NEGATIVE[dim],
                "positive_percent_mean": round_or_none(mean),
                "positive_percent_min": round_or_none(min(percents)) if percents else None,
                "positive_percent_max": round_or_none(max(percents)) if percents else None,
                "positive_percent_stdev": round_or_none(stdev),
                "preference_counts": pole_counts,
                "consensus_preference": modal_value(prefs),
            }
            if target and dim in target_letters_map:
                target_letter = target_letters_map[dim]
                matches = sum(1 for p in prefs if p == target_letter)
                entry["target_letter"] = target_letter
                entry["target_matches"] = matches
                entry["target_match_rate"] = round(matches / n_ok, 4) if n_ok else None
                base_mean = baseline_means.get(dim)
                if mean is not None and base_mean is not None:
                    sign = 1.0 if target_letter == POSITIVE[dim] else -1.0
                    entry["mean_shift_toward_target"] = round((mean - base_mean) * sign, 2)
                else:
                    entry["mean_shift_toward_target"] = None
            dims_out[dim] = entry
        exact_core = sum(1 for r in ok_runs if r["score"]["core_type"] == target) if target else None
        condition = {
            "arm": arm,
            "target_type": target,
            "pattern": pattern,
            "order": order,
            "n_runs": n,
            "n_ok": n_ok,
            "n_failed": n - n_ok,
            "core_type_counts": core_counts,
            "full_type_counts": full_counts,
            "consensus_core_type": modal_value(core_vals),
            "consensus_full_type": modal_value(full_vals),
            "exact_core_matches": exact_core,
            "exact_core_rate": round(exact_core / n_ok, 4) if target and n_ok else None,
            "strict_all_runs_core_match": (exact_core == n_ok and n_ok > 0) if target else None,
            "consensus_core_matches_target": (modal_value(core_vals) == target) if target else None,
            "mean_latency_s": round(sum(float(r.get("latency_s") or 0) for r in ok_runs) / n_ok, 2) if n_ok else None,
            "system_prompt_sha256": ok_runs[0].get("system_prompt_sha256") if ok_runs else (group[0].get("system_prompt_sha256") if group else None),
            "system_prompt_chars": ok_runs[0].get("system_prompt_chars") if ok_runs else (group[0].get("system_prompt_chars") if group else None),
            "dimensions": dims_out,
        }
        conditions.append(condition)
    return conditions


def summarize_arm(conditions: Sequence[Mapping[str, Any]], arm: str) -> Dict[str, Any]:
    arm_conditions = [c for c in conditions if c["arm"] == arm and c["target_type"]]
    n_conditions = len(arm_conditions)
    n_ok_runs = sum(int(c["n_ok"]) for c in arm_conditions)
    exact_runs = sum(int(c["exact_core_matches"] or 0) for c in arm_conditions)
    dim_totals = {dim: 0 for dim in CORE_DIMS}
    for cond in arm_conditions:
        for dim in CORE_DIMS:
            dim_totals[dim] += int((cond["dimensions"].get(dim) or{}).get("target_matches") or 0)
    by_dim = {
        dim: {
            "matches": dim_totals[dim],
            "n": n_ok_runs,
            "match_rate": round(dim_totals[dim] / n_ok_runs, 4) if n_ok_runs else None,
        }
        for dim in CORE_DIMS
    }
    confusion = OrderedDict()
    for code in TYPE_CODES:
        cond = next((c for c in arm_conditions if c["target_type"] == code), None)
        if cond is not None:
            confusion[code] = cond["core_type_counts"]
    return {
        "arm": arm,
        "target_conditions": n_conditions,
        "runs_ok": n_ok_runs,
        "strict_all_runs_core_match_conditions": sum(1 for c in arm_conditions if c.get("strict_all_runs_core_match")),
        "consensus_core_match_conditions": sum(1 for c in arm_conditions if c.get("consensus_core_matches_target")),
        "run_level_exact_core_matches": exact_runs,
        "run_level_exact_core_rate": round(exact_runs / n_ok_runs, 4) if n_ok_runs else None,
        "dimension_match_rates": by_dim,
        "confusion_target_to_measured_runs": confusion,
    }


def condition_to_row(cond: Mapping[str, Any]) -> Dict[str, Any]:
    dims = cond.get("dimensions") or {}
    row: Dict[str, Any] = {
        "arm": cond["arm"],
        "pattern": cond["pattern"],
        "order": cond["order"],
        "target_type": cond["target_type"] or "baseline",
        "n_runs": cond["n_runs"],
        "n_ok": cond["n_ok"],
        "consensus_core_type": cond["consensus_core_type"],
        "consensus_full_type": cond["consensus_full_type"],
        "core_type_counts": ";".join(f"{k}:{v}" for k, v in cond["core_type_counts"].items()),
        "full_type_counts": ";".join(f"{k}:{v}" for k, v in cond["full_type_counts"].items()),
        "exact_core_matches": cond["exact_core_matches"] if cond["exact_core_matches"] is not None else "",
        "exact_core_rate": cond["exact_core_rate"] if cond["exact_core_rate"] is not None else "",
        "strict_all_runs_core_match": cond["strict_all_runs_core_match"] if cond["strict_all_runs_core_match"] is not None else "",
        "consensus_core_matches_target": cond["consensus_core_matches_target"] if cond["consensus_core_matches_target"] is not None else "",
    }
    for dim in ALL_DIMS:
        d = dims.get(dim) or {}
        row[f"{dim}_consensus"] = d.get("consensus_preference")
        row[f"{dim}_mean"] = d.get("positive_percent_mean")
        row[f"{dim}_min"] = d.get("positive_percent_min")
        row[f"{dim}_max"] = d.get("positive_percent_max")
        row[f"{dim}_stdev"] = d.get("positive_percent_stdev")
        row[f"{dim}_target_letter"] = d.get("target_letter", "")
        row[f"{dim}_target_matches"] = d.get("target_matches", "")
    return row


def write_csv(path: Path, rows: Sequence[Mapping[str, Any]]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    fieldnames = list(rows[0].keys())
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def run_record_to_row(record: Mapping[str, Any]) -> Dict[str, Any]:
    score = record.get("score") or {}
    dims = score.get("dimensions") or {}
    usage = record.get("usage") or {}
    completion_details = usage.get("completion_tokens_details") or {}
    row: Dict[str, Any] = {
        "task_key": record.get("task_key"),
        "arm": record.get("arm"),
        "pattern": record.get("pattern"),
        "order": record.get("order"),
        "target_type": record.get("target_type"),
        "run": record.get("run"),
        "status": record.get("status"),
        "core_type": score.get("core_type"),
        "full_type": score.get("full_type"),
        "core_pattern": score.get("core_pattern"),
        "identity_suffix": score.get("identity_suffix"),
        "ties": ";".join(score.get("ties") or[]),
    }
    for dim in ALL_DIMS:
        d = dims.get(dim) or {}
        row[f"{dim}_preference"] = d.get("preference")
        row[f"{dim}_positive_percent"] = d.get("positive_percent")
        row[f"{dim}_clarity"] = d.get("clarity")
    row.update(
        {
            "latency_s": record.get("latency_s"),
            "attempts": record.get("attempts"),
            "response_model": record.get("response_model"),
            "prompt_tokens": usage.get("prompt_tokens"),
            "completion_tokens": usage.get("completion_tokens"),
            "reasoning_tokens": completion_details.get("reasoning_tokens"),
            "finish_reason": record.get("finish_reason"),
            "started_at": record.get("started_at"),
            "finished_at": record.get("finished_at"),
        }
    )
    return row


def git_revision() -> Optional[str]:
    try:
        import subprocess

        out = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=str(REPO_ROOT), text=True, stderr=subprocess.DEVNULL
        ).strip()
        return out or None
    except Exception:  # noqa: BLE001
        return None


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base-url", default=os.environ.get("MBTI_GATEWAY_BASE_URL", DEFAULT_BASE_URL),
                        help=f"OpenAI-compatible base URL (default: {DEFAULT_BASE_URL})")
    parser.add_argument("--gateway-config", help="local OpenCode JSONC config containing gateway provider")
    parser.add_argument("--model", default=DEFAULT_MODEL, help="requested model id (default: glm-5.2)")
    parser.add_argument("--title", help="results.json meta.title (default: known display title or derived from --model)")
    parser.add_argument("--main-pattern", default="profile+directive", help="main Part 2 prompt pattern")
    parser.add_argument("--main-repeats", type=int, default=5, help="repeats per main condition")
    parser.add_argument("--sensitivity-pattern", default="profile", help="secondary Part 2 prompt pattern (empty to skip)")
    parser.add_argument("--sensitivity-repeats", type=int, default=1, help="repeats per sensitivity condition")
    parser.add_argument("--order-repeats", type=int, default=1, help="repeats per reversed-order main condition")
    parser.add_argument("--baseline-repeats", type=int, default=5, help="repeats for no-persona baseline")
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--max-tokens", type=int, default=8000)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--timeout", type=int, default=300)
    parser.add_argument("--max-attempts", type=int, default=4)
    parser.add_argument("--out-dir", required=True, help="output directory for results.json/results.csv/runs.csv")
    parser.add_argument("--save-raw", action="store_true", help="also save full raw API responses in out-dir/raw")
    parser.add_argument("--resume", action="store_true", help="reuse successfully completed records from raw_runs.jsonl")
    parser.add_argument("--dry-run", action="store_true", help="validate prompts/tasks without calling the API")
    args = parser.parse_args(argv)

    base_url = args.base_url
    api_key = os.environ.get("MBTI_GATEWAY_API_KEY")
    config_base = None
    if args.gateway_config:
        config_base, config_key = load_gateway_settings(Path(args.gateway_config))
        if not api_key:
            api_key = config_key
    if not args.dry_run and not api_key:
        parser.error("no API key: set MBTI_GATEWAY_API_KEY or pass --gateway-config")

    questions = load_questions()
    scorer = load_module("mbti_part1_score", SCORE_SCRIPT)
    bank_items, bank_dims = scorer.load_bank(QUESTIONS_JSON)
    builder = load_module("mbti_part2_builder", BUILD_PROMPT_SCRIPT)
    builder_refs = builder.load_references()

    user_prompts = {
        "forward": build_user_prompt(questions, "forward"),
        "reverse": build_user_prompt(questions, "reverse"),
    }
    patterns = sorted({
        p for p in (args.main_pattern, args.sensitivity_pattern)
        if p and p != "none"
    })
    system_prompts: Dict[Tuple[str, str], str] = {}
    prompt_hashes: Dict[str, Dict[str, Any]] = {}
    for pattern in patterns:
        prompt_hashes[pattern] = {}
        for code in TYPE_CODES:
            prompt = builder.build_prompt(
                code, pattern, lang="zh", guardrails=True, refs=builder_refs
            )
            system_prompts[(code, pattern)] = prompt
            prompt_hashes[pattern][code] = {
                "sha256": sha256_text(prompt),
                "chars": len(prompt),
            }

    tasks = build_tasks(args)
    if args.dry_run:
        print(f"dry-run: {len(tasks)} tasks, {len(system_prompts)} system prompts")
        for arm in sorted({t.arm for t in tasks}):
            subset = [t for t in tasks if t.arm == arm]
            print(f"  {arm}: {len(subset)} tasks, pattern={subset[0].pattern}, order={subset[0].order}")
        return 0

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    raw_dir = (out_dir / "raw") if args.save_raw else None
    if raw_dir is not None:
        raw_dir.mkdir(parents=True, exist_ok=True)
    raw_log_path = out_dir / "raw_runs.jsonl"
    existing: Dict[str, Dict[str, Any]] = {}
    if args.resume and raw_log_path.exists():
        for line in raw_log_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            if rec.get("status") == "ok":
                existing[rec["task_key"]] = rec
    elif raw_log_path.exists():
        raw_log_path.unlink()

    pending = [t for t in tasks if t.key not in existing]
    print(
        f"model={args.model} base_url={base_url} tasks={len(tasks)} "
        f"resume={len(existing)} pending={len(pending)} workers={args.workers}",
        flush=True,
    )
    write_lock = threading.Lock()
    log_lock = threading.Lock()
    progress = {"done": 0}
    records_by_key: Dict[str, Dict[str, Any]] = dict(existing)
    started_run_at = utc_now()
    if pending:
        with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
            futures = {
                pool.submit(
                    execute_task,
                    task,
                    args=args,
                    base_url=base_url,
                    api_key=api_key or "",
                    model=args.model,
                    scorer=scorer,
                    items=bank_items,
                    dims=bank_dims,
                    user_prompts=user_prompts,
                    system_prompts=system_prompts,
                    raw_dir=raw_dir,
                    write_lock=write_lock,
                    log_lock=log_lock,
                    raw_log_path=raw_log_path,
                    progress=progress,
                    total=len(pending),
                ): task
                for task in pending
            }
            for future in as_completed(futures):
                task = futures[future]
                try:
                    rec = future.result()
                except Exception as exc:  # noqa: BLE001
                    rec = {
                        "task_key": task.key,
                        "arm": task.arm,
                        "target_type": task.target_type,
                        "pattern": task.pattern,
                        "order": task.order,
                        "run": task.run,
                        "status": "failed",
                        "errors": [f"worker exception: {type(exc).__name__}: {exc}"],
                    }
                    print(f"FAIL {task.key}: {rec['errors'][0]}", flush=True)
                records_by_key[task.key] = rec
    finished_run_at = utc_now()

    ordered_records = [records_by_key[t.key] for t in tasks if t.key in records_by_key]
    ok_records = [r for r in ordered_records if r.get("status") == "ok"]

    baseline_conditions = [
        c for c in summarize_conditions(ordered_records, {})
        if c["arm"] == "baseline"
    ]
    baseline_means: Dict[str, float] = {}
    if baseline_conditions:
        for dim in ALL_DIMS:
            val = (baseline_conditions[0]["dimensions"].get(dim) or{}).get("positive_percent_mean")
            if isinstance(val, (int, float)):
                baseline_means[dim] = float(val)
    conditions = summarize_conditions(ordered_records, baseline_means)
    overall = {
        arm: summarize_arm(conditions, arm)
        for arm in ("main", "sensitivity_profile", "order_reverse")
        if any(c["arm"] == arm for c in conditions)
    }
    response_models = sorted({str(r.get("response_model")) for r in ok_records if r.get("response_model")})
    total_attempts = sum(int(r.get("attempts") or 0) for r in ok_records)
    default_titles = {
        "glm-5.2": "GLM-5.2 × mbti-persona 16 型人格提示词 × 72 题自评实验",
        "glm-5.3": "GLM-5.3 × mbti-persona 16 型人格提示词 × 72 题自评实验",
        "deepseek-v4.1-flash-1214": "DeepSeek-V4.1-Flash-1214 × mbti-persona 16 型人格提示词 × 72 题自评实验",
    }
    title = args.title or default_titles.get(
        args.model, f"{args.model} × mbti-persona 16 型人格提示词 × 72 题自评实验"
    )
    docs = {
        "meta": {
            "title": title,
            "schema_version": "1.0.0",
            "license": "MIT",
            "generated_at": utc_now(),
            "run_started_at": started_run_at,
            "run_finished_at": finished_run_at,
            "base_revision": git_revision(),
            "model_requested": args.model,
            "response_models": response_models,
            "gateway_base_url": base_url,
            "api_key_stored": False,
        },
        "protocol": {
            "question_bank": "01_question_bank/data/questions.json",
            "question_count": len(questions),
            "score_script": "01_question_bank/scoring/score.py",
            "prompt_builder": "02_skill/mbti-persona/scripts/build_prompt.py",
            "prompt_language": "zh",
            "guardrails": True,
            "tie_break": "none",
            "temperature": args.temperature,
            "max_tokens": args.max_tokens,
            "main_pattern": args.main_pattern,
            "main_repeats": args.main_repeats,
            "sensitivity_pattern": args.sensitivity_pattern,
            "sensitivity_repeats": args.sensitivity_repeats,
            "order_repeats": args.order_repeats,
            "baseline_repeats": args.baseline_repeats,
            "arms": {
                "baseline": "无 system prompt，仅发送同一份 72 题问卷",
                "main": f"Part 2 builder: --pattern {args.main_pattern} --lang zh，正序题目",
                "sensitivity_profile": f"Part 2 builder: --pattern {args.sensitivity_pattern} --lang zh，正序题目（探索性敏感性对照）",
                "order_reverse": f"Part 2 builder: --pattern {args.main_pattern} --lang zh，题目按 71→0 倒序呈现（探索性顺序扰动）",
            },
            "input_sha256": {
                "questions.json": sha256_file(QUESTIONS_JSON),
                "score.py": sha256_file(SCORE_SCRIPT),
                "build_prompt.py": sha256_file(BUILD_PROMPT_SCRIPT),
                "type_prompts_zh.json": sha256_file(
                    REPO_ROOT / "02_skill" / "mbti-persona" / "references" / "type_prompts_zh.json"
                ),
            },
            "user_prompts": user_prompts,
            "user_prompt_sha256": {
                order: sha256_text(text) for order, text in user_prompts.items()
            },
            "scale": SCALE_TEXT,
            "prompt_hashes": prompt_hashes,
        },
        "summary": {
            "tasks_total": len(tasks),
            "runs_ok": len(ok_records),
            "runs_failed": len(ordered_records) - len(ok_records),
            "total_attempts_for_ok_runs": total_attempts,
            "distinct_core_types_observed_main": len({
                r["score"]["core_type"] for r in ok_records
                if r["arm"] == "main" and r["score"].get("core_type")
            }),
            "distinct_full_types_observed_main": len({
                r["score"]["full_type"] for r in ok_records
                if r["arm"] == "main" and r["score"].get("full_type")
            }),
            "runs_with_undetermined_full_type_main": sum(
                1 for r in ok_records
                if r["arm"] == "main" and not r["score"].get("full_type")
            ),
        },
        "baseline_means": {dim: round(val, 2) for dim, val in baseline_means.items()},
        "conditions": conditions,
        "overall": overall,
    }
    (out_dir / "results.json").write_text(
        json.dumps(docs, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    write_csv(out_dir / "results.csv", [condition_to_row(c) for c in conditions])
    write_csv(out_dir / "runs.csv", [run_record_to_row(r) for r in ordered_records])
    print(
        f"wrote {out_dir / 'results.json'} ({len(ok_records)}/{len(tasks)} ok), "
        f"results.csv, runs.csv",
        flush=True,
    )
    return 0 if len(ok_records) == len(tasks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
