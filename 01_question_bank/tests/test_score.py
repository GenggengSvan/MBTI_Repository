#!/usr/bin/env python3
"""Unit tests for the 72-item bank and scoring script (stdlib only)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scoring"))
import score as sc  # noqa: E402

BANK_CSV = ROOT / "data" / "questions.csv"
BANK_JSON = ROOT / "data" / "questions.json"
SAMPLE = ROOT / "examples" / "sample_answers.json"
SAMPLE_CORE_CSV = ROOT / "examples" / "sample_answers_core.csv"


class BankTests(unittest.TestCase):
    def setUp(self):
        self.items, self.dims = sc.load_bank(BANK_CSV)

    def test_bank_shape_and_counts(self):
        self.assertEqual(len(self.items), 72)
        self.assertEqual(len({i["id"] for i in self.items}), 72)
        self.assertEqual(len({i["text_zh"] for i in self.items}), 72)
        self.assertEqual(len({i["text_en"] for i in self.items}), 72)
        core = [i for i in self.items if i["module"] == "core"]
        ident = [i for i in self.items if i["module"] == "identity"]
        self.assertEqual(len(core), 60)
        self.assertEqual(len(ident), 12)
        for dim, pos, neg in [("EI", "E", "I"), ("SN", "N", "S"), ("TF", "T", "F"), ("JP", "J", "P")]:
            sub = [i for i in core if i["dimension"] == dim]
            self.assertEqual(len(sub), 15, dim)
            self.assertEqual(sum(i["keyed_pole"] == pos for i in sub), 8, dim)
            self.assertEqual(sum(i["keyed_pole"] == neg for i in sub), 7, dim)
        self.assertEqual(sum(i["keyed_pole"] == "A" for i in ident), 6)
        self.assertEqual(sum(i["keyed_pole"] == "T" for i in ident), 6)
        for dim in ("EI", "SN", "TF", "JP"):
            self.assertGreaterEqual(len({i["facet"] for i in core if i["dimension"] == dim}), 13)
            self.assertTrue(all(i["facet"] for i in core if i["dimension"] == dim))

    def test_csv_and_json_match(self):
        j_items, j_dims = sc.load_bank(BANK_JSON)
        self.assertEqual(j_items, self.items)
        self.assertEqual(j_dims["EI"]["positive_pole"], "E")
        meta = json.loads(BANK_JSON.read_text(encoding="utf-8"))["meta"]
        self.assertEqual(meta["item_counts"]["total"], 72)
        self.assertEqual(meta["scoring"]["positive_letter_if"], "raw > 0")

    def test_core_items_interleaved_first_60_and_identity_last_12(self):
        self.assertTrue(all(i["module"] == "core" for i in self.items[:60]))
        self.assertTrue(all(i["module"] == "identity" for i in self.items[60:]))
        first_four = [i["dimension"] for i in self.items[:4]]
        self.assertEqual(first_four, ["EI", "SN", "TF", "JP"])

    def test_answer_template_has_all_items(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "blank.csv"
            p.write_text((ROOT / "data" / "answer_template.csv").read_text(encoding="utf-8"), encoding="utf-8")
            self.assertEqual(sc.load_answers(str(p)),{})


class ScoringTests(unittest.TestCase):
    def setUp(self):
        self.items, self.dims = sc.load_bank(BANK_CSV)

    def _extreme(self, toward_positive: bool):
        ans = {}
        for i in self.items:
            if toward_positive:
                ans[i["id"]] = 7 if i["direction"] == 1 else 1
            else:
                ans[i["id"]] = 1 if i["direction"] == 1 else 7
        return ans

    def test_all_highest_positive_pole(self):
        r = sc.score_answers(self._extreme(True), self.items, self.dims)
        self.assertEqual(r["core_type"], "ENTJ")
        self.assertEqual(r["identity_suffix"], "A")
        self.assertEqual(r["full_type"], "ENTJ-A")
        for dim in sc.ALL_DIMENSIONS:
            d = r["dimensions"][dim]
            self.assertEqual(d["positive_percent"], 100.0)
            self.assertEqual(d["clarity"], 100.0)
            self.assertTrue(d["complete"])
            self.assertEqual(d["answered"], d["total"])
        self.assertEqual(r["ties"], [])
        self.assertEqual(r["warnings"],[])

    def test_all_lowest_negative_pole(self):
        r = sc.score_answers(self._extreme(False), self.items, self.dims)
        self.assertEqual(r["core_type"], "ISFP")
        self.assertEqual(r["full_type"], "ISFP-T")
        for dim in sc.ALL_DIMENSIONS:
            self.assertEqual(r["dimensions"][dim]["positive_percent"], 0.0)
            self.assertEqual(r["dimensions"][dim]["negative_percent"], 100.0)

    def test_neutral_answers_are_ties(self):
        ans = {i["id"]: 4 for i in self.items}
        r = sc.score_answers(ans, self.items, self.dims)
        self.assertEqual(r["ties"], ["EI", "SN", "TF", "JP", "AT"])
        self.assertEqual(r["core_pattern"], "????")
        self.assertIsNone(r["core_type"])
        self.assertIsNone(r["full_type"])
        self.assertEqual(r["identity_suffix"], "?")
        for dim in sc.ALL_DIMENSIONS:
            d = r["dimensions"][dim]
            self.assertEqual(d["raw"], 0)
            self.assertEqual(d["positive_percent"], 50.0)
            self.assertEqual(d["preference"], "?")
        r_pos = sc.score_answers(ans, self.items, self.dims, tie_break="positive")
        self.assertEqual(r_pos["core_type"], "ENTJ")
        self.assertEqual(r_pos["full_type"], "ENTJ-A")
        self.assertEqual(r_pos["ties"], ["EI", "SN", "TF", "JP", "AT"])
        r_neg = sc.score_answers(ans, self.items, self.dims, tie_break="negative")
        self.assertEqual(r_neg["core_type"], "ISFP")
        self.assertEqual(r_neg["full_type"], "ISFP-T")

    def test_sample_answers_json(self):
        ans = sc.load_answers(str(SAMPLE))
        self.assertEqual(len(ans), 72)
        r = sc.score_answers(ans, self.items, self.dims)
        self.assertEqual(r["core_type"], "INFJ")
        self.assertEqual(r["identity_suffix"], "A")
        self.assertEqual(r["full_type"], "INFJ-A")
        self.assertEqual(r["dimensions"]["EI"]["raw"], -26)
        self.assertEqual(r["dimensions"]["SN"]["raw"], 32)
        self.assertEqual(r["dimensions"]["TF"]["raw"], -18)
        self.assertEqual(r["dimensions"]["JP"]["raw"], 16)
        self.assertEqual(r["dimensions"]["AT"]["raw"], 21)
        self.assertEqual(r["dimensions"]["EI"]["positive_percent"], 21.1)
        self.assertEqual(r["dimensions"]["SN"]["clarity_label_zh"], "强")

    def test_sample_answers_core_csv_optional_identity(self):
        ans = sc.load_answers(str(SAMPLE_CORE_CSV))
        self.assertEqual(len(ans), 60)
        r = sc.score_answers(ans, self.items, self.dims)
        self.assertEqual(r["core_type"], "INFJ")
        self.assertIsNone(r["identity_suffix"])
        self.assertEqual(r["full_type"], "INFJ")
        self.assertFalse(r["completion"]["identity_complete"])
        self.assertEqual(r["completion"]["identity_answered"], 0)

    def test_incomplete_core_dimension_is_not_classified(self):
        ans = sc.load_answers(str(SAMPLE))
        ans.pop(0, None)  # EI item
        r = sc.score_answers(ans, self.items, self.dims)
        self.assertFalse(r["dimensions"]["EI"]["complete"])
        self.assertEqual(r["dimensions"]["EI"]["missing_ids"], [0])
        self.assertEqual(r["dimensions"]["EI"]["preference"], "?")
        self.assertIsNone(r["core_type"])
        self.assertIsNone(r["full_type"])
        self.assertTrue(r["warnings"])
        self.assertEqual(r["completion"]["answered"], 71)

    def test_partial_identity_blocks_full_type_only(self):
        ans = sc.load_answers(str(SAMPLE))
        ans.pop(60, None)
        r = sc.score_answers(ans, self.items, self.dims)
        self.assertEqual(r["core_type"], "INFJ")
        self.assertEqual(r["identity_suffix"], "?")
        self.assertIsNone(r["full_type"])
        self.assertTrue(any("AT" in w for w in r["warnings"]))

    def test_unknown_answer_id_rejected(self):
        ans = {999: 4}
        with self.assertRaises(sc.InputError):
            sc.score_answers(ans, self.items, self.dims)

    def test_invalid_tie_break_rejected(self):
        with self.assertRaises(sc.InputError):
            sc.score_answers({}, self.items, self.dims, tie_break="coinflip")

    def test_render_text_and_json_serializable(self):
        ans = sc.load_answers(str(SAMPLE))
        r = sc.score_answers(ans, self.items, self.dims)
        zh = sc.render_text(r, self.items, self.dims, "zh")
        en = sc.render_text(r, self.items, self.dims, "en")
        self.assertIn("INFJ-A", zh)
        self.assertIn("INFJ-A", en)
        self.assertIn("清晰度", zh)
        self.assertIn("clarity", en)
        json.dumps(r, ensure_ascii=False)


class InputTests(unittest.TestCase):
    def test_normalize_supported_shapes(self):
        self.assertEqual(sc.normalize_answers([5, 4, 7]), {0: 5, 1: 4, 2: 7})
        self.assertEqual(sc.normalize_answers({"0": 5, "q1": "4"}), {0: 5, 1: 4})
        self.assertEqual(sc.normalize_answers({"responses": {"12": 6}}), {12: 6})
        self.assertEqual(sc.normalize_answers({"responses": [4, None, 6], "meta": "x"}), {0: 4, 2: 6})

    def test_normalize_rejects_bad_values(self):
        for bad in ([0], [8], ["4.5"], [True], {"a": 4}, {"1": "x"}):
            with self.assertRaises(sc.InputError):
                sc.normalize_answers(bad)

    def test_normalize_ignores_blank_values(self):
        self.assertEqual(sc.normalize_answers({"0": None, "1": "", "2": 5}), {2: 5})
        self.assertEqual(sc.normalize_answers(["", None, 5]), {2: 5})

    def test_load_csv_answers(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "a.csv"
            p.write_text("id,response\n0,7\n1,\n2,4\n", encoding="utf-8")
            self.assertEqual(sc.load_answers(str(p)), {0: 7, 2: 4})
            p2 = Path(td) / "b.csv"
            p2.write_text("q,answer\n5,3\n", encoding="utf-8")
            self.assertEqual(sc.load_answers(str(p2)), {5: 3})
            p3 = Path(td) / "bad.csv"
            p3.write_text("foo,bar\n1,2\n", encoding="utf-8")
            with self.assertRaises(sc.InputError):
                sc.load_answers(str(p3))

    def test_load_json_list(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "a.json"
            p.write_text("[4, 5, 6]", encoding="utf-8")
            self.assertEqual(sc.load_answers(str(p)), {0: 4, 1: 5, 2: 6})
            p2 = Path(td) / "bad.json"
            p2.write_text("{not json", encoding="utf-8")
            with self.assertRaises(sc.InputError):
                sc.load_answers(str(p2))

    def test_load_bank_rejects_keying_mismatch(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "bad.csv"
            p.write_text(
                "id,module,dimension,facet,keyed_pole,direction,text_zh,text_en\n"
                "0,core,EI,social,E,-1,测试,test\n",
                encoding="utf-8",
            )
            with self.assertRaises(sc.InputError):
                sc.load_bank(p)

    def test_cli_json_output(self):
        import io
        from contextlib import redirect_stdout
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = sc.main(["--answers", str(SAMPLE), "--format", "json"])
        self.assertEqual(code, 0)
        payload = json.loads(buf.getvalue())
        self.assertEqual(payload["full_type"], "INFJ-A")
        self.assertEqual(payload["completion"]["answered"], 72)

    def test_cli_error_returns_2(self):
        import io
        from contextlib import redirect_stderr
        err = io.StringIO()
        with redirect_stderr(err):
            code = sc.main(["--answers", "/nonexistent/answers.json"])
        self.assertEqual(code, 2)
        self.assertIn("error:", err.getvalue())


if __name__ == "__main__":
    unittest.main(verbosity=2)
