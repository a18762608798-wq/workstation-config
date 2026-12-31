#!/usr/bin/env python3
"""Regression cases for mistakes native bd lint cannot detect."""

import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_spec.py"
SPEC = importlib.util.spec_from_file_location("check_spec", SCRIPT)
CHECKER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECKER)

BODY = r"""# Scientific Description

## Objective
检验态的归一化。

## Computation Definition
模型按 BND-001 定义，初态满足 PRE-001。

## Outputs
输出满足 POST-001 的记录。

# Specification Contract

## Boundary
- BND-001: 只研究封闭系统。

## Preconditions
- PRE-001: 输入态已归一化。

## Postconditions
- POST-001: 输出约定记录时刻的态。

## Invariants
- INV-001: 要求 $|\langle\psi|\psi\rangle-1|<10^{-10}$。

## Validation
- VAL-001 verifies PRE-001, POST-001, INV-001: 检查输入、输出和记录时刻。
"""


def record(rid="sci-test", body=BODY):
    return {"id": rid, "title": "结构测试", "description": body,
            "issue_type": "spec", "status": "spec_confirmed",
            "metadata": {"scientific_spec_schema": 1}}


class CheckSpecTests(unittest.TestCase):
    def codes(self, result, severity="errors"):
        return {item["code"] for item in result[severity]}

    def test_compact_group_and_readback(self):
        body = ("# Objective\n检验归一化。\n# Definition\n## Model\n"
                "- DEF-001: 输入态归一化。\n- DEF-002: 输出末态范数。\n"
                "# Validation\n- VAL-001 verifies DEF-001, DEF-002: 检查输入和输出范数。")
        item = record(body=body)
        item["metadata"]["scientific_spec_schema"] = 2
        self.assertTrue(CHECKER.check([item, record("legacy")])["ok"])
        for old, new, code in [
            ("# Definition", "# Notes", "missing_section"),
            ("检验归一化。", "", "empty_objective"),
            ("检查输入和输出范数。", "", "empty_validation"),
            (", DEF-002", "", "uncovered_constraint"),
            (", DEF-002", ", DEF-999", "dangling_reference"),
            ("# Validation", "## Definition", "duplicate_section"),
        ]:
            with self.subTest(code=code):
                result = CHECKER.check([dict(item, description=body.replace(old, new))])
                self.assertIn(code, self.codes(result))
        item.pop("metadata")
        self.assertTrue(CHECKER.check([item], historical=True)["ok"])
        self.assertFalse(CHECKER.check([item])["ok"])

    def test_legacy_headings_still_checked(self):
        item = record(body=BODY.replace("## Outputs", "## Unknown"))
        self.assertIn("missing_section", self.codes(CHECKER.check([item])))

    def test_complete_spec_and_literal_math(self):
        result = CHECKER.check([record()])
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["scientific_validity"], "not_evaluated")

    def test_dangling_validation_and_duplicate_definition(self):
        value = record(body=BODY.replace("verifies PRE-001", "verifies PRE-999")
                       + "\n- INV-001: 重复定义。\n")
        result = CHECKER.check([value])
        self.assertIn("dangling_reference", self.codes(result))
        self.assertIn("duplicate_clause", self.codes(result))

    def test_coverage_and_validation_of_a_validation(self):
        value = record(body=BODY.replace(", INV-001", "").replace(
            "verifies PRE-001", "verifies VAL-001"))
        result = CHECKER.check([value])
        self.assertIn("invalid_validation_target", self.codes(result))
        self.assertIn("uncovered_constraint", self.codes(result))

    def test_blocking_questions_change_severity_with_state(self):
        value = record(body=BODY + "\n- OQ-001 [blocking]: 尚缺参数范围。\n")
        self.assertIn("blocking_question", self.codes(CHECKER.check([value])))
        value["status"] = "spec_draft"
        result = CHECKER.check([value])
        self.assertTrue(result["ok"], result)
        self.assertIn("blocking_question", self.codes(result, "warnings"))
        self.assertFalse(CHECKER.check([value], strict=True)["ok"])

    def test_cross_record_and_pinned_version_are_not_conflated(self):
        value = record(body=BODY + "\n参考 sci-other#INV-001。\n")
        result = CHECKER.check([value])
        self.assertIn("external_reference_unverified", self.codes(result, "warnings"))
        self.assertTrue(CHECKER.check([value, record("sci-other")])["ok"])
        value["description"] = BODY + "\n参考 sci-other@abcdef#INV-001。\n"
        result = CHECKER.check([value, record("sci-other")])
        self.assertIn("historical_reference_unverified", self.codes(result, "warnings"))
        self.assertFalse(CHECKER.check([value, record("sci-other")], strict=True)["ok"])

    def test_math_delimiters_spacing_and_unclosed_display(self):
        value = record(body=BODY + "\n错误 \\(x\\)。\n$$x$$\n文字$x$文字\n$$\nx\n")
        result = CHECKER.check([value])
        self.assertTrue({"non_dollar_math", "display_delimiter", "outside_math_spacing",
                         "unclosed_display_math"} <= self.codes(result))
        self.assertFalse(CHECKER.check([record(body=BODY + "\n$x\n")])["ok"])
        self.assertTrue(CHECKER.check([record(body=BODY + "\n$$\nx=1.\n$$\n")])["ok"])

    def test_examples_are_ignored_and_placeholders_are_not(self):
        backticks = chr(96) * 3
        value = record(body=BODY + "\n" + backticks + "\n- INV-999: 示例\n"
                       + r"\(example\)" + "\n" + backticks + "\n")
        self.assertTrue(CHECKER.check([value])["ok"])
        value["description"] += "\n{{尚未填写}}\n"
        self.assertIn("placeholder", self.codes(CHECKER.check([value])))

    def test_history_cannot_be_filled_with_current_metadata(self):
        value = record()
        value.pop("metadata")
        self.assertFalse(CHECKER.check([value])["ok"])
        self.assertTrue(CHECKER.check([value], historical=True)["ok"])
        value["acceptance_criteria"] = "旧字段含有规范"
        self.assertIn("split_contract", self.codes(CHECKER.check([value], historical=True)))

    def test_multiple_snapshots_and_input_errors(self):
        self.assertIn("duplicate_record", self.codes(CHECKER.check([record(), record()])))
        for text in ["not json", "[]", "[null]"]:
            with self.subTest(text=text):
                result = subprocess.run([sys.executable, str(SCRIPT)], input=text,
                                        text=True, capture_output=True)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(json.loads(result.stdout)["errors"][0]["code"], "input_error")

    def test_checker_does_not_mutate_input(self):
        value = record()
        before = copy.deepcopy(value)
        CHECKER.check([value])
        self.assertEqual(value, before)


if __name__ == "__main__":
    unittest.main()
