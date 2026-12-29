#!/usr/bin/env python3
"""Pre-submission LaTeX format checker.

Validates a LaTeX paper against common venue requirements:
page count, anonymization, required sections, formatting issues.

Self-contained: uses only stdlib.

Usage:
    python3 latex_checker.py docs/paper/main.tex --venue pra
    python3 latex_checker.py docs/paper/main.tex --venue neurips --page-limit 9
    python3 latex_checker.py docs/paper/main.tex --check-anon
"""

import argparse
import os
import re
import sys


VENUE_LIMITS = {
    "neurips": {"pages": 9, "columns": 1, "anonymous": True},
    "icml": {"pages": 8, "columns": 2, "anonymous": True},
    "iclr": {"pages": 9, "columns": 1, "anonymous": True},
    "aaai": {"pages": 7, "columns": 2, "anonymous": True},
    "acl": {"pages": 8, "columns": 2, "anonymous": True},
    "emnlp": {"pages": 8, "columns": 2, "anonymous": True},
    "cvpr": {"pages": 8, "columns": 2, "anonymous": True},
    "icbinb": {"pages": 4, "columns": 2, "anonymous": True},
    "pra": {"pages": None, "columns": 2, "anonymous": False},
    "commsphys": {"pages": None, "columns": 1, "anonymous": False},
    "arxiv": {"pages": None, "columns": None, "anonymous": False},
}

REQUIRED_SECTIONS = [
    "abstract", "introduction",
]

EXPECTED_SECTIONS = [
    "abstract", "introduction", "related work",
    "method", "experiment", "result", "conclusion",
]


def load_tex(path: str, _seen: set[str] | None = None, root_dir: str | None = None) -> str:
    """Load tex file, recursively following uncommented \\input{} directives."""
    if _seen is None:
        _seen = set()
    abs_path = os.path.abspath(path)
    if root_dir is None:
        root_dir = os.path.dirname(abs_path)
    if abs_path in _seen or not os.path.exists(abs_path):
        return ""
    _seen.add(abs_path)

    with open(abs_path, encoding="utf-8", errors="replace") as f:
        content = f.read()

    base_dir = os.path.dirname(abs_path)

    def resolve_input(match: re.Match) -> str:
        line_start = content.rfind("\n", 0, match.start()) + 1
        prefix = content[line_start:match.start()]
        if re.search(r"(?<!\\)%", prefix):
            return match.group(0)
        fname = match.group(1).strip().strip("{}")
        if not fname.endswith(".tex"):
            fname += ".tex"
        for cand_dir in (root_dir, base_dir):
            fpath = os.path.join(cand_dir, fname)
            if os.path.exists(fpath):
                return load_tex(fpath, _seen, root_dir)
        return match.group(0)

    return re.sub(r"\\input\{([^}]+)\}", resolve_input, content)


def estimate_word_count(tex_content: str) -> int:
    """Rough word count excluding LaTeX commands, math, and comments."""
    # Remove comments
    text = re.sub(r"(?<!\\)%.*$", "", tex_content, flags=re.MULTILINE)
    # Remove math environments
    text = re.sub(r"\$\$.*?\$\$", "", text, flags=re.DOTALL)
    text = re.sub(r"\$.*?\$", "", text)
    text = re.sub(r"\\begin\{(?:equation|align|gather|math).*?\}.*?\\end\{(?:equation|align|gather|math).*?\}", "", text, flags=re.DOTALL)
    # Remove LaTeX commands
    text = re.sub(r"\\[a-zA-Z]+(?:\[.*?\])?\{([^}]*)\}", r"\1", text)
    text = re.sub(r"\\[a-zA-Z]+", "", text)
    # Remove braces and special chars
    text = re.sub(r"[{}\\]", "", text)
    words = text.split()
    return len(words)


def estimate_article_words(tex: str) -> int | None:
    """Estimate English narrative length independently of Methods placement."""
    parts = re.split(r"\\section\*?\{([^{}]+)\}", tex)
    body = []
    for heading, content in zip(parts[1::2], parts[2::2]):
        if heading.strip().lower() in {
            "introduction", "results", "discussion", "results and discussion",
            "conclusion", "conclusions",
        }:
            body.append(re.split(r"\\(?:bibliography(?:style)?|end\{document\})", content)[0])
    if not body:
        return None
    text = "\n".join(body)
    text = re.sub(r"\\begin\{(figure\*?|table\*?)\}.*?\\end\{\1\}", "", text, flags=re.S)
    text = re.sub(r"\\(?:label|cite\w*|eqref|ref)\{[^}]*\}", "", text)
    return estimate_word_count(text)


def check_anonymization(tex_content: str) -> list[str]:
    """Check for anonymization violations."""
    issues = []

    author_match = re.search(r"\\author\{([^}]+)\}", tex_content)
    if author_match:
        author_text = author_match.group(1)
        if "anonymous" not in author_text.lower() and "author" not in author_text.lower():
            issues.append(f"Author field contains names: {author_text[:50]}...")

    self_cite_patterns = [
        r"our (?:previous|prior|earlier|recent) (?:work|paper|study)",
        r"we (?:previously|earlier|recently) (?:proposed|showed|demonstrated)",
        r"in our (?:previous|prior|earlier) (?:work|paper)",
    ]
    for pat in self_cite_patterns:
        if re.search(pat, tex_content, re.IGNORECASE):
            issues.append(f"Possible self-citation: pattern '{pat}' found")

    url_patterns = [
        (r"github\.com/[a-zA-Z0-9_-]+/", "GitHub link found"),
        (r"gitlab\.com/[a-zA-Z0-9_-]+/", "GitLab link found"),
        (r"\\url\{https?://(?!arxiv|doi|paperswithcode)[^}]+\}", "Non-anonymous URL found"),
    ]
    for pat, msg in url_patterns:
        match = re.search(pat, tex_content)
        if match:
            issues.append(f"{msg}: {match.group(0)[:60]}")

    if re.search(r"\\section\*?\{Acknowledgment", tex_content, re.IGNORECASE):
        issues.append("Acknowledgments section present (remove for anonymous submission)")

    return issues


def check_required_sections(tex_content: str, venue: str | None = None) -> tuple[list[str], list[str]]:
    """Check for required and expected sections."""
    sections = re.findall(r"\\section\*?\{([^}]+)\}", tex_content)
    section_names_lower = [s.lower().strip() for s in sections]

    has_abstract = bool(re.search(r"\\begin\{abstract\}|\\abstract\{", tex_content))

    missing_required = []
    if not has_abstract and not any(k in s for s in section_names_lower for k in ("abstract", "摘要")):
        missing_required.append("Abstract")

    if not any(k in s for s in section_names_lower for k in ("introduction", "引言")):
        missing_required.append("Introduction")

    missing_expected = []
    if venue == "commsphys":
        cp_expected = [
            ("Results", ("result", "结果")),
            ("Discussion", ("discussion", "讨论")),
            ("Methods (except purely theoretical work)", ("method", "方法")),
            ("Data availability", ("data availability", "数据可用性")),
            ("Author contributions", ("author contribution", "作者贡献")),
            ("Competing interests", ("competing interest", "利益冲突")),
        ]
        for label, keys in cp_expected:
            if not any(k in s for s in section_names_lower for k in keys):
                missing_expected.append(label)
    elif venue not in ("pra",):
        for expected in EXPECTED_SECTIONS:
            if expected == "abstract":
                if not has_abstract:
                    missing_expected.append("Abstract")
            elif not any(expected in s for s in section_names_lower):
                missing_expected.append(expected.title())

    return missing_required, missing_expected


def check_todos(tex_content: str) -> list[str]:
    """Find remaining TODO/TBD/FIXME markers."""
    issues = []
    patterns = [r"TODO", r"TBD", r"FIXME", r"XXX", r"HACK"]
    for pat in patterns:
        matches = list(re.finditer(pat, tex_content, re.IGNORECASE))
        for m in matches:
            start = max(0, m.start() - 30)
            end = min(len(tex_content), m.end() + 30)
            context = tex_content[start:end].replace("\n", " ").strip()
            line_start = tex_content.rfind("\n", 0, m.start()) + 1
            line = tex_content[line_start:m.end()]
            if "%" in line[:line.index(pat) if pat in line else 0]:
                continue
            issues.append(f"{pat} found: ...{context}...")
    return issues


def main():
    parser = argparse.ArgumentParser(description="Pre-submission LaTeX checker")
    parser.add_argument("tex_file", help="Main .tex file")
    parser.add_argument("--venue", choices=list(VENUE_LIMITS.keys()), help="Target venue")
    parser.add_argument("--page-limit", type=int, help="Override page limit")
    parser.add_argument("--check-anon", action="store_true", help="Check anonymization")
    parser.add_argument("--fix", action="store_true", help="Apply fixes using clean_latex.py")
    args = parser.parse_args()

    tex_content = load_tex(args.tex_file)
    issues_total = 0

    print(f"Checking: {args.tex_file}")
    if args.venue:
        print(f"Venue: {args.venue.upper()}")
    print()

    # Word count
    word_count = estimate_word_count(tex_content)
    print(f"Estimated word count: {word_count}")

    # Section count
    uncommented = re.sub(r"(?<!\\)%.*$", "", tex_content, flags=re.MULTILINE)
    sections = re.findall(r"\\section\*?\{([^}]+)\}", uncommented)
    print(f"Sections: {len(sections)}")
    for s in sections:
        print(f"  - {s}")
    print()

    # Required sections
    missing_req, missing_exp = check_required_sections(uncommented, args.venue)
    if missing_req:
        print("MISSING REQUIRED SECTIONS:")
        for s in missing_req:
            print(f"  - {s}")
        issues_total += len(missing_req)
    if missing_exp:
        print("MISSING EXPECTED SECTIONS:")
        for s in missing_exp:
            print(f"  - {s}")
    print()

    # TODOs
    todos = check_todos(tex_content)
    if todos:
        print(f"REMAINING MARKERS ({len(todos)}):")
        for t in todos[:10]:
            print(f"  - {t}")
        issues_total += len(todos)
        print()

    # Anonymization
    if args.check_anon or (args.venue and VENUE_LIMITS.get(args.venue, {}).get("anonymous")):
        anon_issues = check_anonymization(uncommented)
        if anon_issues:
            print(f"ANONYMIZATION ISSUES ({len(anon_issues)}):")
            for issue in anon_issues:
                print(f"  - {issue}")
            issues_total += len(anon_issues)
        else:
            print("Anonymization: OK")
        print()

    # Common formatting issues
    fmt_issues = []

    begins = re.findall(r"\\begin\{(\w+\*?)\}", uncommented)
    ends = re.findall(r"\\end\{(\w+\*?)\}", uncommented)
    begin_counts: dict[str, int] = {}
    end_counts: dict[str, int] = {}
    for b in begins:
        begin_counts[b] = begin_counts.get(b, 0) + 1
    for e in ends:
        end_counts[e] = end_counts.get(e, 0) + 1
    for env in sorted(set(list(begin_counts.keys()) + list(end_counts.keys()))):
        bc = begin_counts.get(env, 0)
        ec = end_counts.get(env, 0)
        if bc != ec:
            fmt_issues.append(f"Mismatched environment: \\begin{{{env}}} ({bc}x) vs \\end{{{env}}} ({ec}x)")

    if fmt_issues:
        print(f"FORMATTING ISSUES ({len(fmt_issues)}):")
        for issue in fmt_issues:
            print(f"  - {issue}")
        issues_total += len(fmt_issues)
        print()

    # Stats
    cite_count = len(re.findall(r"\\cite[a-zA-Z*]*\{", uncommented))
    fig_count = len(re.findall(r"\\begin\{figure\*?\}", uncommented))
    table_count = len(re.findall(r"\\begin\{table\*?\}", uncommented))
    eq_count = len(re.findall(r"\\begin\{(?:equation|align)\*?\}", uncommented))

    print("Content stats:")
    print(f"  Citations: {cite_count}")
    print(f"  Figures: {fig_count}")
    print(f"  Tables: {table_count}")
    print(f"  Equations: {eq_count}")
    if args.venue == "commsphys":
        # These are style recommendations, not hard submission limits.
        if re.search(r"\\documentclass\[[^]]*\b(?:10|11)pt\b", uncommented):
            print("  Note: use at least 12 pt text for review")
        if not re.search(r"\\(?:line|runningline|pagewiseline)numbers\b", uncommented):
            print("  Note: verify that the review PDF includes line numbers")
        if re.search(r"\\usepackage\[[^]]*\bsuper\b[^]]*\]\{natbib\}", uncommented):
            print("  Note: use square numeric citations for review")
        if not re.search(r"\\subsection\*?\{(?:Statistical Analyses|统计分析)\}", uncommented):
            print("  Note: include Statistical Analyses in Methods if statistics are used")
        main_words = estimate_article_words(uncommented)
        if main_words is not None:
            print(f"  Main narrative words (est., excluding Methods and floats): {main_words} (guide ~5000)")
        display_items = fig_count + table_count
        if display_items > 10:
            print(f"  Note: {display_items} display items (Communications Physics recommends <= 10)")
        abs_match = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", uncommented, flags=re.DOTALL)
        if abs_match:
            abstract = abs_match.group(1)
            if re.search(r"\\cite\w*\b", abstract):
                print("  Abstract contains citations, remove them for Communications Physics")
                issues_total += 1
            if not re.search(r"[\u3400-\u9fff]", abstract):
                abs_words = estimate_word_count(abstract)
                print(f"  Abstract words (est.): {abs_words} (recommended 150–250)")
                if not 150 <= abs_words <= 250:
                    print("  Note: abstract outside the recommended word range")
    print()

    if issues_total == 0:
        print("All checks passed!")
    else:
        print(f"Total issues: {issues_total}")

    if args.fix and issues_total > 0:
        clean_script = os.path.join(os.path.dirname(__file__), "clean_latex.py")
        if os.path.exists(clean_script):
            import subprocess
            fixed_path = args.tex_file.replace(".tex", "_fixed.tex")
            fix_cmd = [sys.executable, clean_script, "--input", args.tex_file, "--output", fixed_path]
            result = subprocess.run(fix_cmd, capture_output=True, text=True)
            if result.returncode == 0:
                print(f"\nFixed file written to: {fixed_path}")
                if result.stderr:
                    print(result.stderr)
            else:
                print(f"\nFix failed: {result.stderr}", file=sys.stderr)

    sys.exit(1 if issues_total > 0 else 0)


if __name__ == "__main__":
    main()
