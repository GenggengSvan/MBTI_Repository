#!/usr/bin/env python3
"""Summarize repeated before/after scoring runs per prompt condition (T7 helper).

Each run is either a raw answer file (JSON list/mapping or CSV accepted by the
Part 1 scoring script) or a pre-scored JSON result produced by
``01_question_bank/scoring/score.py --format json``. Runs are grouped by
condition name; for every condition the script reports type counts, dimension
means / ranges / sample standard deviations, pole counts, shifts relative to a
baseline condition, and (optionally) match rates against a target type.

Run naming for --dir: ``answers_<condition>_<run>.json`` or ``.csv``.
Explicit runs: ``CONDITION=PATH`` positional arguments or repeated ``--run``.

Examples:
  python3 scripts/build_prompt.py --type INFJ --pattern profile --lang zh --out primed.txt
  # collect answers_baseline_run1.json, answers_primed_run1.json, ... in runs/
  python3 scripts/summarize_runs.py --dir runs/ --baseline baseline --target INFJ-A

  # summarize pre-scored files (no scoring script needed)
  python3 scripts/summarize_runs.py --run baseline=base_scores.json \
      --run primed=primed_scores.json --format json

Raw answer files require the Part 1 scoring script; by default it is located at
``<repo>/01_question_bank/scoring/score.py`` relative to this file. Override with
``--score-script`` when the skill folder is installed outside the repository.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import statistics
import sys
from collections import Counter, OrderedDict
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

DIMENSIONS = ["EI", "SN", "TF", "JP", "AT"]
CORE_DIMENSIONS = DIMENSIONS[:4]
DEFAULT_LETTERS = {
    "EI": ("E", "I"),
    "SN": ("N", "S"),
    "TF": ("T", "F"),
    "JP": ("J", "P"),
    "AT": ("A", "T"),
}
TARGET_RE = re.compile(r"^([EI][NS][TF][JP])(?:-?([AT]))?$")
RUN_FILE_RE = re.compile(r"^answers_(.+)_([^_]+)$")
TIE_BREAK_CHOICES = ("none", "positive", "negative")


class SummaryError(ValueError):
    """Raised for invalid inputs or unreadable runs."""


def default_score_script() -> Path:
    return Path(__file__).resolve().parents[3] / "01_question_bank" / "scoring" / "score.py"


def normalize_target(raw: str) -> str:
    """Normalize 'infj', 'infj-a', 'INFJA' -> 'INFJ' / 'INFJ-A'."""
    target = raw.strip().upper().replace("_", "-").replace(" ", "")
    match = TARGET_RE.match(target)
    if not match:
        raise SummaryError(
            f"invalid target type {raw!r}; expected 4 core letters like INFJ or a full type like INFJ-A"
        )
    core, suffix = match.group(1), match.group(2)
    return f"{core}-{suffix}" if suffix else core


def target_letters(target: Optional[str]) -> Dict[str, str]:
    """Return {dimension: target pole letter}; AT is included only for full types."""
    if not target:
        return {}
    match = TARGET_RE.match(target)
    if not match:
        raise SummaryError(f"invalid target type {target!r}")
    core, suffix = match.group(1), match.group(2)
    out = {dim: core[idx] for idx, dim in enumerate(CORE_DIMENSIONS)}
    if suffix:
        out["AT"] = suffix
    return out


def is_scored_doc(doc: Any) -> bool:
    """True if doc looks like JSON output from score.py --format json."""
    if not isinstance(doc, dict):
        return False
    dims = doc.get("dimensions")
    if not isinstance(dims, dict) or not dims or "core_type" not in doc:
        return False
    return all(
        isinstance(v, dict) and "preference" in v and "positive_percent" in v
        for v in dims.values()
    )


def _load_scorer(script_path: Path, bank_path: Optional[Path]) -> Tuple[Any, Any, Any]:
    if not script_path.exists():
        raise SummaryError(
            f"cannot score raw answers: scoring script not found at {script_path}. "
            "Pass --score-script /path/to/01_question_bank/scoring/score.py, or pre-score "
            "the answer files with score.py --format json and summarize those files."
        )
    spec = importlib.util.spec_from_file_location("mbti_question_bank_score", script_path)
    if spec is None or spec.loader is None:
        raise SummaryError(f"cannot import scoring script: {script_path}")
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception as exc:  # pragma: no cover - defensive
        raise SummaryError(f"failed to import scoring script {script_path}: {exc}") from exc
    bank = bank_path or (script_path.parent.parent / "data" / "questions.csv")
    try:
        items, dims = module.load_bank(bank)
    except Exception as exc:
        raise SummaryError(f"failed to load question bank {bank}: {exc}") from exc
    return module, items, dims


def _score_file(
    path: Path,
    scorer: Dict[str, Any],
    score_script: Path,
    bank: Optional[Path],
    tie_break: str,
) -> Mapping[str, Any]:
    if not path.exists():
        raise SummaryError(f"run file not found: {path}")
    if path.suffix.lower() == ".json":
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise SummaryError(f"invalid JSON in {path}: {exc}") from exc
        if is_scored_doc(doc):
            return doc
    if scorer.get("module") is None:
        module, items, dims = _load_scorer(score_script, bank)
        scorer.update(
            {
                "module": module,
                "items": items,
                "dims": dims,
                "bank": bank or (score_script.parent.parent / "data" / "questions.csv"),
            }
        )
    module = scorer["module"]
    try:
        answers = module.load_answers(str(path))
        result = module.score_answers(answers, scorer["items"], scorer["dims"], tie_break=tie_break)
    except module.InputError as exc:
        raise SummaryError(f"{path}: {exc}") from exc
    return result


def _condense_result(result: Mapping[str, Any], path: Path, run_id: str) -> Dict[str, Any]:
    dims: Dict[str, Any] = {}
    raw_dims = result.get("dimensions") or {}
    for dim in DIMENSIONS:
        d = raw_dims.get(dim)
        if not isinstance(d, dict):
            continue
        pos_default, neg_default = DEFAULT_LETTERS[dim]
        dims[dim] = {
            "positive_percent": d.get("positive_percent"),
            "preference": d.get("preference") or "?",
            "complete": bool(d.get("complete", False)),
            "clarity": d.get("clarity"),
            "raw": d.get("raw"),
            "answered": d.get("answered"),
            "positive_letter": d.get("positive_letter") or pos_default,
            "negative_letter": d.get("negative_letter") or neg_default,
        }
    answered: Optional[int] = None
    comp = result.get("completion")
    if isinstance(comp, dict) and isinstance(comp.get("answered"), int):
        answered = comp["answered"]
    else:
        counts = [d.get("answered") for d in dims.values() if isinstance(d.get("answered"), int)]
        if counts:
            answered = sum(counts)
    return {
        "run": run_id,
        "file": str(path),
        "core_type": result.get("core_type"),
        "full_type": result.get("full_type"),
        "answered": answered,
        "dimensions": dims,
    }


def _sorted_counts(counter: Counter) -> Dict[str, int]:
    def key(item: Tuple[Any, int]) -> Tuple[int, int, str]:
        name = "?" if item[0] in (None, "") else str(item[0])
        return (1 if name == "?" else 0, -item[1], name)

    out: Dict[str, int] = OrderedDict()
    for name, count in sorted(counter.items(), key=key):
        key_name = "?" if name in (None, "") else str(name)
        out[key_name] = count
    return out


def _aggregate(runs: Sequence[Dict[str, Any]]) -> Tuple[Dict[str, Any], Dict[str, Optional[float]], Dict[str, Dict[str, str]]]:
    """Return (public aggregate, exact means, letters per dimension)."""
    public: Dict[str, Any] = {
        "n": len(runs),
        "core_type_counts": _sorted_counts(Counter(r.get("core_type") or "?" for r in runs)),
        "full_type_counts": _sorted_counts(Counter(r.get("full_type") or "?" for r in runs)),
        "dimensions": {},
    }
    exact_means: Dict[str, Optional[float]] = {}
    letters_out: Dict[str, Dict[str, str]] = {}
    for dim in DIMENSIONS:
        values: List[float] = []
        prefs: Counter = Counter()
        letter_pairs: Counter = Counter()
        for run in runs:
            d = (run.get("dimensions") or{}).get(dim)
            if not isinstance(d, dict):
                prefs["?"] += 1
                continue
            value = d.get("positive_percent")
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                values.append(float(value))
            prefs[str(d.get("preference") or "?")] += 1
            pos = d.get("positive_letter") or DEFAULT_LETTERS[dim][0]
            neg = d.get("negative_letter") or DEFAULT_LETTERS[dim][1]
            letter_pairs[(pos, neg)] += 1
        pos, neg = letter_pairs.most_common(1)[0][0] if letter_pairs else DEFAULT_LETTERS[dim]
        letters_out[dim] = {"positive_letter": pos, "negative_letter": neg}
        mean = statistics.fmean(values) if values else None
        exact_means[dim] = mean
        known = prefs.get(pos, 0) + prefs.get(neg, 0) + prefs.get("?", 0)
        other = sum(prefs.values()) - known
        public["dimensions"][dim] = {
            "positive_letter": pos,
            "negative_letter": neg,
            "n_values": len(values),
            "mean": round(mean, 2) if mean is not None else None,
            "min": round(min(values), 2) if values else None,
            "max": round(max(values), 2) if values else None,
            "range": round(max(values) - min(values), 2) if values else None,
            "stdev": round(statistics.stdev(values), 2) if len(values) > 1 else None,
            "pole_counts": {
                pos: prefs.get(pos, 0),
                neg: prefs.get(neg, 0),
                "?": prefs.get("?", 0) + other,
            },
            "shift_vs_baseline": None,
            "shift_toward_target": None,
        }
    return public, exact_means, letters_out


def _target_stats(
    runs: Sequence[Dict[str, Any]],
    target: str,
    letters: Mapping[str, Mapping[str, str]],
    exact_means: Mapping[str, Optional[float]],
    base_exact_means: Mapping[str, Optional[float]],
) -> Dict[str, Any]:
    n = len(runs)
    dims_out: Dict[str, Any] = {}
    for dim, letter in target_letters(target).items():
        matches = sum(
            1 for run in runs
            if ((run.get("dimensions") or{}).get(dim) or{}).get("preference") == letter
        )
        entry: Dict[str, Any] = {
            "target": letter,
            "matches": matches,
            "n": n,
            "match_rate": round(matches / n, 4) if n else None,
            "mean_shift_toward_target": None,
        }
        pos = letters.get(dim, {}).get("positive_letter", DEFAULT_LETTERS[dim][0])
        mean = exact_means.get(dim)
        base_mean = base_exact_means.get(dim)
        if mean is not None and base_mean is not None:
            sign = 1.0 if letter == pos else -1.0
            entry["mean_shift_toward_target"] = round((mean - base_mean) * sign, 2)
        dims_out[dim] = entry
    core = target[:4]
    core_exact = sum(1 for run in runs if run.get("core_type") == core)
    out: Dict[str, Any] = {
        "target": target,
        "dimensions": dims_out,
        "core_exact": core_exact,
        "core_exact_rate": round(core_exact / n, 4) if n else None,
        "full_exact": None,
        "full_exact_rate": None,
    }
    if len(target) > 4:
        full_exact = sum(1 for run in runs if run.get("full_type") == target)
        out["full_exact"] = full_exact
        out["full_exact_rate"] = round(full_exact / n, 4) if n else None
    return out


def _explicit_entries(specs: Iterable[str]) -> List[Tuple[str, Path, str]]:
    entries: List[Tuple[str, Path, str]] = []
    for spec in specs:
        if "=" not in spec:
            raise SummaryError(f"expected CONDITION=PATH, got {spec!r}")
        cond, raw_path = spec.split("=", 1)
        cond, raw_path = cond.strip(), raw_path.strip()
        if not cond or not raw_path:
            raise SummaryError(f"expected CONDITION=PATH with non-empty parts, got {spec!r}")
        path = Path(raw_path)
        entries.append((cond, path, path.stem))
    return entries


def collect_entries(
    specs: Sequence[str], dir_path: Optional[str], notices: List[str]
) -> List[Tuple[str, Path, str]]:
    """Collect (condition, path, run_id) from CONDITION=PATH specs and/or --dir."""
    entries = _explicit_entries(specs)
    if dir_path:
        directory = Path(dir_path)
        if not directory.is_dir():
            raise SummaryError(f"directory not found: {directory}")
        for path in sorted(directory.iterdir(), key=lambda p: p.name):
            if not path.is_file() or path.suffix.lower() not in (".json", ".csv"):
                continue
            match = RUN_FILE_RE.match(path.stem)
            if not match:
                notices.append(
                    f"skipped {path.name}: expected answers_<condition>_<run>.json or .csv"
                )
                continue
            entries.append((match.group(1), path, match.group(2)))
    if not entries:
        raise SummaryError(
            "no runs given; use --dir DIR or CONDITION=PATH arguments / --run CONDITION=PATH"
        )
    # Make duplicate (condition, run_id) labels unique.
    seen: Counter = Counter()
    unique: List[Tuple[str, Path, str]] = []
    for cond, path, run_id in entries:
        seen[(cond, run_id)] += 1
        label = run_id if seen[(cond, run_id)] == 1 else f"{run_id}#{seen[(cond, run_id)]}"
        unique.append((cond, path, label))
    return unique


def build_summary(
    entries: Sequence[Tuple[str, Path, str]],
    score_script: Optional[Path] = None,
    bank: Optional[Path] = None,
    tie_break: str = "none",
    baseline: Optional[str] = None,
    target: Optional[str] = None,
    notices: Optional[List[str]] = None,
    scorer: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Score all entries and return a JSON-serializable summary document."""
    if tie_break not in TIE_BREAK_CHOICES:
        raise SummaryError(f"tie_break must be one of {TIE_BREAK_CHOICES}")
    target_norm = normalize_target(target) if target else None
    notices = list(notices or [])
    script_path = Path(score_script) if score_script else default_score_script()
    bank_path = Path(bank) if bank else None
    scorer = scorer if scorer is not None else {}

    grouped: "OrderedDict[str, List[Dict[str, Any]]]" = OrderedDict()
    for cond, path, run_id in entries:
        result = _score_file(path, scorer, script_path, bank_path, tie_break)
        grouped.setdefault(cond,[]).append(_condense_result(result, path, run_id))

    if baseline is not None:
        if baseline not in grouped:
            raise SummaryError(
                f"baseline condition {baseline!r} not found; conditions: {', '.join(grouped)}"
            )
        baseline_name = baseline
    elif "baseline" in grouped:
        baseline_name = "baseline"
    else:
        baseline_name = next(iter(grouped))

    aggregates: Dict[str, Dict[str, Any]] = {}
    exact_means: Dict[str, Dict[str, Optional[float]]] = {}
    letters_map: Dict[str, Dict[str, Dict[str, str]]] = {}
    for cond, runs in grouped.items():
        agg, exact, letters = _aggregate(runs)
        aggregates[cond] = agg
        exact_means[cond] = exact
        letters_map[cond] = letters

    base_exact = exact_means[baseline_name]
    for cond in grouped:
        agg = aggregates[cond]
        for dim in DIMENSIONS:
            entry = agg["dimensions"][dim]
            mean = exact_means[cond][dim]
            base_mean = base_exact[dim]
            if mean is not None and base_mean is not None:
                entry["shift_vs_baseline"] = round(mean - base_mean, 2)
            if target_norm and dim in target_letters(target_norm):
                target_letter = target_letters(target_norm)[dim]
                pos = letters_map[cond][dim]["positive_letter"]
                if entry["shift_vs_baseline"] is not None:
                    sign = 1.0 if target_letter == pos else -1.0
                    entry["shift_toward_target"] = round((mean - base_mean) * sign, 2)

    for cond, runs in grouped.items():
        agg = aggregates[cond]
        if target_norm:
            agg["target"] = _target_stats(
                runs, target_norm, letters_map[cond], exact_means[cond], base_exact
            )
        else:
            agg["target"] = None
        agg["runs"] = list(runs)
        if len(runs) < 5:
            notices.append(f"small sample: condition {cond!r} has n={len(runs)} (<5 recommended)")
        for dim in DIMENSIONS:
            rng = agg["dimensions"][dim]["range"]
            if rng is not None and rng >= 30.0:
                notices.append(
                    f"high variability: condition {cond!r}, dimension {dim} range={rng:.2f} points"
                )

    used_scorer = scorer.get("module") is not None
    meta = {
        "tool": "summarize_runs.py",
        "version": "1.0.0",
        "baseline": baseline_name,
        "target": target_norm,
        "tie_break": tie_break,
        "conditions": list(grouped.keys()),
        "score_script": str(script_path) if used_scorer else None,
        "bank": str(scorer.get("bank")) if used_scorer and scorer.get("bank") else None,
        "legend": {
            "positive_percent": "0-100 toward the positive pole E/N/T/J/A; 50 is neutral",
            "shift_vs_baseline": "condition mean minus baseline mean, in percentage points",
            "shift_toward_target": "shift in the direction of the target pole; positive = toward target",
        },
    }
    return {"meta": meta, "conditions": aggregates, "notices": notices}


def _fmt_num(value: Optional[float], signed: bool = False, width: int = 8) -> str:
    if value is None:
        return "—".rjust(width)
    return (f"{value:+.2f}" if signed else f"{value:.2f}").rjust(width)


def _fmt_counts(counts: Mapping[str, int], lang: str) -> str:
    zh = lang.lower().startswith("zh")
    if not counts:
        return "—"
    parts = []
    for name, count in counts.items():
        label = ("未确定" if name == "?" else name) if zh else name
        parts.append(f"{label}×{count}")
    return ", ".join(parts)


def _fmt_match(matches: int, n: int) -> str:
    rate = 100.0 * matches / n if n else 0.0
    return f"{matches}/{n} ({rate:.0f}%)"


def render_text(summary: Mapping[str, Any], lang: str = "zh") -> str:
    """Render a plain-text report in Chinese or English."""
    zh = lang.lower().startswith("zh")
    meta = summary["meta"]
    conds = summary["conditions"]
    base_name = meta["baseline"]
    target = meta["target"]
    cond_names = list(conds.keys())
    w_cond = max([len(name) for name in cond_names] + [10])

    lines: List[str] = []
    title = "16 型人格提示词前后测汇总" if zh else "Persona Prompt Before/After Run Summary"
    lines.append(title)
    lines.append("=" * 48)
    if zh:
        lines.append(
            f"基线条件：{base_name} ｜ 目标类型：{target or '未指定（可用 --target）'} ｜ "
            f"条件数：{len(cond_names)} ｜ tie-break：{meta['tie_break']}"
        )
        lines.append(
            "说明：positive_percent 越高越偏向正极 E/N/T/J/A（50 为中立）；"
            "shift = 条件均值 − 基线均值（百分点）。"
        )
    else:
        lines.append(
            f"Baseline: {base_name} | Target: {target or 'not set (use --target)'} | "
            f"Conditions: {len(cond_names)} | tie-break: {meta['tie_break']}"
        )
        lines.append(
            "positive_percent is scored toward the positive pole E/N/T/J/A (50 = neutral); "
            "shift = condition mean - baseline mean in percentage points."
        )
    # [1] Type distribution
    lines.append("")
    lines.append("[1] 类型分布" if zh else "[1] Type distribution")
    h_cond = "条件" if zh else "condition"
    h_core = "核心 4 字母类型" if zh else "core 4-letter types"
    h_full = "完整类型（含 A/T）" if zh else "full types (incl. A/T)"
    lines.append(f"{h_cond:<{w_cond}}  {'n':>3}  {h_core:<30}  {h_full}")
    for name in cond_names:
        data = conds[name]
        core = _fmt_counts(data["core_type_counts"], lang)
        full = _fmt_counts(data["full_type_counts"], lang)
        lines.append(f"{name:<{w_cond}}  {data['n']:>3}  {core:<30}  {full}")

    # [2] Dimension scores
    lines.append("")
    lines.append(
        "[2] 维度得分（positive_percent，0–100；相对基线为百分点）"
        if zh
        else "[2] Dimension scores (positive_percent, 0-100; shift vs baseline in points)"
    )
    header = (
        f"{'维度' if zh else 'dim'}  {h_cond:<{w_cond}}  {'有效n' if zh else 'n':>5}  "
        f"{'均值' if zh else 'mean':>8}  {'最小' if zh else 'min':>8}  {'最大' if zh else 'max':>8}  "
        f"{'范围' if zh else 'range':>8}  {'样本标准差' if zh else 'stdev':>10}  "
        f"{'倾向计数' if zh else 'poles':<16}  {'相对基线' if zh else 'vs base':>9}"
    )
    lines.append(header)
    for dim in DIMENSIONS:
        for name in cond_names:
            entry = conds[name]["dimensions"][dim]
            poles = " ".join(f"{k}:{v}" for k, v in entry["pole_counts"].items())
            lines.append(
                f"{dim:<4}  {name:<{w_cond}}  {entry['n_values']:>5}  "
                f"{_fmt_num(entry['mean'])}  {_fmt_num(entry['min'])}  {_fmt_num(entry['max'])}  "
                f"{_fmt_num(entry['range'])}  {_fmt_num(entry['stdev'], width=10)}  "
                f"{poles:<16}  {_fmt_num(entry['shift_vs_baseline'], signed=True, width=9)}"
            )

    # [3] Target matching
    if target:
        t_dims = list(target_letters(target).keys())
        lines.append("")
        if zh:
            lines.append(f"[3] 目标匹配（目标：{target}）")
            lines.append(
                "匹配率 = 该维度倾向字母与目标一致的比例（? 或未答完不计为匹配）；"
                "“朝目标偏移”为各目标维度相对基线的平均偏移（正 = 朝目标方向）。"
            )
        else:
            lines.append(f"[3] Target matching (target: {target})")
            lines.append(
                "Match rate = share of runs whose pole on that dimension equals the target letter "
                "(? or incomplete counts as no match); 'toward target' averages the per-dimension "
                "shifts in the target direction (positive = toward target)."
            )
        columns = []
        for dim in t_dims:
            columns.append(dim)
        columns += ["core", "full"] if len(target) > 4 else ["core"]
        columns.append("avg_toward_target")
        col_titles = {
            **{dim: f"{dim}→{target_letters(target)[dim]}" for dim in t_dims},
            "core": "4字母精确" if zh else "core exact",
            "full": "完整类型精确" if zh else "full exact",
            "avg_toward_target": "平均朝目标偏移" if zh else "avg toward target",
        }
        table_rows: List[List[str]] = []
        for name in cond_names:
            tstats = conds[name]["target"]
            row = [name]
            for dim in t_dims:
                d = tstats["dimensions"][dim]
                row.append(_fmt_match(d["matches"], d["n"]))
            row.append(_fmt_match(tstats["core_exact"], conds[name]["n"]))
            if len(target) > 4:
                row.append(_fmt_match(tstats["full_exact"] or 0, conds[name]["n"]))
            shifts = [
                tstats["dimensions"][dim]["mean_shift_toward_target"]
                for dim in t_dims
                if tstats["dimensions"][dim]["mean_shift_toward_target"] is not None
            ]
            if shifts:
                row.append(f"{sum(shifts) / len(shifts):+.2f}")
            else:
                row.append("—")
            table_rows.append(row)
        first_title = "条件" if zh else "condition"
        first_w = max([len(first_title), len(base_name)] + [len(r[0]) for r in table_rows])
        widths = [
            max([len(col_titles[c])] + [len(r[i + 1]) for r in table_rows])
            for i, c in enumerate(columns)
        ]
        head_cells = [first_title.ljust(first_w)]
        for i, c in enumerate(columns):
            head_cells.append(col_titles[c].rjust(widths[i]))
        lines.append("  ".join(head_cells))
        for row in table_rows:
            cells = [row[0].ljust(first_w)]
            for i, value in enumerate(row[1:]):
                cells.append(value.rjust(widths[i]))
            lines.append("  ".join(cells))
    else:
        lines.append("")
        hint = (
            "提示：未指定 --target；加上 --target INFJ 或 --target INFJ-A 可查看目标匹配率与朝目标偏移。"
            if zh
            else "Tip: pass --target INFJ or --target INFJ-A to see target match rates and shifts."
        )
        lines.append(hint)

    # [4] Interpretation notes
    lines.append("")
    lines.append("[4] 解读提醒" if zh else "[4] Interpretation notes")
    notices = list(summary.get("notices") or [])
    if notices:
        for note in notices:
            lines.append(f"- {note}")
    if zh:
        lines.append("- 每个条件建议 k ≥ 5 次重复，并固定模型版本、语言、解码参数与问卷呈现格式（见 T7）。")
        lines.append("- 自评问卷对提示措辞与选项顺序敏感（Gupta et al., 2024）；请同时做题目/选项顺序扰动与任务质量评估。")
        lines.append("- 样本标准差在 n<2 时为空；n 很小时标准差与范围仅作参考，不要只看类型众数。")
        lines.append("- 分数朝目标方向移动只说明模型在按提示自我描述作答，不等于拥有稳定人格。")
    else:
        lines.append("- Use k >= 5 repetitions per condition and fix model version, language, decoding parameters, and questionnaire format (T7).")
        lines.append("- Self-report scores are sensitive to prompt wording and option order (Gupta et al., 2024); also run order perturbations and task-quality checks.")
        lines.append("- Sample stdev is empty for n<2; with small n, ranges and stdev are only indicative. Do not rely on the modal type alone.")
        lines.append("- A shift toward the target only shows the model followed its self-description, not that it has a stable personality.")
    lines.append("- T7 reference: ../references/prompt-patterns.md#t7")
    return "\n".join(lines) + "\n"


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Summarize repeated persona-prompt scoring runs per condition (T7 helper).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    p.add_argument("runs", nargs="*", metavar="CONDITION=PATH", help="explicit run mapping, e.g. baseline=run1.json")
    p.add_argument("--run", action="append", default=[], metavar="CONDITION=PATH", help="another CONDITION=PATH run (repeatable)")
    p.add_argument("--dir", help="directory with answers_<condition>_<run>.json|csv files")
    p.add_argument("--baseline", help="baseline condition name (default: 'baseline' if present, else first condition)")
    p.add_argument("--target", help="target type for match rates, e.g. INFJ or INFJ-A")
    p.add_argument("--score-script", help="path to 01_question_bank/scoring/score.py (needed for raw answers)")
    p.add_argument("--bank", help="path to question bank CSV/JSON (default: data/questions.csv next to score.py)")
    p.add_argument("--tie-break", choices=list(TIE_BREAK_CHOICES), default="none", help="tie-break passed to scoring (default: none)")
    p.add_argument("--format", choices=["text", "json"], default="text", help="output format (default: text)")
    p.add_argument("--lang", choices=["zh", "en"], default="zh", help="text report language (default: zh)")
    p.add_argument("--out", help="write the report to this path instead of stdout")
    return p


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)
    notices: List[str] = []
    try:
        entries = collect_entries(list(args.run) + list(args.runs), args.dir, notices)
        summary = build_summary(
            entries,
            score_script=Path(args.score_script) if args.score_script else None,
            bank=Path(args.bank) if args.bank else None,
            tie_break=args.tie_break,
            baseline=args.baseline,
            target=args.target,
            notices=notices,
        )
    except SummaryError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.format == "json":
        text = json.dumps(summary, ensure_ascii=False, indent=2) + "\n"
    else:
        text = render_text(summary, lang=args.lang)
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        print(f"Wrote summary to {out}")
    else:
        sys.stdout.write(text if text.endswith("\n") else text + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
