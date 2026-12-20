#!/usr/bin/env python3
"""Score the original 72-item bilingual MBTI-style question bank.

No third-party dependencies. Python 3.9+.

Examples:
    python3 score.py --answers ../examples/sample_answers.json
    python3 score.py --answers my_answers.csv --format json
    python3 score.py --interactive --lang zh --module all
    python3 score.py --interactive --lang en --module core
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Tuple

CORE_DIMENSIONS = ["EI", "SN", "TF", "JP"]
ALL_DIMENSIONS = CORE_DIMENSIONS + ["AT"]
DEFAULT_BANK = Path(__file__).resolve().parent.parent / "data" / "questions.csv"

# Fallback metadata used when only the CSV bank is available.
DIMENSIONS: Dict[str, Dict[str, str]] = {
    "EI": {
        "name_zh": "精力来源",
        "name_en": "Energy",
        "positive_pole": "E",
        "negative_pole": "I",
        "positive_letter": "E",
        "negative_letter": "I",
        "positive_label_zh": "外向 E",
        "negative_label_zh": "内向 I",
        "positive_label_en": "Extraversion E",
        "negative_label_en": "Introversion I",
    },
    "SN": {
        "name_zh": "信息获取",
        "name_en": "Information",
        "positive_pole": "N",
        "negative_pole": "S",
        "positive_letter": "N",
        "negative_letter": "S",
        "positive_label_zh": "直觉 N",
        "negative_label_zh": "实感 S",
        "positive_label_en": "Intuition N",
        "negative_label_en": "Sensing S",
    },
    "TF": {
        "name_zh": "决策方式",
        "name_en": "Decisions",
        "positive_pole": "T",
        "negative_pole": "F",
        "positive_letter": "T",
        "negative_letter": "F",
        "positive_label_zh": "思考 T",
        "negative_label_zh": "情感 F",
        "positive_label_en": "Thinking T",
        "negative_label_en": "Feeling F",
    },
    "JP": {
        "name_zh": "生活与行动",
        "name_en": "Lifestyle",
        "positive_pole": "J",
        "negative_pole": "P",
        "positive_letter": "J",
        "negative_letter": "P",
        "positive_label_zh": "判断 J",
        "negative_label_zh": "感知 P",
        "positive_label_en": "Judging J",
        "negative_label_en": "Perceiving P",
    },
    "AT": {
        "name_zh": "身份认同",
        "name_en": "Identity",
        "positive_pole": "A",
        "negative_pole": "T",
        "positive_letter": "A",
        "negative_letter": "T",
        "positive_label_zh": "坚决 A",
        "negative_label_zh": "动荡 T",
        "positive_label_en": "Assertive A",
        "negative_label_en": "Turbulent T",
    },
}

SCALE = {
    1: ("非常不同意", "Strongly disagree"),
    2: ("不同意", "Disagree"),
    3: ("有些不同意", "Slightly disagree"),
    4: ("中立", "Neither agree nor disagree"),
    5: ("有些同意", "Slightly agree"),
    6: ("同意", "Agree"),
    7: ("非常同意", "Strongly agree"),
}


class InputError(ValueError):
    """Raised for malformed banks or answer files."""


def _as_int(value: Any) -> int:
    if isinstance(value, bool):
        raise InputError("response must be an integer from 1 to 7")
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        s = value.strip()
        digits = s[1:] if s[:1] in ("+", "-") else s
        if digits.isdigit():
            return int(s)
    raise InputError(f"response must be an integer from 1 to 7, got {value!r}")


def load_bank(path: Path) -> Tuple[List[Dict[str, Any]], Dict[str, Dict[str, str]]]:
    """Load items and dimension metadata from a CSV or JSON bank."""
    path = Path(path)
    if not path.exists():
        raise InputError(f"question bank not found: {path}")
    suffix = path.suffix.lower()
    dims = {k: dict(v) for k, v in DIMENSIONS.items()}
    if suffix == ".json":
        with path.open(encoding="utf-8") as f:
            doc = json.load(f)
        raw_items = doc.get("items", doc if isinstance(doc, list) else [])
        meta_dims = doc.get("meta",{}).get("dimensions")
        if isinstance(meta_dims, dict):
            for key, value in meta_dims.items():
                if key in dims:
                    dims[key].update(value)
    elif suffix == ".csv":
        with path.open(encoding="utf-8", newline="") as f:
            raw_items = list(csv.DictReader(f))
    else:
        raise InputError(f"unsupported bank format (use .csv or .json): {path}")

    items: List[Dict[str, Any]] = []
    for raw in raw_items:
        try:
            item = {
                "id": _as_int(raw["id"]),
                "module": str(raw.get("module", "core")),
                "dimension": str(raw["dimension"]),
                "facet": str(raw.get("facet", "")),
                "keyed_pole": str(raw["keyed_pole"]),
                "direction": _as_int(raw["direction"]),
                "text_zh": str(raw.get("text_zh", "")),
                "text_en": str(raw.get("text_en", "")),
            }
        except KeyError as exc:
            raise InputError(f"bank row missing field {exc}: {raw!r}") from exc
        if item["dimension"] not in dims:
            raise InputError(f"unknown dimension {item['dimension']!r} for item {item['id']}")
        if item["direction"] not in (-1, 1):
            raise InputError(f"invalid direction for item {item['id']}: {item['direction']}")
        d = dims[item["dimension"]]
        expected = 1 if item["keyed_pole"] == d["positive_pole"] else -1
        if item["keyed_pole"] not in (d["positive_pole"], d["negative_pole"]) or item["direction"] != expected:
            raise InputError(
                f"keying mismatch for item {item['id']}: keyed_pole={item['keyed_pole']}, "
                f"direction={item['direction']}, dimension={item['dimension']}"
            )
        items.append(item)
    if not items:
        raise InputError("question bank is empty")
    if len({item["id"] for item in items}) != len(items):
        raise InputError("duplicate item ids in bank")
    items.sort(key=lambda x: x["id"])
    return items, dims


def normalize_answers(raw: Any) -> Dict[int, int]:
    """Normalize supported answer containers to {item_id: response}."""
    if isinstance(raw, dict):
        if "responses" in raw and len(raw) == 1:
            return normalize_answers(raw["responses"])
        if "responses" in raw and isinstance(raw["responses"], (list, dict)) and not any(
            str(k).isdigit() for k in raw
        ):
            return normalize_answers(raw["responses"])
        out: Dict[int, int] = {}
        for key, value in raw.items():
            if value is None or (isinstance(value, str) and not value.strip()):
                continue
            key_s = str(key).strip()
            if key_s[:1].lower() == "q":
                key_s = key_s[1:]
            if not key_s.isdigit():
                raise InputError(f"answer key must be an item id, got {key!r}")
            item_id = int(key_s)
            value_int = _as_int(value)
            if not 1 <= value_int <= 7:
                raise InputError(f"answer for item {item_id} must be 1..7, got {value_int}")
            if item_id in out:
                raise InputError(f"duplicate answer for item {item_id}")
            out[item_id] = value_int
        return out
    if isinstance(raw, list):
        out = {}
        for item_id, value in enumerate(raw):
            if value is None or (isinstance(value, str) and not value.strip()):
                continue
            value_int = _as_int(value)
            if not 1 <= value_int <= 7:
                raise InputError(f"answer for item {item_id} must be 1..7, got {value_int}")
            out[item_id] = value_int
        return out
    raise InputError("answers must be a JSON list, a JSON object, or an id,response CSV")


def load_answers(path: str) -> Dict[int, int]:
    """Read answers from JSON (list or mapping) or CSV (id,response)."""
    if path == "-":
        text = sys.stdin.read()
        try:
            raw = json.loads(text)
        except json.JSONDecodeError as exc:
            raise InputError(f"stdin is not valid JSON: {exc}") from exc
        return normalize_answers(raw)
    p = Path(path)
    if not p.exists():
        raise InputError(f"answers file not found: {p}")
    if p.suffix.lower() == ".json":
        with p.open(encoding="utf-8") as f:
            try:
                raw = json.load(f)
            except json.JSONDecodeError as exc:
                raise InputError(f"invalid JSON in {p}: {exc}") from exc
        return normalize_answers(raw)
    if p.suffix.lower() == ".csv":
        out: Dict[int, int] = {}
        with p.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames:
                raise InputError(f"empty CSV: {p}")
            fields = {name.strip().lower(): name for name in reader.fieldnames if name}
            id_col = fields.get("id") or fields.get("question_id") or fields.get("q")
            value_col = None
            for candidate in ("response_1_to_7", "response", "answer", "rating", "score"):
                if candidate in fields:
                    value_col = fields[candidate]
                    break
            if not id_col or not value_col:
                raise InputError(f"CSV must have id and response/answer columns: {p}")
            for row in reader:
                raw_id = (row.get(id_col) or "").strip()
                raw_val = (row.get(value_col) or "").strip()
                if not raw_id and not raw_val:
                    continue
                if not raw_val:
                    continue
                try:
                    item_id = _as_int(raw_id)
                    val = _as_int(raw_val)
                except InputError as exc:
                    raise InputError(f"bad row in {p}: {row!r}") from exc
                if not 1 <= val <= 7:
                    raise InputError(f"answer for item {item_id} must be 1..7, got {val}")
                if item_id in out:
                    raise InputError(f"duplicate answer for item {item_id}")
                out[item_id] = val
        return out
    raise InputError(f"unsupported answers format (use .json or .csv): {p}")


def clarity_label_zh(clarity_pct: float) -> str:
    if clarity_pct >= 60:
        return "强"
    if clarity_pct >= 30:
        return "中等"
    if clarity_pct >= 10:
        return "轻微"
    return "接近中立"


def clarity_label_en(clarity_pct: float) -> str:
    if clarity_pct >= 60:
        return "strong"
    if clarity_pct >= 30:
        return "moderate"
    if clarity_pct >= 10:
        return "slight"
    return "near neutral"


def score_answers(
    answers: Mapping[int, int],
    items: List[Dict[str, Any]],
    dims: Optional[Dict[str, Dict[str, str]]] = None,
    tie_break: str = "none",
) -> Dict[str, Any]:
    """Compute dimension scores and type from normalized answers.

    Percent scores are 0..100 toward the positive pole (E, N, T, J, A).
    50.0 is neutral; a complete dimension with raw == 0 is a tie and yields '?'
    unless tie_break is 'positive' or 'negative'.
    """
    if tie_break not in ("none", "positive", "negative"):
        raise InputError("tie_break must be 'none', 'positive', or 'negative'")
    dims = dims or DIMENSIONS
    item_ids = {item["id"] for item in items}
    unknown = sorted(set(answers) - item_ids)
    if unknown:
        raise InputError(f"answers contain unknown item ids: {unknown[:10]}")

    result_dims: Dict[str, Any] = {}
    ties: List[str] = []
    warnings: List[str] = []
    letters: Dict[str, str] = {}
    identity_suffix: Optional[str] = None

    for dim in ALL_DIMENSIONS:
        meta = dims[dim]
        dim_items = [item for item in items if item["dimension"] == dim]
        expected = len(dim_items)
        if expected == 0:
            continue
        answered_items = [item for item in dim_items if item["id"] in answers]
        missing = [item["id"] for item in dim_items if item["id"] not in answers]
        n = len(answered_items)
        complete = n == expected

        if n == 0:
            entry = {
                "name_zh": meta.get("name_zh", dim),
                "name_en": meta.get("name_en", dim),
                "positive_pole": meta["positive_pole"],
                "negative_pole": meta["negative_pole"],
                "positive_letter": meta["positive_letter"],
                "negative_letter": meta["negative_letter"],
                "raw": None,
                "max_abs": 0,
                "positive_percent": None,
                "negative_percent": None,
                "clarity": None,
                "clarity_label_zh": None,
                "clarity_label_en": None,
                "preference": "?",
                "preference_label_zh": "未作答",
                "preference_label_en": "unanswered",
                "tie": False,
                "complete": False,
                "answered": 0,
                "total": expected,
                "missing_ids": missing,
            }
            result_dims[dim] = entry
            letters[dim] = "?"
            if dim in CORE_DIMENSIONS:
                warnings.append(f"{dim}: 0/{expected} answered")
            continue

        raw = sum((answers[item["id"]] - 4) * item["direction"] for item in answered_items)
        max_abs = 3 * n
        pct_pos = 50.0 + 50.0 * raw / max_abs
        clarity = 100.0 * abs(raw) / max_abs

        is_tie = complete and raw == 0
        if raw > 0:
            pref = meta["positive_letter"]
            pref_label_zh = meta["positive_label_zh"]
            pref_label_en = meta["positive_label_en"]
        elif raw < 0:
            pref = meta["negative_letter"]
            pref_label_zh = meta["negative_label_zh"]
            pref_label_en = meta["negative_label_en"]
        else:
            is_tie = complete
            if complete and tie_break == "positive":
                pref = meta["positive_letter"]
                pref_label_zh = meta["positive_label_zh"]
                pref_label_en = meta["positive_label_en"]
            elif complete and tie_break == "negative":
                pref = meta["negative_letter"]
                pref_label_zh = meta["negative_label_zh"]
                pref_label_en = meta["negative_label_en"]
            else:
                pref = "?"
                pref_label_zh = "完全居中（并列）" if complete else "未答完"
                pref_label_en = "exact tie" if complete else "incomplete"
        if is_tie:
            ties.append(dim)
        if not complete:
            pref = "?"
            pref_label_zh = "未答完"
            pref_label_en = "incomplete"
            warnings.append(
                f"{dim}: {n}/{expected} answered (missing {len(missing)} items); "
                "a definitive pole requires all items in this dimension"
            )

        # Preference is only definitive when the dimension is complete and untied/resolved.
        if complete and pref in (meta["positive_letter"], meta["negative_letter"]):
            letters[dim] = pref
        else:
            letters[dim] = "?"

        entry = {
            "name_zh": meta.get("name_zh", dim),
            "name_en": meta.get("name_en", dim),
            "positive_pole": meta["positive_pole"],
            "negative_pole": meta["negative_pole"],
            "positive_letter": meta["positive_letter"],
            "negative_letter": meta["negative_letter"],
            "raw": raw,
            "max_abs": max_abs,
            "positive_percent": round(pct_pos, 1),
            "negative_percent": round(100.0 - pct_pos, 1),
            "clarity": round(clarity, 1),
            "clarity_label_zh": clarity_label_zh(clarity),
            "clarity_label_en": clarity_label_en(clarity),
            "preference": pref,
            "preference_label_zh": pref_label_zh,
            "preference_label_en": pref_label_en,
            "tie": is_tie,
            "complete": complete,
            "answered": n,
            "total": expected,
            "missing_ids": missing,
        }
        result_dims[dim] = entry

    core_complete = all(result_dims[d]["complete"] for d in CORE_DIMENSIONS if d in result_dims)
    core_pattern = "".join(letters.get(d, "?") for d in CORE_DIMENSIONS)
    core_type = core_pattern if core_complete and "?" not in core_pattern else None
    if not core_complete:
        warnings.append("Core 60 items are incomplete; a 4-letter core type cannot be assigned.")

    if "AT" in result_dims:
        at = result_dims["AT"]
        if at["answered"] == 0:
            identity_suffix = None
        elif at["complete"] and at["preference"] in ("A", "T"):
            identity_suffix = at["preference"]
        else:
            identity_suffix = "?"
    else:
        identity_suffix = None

    full_type: Optional[str] = None
    if core_type:
        if identity_suffix is None:
            full_type = core_type
        elif identity_suffix in ("A", "T"):
            full_type = f"{core_type}-{identity_suffix}"
        else:
            full_type = None

    total_items = len(items)
    answered_total = sum(1 for item in items if item["id"] in answers)
    return {
        "core_type": core_type,
        "full_type": full_type,
        "core_pattern": core_pattern,
        "identity_suffix": identity_suffix,
        "dimensions": result_dims,
        "ties": ties,
        "warnings": warnings,
        "tie_break": tie_break,
        "completion": {
            "answered": answered_total,
            "total": total_items,
            "core_complete": core_complete,
            "identity_complete": bool(
                "AT" in result_dims
                and result_dims["AT"]["complete"]
                and result_dims["AT"]["answered"] > 0
            ),
            "identity_answered": result_dims.get("AT",{}).get("answered", 0),
        },
    }


def render_text(result: Mapping[str, Any], items: List[Dict[str, Any]], dims: Dict[str, Dict[str, str]], lang: str = "zh") -> str:
    """Render a human-readable report in Chinese or English."""
    zh = lang.lower().startswith("zh")
    lines: List[str] = []
    title = "16 型人格倾向自评结果" if zh else "MBTI-Style Self-Report Result"
    lines.append(title)
    lines.append("=" * max(24, len(title) * 2))
    quick = {"EI": "E/I", "SN": "S/N", "TF": "T/F", "JP": "J/P", "AT": "A/T"}
    for dim in ALL_DIMENSIONS:
        d = result["dimensions"].get(dim)
        if not d:
            continue
        axis = quick[dim]
        axis_name = f"{axis} {d['name_zh'] if zh else d['name_en']}"
        if d["answered"] == 0:
            lines.append(f"{axis_name} | " + ("未作答" if zh else "unanswered"))
            continue
        label = d["preference_label_zh"] if zh else d["preference_label_en"]
        if d["tie"] and result["tie_break"] == "none":
            status = "并列(?)" if zh else "tie (?)"
        elif d["tie"]:
            status = "并列已破平" if zh else "tie resolved"
        elif not d["complete"]:
            status = f"未答完 {d['answered']}/{d['total']}" if zh else f"incomplete {d['answered']}/{d['total']}"
        else:
            status = "完成" if zh else "complete"
        strength = d["clarity_label_zh"] if zh else d["clarity_label_en"]
        if zh:
            lines.append(
                f"{axis_name} | {label} | 正极 {d['positive_percent']:.1f}% / 负极 {d['negative_percent']:.1f}% "
                f"| 清晰度 {d['clarity']:.1f}%（{strength}） | {status}"
            )
        else:
            lines.append(
                f"{axis_name} | {label} | positive {d['positive_percent']:.1f}% / negative {d['negative_percent']:.1f}% "
                f"| clarity {d['clarity']:.1f}% ({strength}) | {status}"
            )
    lines.append("")
    core = result["core_type"]
    full = result["full_type"]
    suffix = result["identity_suffix"]
    if zh:
        if core:
            lines.append(f"核心 4 字母类型：{core}")
            if full:
                lines.append(f"含身份维度完整类型：{full}")
            elif suffix is None:
                lines.append("身份维度（A/T）：未作答，未附加后缀")
            else:
                lines.append("身份维度（A/T）：未答完或并列，无法确定后缀")
        else:
            lines.append(f"核心 4 字母类型：无法确定（当前模式 {result['core_pattern']}）")
            lines.append("请完成核心 60 题；身份维度 12 题为可选。")
        if result["ties"]:
            tb = {"none": "未采用强制破平，记为 ?", "positive": "已按正极破平", "negative": "已按负极破平"}[result["tie_break"]]
            lines.append(f"并列维度：{', '.join(result['ties'])}（{tb}）")
        if result["warnings"] and not core:
            for w in result["warnings"]:
                if "Core 60" not in w:
                    lines.append(f"提示：{w}")
    else:
        if core:
            lines.append(f"Core 4-letter type: {core}")
            if full:
                lines.append(f"Full type incl. identity: {full}")
            elif suffix is None:
                lines.append("Identity (A/T): unanswered; suffix not appended")
            else:
                lines.append("Identity (A/T): incomplete or tied; suffix undetermined")
        else:
            lines.append(f"Core 4-letter type: undetermined (pattern {result['core_pattern']})")
            lines.append("Complete all 60 core items; the 12 identity items are optional.")
        if result["ties"]:
            tb = {"none": "no forced tie-break, shown as ?", "positive": "forced to positive pole", "negative": "forced to negative pole"}[result["tie_break"]]
            lines.append(f"Tied dimensions: {', '.join(result['ties'])} ({tb})")
        if result["warnings"] and not core:
            for w in result["warnings"]:
                if "Core 60" not in w:
                    lines.append(f"Note: {w}")
    comp = result["completion"]
    if zh:
        lines.append(f"作答进度：{comp['answered']}/{comp['total']} 题（核心 {sum(result['dimensions'][d]['answered'] for d in CORE_DIMENSIONS)}/60，身份 {comp['identity_answered']}/12）")
        lines.append("说明：百分数表示偏向正极（E/N/T/J/A）的方向与强度；50% 为中立。清晰度 = |raw| / 最大可能值。")
        lines.append("本结果仅供自我探索、角色提示词实验与教学使用，不是临床诊断，也不是官方 MBTI 测评。")
    else:
        lines.append(f"Progress: {comp['answered']}/{comp['total']} answered (core {sum(result['dimensions'][d]['answered'] for d in CORE_DIMENSIONS)}/60, identity {comp['identity_answered']}/12)")
        lines.append("Percent is scored toward the positive pole (E/N/T/J/A); 50% is neutral. Clarity = |raw| / maximum possible |raw|.")
        lines.append("For self-exploration, role-play prompt experiments, and teaching only; not a clinical diagnosis or official MBTI assessment.")
    return "\n".join(lines)


def run_interactive(items: List[Dict[str, Any]], lang: str, module: str) -> Dict[int, int]:
    """Ask items on the command line and return {item_id: response}."""
    zh = lang.lower().startswith("zh")
    selected = [item for item in items if module == "all" or item["module"] == "core"]
    answers: Dict[int, int] = {}
    print("输入 1-7 表示同意程度；输入 s 跳过；输入 q 结束并计分。" if zh else "Enter 1-7 to answer; 's' to skip; 'q' to stop and score.")
    for idx, item in enumerate(selected, start=1):
        text = item["text_zh"] if zh else item["text_en"]
        tag = "核心" if item["module"] == "core" else "身份"
        tag_en = "core" if item["module"] == "core" else "identity"
        print(f"\n[{idx}/{len(selected)}] ({tag if zh else tag_en} #{item['id']}) {text}")
        if zh:
            print("  1 非常不同意 | 2 不同意 | 3 有些不同意 | 4 中立 | 5 有些同意 | 6 同意 | 7 非常同意")
        else:
            print("  1 Strongly disagree | 2 Disagree | 3 Slightly disagree | 4 Neutral | 5 Slightly agree | 6 Agree | 7 Strongly agree")
        while True:
            raw = input("> ").strip().lower()
            if raw == "q":
                return answers
            if raw == "s" or raw == "":
                break
            try:
                value = _as_int(raw)
            except InputError:
                print("请输入 1-7、s 或 q。" if zh else "Please enter 1-7, 's', or 'q'.")
                continue
            if not 1 <= value <= 7:
                print("请输入 1-7、s 或 q。" if zh else "Please enter 1-7, 's', or 'q'.")
                continue
            answers[item["id"]] = value
            break
    return answers


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Score the original bilingual 72-item MBTI-style question bank.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("--answers", help="JSON file (list or {id: 1..7} map), CSV (id,response), or '-' for JSON stdin")
    p.add_argument("--bank", default=str(DEFAULT_BANK), help=f"question bank CSV or JSON (default: {DEFAULT_BANK.name})")
    p.add_argument("--format", choices=["text", "json"], default="text", help="output format (default: text)")
    p.add_argument("--lang", choices=["zh", "en"], default="zh", help="report / interactive language (default: zh)")
    p.add_argument("--tie-break", choices=["none", "positive", "negative"], default="none",
                   help="how to resolve raw==0 on complete dimensions (default: none -> ?)")
    p.add_argument("--interactive", action="store_true", help="answer questions interactively on the terminal")
    p.add_argument("--module", choices=["core", "all"], default="all", help="items asked in interactive mode (default: all)")
    p.add_argument("--save-answers", metavar="PATH", help="save interactive answers as JSON")
    return p


def main(argv: Optional[Iterable[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)
    if not args.interactive and not args.answers:
        parser.error("provide --answers PATH or use --interactive")
    try:
        items, dims = load_bank(Path(args.bank))
        if args.interactive:
            answers = run_interactive(items, args.lang, args.module)
            if args.save_answers:
                out = {"responses": {str(k): v for k, v in sorted(answers.items())}}
                Path(args.save_answers).write_text(
                    json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
                )
                print((f"已保存 {len(answers)} 条作答到 {args.save_answers}" if args.lang == "zh" else f"Saved {len(answers)} answers to {args.save_answers}"))
        else:
            answers = load_answers(args.answers)
        score = score_answers(answers, items, dims, tie_break=args.tie_break)
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.format == "json":
        print(json.dumps(score, ensure_ascii=False, indent=2))
    else:
        print(render_text(score, items, dims, args.lang))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
