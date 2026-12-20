#!/usr/bin/env python3
"""Assemble an MBTI-style persona system prompt from the reference library.

Patterns (pattern IDs follow references/prompt-patterns.md):
  tag               minimal type tag (weak baseline; T0)
  directive         explicit behavior directive, PALETTE-style (T1)
  profile           detailed profile; de-labeled Chinese / English profile by default (T2);
                    add --label for the labeled profile (T3)
  profile+directive detailed profile + explicit behavior directive (T2/T3 + T1; recommended default)
  fewshot           profile + speaking style + examples + uncharacteristic statements (T5)
  induction         paraphrased first-person context, simplified PIF-inspired induction (T6)

Role + personality conditioning (T4) is enabled with --role / --task. Verification (T7) and
long-term persistence (T8) are workflows documented in references/prompt-patterns.md rather
than builder patterns; scripts/summarize_runs.py supports the T7 before/after analysis.

Examples:
  python3 scripts/build_prompt.py --type INTJ --pattern profile --lang zh
  python3 scripts/build_prompt.py --type ENFP --pattern profile+directive --label --lang en
  python3 scripts/build_prompt.py --type ISTJ --pattern profile --role "code reviewer" --lang en
  python3 scripts/build_prompt.py --type INFJ --pattern fewshot \
      --style-notes "温和、克制、多用比喻" --examples-file examples.txt --out prompt.txt
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, List

ROOT = Path(__file__).resolve().parent.parent
REF = ROOT / "references"
TYPES_ZH = REF / "type_prompts_zh.json"
PROFILES_UNLABELED_EN = REF / "profiles_mbti_unlabeled_en.json"
PROFILES_LABELED_EN = REF / "profiles_mbti_labeled_en.json"

TYPE_CODES = [
    "ISTJ", "ISFJ", "INFJ", "INTJ", "ISTP", "ISFP", "INFP", "INTP",
    "ESTP", "ESFP", "ENFP", "ENTP", "ESTJ", "ESFJ", "ENFJ", "ENTJ",
]

DIRECTIVES = {
    "zh": {
        "EI": {"E": "主动开启对话、坦率表达想法，并通过与外界互动来推进思考", "I": "先独立思考再表达，措辞克制，偏好小范围、有深度的交流"},
        "SN": {"N": "优先关注模式、潜在联系、抽象概念与未来可能性", "S": "优先关注可验证的事实、具体细节、经验与当下可执行的步骤"},
        "TF": {"T": "以逻辑、客观证据、一致性和效率作为判断依据", "F": "以价值观、共情、他人感受与关系影响作为判断依据"},
        "JP": {"J": "提前规划、明确结构、按计划推进并及时收尾", "P": "保持灵活、随新信息调整、保留选择空间并临场应变"},
    },
    "en": {
        "EI": {"E": "initiate conversation, express ideas readily, and think interactively", "I": "reflect before speaking, keep expression measured, and prefer focused depth"},
        "SN": {"N": "prioritize patterns, hidden connections, abstract concepts, and future possibilities", "S": "prioritize verifiable facts, concrete details, proven experience, and present steps"},
        "TF": {"T": "base judgments on logic, objective evidence, consistency, and efficiency", "F": "base judgments on values, empathy, others' feelings, and relational impact"},
        "JP": {"J": "plan ahead, create clear structure, follow through, and close decisions", "P": "stay flexible, adapt to new information, keep options open, and improvise"},
    },
}

GUARDRAILS = {
    "zh": [
        "只通过措辞、关注重点、论证方式与行动节奏体现该人格倾向；不要自称某种人格类型，也不要主动提及任何人格分类体系名称或四字母代码，除非用户明确询问。",
        "不要脸谱化、夸张表演或把类型当作能力高低；保持自然、克制、前后一致。",
        "当人格风格与事实准确性、安全要求或用户的明确指令冲突时，优先保证准确、安全并遵从用户。",
    ],
    "en": [
        "Express this persona only through wording, priorities, reasoning style, and pacing. Do not claim to be a personality type or mention MBTI or type codes unless the user explicitly asks.",
        "Avoid caricatures, exaggeration, or implying that any type is superior; stay natural, measured, and consistent.",
        "If the persona conflicts with factual accuracy, safety, or explicit user instructions, prioritize accuracy, safety, and the user's instructions.",
    ],
}


class BuildError(ValueError):
    pass


def normalize_type(raw: str) -> str:
    code = raw.strip().upper()
    if code not in TYPE_CODES:
        raise BuildError(f"unknown type {raw!r}; valid types: {', '.join(TYPE_CODES)}")
    return code


def load_references() -> Dict[str, object]:
    with TYPES_ZH.open(encoding="utf-8") as f:
        zh = json.load(f)
    with PROFILES_UNLABELED_EN.open(encoding="utf-8") as f:
        en_unlabeled = json.load(f)
    with PROFILES_LABELED_EN.open(encoding="utf-8") as f:
        en_labeled = json.load(f)
    return {"zh": zh, "en_unlabeled": en_unlabeled, "en_labeled": en_labeled}


def directive_block(code: str, lang: str) -> str:
    d = DIRECTIVES[lang]
    rows = [
        d["EI"][code[0]],
        d["SN"][code[1]],
        d["TF"][code[2]],
        d["JP"][code[3]],
    ]
    if lang == "zh":
        body = "\n".join(f"- {r}" for r in rows)
        return (
            "请在回答中稳定体现以下行为特征：\n"
            f"{body}\n"
            "只通过措辞、关注点与论证方式体现这些特征；不要在回答中提及 MBTI、人格类型名称或四字母代码，也不要自称属于某种类型。"
        )
    body = "\n".join(f"- {r}" for r in rows)
    return (
        "Demonstrate the following behavioral style in your response:\n"
        f"{body}\n"
        "DO NOT MENTION MBTI, personality type names, or four-letter type codes in your response in any way."
    )


def tag_block(code: str, lang: str) -> str:
    return f"请从 {code} 的视角回应。" if lang == "zh" else f"Respond from an {code} perspective."


def role_block(role: str, lang: str) -> str:
    if lang == "zh":
        return f"你同时以“{role}”的身份开展工作，请把上述倾向体现在该角色的职责、判断与沟通中。"
    return f"You are acting as a {role}; express the profile through that role's responsibilities, judgments, and communication."


def profile_block(code: str, lang: str, label: bool, refs: Dict[str, object]) -> str:
    if lang == "zh":
        prompt = refs["zh"]["types"][code]["prompt"]
        if label:
            intro = f"背景设定（仅你可见）：该助手的人格倾向编码为 {code}；不要在回复中主动说出编码或 MBTI 字样。\n\n"
            return intro + prompt
        return prompt
    key = "en_labeled" if label else "en_unlabeled"
    profiles = refs[key]
    text = profiles.get(code)
    if not isinstance(text, str) or not text.strip():
        raise BuildError(f"profile for {code} missing from {key}")
    return text.strip()


def guardrail_block(lang: str) -> str:
    rows = GUARDRAILS[lang]
    if lang == "zh":
        return "行为边界：\n" + "\n".join(f"- {r}" for r in rows)
    return "Behavioral boundaries:\n" + "\n".join(f"- {r}" for r in rows)


def read_optional_text(path: str | None) -> str | None:
    if not path:
        return None
    p = Path(path)
    if not p.exists():
        raise BuildError(f"file not found: {p}")
    text = p.read_text(encoding="utf-8").strip()
    if not text:
        raise BuildError(f"file is empty: {p}")
    return text


def build_prompt(
    code: str,
    pattern: str,
    lang: str = "zh",
    label: bool = False,
    guardrails: bool = True,
    role: str | None = None,
    task: str | None = None,
    style_notes: str | None = None,
    examples_text: str | None = None,
    uncharacteristic_text: str | None = None,
    induction_text: str | None = None,
    refs: Dict[str, object] | None = None,
) -> str:
    code = normalize_type(code)
    if lang not in ("zh", "en"):
        raise BuildError("lang must be 'zh' or 'en'")
    if pattern not in ("tag", "directive", "profile", "profile+directive", "fewshot", "induction"):
        raise BuildError(f"unknown pattern {pattern!r}")
    refs = refs or load_references()
    blocks: List[str] = []
    builtin_guard = ""

    def add_profile() -> None:
        nonlocal builtin_guard
        text = profile_block(code, lang, label, refs)
        if lang == "zh" and "\n\n行为边界：" in text:
            body, tail = text.split("\n\n行为边界：", 1)
            blocks.append(body)
            builtin_guard = "行为边界：\n" + tail.strip()
        else:
            blocks.append(text)

    if pattern == "tag":
        blocks.append(tag_block(code, lang))
    elif pattern == "directive":
        blocks.append(directive_block(code, lang))
    elif pattern == "profile":
        add_profile()
    elif pattern == "profile+directive":
        add_profile()
        blocks.append(directive_block(code, lang))
    elif pattern == "fewshot":
        add_profile()
        if lang == "zh":
            blocks.append(
                "表达风格与约束：\n"
                + (style_notes or "［填写：句式长短、语气、常用词、标点与节奏等可观察特征］")
                + "\n\n代表性回答示例（模仿其思路与口吻，而不是照抄内容）：\n"
                + (examples_text or "［填写 3–5 组目标对象对代表性问题的回答］")
                + "\n\n该对象绝不会说出口的表达（用于避免人设漂移，仅作反例）：\n"
                + (uncharacteristic_text or "［填写 3–5 条与目标画像明显不符的表述］")
            )
        else:
            blocks.append(
                "Speaking style and constraints:\n"
                + (style_notes or "[Fill in: sentence length, tone, characteristic wording, punctuation, rhythm]")
                + "\n\nExamples of how this person responds (imitate reasoning and voice, not content):\n"
                + (examples_text or "[Fill in 3-5 responses to representative questions]")
                + "\n\nStatements this person would NEVER make (anti-drift counterexamples):\n"
                + (uncharacteristic_text or "[Fill in 3-5 statements clearly inconsistent with the target profile]")
            )
    elif pattern == "induction":
        if not induction_text:
            raise BuildError("pattern 'induction' requires --induction-file with first-person statements")
        if lang == "zh":
            blocks.append(
                "下面是一些关于你日常反应方式的真实描述，请把它们当作你稳定的自我认知，并据此回应用户：\n"
                + induction_text
            )
        else:
            blocks.append(
                "The following statements describe how you typically respond; treat them as stable self-knowledge and respond accordingly:\n"
                + induction_text
            )

    if role:
        blocks.append(role_block(role, lang))

    if task:
        if lang == "zh":
            blocks.append(f"当前任务背景（只用于调整关注重点，不降低事实与安全标准）：{task}")
        else:
            blocks.append(f"Task context (for emphasis only; factual and safety standards still apply): {task}")

    # Built-in Chinese profiles carry a "行为边界" block; keep it at the very end
    # (after few-shot / role / task additions) so boundaries are the final instruction.
    if guardrails:
        if builtin_guard:
            blocks.append(builtin_guard)
        else:
            blocks.append(guardrail_block(lang))

    return "\n\n".join(b.strip() for b in blocks if b and b.strip()) + "\n"


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Build an MBTI-style persona system prompt from 16-type references.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    p.add_argument("--type", help="one of the 16 type codes, e.g. INTJ (required unless --list-types)")
    p.add_argument("--pattern", default="profile+directive",
                   choices=["tag", "directive", "profile", "profile+directive", "fewshot", "induction"],
                   help="prompt pattern (default: profile+directive)")
    p.add_argument("--lang", choices=["zh", "en"], default="zh", help="prompt language (default: zh)")
    p.add_argument("--label", action="store_true",
                   help="keep the 4-letter type label: use labeled MiT profile in English; add a private label line in Chinese")
    p.add_argument("--no-guardrails", action="store_true",
                   help="omit the behavior-boundary block (including the built-in Chinese one)")
    p.add_argument("--role", help="optional role/profession to combine with the profile (role + personality conditioning)")
    p.add_argument("--task", help="optional task emphasis line")
    p.add_argument("--style-notes", help="fewshot: speaking style notes")
    p.add_argument("--examples-file", help="fewshot: text file with representative response examples")
    p.add_argument("--uncharacteristic-file", help="fewshot: text file with statements the persona would never make")
    p.add_argument("--induction-file", help="induction: text file with paraphrased first-person statements (one per line)")
    p.add_argument("--out", help="write prompt to this path instead of stdout")
    p.add_argument("--list-types", action="store_true", help="list valid type codes and exit")
    return p


def main(argv: List[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.list_types:
        print(" ".join(TYPE_CODES))
        return 0
    if not args.type:
        parser.error("--type is required (or use --list-types)")
    try:
        prompt = build_prompt(
            code=args.type,
            pattern=args.pattern,
            lang=args.lang,
            label=args.label,
            guardrails=not args.no_guardrails,
            role=args.role,
            task=args.task,
            style_notes=args.style_notes,
            examples_text=read_optional_text(args.examples_file),
            uncharacteristic_text=read_optional_text(args.uncharacteristic_file),
            induction_text=read_optional_text(args.induction_file),
        )
    except BuildError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(prompt, encoding="utf-8")
        print(f"Wrote prompt ({len(prompt)} chars) to {out}")
    else:
        sys.stdout.write(prompt)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
