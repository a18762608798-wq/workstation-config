#!/usr/bin/env python3
"""Read Beads JSON; check references and notation without calling or writing bd."""

import argparse
import json
import re
import sys
from pathlib import Path


CLAUSE = r"(?:DEF|BND|DEP|PRE|POST|INV|VAL|OQ)-[0-9]{3,}"
DEFINITION = re.compile(
    r"^\s*[-*+]\s+\x60?(?P<id>" + CLAUSE + r")\x60?(?=\s|[:：])(?P<body>.*)$"
)
REFERENCE = re.compile(
    r"(?<![A-Za-z0-9_@/#-])"
    r"(?:(?P<owner>[A-Za-z][A-Za-z0-9_.-]*)(?:@(?P<commit>[A-Za-z0-9_-]+))?#)?"
    r"(?P<id>" + CLAUSE + r")(?![A-Za-z0-9_-])"
)
STATES = {"spec_draft", "spec_confirmed", "spec_superseded"}
TARGET_KINDS = {"DEF", "BND", "DEP", "PRE", "POST", "INV"}


COMMON = {"Objective", "Validation"}
LEGACY = COMMON | {"Scientific Description", "Specification Contract",
                   "Computation Definition", "Outputs", "Boundary"}
COMPACT = COMMON | {"Definition"}


def without_fences(text):
    """Preserve line numbers while excluding examples inside fenced code."""
    marker = None
    result = []
    for line in text.splitlines():
        fence = re.match(r"^\s*(\x60{3,}|~{3,})", line)
        if fence:
            token = fence.group(1)
            if marker is None:
                marker = token
            elif token[0] == marker[0] and len(token) >= len(marker):
                marker = None
            result.append("")
        else:
            result.append(line if marker is None else "")
    return "\n".join(result)


def definitions(text):
    found = {}
    for line_number, line in enumerate(text.splitlines(), 1):
        match = DEFINITION.match(line)
        if match:
            found.setdefault(match["id"], []).append(
                {"line": line_number, "body": match["body"]}
            )
    return found


def check(records, historical=False, strict=False):
    errors, warnings = [], []

    def report(target, code, record, message, line=None):
        item = {"code": code, "record": record, "message": message}
        if line is not None:
            item["line"] = line
        target.append(item)

    index, bodies, clauses = {}, {}, {}
    for number, record in enumerate(records, 1):
        rid = record.get("id")
        if not isinstance(rid, str) or not rid:
            report(errors, "missing_id", str(number), "记录缺少明确 ID。")
            continue
        if rid in index:
            report(errors, "duplicate_record", rid, "同一 ID 出现多个快照，不能确定引用目标。")
            continue
        index[rid] = record
        body = record.get("description")
        if not isinstance(body, str) or not body.strip():
            report(errors, "missing_body", rid, "description 中没有完整规范正文。")
            body = ""
        text = without_fences(body)
        bodies[rid] = text
        clauses[rid] = definitions(text)

    for rid, record in index.items():
        text, local = bodies[rid], clauses[rid]
        confirmed = record.get("status") == "spec_confirmed"
        incomplete = errors if confirmed else warnings
        if record.get("issue_type") != "spec":
            report(errors, "wrong_type", rid, "该记录不是 spec 类型。")
        if record.get("status") not in STATES:
            report(errors, "wrong_status", rid, "规范未使用独立的规范生命周期状态。")
        metadata = record.get("metadata", {})
        value = metadata.get("scientific_spec_schema") if isinstance(metadata, dict) else None
        headings = {}
        sections = {}
        current = None
        for number, line in enumerate(text.splitlines(), 1):
            heading = re.match(r"^(#{1,6})\s+(.+?)\s*$", line)
            if heading:
                title = heading[2]
                headings.setdefault(title, []).append(number)
                if title in COMPACT or len(heading[1]) == 1:
                    current = title
            elif line.strip():
                sections[number] = current
        if historical and value is None:
            value = 2 if "Definition" in headings and "Specification Contract" not in headings else 1
        if type(value) is not int or value not in (1, 2):
            report(errors, "wrong_schema", rid, "需要整数 metadata.scientific_spec_schema=1 或 2。")
        compact = value == 2
        for title in sorted(COMPACT if compact else LEGACY):
            if title not in headings:
                report(incomplete, "missing_section", rid, f"缺少 {title} 章节。")
            elif compact and len(headings[title]) != 1:
                report(errors, "duplicate_section", rid, f"重复章节 {title}。")
        if compact and "Objective" not in sections.values():
            report(incomplete, "empty_objective", rid, "Objective 缺少目标。")
        if record.get("acceptance_criteria"):
            report(errors, "split_contract", rid, "另有 acceptance_criteria；应先核对旧存储约定，不能遗漏或静默迁移。")
        # Ignore legitimate nested braces inside math when looking for template tokens.
        prose = re.sub(r"\$\$[\s\S]*?\$\$|\$[^$\n]*\$", "", text)
        if re.search(r"\{\{[^{}\n]+\}\}", prose):
            report(errors, "placeholder", rid, "正文仍有未替换的模板占位符。")
        for cid, entries in local.items():
            if len(entries) > 1:
                report(errors, "duplicate_clause", rid, f"{cid} 被重复定义。", entries[1]["line"])
            if compact and not cid.startswith("OQ-"):
                entry = entries[0]
                section = "Validation" if cid.startswith("VAL-") else "Definition"
                if sections.get(entry["line"]) != section:
                    report(errors, "wrong_section", rid, f"{cid} 应位于 {section}。", entry["line"])
                if not entry["body"].strip(" ：:\t"):
                    report(incomplete, "empty_clause", rid, f"{cid} 缺少内容。", entry["line"])
            if cid.startswith("OQ-") and re.search(r"\[blocking\]", entries[0]["body"]):
                report(incomplete, "blocking_question", rid, f"{cid} 尚未解决。", entries[0]["line"])
        normative = {cid for cid in local if cid.split("-")[0] in TARGET_KINDS}
        validations = {cid for cid in local if cid.startswith("VAL-")}
        if not normative:
            report(incomplete, "missing_contract", rid, "没有带稳定 ID 的规范性约束。")
        if not validations:
            report(incomplete, "missing_validation", rid, "没有带稳定 ID 的验证定义。")

        unresolved = set()

        def resolve(match):
            owner = match["owner"] or rid
            key = (owner, match["commit"], match["id"])
            if match["commit"]:
                if key not in unresolved:
                    report(warnings, "historical_reference_unverified", rid,
                           f"{match.group(0)} 需按指定 commit 单独核验，不能用当前快照替代。")
                    unresolved.add(key)
                return None
            if owner not in index:
                if key not in unresolved:
                    report(warnings, "external_reference_unverified", rid,
                           f"未提供 {owner} 的正文，无法核验 {match.group(0)}。")
                    unresolved.add(key)
                return None
            if match["id"] not in clauses[owner]:
                if key not in unresolved:
                    report(errors, "dangling_reference", rid, f"{match.group(0)} 没有对应定义。")
                    unresolved.add(key)
                return None
            return owner, match["id"]

        for match in REFERENCE.finditer(text):
            resolve(match)
        covered = set()
        for vid in validations:
            entry = local[vid][0]
            marker = re.search(r"\bverifies\b", entry["body"])
            parts = re.split(r"[:：]", entry["body"][marker.end():], maxsplit=1) if marker else []
            targets_text = parts[0] if parts else ""
            if compact and (len(parts) != 2 or not parts[1].strip()):
                report(incomplete, "empty_validation", rid, f"{vid} 缺少验证方法。", entry["line"])
            targets = list(REFERENCE.finditer(targets_text))
            if not targets:
                report(errors, "missing_verifies", rid, f"{vid} 缺少 verifies 及明确约束引用。", entry["line"])
            for match in targets:
                if match["id"].split("-")[0] not in TARGET_KINDS:
                    report(errors, "invalid_validation_target", rid,
                           f"{vid} 引用 {match.group(0)}，它不是被验证的科学约束。", entry["line"])
                    continue
                target = resolve(match)
                if target and target[0] == rid:
                    covered.add(target[1])
        for cid in sorted(local):
            if cid.startswith(("DEF-", "PRE-", "POST-", "INV-")) and cid not in covered:
                report(incomplete, "uncovered_constraint", rid, f"{cid} 尚无本记录内明确的 VAL 覆盖。")
        check_math(text, rid, errors)

    return {
        "scope": "structure_only",
        "ok": not errors and (not strict or not warnings),
        "records": len(index),
        "errors": errors,
        "warnings": warnings,
        "scientific_validity": "not_evaluated",
    }


def check_math(text, rid, errors):
    display_start = None
    display_has_content = False

    def fail(code, message, line):
        errors.append({"code": code, "record": rid, "line": line, "message": message})

    for number, line in enumerate(text.splitlines(), 1):
        if re.search(r"\\[()[\]]", line):
            fail("non_dollar_math", "公式应采用美元符号定界格式。", number)
        if "$$" in line:
            if line.strip() != "$$":
                fail("display_delimiter", "独立公式的两个定界符须各自单独占一行。", number)
                continue
            if display_start is None:
                display_start, display_has_content = number, False
            else:
                if not display_has_content:
                    fail("empty_math", "独立公式没有内容。", display_start)
                display_start = None
            continue
        if display_start is not None:
            display_has_content |= bool(line.strip())
            continue
        positions = [m.start() for m in re.finditer(r"(?<!\\)\$", line)]
        if len(positions) % 2:
            fail("unclosed_inline_math", "行内公式定界符未配对。", number)
            continue
        for start, end in zip(positions[::2], positions[1::2]):
            content = line[start + 1:end]
            if not content or content != content.strip():
                fail("inline_math_spacing", "行内公式不能为空，定界符内侧不留首尾空格。", number)
            before = line[start - 1] if start else ""
            after = line[end + 1] if end + 1 < len(line) else ""
            if (before and before.isalnum()) or (after and after.isalnum()):
                fail("outside_math_spacing", "公式定界符与外侧文字之间需要空格。", number)
    if display_start is not None:
        fail("unclosed_display_math", "独立公式定界符未配对。", display_start)


def read_records(paths):
    records = []
    for path in paths or ["-"]:
        text = sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8")
        value = json.loads(text)
        items = value if isinstance(value, list) else [value]
        if not items or any(not isinstance(item, dict) for item in items):
            raise ValueError("输入须为非空 Beads 记录对象或对象数组。")
        records.extend(items)
    return records


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", help="Beads JSON 文件；省略时读 stdin。")
    parser.add_argument("--historical", action="store_true", help="历史投影可缺少辅助 metadata。")
    parser.add_argument("--strict", action="store_true", help="未核验项等 warning 也导致失败。")
    args = parser.parse_args(argv)
    try:
        report = check(read_records(args.files), args.historical, args.strict)
    except (OSError, ValueError) as exc:
        print(json.dumps({"scope": "structure_only", "ok": False,
                          "errors": [{"code": "input_error", "message": str(exc)}]},
                         ensure_ascii=False, indent=2))
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
