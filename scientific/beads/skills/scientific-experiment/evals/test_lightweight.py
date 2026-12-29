"""Exercise lightweight paths against real bd in an isolated synthetic project."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

SKILLS = Path(__file__).resolve().parents[2]
SCRIPT = SKILLS / "scientific-experiment/scripts/experiment.py"
CHECK = SKILLS / "scientific-spec/scripts/check_spec.py"


def check(root):
    def run(*args, expected=0, stdin=None):
        result = subprocess.run(args, cwd=root, text=True, capture_output=True, input=stdin,
                                env=dict(os.environ, BD_DISABLE_METRICS="1", BD_NO_PUSH="1"))
        assert result.returncode == expected, (args, result.stdout, result.stderr)
        return result.stdout

    def bd(*args):
        return run("bd", "-C", str(root), *args)

    def tool(*args, expected=0):
        out = run(sys.executable, str(SCRIPT), "--project", str(root), *args, expected=expected)
        return json.loads(out) if out else None

    def rows():
        return json.loads(bd("--readonly", "list", "--all", "--limit", "0", "--json"))

    run("git", "init", "--initial-branch=main")
    run("git", "config", "user.name", "Scientific Tests")
    run("git", "config", "user.email", "test@localhost")
    run("bd", "init", "--non-interactive", "--skip-agents", "--skip-hooks", "--prefix", "lite")
    bd("config", "set", "types.custom", "spec,artifact")
    bd("config", "set", "status.custom", "spec_confirmed:frozen")
    bd("config", "set", "lint.sections.spec", "Objective,Validation")

    trial = ("explore", "--work", "pulse", "--question", "比较线路", "--variant", "A", "--variant", "B")
    first = tool(*trial)
    assert not tool(*trial)["new"] and len(rows()) == 1
    assert tool("map", "--json") == {} and tool("audit", "--json")["ok"]
    tool("explore", "--work", "../escape", "--question", "test", "--variant", "A", expected=1)
    body = "# Objective\n检查常数。\n# Definition\n- DEF-001: 常数 1。\n# Validation\n- VAL-001 verifies DEF-001: 检查相等。"
    item = json.loads(bd("create", "合成规范", "--type", "spec", "--status", "spec_confirmed",
                         "--description", body, "--metadata", '{"scientific_spec_schema":2}',
                         "--validate", "--json"))
    spec = item["id"]
    assert json.loads(run(sys.executable, str(CHECK), stdin=json.dumps(item)))["ok"]
    commit = json.loads(bd("--readonly", "history", spec, "--json"))[0]["CommitHash"]
    old = bd("--readonly", "show", spec, "--as-of", commit, "--json")
    assert json.loads(run(sys.executable, str(CHECK), "--historical", stdin=old))["ok"]
    reference = f"{spec}@{commit}"
    finish = ("conclude", first["issue"], "promote", "--reason", "A")
    tool(*finish, expected=1)
    tool(*finish, "--target", spec)
    tool(*finish, "--target", spec)
    record = tool("map", "--include-explore", "--json")["explore"][0]
    assert record["status"] == "closed" and record["outcome"]["target"] == spec
    for outcome in ("drop", "hold"):
        trial_id = tool("explore", "--work", outcome, "--question", "比较", "--variant", "C")["issue"]
        tool("conclude", trial_id, outcome, "--reason", "选项待复核")
    # 轻量归档预检与 pruned 补标
    drop_dir = root / "explore" / "drop"
    (drop_dir / "note.txt").write_text("temp", encoding="utf-8")
    (root / "docs_note.md").write_text("see explore/drop/note.txt\n", encoding="utf-8")
    check = tool("explore-prune-check", "lite-explore-drop")
    assert check["exists"] and "explore/drop/note.txt" in check["untracked_or_ignored"]
    assert "docs_note.md:1" in check["doc_refs"]
    tool("conclude", "lite-explore-drop", "drop", "--reason", "选项待复核", "--dir-state", "pruned", expected=1)
    trash = root / ".trash"
    trash.mkdir()
    drop_dir.rename(trash / "drop")
    hold_dir = root / "explore" / "hold"
    hold_dir.rename(trash / "hold")
    tool("conclude", "lite-explore-hold", "hold", "--reason", "选项待复核", "--dir-state", "pruned", expected=1)
    updated = tool("conclude", "lite-explore-drop", "drop", "--reason", "选项待复核",
                   "--dir-state", "pruned", "--git-ref", "deadbeef", "--data-note", "可重算")
    assert updated["dir_state"] == "pruned" and updated["git_ref"] == "deadbeef"
    assert updated["data_note"] == "可重算"
    tool("conclude", "lite-explore-drop", "drop", "--reason", "改写结论", expected=1)
    (trash / "hold").rename(hold_dir)
    (root / "docs_note.md").unlink()
    drop_row = [r for r in tool("map", "--include-explore", "--json")["explore"] if r["id"] == "lite-explore-drop"][0]
    assert drop_row["outcome"]["dir_state"] == "pruned"
    assert drop_row["outcome"]["git_ref"] == "deadbeef"
    (root / "outline.md").write_text("- [D22a] A\n- [D22b] B\n", encoding="utf-8")
    tool("register", "pulse-data")
    tool("register", "pulse-chart", "--alias", "D22a")
    tool("register", "pulse-chart", "--alias", "D22b")
    tool("register", "pulse-data", "--alias", "D22a", expected=1)
    tool("register", "D22a", expected=1)
    tool("register", "d22a", expected=1)
    mapped = tool("map", "--outline", "outline.md", "--json")
    assert set(mapped) == {"pulse-data", "pulse-chart"}
    assert set(mapped["pulse-chart"]["outline_sources"]) == {"D22a", "D22b"}
    assert json.loads(bd("--readonly", "config", "get", "types.custom", "--json"))["value"] == "spec,artifact,explore,product"
    args = ("task", "--work", "compute", "--spec", reference)
    producer = tool(*args, "pulse-data")["issue"]
    assert not tool(*args, "pulse-data")["new"]
    tool(*args, "pulse-chart", expected=1)

    def publish(issue, code, filename, inputs, expected=0, digest=True, report=None):
        path = root / filename
        path.write_bytes(b"synthetic")
        data = {"passed": True, "spec": reference, "inputs": inputs,
                "outputs": {code: {"version": "v1", "files": [filename]}}}
        if digest:
            data["artifact_sha256"] = {filename: hashlib.sha256(path.read_bytes()).hexdigest()}
        report = report or f"{code}.json"
        (root / report).write_text(json.dumps(data), encoding="utf-8")
        tool("publish", issue, report, expected=expected)

    publish(producer, "pulse-data", "explore/pulse/test.csv", {}, expected=1)
    (root / "alias.csv").symlink_to("explore/pulse/test.csv")
    publish(producer, "pulse-data", "alias.csv", {}, expected=1)
    publish(producer, "pulse-data", "test.csv", {}, expected=1, report="explore/pulse/report.json")
    publish(producer, "pulse-data", "test.csv", {})
    before = len(rows())
    draft = ("figure-draft", "--work", "layout")
    directory = tool(*draft, "--input", "pulse-data@v1")["directory"]
    tool(*draft, "--input", "pulse-data@v1")
    tool(*draft, expected=1)
    assert len(rows()) == before
    figure = tool("task", "--work", "chart", "--spec", reference, "--from-draft", "layout", "pulse-chart")
    pins = {"pulse-data": "v1"}
    assert figure["sci_inputs"] == pins
    publish(figure["issue"], "pulse-chart", f"{directory}/figure.pdf", pins, expected=1)
    publish(figure["issue"], "pulse-chart", "chart.pdf", pins, expected=1, digest=False)
    publish(figure["issue"], "pulse-chart", "chart.pdf", pins)
    assert tool("audit", "--json")["ok"]
    paper = json.loads(bd("create", "稿件", "--type", "task", "--metadata", json.dumps({
        "sci_paper_inputs": {"pulse-chart": "v1"},
        "sci_paper_sources": [f"{directory}/figure.pdf"]}), "--json"))
    bd("dep", "add", paper["id"], figure["issue"])
    findings = tool("audit", "--paper-task", paper["id"], "--json", expected=1)["findings"]
    assert [item["kind"] for item in findings] == ["paper_source"]
    tool("register", "result")
    task = tool("task", "--work", "result-v1", "--spec", reference, "--input", "pulse-data@v1",
                "--input", "pulse-chart@v1", "result")
    assert task["sci_inputs"] == {"pulse-data": "v1", "pulse-chart": "v1"}
    publish(task["issue"], "result", "summary.csv", task["sci_inputs"])
    assert tool("audit", "--json")["ok"]
    (root / "test.csv").write_bytes(b"changed")
    tool(*draft, "--input", "pulse-data@v1", expected=1)
    assert not tool("audit", "--json", expected=1)["ok"]
    print("通过轻量规范、探索、别名、单任务、图件迭代、正式发布与审计。")


if __name__ == "__main__":
    root = Path(tempfile.mkdtemp(prefix="scientific-lightweight-")).resolve()
    print(root, flush=True)
    check(root)
