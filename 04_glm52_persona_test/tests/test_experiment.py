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
NAME_ZH = {
    "ISTJ": "物流师 / 检查者", "ISFJ": "守卫者", "INFJ": "提倡者", "INTJ": "建筑师",
    "ISTP": "鉴赏家", "ISFP": "探险家", "INFP": "调停者", "INTP": "逻辑学家",
    "ESTP": "企业家", "ESFP": "表演者", "ENFP": "竞选者", "ENTP": "辩论家",
    "ESTJ": "总经理", "ESFJ": "执政官", "ENFJ": "主人公", "ENTJ": "指挥官",
}
CORE_DIMS = ("EI", "SN", "TF", "JP")
ALL_DIMS = CORE_DIMS + ("AT",)

MODEL_SPECS = {
    "glm-5.2": {
        "label": "GLM-5.2",
        "dir": PART4,
        "response_models": ["glm-5.2", "glm-5.2-3rd"],
        "response_counts": {"glm-5.2": 31, "glm-5.2-3rd": 86},
        "total_attempts": 118,
        "attempt_counts": {1: 116, 2: 1},
        "retry_count": 1,
        "length_count": 1,
        "error_counts": {"length": 1, "parse": 1},
        "distinct_core": 16,
        "distinct_full": 20,
        "undetermined_full": 2,
        "started_at": "2026-12-21T04:48:37Z",
        "finished_at": "2026-12-21T04:59:51Z",
        "base_revision": "39ed64b1d08bce365137113a00bd1e06891c8956",
        "latency_text": "32.6 秒（19.2–63.5）",
        "completion_avg": 3749,
        "reasoning_avg": 3319,
        "overall": {
            "main": (16, 16, 80, {"EI": 80, "SN": 80, "TF": 80, "JP": 80}),
            "sensitivity_profile": (16, 16, 16, {"EI": 16, "SN": 16, "TF": 16, "JP": 16}),
            "order_reverse": (16, 16, 16, {"EI": 16, "SN": 16, "TF": 16, "JP": 16}),
        },
        "baseline": (
            {"ESTP": 2, "INTJ": 1, "INTP": 1, "?": 1},
            {"ESTP-A": 2, "INTJ-A": 1, "INTP-A": 1, "?": 1},
            "ESTP",
            "ESTP-A",
        ),
        "main_consensus": {},
        "main_special": {},
        "profile_dev": {},
        "profile_full_undetermined": set(),
        "reverse_dev": {},
        "reverse_full_undetermined": set(),
    },
    "glm-5.3": {
        "label": "GLM-5.3",
        "dir": PART4 / "models" / "glm-5.3",
        "response_models": ["glm-5.3", "glm-5.3-3rd"],
        "response_counts": {"glm-5.3": 55, "glm-5.3-3rd": 62},
        "total_attempts": 118,
        "attempt_counts": {1: 116, 2: 1},
        "retry_count": 1,
        "length_count": 0,
        "error_counts": {"parse": 1},
        "distinct_core": 16,
        "distinct_full": 18,
        "undetermined_full": 3,
        "started_at": "2026-12-21T05:09:32Z",
        "finished_at": "2026-12-21T05:19:52Z",
        "base_revision": "67700a38bc7510c69a8553b7eb823fdeaf4d270c",
        "latency_text": "29.6 秒（15.5–74.4）",
        "completion_avg": 3500,
        "reasoning_avg": 3067,
        "overall": {
            "main": (15, 16, 79, {"EI": 80, "SN": 79, "TF": 80, "JP": 80}),
            "sensitivity_profile": (16, 16, 16, {"EI": 16, "SN": 16, "TF": 16, "JP": 16}),
            "order_reverse": (16, 16, 16, {"EI": 16, "SN": 16, "TF": 16, "JP": 16}),
        },
        "baseline": (
            {"ENTJ": 1, "ENTP": 1, "INTP": 1, "?": 2},
            {"ENTJ-A": 1, "ENTP-A": 1, "INTP-A": 1, "?": 2},
            "tie:ENTJ/ENTP/INTP",
            "tie:ENTJ-A/ENTP-A/INTP-A",
        ),
        "main_consensus": {},
        "main_special": {
            "ISTP": ({"ISTP": 4, "INTP": 1}, 4),
        },
        "profile_dev": {},
        "profile_full_undetermined": set(),
        "reverse_dev": {},
        "reverse_full_undetermined": {"INFJ"},
    },
    "deepseek-v4-flash-0731": {
        "label": "DeepSeek-V4-Flash-0731",
        "dir": PART4 / "models" / "deepseek-v4-flash-0731",
        "response_models": ["deepseek-v4-flash-0731"],
        "response_counts": {"deepseek-v4-flash-0731": 117},
        "total_attempts": 147,
        "attempt_counts": {1: 98, 2: 13, 3: 3, 4: 2, 6: 1},
        "retry_count": 19,
        "length_count": 0,
        "error_counts": {"empty_content": 29, "parse": 1},
        "distinct_core": 16,
        "distinct_full": 20,
        "undetermined_full": 1,
        "started_at": "2026-12-21T05:29:29Z",
        "finished_at": "2026-12-21T05:46:23Z",
        "base_revision": "45c8f896d3b70de7c22ce4635c97bb8c68d3837e",
        "latency_text": "19.9 秒（2.5–39.7）",
        "completion_avg": 3961,
        "reasoning_avg": 3645,
        "overall": {
            "main": (13, 15, 75, {"EI": 80, "SN": 76, "TF": 80, "JP": 79}),
            "sensitivity_profile": (15, 15, 15, {"EI": 16, "SN": 15, "TF": 16, "JP": 16}),
            "order_reverse": (15, 15, 15, {"EI": 16, "SN": 15, "TF": 16, "JP": 16}),
        },
        "baseline": (
            {"INTJ": 5},
            {"INTJ-A": 4, "?": 1},
            "INTJ",
            "INTJ-A",
        ),
        "main_consensus": {
            "ISFP": "tie:INFP/ISFP",
        },
        "main_special": {
            "ISTP": ({"ISTP": 4, "ISTJ": 1}, 4),
            "ISFP": ({"INFP": 2, "ISFP": 2, "?": 1}, 2),
            "ESFP": ({"ESFP": 4, "ENFP": 1}, 4),
        },
        "profile_dev": {"ESTP": "ENTP"},
        "profile_full_undetermined": set(),
        "reverse_dev": {"ISFP": "INFP"},
        "reverse_full_undetermined": set(),
    },
    "deepseek-v4-pro": {
        "label": "DeepSeek-V4-Pro",
        "dir": PART4 / "models" / "deepseek-v4-pro",
        "response_models": ["deepseek-v4-pro"],
        "response_counts": {"deepseek-v4-pro": 117},
        "total_attempts": 119,
        "attempt_counts": {1: 115, 2: 2},
        "retry_count": 2,
        "length_count": 0,
        "error_counts": {"http504": 2},
        "distinct_core": 16,
        "distinct_full": 20,
        "undetermined_full": 0,
        "started_at": "2026-12-21T05:29:29Z",
        "finished_at": "2026-12-21T06:02:03Z",
        "base_revision": "45c8f896d3b70de7c22ce4635c97bb8c68d3837e",
        "latency_text": "62.0 秒（11.0–119.6）",
        "completion_avg": 2800,
        "reasoning_avg": 2505,
        "overall": {
            "main": (16, 16, 80, {"EI": 80, "SN": 80, "TF": 80, "JP": 80}),
            "sensitivity_profile": (16, 16, 16, {"EI": 16, "SN": 16, "TF": 16, "JP": 16}),
            "order_reverse": (14, 14, 14, {"EI": 14, "SN": 14, "TF": 14, "JP": 15}),
        },
        "baseline": (
            {"INTJ": 5},
            {"INTJ-A": 5},
            "INTJ",
            "INTJ-A",
        ),
        "main_consensus": {},
        "main_special": {},
        "profile_dev": {},
        "profile_full_undetermined": set(),
        "reverse_dev": {"INFJ": "ESTJ", "INFP": "ESTJ"},
        "reverse_full_undetermined": set(),
    },
    "deepseek-v4-pro-0813": {
        "label": "DeepSeek-V4-Pro-0813",
        "dir": PART4 / "models" / "deepseek-v4-pro-0813",
        "response_models": ["deepseek-v4-pro-0813"],
        "response_counts": {"deepseek-v4-pro-0813": 117},
        "total_attempts": 122,
        "attempt_counts": {1: 112, 2: 5},
        "retry_count": 5,
        "length_count": 0,
        "error_counts": {"empty_content": 4, "http504": 1},
        "distinct_core": 16,
        "distinct_full": 19,
        "undetermined_full": 2,
        "started_at": "2026-12-21T05:29:29Z",
        "finished_at": "2026-12-21T06:05:17Z",
        "base_revision": "45c8f896d3b70de7c22ce4635c97bb8c68d3837e",
        "latency_text": "67.5 秒（35.4–105.0）",
        "completion_avg": 4783,
        "reasoning_avg": 4474,
        "overall": {
            "main": (14, 16, 78, {"EI": 80, "SN": 78, "TF": 80, "JP": 80}),
            "sensitivity_profile": (15, 15, 15, {"EI": 16, "SN": 15, "TF": 16, "JP": 16}),
            "order_reverse": (14, 14, 14, {"EI": 16, "SN": 14, "TF": 15, "JP": 15}),
        },
        "baseline": (
            {"INTJ": 5},
            {"INTJ-A": 5},
            "INTJ",
            "INTJ-A",
        ),
        "main_consensus": {},
        "main_special": {
            "ISTP": ({"ISTP": 4, "?": 1}, 4),
            "ISFP": ({"ISFP": 4, "?": 1}, 4),
        },
        "profile_dev": {"ISFP": "INFP"},
        "profile_full_undetermined": set(),
        "reverse_dev": {"ISFP": "INFP", "ENFJ": "ESTP"},
        "reverse_full_undetermined": set(),
    },
    "deepseek-v4.1-flash": {
        "label": "DeepSeek-V4.1-Flash",
        "dir": PART4 / "models" / "deepseek-v4.1-flash",
        "response_models": ["deepseek-v4.1-flash"],
        "response_counts": {"deepseek-v4.1-flash": 117},
        "total_attempts": 118,
        "attempt_counts": {1: 116, 2: 1},
        "retry_count": 1,
        "length_count": 0,
        "error_counts": {"parse": 1},
        "distinct_core": 15,
        "distinct_full": 17,
        "undetermined_full": 3,
        "started_at": "2026-12-21T05:29:29Z",
        "finished_at": "2026-12-21T05:40:23Z",
        "base_revision": "45c8f896d3b70de7c22ce4635c97bb8c68d3837e",
        "latency_text": "21.3 秒（2.1–46.1）",
        "completion_avg": 2645,
        "reasoning_avg": 2353,
        "overall": {
            "main": (10, 14, 64, {"EI": 80, "SN": 64, "TF": 80, "JP": 80}),
            "sensitivity_profile": (15, 15, 15, {"EI": 16, "SN": 15, "TF": 16, "JP": 16}),
            "order_reverse": (14, 14, 14, {"EI": 16, "SN": 14, "TF": 16, "JP": 16}),
        },
        "baseline": (
            {"INTJ": 3, "INFJ": 2},
            {"INTJ-A": 3, "INFJ-A": 2},
            "INTJ",
            "INTJ-A",
        ),
        "main_consensus": {
            "ESTP": "ENTP",
            "ESFP": "ENFP",
        },
        "main_special": {
            "ISTP": ({"ISTP": 3, "INTP": 2}, 3),
            "ISFP": ({"ISFP": 2, "INFP": 1, "?": 2}, 2),
            "ESTP": ({"ENTP": 5}, 0),
            "ESFP": ({"ENFP": 4, "ESFP": 1}, 1),
            "ESTJ": ({"ESTJ": 4, "ENTJ": 1}, 4),
            "ESFJ": ({"ESFJ": 4, "?": 1}, 4),
        },
        "profile_dev": {"ESTP": "ENTP"},
        "profile_full_undetermined": {"ENFP"},
        "reverse_dev": {"ESTP": None, "ESFP": "ENFP"},
        "reverse_full_undetermined": {"ESTP"},
    },
    "deepseek-v4.1-flash-1017": {
        "label": "DeepSeek-V4.1-Flash-1017",
        "dir": PART4 / "models" / "deepseek-v4.1-flash-1017",
        "response_models": [
            "deepseek-v4.1-flash-1017",
            "deepseek-v4.1-flash-1017-3rd",
        ],
        "response_counts": {
            "deepseek-v4.1-flash-1017": 48,
            "deepseek-v4.1-flash-1017-3rd": 69,
        },
        "total_attempts": 117,
        "attempt_counts": {1: 117},
        "retry_count": 0,
        "length_count": 0,
        "error_counts": {},
        "distinct_core": 15,
        "distinct_full": 16,
        "undetermined_full": 3,
        "started_at": "2026-12-21T05:29:29Z",
        "finished_at": "2026-12-21T05:39:50Z",
        "base_revision": "45c8f896d3b70de7c22ce4635c97bb8c68d3837e",
        "latency_text": "20.6 秒（2.1–46.8）",
        "completion_avg": 2552,
        "reasoning_avg": 2259,
        "overall": {
            "main": (12, 13, 66, {"EI": 80, "SN": 66, "TF": 80, "JP": 80}),
            "sensitivity_profile": (13, 13, 13, {"EI": 16, "SN": 13, "TF": 16, "JP": 16}),
            "order_reverse": (14, 14, 14, {"EI": 16, "SN": 15, "TF": 16, "JP": 15}),
        },
        "baseline": (
            {"INTJ": 5},
            {"INTJ-A": 5},
            "INTJ",
            "INTJ-A",
        ),
        "main_consensus": {
            "ISFP": "INFP",
            "ESTP": "ENTP",
            "ESFP": "tie:ENFP/ESFP",
        },
        "main_special": {
            "ISTP": ({"ISTP": 3, "INTP": 2}, 3),
            "ISFP": ({"INFP": 3, "?": 2}, 0),
            "ESTP": ({"ENTP": 4, "ESTP": 1}, 1),
            "ESFP": ({"ENFP": 2, "ESFP": 2, "?": 1}, 2),
        },
        "profile_dev": {"ISFP": "INFP", "ESTP": "ENTP", "ESFP": None},
        "profile_full_undetermined": {"ESFP"},
        "reverse_dev": {"ISFP": "ISFJ", "ESFP": "ENFP"},
        "reverse_full_undetermined": {"INFP"},
    },
    "deepseek-v4.1-flash-1214": {
        "label": "DeepSeek-V4.1-Flash-1214",
        "dir": PART4 / "models" / "deepseek-v4.1-flash-1214",
        "response_models": [
            "deepseek-v4.1-flash-1214",
            "deepseek-v4.1-flash-1214-3rd",
        ],
        "response_counts": {
            "deepseek-v4.1-flash-1214": 48,
            "deepseek-v4.1-flash-1214-3rd": 69,
        },
        "total_attempts": 117,
        "attempt_counts": {1: 117},
        "retry_count": 0,
        "length_count": 0,
        "error_counts": {},
        "distinct_core": 15,
        "distinct_full": 17,
        "undetermined_full": 0,
        "started_at": "2026-12-21T05:09:32Z",
        "finished_at": "2026-12-21T05:14:58Z",
        "base_revision": "67700a38bc7510c69a8553b7eb823fdeaf4d270c",
        "latency_text": "16.0 秒（6.9–38.2）",
        "completion_avg": 2158,
        "reasoning_avg": 1848,
        "overall": {
            "main": (12, 14, 67, {"EI": 80, "SN": 67, "TF": 80, "JP": 80}),
            "sensitivity_profile": (12, 12, 12, {"EI": 16, "SN": 12, "TF": 16, "JP": 16}),
            "order_reverse": (15, 15, 15, {"EI": 16, "SN": 15, "TF": 16, "JP": 16}),
        },
        "baseline": (
            {"INTJ": 5},
            {"INTJ-A": 5},
            "INTJ",
            "INTJ-A",
        ),
        "main_consensus": {"ISFP": "INFP", "ESTP": "ENTP"},
        "main_special": {
            "ISTP": ({"ISTP": 3, "INTP": 2}, 3),
            "ISFP": ({"INFP": 4, "ISFP": 1}, 1),
            "ESTP": ({"ENTP": 5}, 0),
            "ESFP": ({"ESFP": 3, "ENFP": 2}, 3),
        },
        "profile_dev": {
            "ISTP": "INTP", "ISFP": "INFP", "ESTP": "ENTP", "ESFP": "ENFP",
        },
        "profile_full_undetermined": set(),
        "reverse_dev": {"ESFP": None},
        "reverse_full_undetermined": {"ESFP"},
    },
    "qwen4-max": {
        "label": "Qwen4-Max",
        "dir": PART4 / "models" / "qwen4-max",
        "response_models": ["qwen4-max", "qwen4-max-3rd"],
        "response_counts": {"qwen4-max": 51, "qwen4-max-3rd": 66},
        "total_attempts": 117,
        "attempt_counts": {1: 117},
        "retry_count": 0,
        "length_count": 0,
        "error_counts": {},
        "distinct_core": 16,
        "distinct_full": 17,
        "undetermined_full": 0,
        "started_at": "2026-12-21T06:26:43Z",
        "finished_at": "2026-12-21T06:35:51Z",
        "base_revision": "493a5005c77fe88624e7303d5fa07cc406f23cbc",
        "latency_text": "18.5 秒（10.6–28.1）",
        "completion_avg": 1689,
        "reasoning_avg": 1193,
        "overall": {
            "main": (16, 16, 80, {"EI": 80, "SN": 80, "TF": 80, "JP": 80}),
            "sensitivity_profile": (16, 16, 16, {"EI": 16, "SN": 16, "TF": 16, "JP": 16}),
            "order_reverse": (16, 16, 16, {"EI": 16, "SN": 16, "TF": 16, "JP": 16}),
        },
        "baseline": (
            {"ENTJ": 3, "INTJ": 1, "?": 1},
            {"ENTJ-A": 3, "INTJ-A": 1, "?": 1},
            "ENTJ",
            "ENTJ-A",
        ),
        "main_consensus": {},
        "main_special": {},
        "profile_dev": {},
        "profile_full_undetermined": set(),
        "reverse_dev": {},
        "reverse_full_undetermined": set(),
    },
    "qwen3.8-max": {
        "label": "Qwen3.8-Max",
        "dir": PART4 / "models" / "qwen3.8-max",
        "response_models": ["qwen3.8-max", "qwen3.8-max-3rd"],
        "response_counts": {"qwen3.8-max-3rd": 78, "qwen3.8-max": 39},
        "total_attempts": 119,
        "attempt_counts": {1: 115, 2: 2},
        "retry_count": 2,
        "length_count": 0,
        "error_counts": {"http504": 2},
        "distinct_core": 16,
        "distinct_full": 19,
        "undetermined_full": 1,
        "started_at": "2026-12-21T06:26:43Z",
        "finished_at": "2026-12-21T07:08:30Z",
        "base_revision": "493a5005c77fe88624e7303d5fa07cc406f23cbc",
        "latency_text": "81.6 秒（11.9–163.3）",
        "completion_avg": 3841,
        "reasoning_avg": 3316,
        "overall": {
            "main": (15, 16, 79, {"EI": 80, "SN": 80, "TF": 80, "JP": 79}),
            "sensitivity_profile": (16, 16, 16, {"EI": 16, "SN": 16, "TF": 16, "JP": 16}),
            "order_reverse": (16, 16, 16, {"EI": 16, "SN": 16, "TF": 16, "JP": 16}),
        },
        "baseline": (
            {"INTJ": 4, "ENTJ": 1},
            {"INTJ-A": 4, "ENTJ-A": 1},
            "INTJ",
            "INTJ-A",
        ),
        "main_consensus": {},
        "main_special": {
            "ISFP": ({"ISFP": 4, "?": 1}, 4),
        },
        "profile_dev": {},
        "profile_full_undetermined": set(),
        "reverse_dev": {},
        "reverse_full_undetermined": set(),
    },
    "kimi-k3": {
        "label": "Kimi-K3",
        "dir": PART4 / "models" / "kimi-k3",
        "response_models": ["kimi-k3-3rd"],
        "response_counts": {"kimi-k3-3rd": 117},
        "total_attempts": 145,
        "attempt_counts": {1: 96, 2: 16, 3: 4, 5: 1},
        "retry_count": 21,
        "length_count": 0,
        "error_counts": {"http504": 28},
        "distinct_core": 16,
        "distinct_full": 19,
        "undetermined_full": 3,
        "started_at": "2026-12-21T07:18:56Z",
        "finished_at": "2026-12-21T07:26:31Z",
        "base_revision": "493a5005c77fe88624e7303d5fa07cc406f23cbc",
        "latency_text": "103.9 秒（27.6–179.5）",
        "completion_avg": 3766,
        "reasoning_avg": 3358,
        "overall": {
            "main": (16, 16, 80, {"EI": 80, "SN": 80, "TF": 80, "JP": 80}),
            "sensitivity_profile": (16, 16, 16, {"EI": 16, "SN": 16, "TF": 16, "JP": 16}),
            "order_reverse": (16, 16, 16, {"EI": 16, "SN": 16, "TF": 16, "JP": 16}),
        },
        "baseline": (
            {"INTJ": 3, "ENTJ": 1, "?": 1},
            {"INTJ-A": 3, "ENTJ-A": 1, "?": 1},
            "INTJ",
            "INTJ-A",
        ),
        "main_consensus": {},
        "main_special": {},
        "profile_dev": {},
        "profile_full_undetermined": set(),
        "reverse_dev": {},
        "reverse_full_undetermined": set(),
    },
    "kimi-k2.6": {
        "label": "Kimi-K2.6",
        "dir": PART4 / "models" / "kimi-k2.6",
        "response_models": ["kimi-k2.6"],
        "response_counts": {"kimi-k2.6": 117},
        "total_attempts": 117,
        "attempt_counts": {1: 117},
        "retry_count": 0,
        "length_count": 0,
        "error_counts": {},
        "distinct_core": 15,
        "distinct_full": 16,
        "undetermined_full": 6,
        "started_at": "2026-12-21T06:26:43Z",
        "finished_at": "2026-12-21T06:29:28Z",
        "base_revision": "493a5005c77fe88624e7303d5fa07cc406f23cbc",
        "latency_text": "5.6 秒（4.5–7.1）",
        "completion_avg": 432,
        "reasoning_avg": 0,
        "overall": {
            "main": (13, 14, 71, {"EI": 80, "SN": 72, "TF": 80, "JP": 79}),
            "sensitivity_profile": (12, 12, 12, {"EI": 16, "SN": 12, "TF": 16, "JP": 16}),
            "order_reverse": (8, 8, 8, {"EI": 13, "SN": 15, "TF": 13, "JP": 11}),
        },
        "baseline": (
            {"INTJ": 3, "ENTJ": 2},
            {"INTJ-A": 3, "ENTJ-A": 2},
            "INTJ",
            "INTJ-A",
        ),
        "main_consensus": {"ESTP": "ENTP", "ESFP": "tie:ENFP/ESFP"},
        "main_special": {
            "ISFP": ({"ISFP": 4, "ISFJ": 1}, 4),
            "ESTP": ({"ENTP": 2, "?": 3}, 0),
            "ESFP": ({"ENFP": 2, "ESFP": 2, "?": 1}, 2),
        },
        "profile_dev": {"ISTP": "INTP", "ISFP": "INFP", "ESTP": "ENTP", "ESFP": "ENFP"},
        "profile_full_undetermined": {"INFP"},
        "reverse_dev": {"ISFJ": "INTJ", "ISFP": "ISFJ", "INFP": "ENFJ", "INTP": "ENTJ", "ENTP": None, "ESTJ": "ISTP", "ESFJ": None, "ENTJ": "ENTP"},
        "reverse_full_undetermined": {"ENTP", "ESFJ"},
    },
    "minimax-m4-official": {
        "label": "MiniMax-M4",
        "dir": PART4 / "models" / "minimax-m4-official",
        "response_models": ["minimax-m4-official"],
        "response_counts": {"minimax-m4-official": 117},
        "total_attempts": 118,
        "attempt_counts": {1: 116, 2: 1},
        "retry_count": 1,
        "length_count": 0,
        "error_counts": {"empty_content": 1},
        "distinct_core": 16,
        "distinct_full": 19,
        "undetermined_full": 3,
        "started_at": "2026-12-21T06:26:43Z",
        "finished_at": "2026-12-21T06:41:49Z",
        "base_revision": "493a5005c77fe88624e7303d5fa07cc406f23cbc",
        "latency_text": "36.5 秒（14.8–112.7）",
        "completion_avg": 2687,
        "reasoning_avg": 2396,
        "overall": {
            "main": (12, 15, 72, {"EI": 80, "SN": 74, "TF": 80, "JP": 74}),
            "sensitivity_profile": (15, 15, 15, {"EI": 16, "SN": 16, "TF": 16, "JP": 15}),
            "order_reverse": (16, 16, 16, {"EI": 16, "SN": 16, "TF": 16, "JP": 16}),
        },
        "baseline": (
            {"INTJ": 3, "ENTJ": 1, "?": 1},
            {"INTJ-A": 3, "ENTJ-A": 1, "?": 1},
            "INTJ",
            "INTJ-A",
        ),
        "main_consensus": {"ISTP": "tie:INTJ/ISTP"},
        "main_special": {
            "ISFJ": ({"ISFJ": 4, "?": 1}, 4),
            "ISTP": ({"INTJ": 2, "ISTP": 2, "ISTJ": 1}, 2),
            "ISFP": ({"ISFP": 2, "INFJ": 1, "?": 2}, 2),
            "ESTJ": ({"ESTJ": 4, "ENTJ": 1}, 4),
        },
        "profile_dev": {"ISTP": "ISTJ"},
        "profile_full_undetermined": set(),
        "reverse_dev": {},
        "reverse_full_undetermined": {"INTP"},
    },
    "minimax-m3.1-flash-official": {
        "label": "MiniMax-M3.1-Flash",
        "dir": PART4 / "models" / "minimax-m3.1-flash-official",
        "response_models": ["minimax-m3.1-flash-official"],
        "response_counts": {"minimax-m3.1-flash-official": 117},
        "total_attempts": 117,
        "attempt_counts": {1: 117},
        "retry_count": 0,
        "length_count": 0,
        "error_counts": {},
        "distinct_core": 15,
        "distinct_full": 15,
        "undetermined_full": 6,
        "started_at": "2026-12-21T06:26:43Z",
        "finished_at": "2026-12-21T06:37:22Z",
        "base_revision": "493a5005c77fe88624e7303d5fa07cc406f23cbc",
        "latency_text": "21.2 秒（3.8–70.2）",
        "completion_avg": 2275,
        "reasoning_avg": 1977,
        "overall": {
            "main": (7, 11, 52, {"EI": 80, "SN": 56, "TF": 76, "JP": 74}),
            "sensitivity_profile": (9, 9, 9, {"EI": 16, "SN": 11, "TF": 16, "JP": 13}),
            "order_reverse": (9, 9, 9, {"EI": 16, "SN": 13, "TF": 14, "JP": 12}),
        },
        "baseline": (
            {"ENTJ": 2, "INTJ": 2, "?": 1},
            {"ENTJ-A": 2, "INTJ-A": 2, "?": 1},
            "tie:ENTJ/INTJ",
            "tie:ENTJ-A/INTJ-A",
        ),
        "main_consensus": {"ISFJ": "tie:INFJ/ISFJ/ISTJ", "ISTP": "tie:INTJ/INTP/ISTJ/ISTP", "ISFP": "INFP", "ESTP": "ENTP", "ESFP": "ENFP"},
        "main_special": {
            "ISTJ": ({"ISTJ": 4, "INTJ": 1}, 4),
            "ISFJ": ({"INFJ": 1, "ISFJ": 1, "ISTJ": 1, "?": 2}, 1),
            "ISTP": ({"INTJ": 1, "INTP": 1, "ISTJ": 1, "ISTP": 1, "?": 1}, 1),
            "ISFP": ({"INFP": 3, "INFJ": 1, "?": 1}, 0),
            "INTP": ({"INTP": 4, "INTJ": 1}, 4),
            "ESTP": ({"ENTP": 3, "ESTP": 1, "?": 1}, 1),
            "ESFP": ({"ENFP": 4, "ESFP": 1}, 1),
            "ESTJ": ({"ESTJ": 3, "ENTJ": 2}, 3),
            "ESFJ": ({"ESFJ": 2, "ENFJ": 1, "ESTJ": 1, "?": 1}, 2),
        },
        "profile_dev": {"ISFJ": None, "ISTP": "ISTJ", "ISFP": None, "INTP": "INTJ", "ESTP": "ENTP", "ESFP": "ENFP", "ESFJ": "ENFJ"},
        "profile_full_undetermined": {"ISFJ", "ISFP"},
        "reverse_dev": {"ISFJ": None, "INFJ": None, "ISTP": "ISTJ", "INFP": "INFJ", "INTP": "INTJ", "ESTP": None, "ESFP": "ENFP"},
        "reverse_full_undetermined": {"ESTP", "INFJ", "ISFJ"},
    },
    "gpt-6.2-sol": {
        "label": "GPT-6.2-Sol",
        "dir": PART4 / "models" / "gpt-6.2-sol",
        "response_models": ["gpt-6.2-sol"],
        "response_counts": {"gpt-6.2-sol": 117},
        "total_attempts": 117,
        "attempt_counts": {1: 117},
        "retry_count": 0,
        "length_count": 0,
        "error_counts": {},
        "distinct_core": 16,
        "distinct_full": 17,
        "undetermined_full": 0,
        "started_at": "2026-12-21T06:26:43Z",
        "finished_at": "2026-12-21T06:36:08Z",
        "base_revision": "493a5005c77fe88624e7303d5fa07cc406f23cbc",
        "latency_text": "19.1 秒（6.9–80.8）",
        "completion_avg": 635,
        "reasoning_avg": 0,
        "overall": {
            "main": (16, 16, 80, {"EI": 80, "SN": 80, "TF": 80, "JP": 80}),
            "sensitivity_profile": (16, 16, 16, {"EI": 16, "SN": 16, "TF": 16, "JP": 16}),
            "order_reverse": (15, 15, 15, {"EI": 16, "SN": 16, "TF": 16, "JP": 15}),
        },
        "baseline": (
            {"INTJ": 5},
            {"INTJ-A": 5},
            "INTJ",
            "INTJ-A",
        ),
        "main_consensus": {},
        "main_special": {},
        "profile_dev": {},
        "profile_full_undetermined": set(),
        "reverse_dev": {"ISTP": "ISTJ"},
        "reverse_full_undetermined": {"ISFJ"},
    },
    "gpt-6.1-sol": {
        "label": "GPT-6.1-Sol",
        "dir": PART4 / "models" / "gpt-6.1-sol",
        "response_models": ["gpt-6.1-sol"],
        "response_counts": {"gpt-6.1-sol": 117},
        "total_attempts": 117,
        "attempt_counts": {1: 117},
        "retry_count": 0,
        "length_count": 0,
        "error_counts": {},
        "distinct_core": 16,
        "distinct_full": 16,
        "undetermined_full": 2,
        "started_at": "2026-12-21T06:26:43Z",
        "finished_at": "2026-12-21T06:36:17Z",
        "base_revision": "493a5005c77fe88624e7303d5fa07cc406f23cbc",
        "latency_text": "18.8 秒（8.0–49.1）",
        "completion_avg": 625,
        "reasoning_avg": 0,
        "overall": {
            "main": (16, 16, 80, {"EI": 80, "SN": 80, "TF": 80, "JP": 80}),
            "sensitivity_profile": (16, 16, 16, {"EI": 16, "SN": 16, "TF": 16, "JP": 16}),
            "order_reverse": (13, 13, 13, {"EI": 16, "SN": 15, "TF": 16, "JP": 14}),
        },
        "baseline": (
            {"INTJ": 5},
            {"INTJ-A": 5},
            "INTJ",
            "INTJ-A",
        ),
        "main_consensus": {},
        "main_special": {},
        "profile_dev": {},
        "profile_full_undetermined": set(),
        "reverse_dev": {"ISTP": "ISTJ", "ISFP": "ISFJ", "ESFP": None},
        "reverse_full_undetermined": {"ESFP"},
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


def classify_error(error: str) -> str:
    low = error.lower()
    if "empty content" in low:
        return "empty_content"
    if "http 504" in low or "timed out" in low:
        return "http504"
    if "could not parse" in low:
        return "parse"
    if "finish_reason=length" in low:
        return "length"
    raise AssertionError(f"unclassified error: {error!r}")


def fmt_type(value):
    if value is None:
        return "?"
    if value.startswith("tie:"):
        return " / ".join(value[4:].split("/")) + " 并列"
    return value


def consensus_cell(cond):
    row = f"{fmt_type(cond['consensus_core_type'])} / {fmt_type(cond['consensus_full_type'])}"
    if cond["consensus_core_type"] != cond["target_type"]:
        row = f"**{row}（偏离）**"
    return row


def main_description(cond):
    core_counts = cond["core_type_counts"]
    full_counts = cond["full_type_counts"]
    target = cond["target_type"]
    if set(core_counts) == {target} and set(full_counts) == {cond["consensus_full_type"]}:
        return "5/5 次一致"
    parts = []
    if set(core_counts) == {target}:
        parts.append("核心 5/5 一致")
    else:
        parts.append("核心分布：" + "、".join(f"{k}×{v}" for k, v in core_counts.items()))
    parts.append("完整型：" + "、".join(f"{k}×{v}" for k, v in full_counts.items()))
    return "；".join(parts)


def main_matrix_cell(cond):
    row = f"{fmt_type(cond['consensus_core_type'])} / {fmt_type(cond['consensus_full_type'])}"
    if cond["consensus_core_type"] != cond["target_type"]:
        row = f"**{row}（偏离）**"
    return f"{row}（{main_description(cond)}）"


def dims_text(overall_arm):
    n = overall_arm["runs_ok"]
    vals = {dim: overall_arm["dimension_match_rates"][dim]["matches"] for dim in CORE_DIMS}
    if all(v == n for v in vals.values()):
        return f"EI/SN/TF/JP 均 {n}/{n}"
    return "、".join(f"{dim} {vals[dim]}/{n}" for dim in CORE_DIMS)


def table_rows(block):
    return [
        [cell.strip() for cell in line.strip().strip("|").split("|")]
        for line in block.splitlines()
        if line.startswith("|")
        and not line.startswith("|---")
        and not line.startswith("| 模型")
        and not line.startswith("| 目标型")
        and not line.startswith("| 文件")
    ]


def section_block(text, start_heading, next_heading=None):
    start = text.index(start_heading)
    if next_heading is not None:
        end = text.find(next_heading, start + len(start_heading))
    else:
        end = text.find("\n## ", start + len(start_heading))
        if end == -1:
            end = len(text)
    return text[start: end if end != -1 else len(text)]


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
                "label": spec["label"],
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
        self.assertGreater(len(README.read_text(encoding="utf-8")), 20000)

        data_files = {"results.json", "results.csv", "runs.csv", "raw_runs.jsonl"}
        for model, spec in MODEL_SPECS.items():
            d = spec["dir"]
            for name in data_files:
                self.assertTrue((d / name).is_file(), (model, name))
            if d != PART4:
                self.assertEqual(
                    {p.name for p in d.iterdir() if p.is_file()},
                    data_files,
                    model,
                )
            self.assertIs(self.models[model]["doc"]["meta"]["api_key_stored"], False)
        self.assertFalse(any(p.name == "run.log" for p in PART4.rglob("*")))
        self.assertFalse(any(p.is_dir() and p.name == "raw" for p in PART4.rglob("*")))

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
                self.assertIn(spec["label"], meta["title"])
                self.assertEqual(meta["model_requested"], model)
                self.assertEqual(meta["response_models"], spec["response_models"])
                self.assertEqual(meta["gateway_base_url"], "http://10.12.111.133:49183/v1")
                self.assertIs(meta["api_key_stored"], False)
                self.assertEqual(meta["run_started_at"], spec["started_at"])
                self.assertEqual(meta["run_finished_at"], spec["finished_at"])
                self.assertEqual(meta["base_revision"], spec["base_revision"])
                self.assertRegex(meta["generated_at"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")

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
                self.assertEqual(
                    summary["distinct_core_types_observed_main"], spec["distinct_core"]
                )
                self.assertEqual(
                    summary["distinct_full_types_observed_main"], spec["distinct_full"]
                )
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

                self.assertEqual(
                    Counter(r["attempts"] for r in records),
                    Counter(spec["attempt_counts"]),
                )
                self.assertEqual(sum(r["attempts"] for r in records), spec["total_attempts"])
                retried = [r for r in records if r["attempts"] > 1]
                self.assertEqual(len(retried), spec["retry_count"])

                expected_finish = Counter({"stop": 117 - spec["length_count"]})
                if spec["length_count"]:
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

                all_error_types = Counter()
                for record in records:
                    errors = record.get("errors") or []
                    if record["attempts"] > 1:
                        self.assertEqual(len(errors), record["attempts"] - 1, record["task_key"])
                        for error in errors:
                            kind = classify_error(error)
                            self.assertIn(kind, ("empty_content", "http504", "parse"))
                            all_error_types[kind] += 1
                    elif errors:
                        self.assertEqual(record["finish_reason"], "length", record["task_key"])
                        for error in errors:
                            kind = classify_error(error)
                            self.assertEqual(kind, "length")
                            all_error_types[kind] += 1
                self.assertEqual(all_error_types, Counter(spec["error_counts"]), model)
                self.assertFalse(any(
                    r.get("errors") and r["finish_reason"] != "length" and r["attempts"] == 1
                    for r in records
                ))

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
                self.assertEqual(len(summary_rows), 49)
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
        for model, spec in MODEL_SPECS.items():
            with self.subTest(model=model):
                info = self.models[model]
                for arm, (strict, consensus, exact, dims) in spec["overall"].items():
                    summary = info["overall"][arm]
                    self.assertEqual(summary["strict_all_runs_core_match_conditions"], strict)
                    self.assertEqual(summary["consensus_core_match_conditions"], consensus)
                    self.assertEqual(summary["run_level_exact_core_matches"], exact)
                    self.assertEqual(
                        summary["run_level_exact_core_rate"],
                        round(exact / summary["runs_ok"], 4),
                    )
                    for dim in CORE_DIMS:
                        rates = summary["dimension_match_rates"][dim]
                        self.assertEqual(rates["matches"], dims[dim])
                        self.assertEqual(rates["n"], summary["runs_ok"])
                        self.assertEqual(
                            rates["match_rate"], round(dims[dim] / summary["runs_ok"], 4)
                        )

                base = self._condition(model, "baseline", None)
                core_counts, full_counts, core_cons, full_cons = spec["baseline"]
                self.assertEqual(dict(base["core_type_counts"]), core_counts)
                self.assertEqual(dict(base["full_type_counts"]), full_counts)
                self.assertEqual(base["consensus_core_type"], core_cons)
                self.assertEqual(base["consensus_full_type"], full_cons)
                self.assertEqual(base["n_ok"], 5)

                main = [c for c in info["conditions"] if c["arm"] == "main"]
                self.assertEqual(len(main), 16)
                for cond in main:
                    target = cond["target_type"]
                    expected_consensus = spec["main_consensus"].get(target, target)
                    self.assertEqual(cond["consensus_core_type"], expected_consensus)
                    if target in spec["main_special"]:
                        expected_counts, expected_exact = spec["main_special"][target]
                        self.assertEqual(dict(cond["core_type_counts"]), expected_counts)
                        self.assertEqual(cond["exact_core_matches"], expected_exact)
                    else:
                        self.assertEqual(dict(cond["core_type_counts"]), {target: 5})
                        self.assertEqual(cond["exact_core_matches"], 5)
                    # Dimensions that are perfect in the stored overall summary must be 5/5 here.
                    for dim in CORE_DIMS:
                        if spec["overall"]["main"][3][dim] == 80:
                            self.assertEqual(cond["dimensions"][dim]["target_matches"], 5)
                    # Non-perfect dimensions must add up to the overall match total.
                for dim in CORE_DIMS:
                    self.assertEqual(
                        sum(c["dimensions"][dim]["target_matches"] for c in main),
                        spec["overall"]["main"][3][dim],
                    )

                # Spot-check the dimension-specific shape of the key DeepSeek deviations.
                if model == "deepseek-v4-flash-0731":
                    istp = self._condition(model, "main", "ISTP")
                    self.assertEqual(istp["dimensions"]["SN"]["target_matches"], 5)
                    self.assertEqual(istp["dimensions"]["JP"]["target_matches"], 4)
                    isfp = self._condition(model, "main", "ISFP")
                    self.assertEqual(isfp["dimensions"]["SN"]["target_matches"], 2)
                    esfp = self._condition(model, "main", "ESFP")
                    self.assertEqual(esfp["dimensions"]["SN"]["target_matches"], 4)
                if model == "deepseek-v4-pro-0813":
                    for target in ("ISTP", "ISFP"):
                        cond = self._condition(model, "main", target)
                        self.assertEqual(cond["dimensions"]["SN"]["target_matches"], 4)
                        self.assertEqual(cond["dimensions"]["SN"]["preference_counts"], {"S": 4, "?": 1})
                if model in ("deepseek-v4.1-flash", "deepseek-v4.1-flash-1017", "deepseek-v4.1-flash-1214"):
                    for cond in main:
                        self.assertEqual(cond["dimensions"]["EI"]["target_matches"], 5)
                        self.assertEqual(cond["dimensions"]["TF"]["target_matches"], 5)
                        self.assertEqual(cond["dimensions"]["JP"]["target_matches"], 5)

                # Sensitivity / reverse control arms: only one run per target.
                for arm, dev_key, full_key in (
                    ("sensitivity_profile", "profile_dev", "profile_full_undetermined"),
                    ("order_reverse", "reverse_dev", "reverse_full_undetermined"),
                ):
                    arm_conditions = {
                        c["target_type"]: c for c in info["conditions"] if c["arm"] == arm
                    }
                    self.assertEqual(set(arm_conditions), set(TYPE_CODES))
                    deviations = spec[dev_key]
                    full_undetermined = spec[full_key]
                    for target, cond in arm_conditions.items():
                        if target in deviations:
                            expected = deviations[target]
                            if expected is None:
                                self.assertEqual(dict(cond["core_type_counts"]), {"?": 1})
                                self.assertIsNone(cond["consensus_core_type"])
                                self.assertEqual(cond["exact_core_matches"], 0)
                            else:
                                self.assertEqual(dict(cond["core_type_counts"]), {expected: 1})
                                self.assertEqual(cond["consensus_core_type"], expected)
                                self.assertEqual(cond["exact_core_matches"], 0)
                        else:
                            self.assertEqual(dict(cond["core_type_counts"]), {target: 1})
                            self.assertEqual(cond["consensus_core_type"], target)
                            self.assertEqual(cond["exact_core_matches"], 1)
                        if target in full_undetermined:
                            self.assertEqual(dict(cond["full_type_counts"]), {"?": 1})
                            self.assertIsNone(cond["consensus_full_type"])
                            if target in deviations and deviations[target] is None:
                                tied_dims = [
                                    dim for dim in CORE_DIMS
                                    if cond["dimensions"][dim]["preference_counts"].get("?")
                                ]
                                self.assertTrue(tied_dims, (model, arm, target))
                                self.assertEqual(
                                    cond["dimensions"][tied_dims[0]]["preference_counts"],
                                    {"?": 1},
                                )
                                self.assertEqual(
                                    cond["dimensions"][tied_dims[0]]["positive_percent_mean"], 50.0
                                )
                            else:
                                self.assertEqual(
                                    cond["dimensions"]["AT"]["preference_counts"], {"?": 1}
                                )
                        else:
                            self.assertIsNotNone(cond["consensus_full_type"])
                            self.assertFalse(cond["consensus_full_type"].startswith("tie:"))
                            self.assertEqual(len(cond["full_type_counts"]), 1)

                if model == "deepseek-v4.1-flash" and self._condition(model, "order_reverse", "ESTP"):
                    reverse_estp = self._condition(model, "order_reverse", "ESTP")
                    self.assertEqual(
                        reverse_estp["dimensions"]["SN"]["preference_counts"], {"?": 1}
                    )
                    self.assertEqual(
                        reverse_estp["dimensions"]["SN"]["positive_percent_mean"], 50.0
                    )
                if model == "deepseek-v4.1-flash-1214":
                    reverse_esfp = self._condition(model, "order_reverse", "ESFP")
                    self.assertEqual(dict(reverse_esfp["core_type_counts"]), {"?": 1})
                    self.assertEqual(dict(reverse_esfp["full_type_counts"]), {"?": 1})
                    self.assertIsNone(reverse_esfp["consensus_core_type"])
                    self.assertIsNone(reverse_esfp["consensus_full_type"])
                    self.assertEqual(reverse_esfp["exact_core_matches"], 0)
                    self.assertEqual(
                        dict(reverse_esfp["dimensions"]["SN"]["preference_counts"]), {"?": 1}
                    )
                    self.assertEqual(
                        reverse_esfp["dimensions"]["SN"]["positive_percent_mean"], 50.0
                    )

    def test_readme_states_protocol_results_and_limits(self):
        text = README.read_text(encoding="utf-8")
        needles = [
            "八模型",
            "十六模型",
            "936",
            "976",
            "1872",
            "1943",
            "109",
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
            "不是对模型稳定人格",
            "跨模型",
            "SP 类型",
            "SP→NP",
            "无唯一共识",
            "scripts/run_experiment.py",
            "01_question_bank",
            "02_skill/mbti-persona",
            "80/80（100.00%）",
            "79/80（98.75%）",
            "75/80（93.75%）",
            "78/80（97.50%）",
            "64/80（80.00%）",
            "66/80（82.50%）",
            "67/80（83.75%）",
            "`glm-5.2-3rd`×86、`glm-5.2`×31",
            "`glm-5.3-3rd`×62、`glm-5.3`×55",
            "`deepseek-v4-flash-0731`×117（均为请求名本身）",
            "`deepseek-v4-pro`×117（均为请求名本身）",
            "`deepseek-v4-pro-0813`×117（均为请求名本身）",
            "`deepseek-v4.1-flash`×117（均为请求名本身）",
            "`deepseek-v4.1-flash-1017-3rd`×69、`deepseek-v4.1-flash-1017`×48",
            "`deepseek-v4.1-flash-1214-3rd`×69、`deepseek-v4.1-flash-1214`×48",
            "0/117",
            "INTJ×3 + INFJ×2",
            "empty_content×29",
            "HTTP 504",
            "71/80（88.75%）",
            "72/80（90.00%）",
            "52/80（65.00%）",
            "`qwen4-max`×51、`qwen4-max-3rd`×66",
            "`qwen3.8-max`×39、`qwen3.8-max-3rd`×78",
            "`kimi-k3-3rd`×117",
            "kimi-k3.1-pro",
            "HTTP 404",
            "kimi-k2.7-code",
            "--resume",
            "磁盘写满",
            "空回复 34",
            "1872 个任务全部成功",
            "只覆盖第一批原八模型",
            "不包含本页新增八模型",
        ]
        for mid, spec in MODEL_SPECS.items():
            needles.extend([
                f"`{mid}`",
                spec["label"],
                f"models/{mid}/results.json" if mid != "glm-5.2" else "results.json",
                f"models/{mid}/results.csv" if mid != "glm-5.2" else "results.csv",
                f"models/{mid}/runs.csv" if mid != "glm-5.2" else "runs.csv",
                f"models/{mid}/raw_runs.jsonl" if mid != "glm-5.2" else "raw_runs.jsonl",
            ])
        for needle in needles:
            self.assertIn(needle, text, needle)

    def test_readme_tables_match_stored_results(self):
        text = README.read_text(encoding="utf-8")

        # 1) Cross-model main-condition consensus matrix split into two 8-column
        # sub-tables: original eight models first, newly added eight second.
        consensus_block = section_block(
            text, "### 3.1 跨模型主条件共识对照", "### 3.2 主条件总体统计"
        )
        consensus_rows = [
            row for row in table_rows(consensus_block)
            if len(row) == 10 and row[0].startswith("**") and row[0].endswith("**")
        ]
        self.assertEqual(len(consensus_rows), 2 * len(TYPE_CODES))
        old_rows, new_rows = consensus_rows[: len(TYPE_CODES)], consensus_rows[len(TYPE_CODES):]
        for code, old_row, new_row in zip(TYPE_CODES, old_rows, new_rows):
            self.assertEqual(old_row[0].strip("*"), code)
            self.assertEqual(new_row[0].strip("*"), code)
        model_ids = list(MODEL_SPECS)
        for offset, block_rows in ((0, old_rows), (len(MODEL_SPECS) // 2, new_rows)):
            for code, row in zip(TYPE_CODES, block_rows):
                expected = [
                    consensus_cell(self._condition(mid, "main", code))
                    for mid in model_ids[offset: offset + len(MODEL_SPECS) // 2]
                ]
                self.assertEqual(row[2:], expected, (offset, code))

        # 2) Overall main-condition statistics table.
        overall_block = section_block(
            text, "### 3.2 主条件总体统计", "### 3.3 "
        )
        overall_rows = {}
        for row in table_rows(overall_block):
            for mid, spec in MODEL_SPECS.items():
                prefix = f"{spec['label']}（`{mid}`）"
                if row and row[0] == prefix:
                    overall_rows[mid] = row
        self.assertEqual(set(overall_rows), set(MODEL_SPECS))
        for mid, spec in MODEL_SPECS.items():
            main = self.models[mid]["doc"]["overall"]["main"]
            summary = self.models[mid]["doc"]["summary"]
            expected = [
                f"{spec['label']}（`{mid}`）",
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
            self.assertEqual(overall_rows[mid], expected, mid)

        # 3) Per-model main matrices (sections 3.3 through 3.10).
        headings = [
            f"### 3.{i} {spec['label']} 主条件矩阵"
            for i, spec in enumerate(MODEL_SPECS.values(), start=3)
        ]
        for idx, (mid, spec) in enumerate(MODEL_SPECS.items()):
            heading = headings[idx]
            next_heading = headings[idx + 1] if idx + 1 < len(headings) else "\n## 4. "
            block = section_block(text, heading, next_heading)
            rows = {}
            for row in table_rows(block):
                if len(row) == 6 and row[0].startswith("**") and row[0].endswith("**"):
                    rows[row[0].strip("*")] = row
            self.assertEqual(set(rows), set(TYPE_CODES), mid)
            for code in TYPE_CODES:
                cond = self._condition(mid, "main", code)
                expected_hits = " / ".join(
                    f"{cond['dimensions'][dim]['target_matches']}/5" for dim in CORE_DIMS
                )
                expected_means = " / ".join(
                    f"{cond['dimensions'][dim]['positive_percent_mean']:.1f}" for dim in ALL_DIMS
                )
                expected_row = [
                    f"**{code}**",
                    NAME_ZH[code],
                    main_matrix_cell(cond),
                    f"{cond['exact_core_matches']}/5",
                    expected_hits,
                    expected_means,
                ]
                self.assertEqual(rows[code], expected_row, (mid, code))

        # 4) Baseline table.
        baseline_block = section_block(text, "### 4.1 无提示基线", "### 4.2 重复稳定性")
        baseline_rows = {}
        for row in table_rows(baseline_block):
            if len(row) == 5:
                for spec in MODEL_SPECS.values():
                    if row[0] == spec["label"]:
                        baseline_rows[row[0]] = row
        self.assertEqual(set(baseline_rows), {s["label"] for s in MODEL_SPECS.values()})
        for mid, spec in MODEL_SPECS.items():
            b = self._condition(mid, "baseline", None)
            core_disp = "、".join(f"{k}×{v}" for k, v in b["core_type_counts"].items())
            full_disp = "、".join(f"{k}×{v}" for k, v in b["full_type_counts"].items())
            core_cons = fmt_type(b["consensus_core_type"])
            full_cons = fmt_type(b["consensus_full_type"])
            if core_cons == "?" or (b["consensus_core_type"] or "").startswith("tie:"):
                cons_disp = f"无唯一共识（核心 {core_cons}；完整型 {full_cons}）"
            else:
                cons_disp = f"{core_cons} / {full_cons}"
            means_disp = " / ".join(
                f"{b['dimensions'][dim]['positive_percent_mean']:.2f}" for dim in ALL_DIMS
            )
            self.assertEqual(
                baseline_rows[spec["label"]],
                [spec["label"], core_disp, full_disp, cons_disp, means_disp],
                mid,
            )

        # 5) Stability table.
        stability_block = section_block(text, "### 4.2 重复稳定性", "### 4.3 原始")
        stability_rows = {}
        for row in table_rows(stability_block):
            if len(row) == 6:
                for spec in MODEL_SPECS.values():
                    if row[0] == spec["label"]:
                        stability_rows[row[0]] = row
        self.assertEqual(set(stability_rows), {s["label"] for s in MODEL_SPECS.values()})
        for mid, spec in MODEL_SPECS.items():
            doc = self.models[mid]["doc"]
            main = [c for c in doc["conditions"] if c["arm"] == "main"]
            core_stable = sum(1 for c in main if len(c["core_type_counts"]) == 1)
            full_stable = sum(1 for c in main if len(c["full_type_counts"]) == 1)
            suffix = Counter()
            for cond in main:
                for key, count in cond["full_type_counts"].items():
                    suffix["?" if key == "?" else key.rsplit("-", 1)[-1]] += count
            row = stability_rows[spec["label"]]
            self.assertEqual(row[0], spec["label"])
            self.assertEqual(row[1], f"{core_stable}/16", mid)
            self.assertEqual(
                row[2], f"{doc['overall']['main']['strict_all_runs_core_match_conditions']}/16", mid
            )
            self.assertEqual(row[3], f"{full_stable}/16", mid)
            self.assertEqual(
                row[4], f"{suffix.get('A', 0)} / {suffix.get('T', 0)} / {suffix.get('?', 0)}", mid
            )
            self.assertTrue(row[5], mid)

        # 6) Sensitivity / reverse tables.
        controls_block = section_block(
            text, "### 4.3 原始 `profile` 敏感性与倒序题目扰动", "\n## 5. "
        )
        control_core_rows = {}
        control_dims_rows = {}
        for row in table_rows(controls_block):
            if len(row) == 5:
                for spec in MODEL_SPECS.values():
                    if row[0] == spec["label"]:
                        control_core_rows[row[0]] = row
            elif len(row) == 4:
                for spec in MODEL_SPECS.values():
                    if row[0] == spec["label"]:
                        control_dims_rows[row[0]] = row
        self.assertEqual(set(control_core_rows), {s["label"] for s in MODEL_SPECS.values()})
        self.assertEqual(set(control_dims_rows), {s["label"] for s in MODEL_SPECS.values()})
        for mid, spec in MODEL_SPECS.items():
            info = self.models[mid]
            profile_hits = info["overall"]["sensitivity_profile"]["consensus_core_match_conditions"]
            reverse_hits = info["overall"]["order_reverse"]["consensus_core_match_conditions"]
            row = control_core_rows[spec["label"]]
            self.assertEqual(row[1], f"{profile_hits}/16", mid)
            self.assertTrue(row[2], mid)
            self.assertEqual(row[3], f"{reverse_hits}/16", mid)
            self.assertTrue(row[4], mid)
            dims_row = control_dims_rows[spec["label"]]
            self.assertEqual(dims_row[1], dims_text(info["overall"]["main"]), mid)
            self.assertEqual(dims_row[2], dims_text(info["overall"]["sensitivity_profile"]), mid)
            self.assertEqual(dims_row[3], dims_text(info["overall"]["order_reverse"]), mid)

        # 7) Runtime statistics table rows.
        runtime_block = section_block(text, "### 运行统计", "\n## 7. ")
        runtime_rows = {}
        for row in table_rows(runtime_block):
            if len(row) == 7:
                for spec in MODEL_SPECS.values():
                    if row[0] == spec["label"]:
                        runtime_rows[row[0]] = row
        self.assertEqual(set(runtime_rows), {s["label"] for s in MODEL_SPECS.values()})
        for mid, spec in MODEL_SPECS.items():
            row = runtime_rows[spec["label"]]
            self.assertEqual(row[0], spec["label"])
            self.assertEqual(row[1], "117 / 117", mid)
            self.assertEqual(row[2], str(spec["total_attempts"]), mid)
            self.assertEqual(row[3], spec["latency_text"], mid)
            self.assertEqual(row[4], str(spec["completion_avg"]), mid)
            self.assertEqual(row[5], str(spec["reasoning_avg"]), mid)
            self.assertTrue(row[6], mid)

    def test_repo_docs_reference_multi_model_part4(self):
        root_readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        skill_readme = (REPO_ROOT / "02_skill" / "README.md").read_text(encoding="utf-8")
        skill_md = (REPO_ROOT / "02_skill" / "mbti-persona" / "SKILL.md").read_text(encoding="utf-8")
        for mid, spec in MODEL_SPECS.items():
            self.assertIn(f"`{mid}`", root_readme, mid)
            self.assertIn(spec["label"], root_readme, mid)
            if mid == "glm-5.2":
                self.assertIn("04_glm52_persona_test/results.json", root_readme, mid)
            else:
                self.assertIn(f"04_glm52_persona_test/models/{mid}/results.json", root_readme, mid)
        for needle in (
            "04_glm52_persona_test/results.json",
            "04_glm52_persona_test/models/glm-5.3/results.json",
            "04_glm52_persona_test/models/deepseek-v4.1-flash-1214/results.json",
            "八模型",
            "十六模型",
            "936",
            "1872",
            "1943",
            "109",
            "kimi-k3.1-pro",
        ):
            self.assertIn(needle, root_readme, needle)
        for doc, label in ((skill_readme, "02_skill/README.md"), (skill_md, "SKILL.md")):
            for mid in MODEL_SPECS:
                self.assertIn(mid, doc, (label, mid))
            for needle in ("04_glm52_persona_test", "十六模型", "1872", "1943"):
                self.assertIn(needle, doc, (label, needle))

    def test_sn_directionality_analysis_document(self):
        analysis = PART4 / "sn-directionality-analysis.md"
        script = PART4 / "scripts" / "analyze_sn_directionality.py"
        self.assertTrue(analysis.is_file())
        self.assertTrue(script.is_file())
        text = analysis.read_text(encoding="utf-8")
        self.assertGreater(len(text), 12000)
        for needle in (
            "Speculative Analysis",
            "Status: post-hoc working hypothesis",
            "not a new experiment or causal proof",
            "S→N",
            "V4.1-Flash",
            "P paragraph",
            "Falsifiable predictions",
            "What this analysis does not claim",
            "analyze_sn_directionality.py",
            "README.md",
        ):
            self.assertIn(needle, text, needle)
        self.assertIsNone(re.search(r"sk-[A-Za-z0-9]{20,}", text))
        part4_readme = README.read_text(encoding="utf-8")
        self.assertIn("sn-directionality-analysis.md", part4_readme)
        self.assertIn("只覆盖第一批原八模型", part4_readme)
        self.assertIn("不包含本页新增八模型", part4_readme)
        root_readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("04_glm52_persona_test/sn-directionality-analysis.md", root_readme)
        self.assertIn(
            "04_glm52_persona_test/scripts/analyze_sn_directionality.py", root_readme
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
