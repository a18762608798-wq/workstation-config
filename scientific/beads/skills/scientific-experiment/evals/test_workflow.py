"""Exercise registration, Formula wiring and evidence checks in a local Beads test project."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "experiment.py"
ENV = dict(os.environ, BD_DISABLE_METRICS="1", BD_NO_PUSH="1")


def test_workflow(root):
    def run(*args, expected=0):
        result = subprocess.run(args, cwd=root, env=ENV, text=True, capture_output=True)
        assert result.returncode == expected, (args, result.stdout, result.stderr)
        return result.stdout

    def bd(*args):
        return run("bd", "-C", str(root), *args)

    def tool(*args, expected=0):
        result = run(sys.executable, str(SCRIPT), "--project", str(root), *args, expected=expected)
        return json.loads(result) if result.strip() else None

    def status(issue):
        return json.loads(bd("--readonly", "show", issue, "--json"))[0]["status"]

    def ready():
        return {row["id"] for row in json.loads(bd("--readonly", "ready", "--limit", "0", "--json"))}

    def close(issue):
        assert issue in ready(), (issue, ready())
        bd("close", issue, "--reason", "隔离测试中推进合成工作项")

    def write(name, value):
        (root / name).write_text(json.dumps(value), encoding="utf-8")

    def report(issues, version, name, spec, inputs=None, passed=True):
        outputs = {}
        for code in issues:
            filename = f"{code}-{version}.json"
            write(filename, {"synthetic": True})
            outputs[code] = {"version": version, "files": [filename]}
        write(name, {"passed": passed, "spec": spec, "inputs": inputs or {}, "outputs": outputs})
        return name

    (root / "outline.md").write_text(
        "1. [D08] 两条线的对照\n"
        "   - [D08a] 第一条线\n   - [D08b] 第二条线\n"
        "2. [D10] 联合测量对照\n"
        "   - [D10a] 第一列\n   - [D10b] 第二列\n"
        "3. [D11] 独立需求，引用 [D08]\n"
        "4. [D99](https://example.com) 普通链接\n"
        "\x60\x60\x60md\n- [D98] 示例\n\x60\x60\x60\n", encoding="utf-8")
    assert [(item["product"], item["kind"]) for item in tool("outline", "outline.md")] == [
        ("D08", "group"), ("D08a", "product"), ("D08b", "product"), ("D10", "group"),
        ("D10a", "product"), ("D10b", "product"), ("D11", "product"),
    ]
    run("git", "init", "--initial-branch=main")
    run("git", "config", "user.name", "Scientific Experiment Tests")
    run("git", "config", "user.email", "experiment-test@localhost")
    run("bd", "init", "--non-interactive", "--skip-agents", "--skip-hooks", "--prefix", "vqc")
    bd("config", "set", "types.custom", "spec,artifact")
    bd("config", "set", "status.custom", "spec_draft:frozen,spec_confirmed:frozen")

    def spec(key, state="spec_confirmed"):
        issue = json.loads(bd("create", key, "--type", "spec", "--status", state,
                              "--description", "合成测试规范。", "--json"))["id"]
        commit = json.loads(bd("--readonly", "history", issue, "--json"))[0]["CommitHash"]
        return f"{issue}@{commit}"

    scope = ["D08a", "D08b", "D10a", "D10b"]
    tool("register", "--outline", "outline.md", "D08", expected=1)
    registered = tool("register", "--outline", "outline.md", *scope)
    assert registered == tool("register", "--outline", "outline.md", *scope)
    tool("register", "S06")
    tool("register", "S04")
    tool("register", "S03", "--view-of", "S06")
    assert json.loads(bd("--readonly", "config", "get", "types.custom", "--json"))["value"] == "spec,artifact,product"
    map_args = ["map", "--outline", "outline.md", "--json"]
    mapping = tool(*map_args)
    assert mapping["D11"]["bead"] is None and mapping["S03"]["view_of"] == "S06"
    assert "D08" not in mapping and "D10" not in mapping

    reference08, reference10 = spec("d08"), spec("d10")

    def workflow(key, reference, *codes, expected=0):
        return tool("pour", "--work", key, "--spec", reference,
                    "--simulation", "S06@vqe-1", "--qubits", "S04@cal-1", *codes, expected=expected)

    workflow("draft", spec("draft", "spec_draft"), *scope[:2], expected=1)
    d08 = workflow("d08-r1", reference08, *scope[:2])
    d10 = workflow("d10-r1", reference10, *scope[2:])
    repeated = workflow("d08-r1", reference08, *scope[:2])
    assert not repeated["new"] and repeated["molecule"] == d08["molecule"] and repeated["steps"] == d08["steps"]
    workflow("d08-r1", reference08, *scope[2:], expected=1)
    workflow("overlap", reference08, *scope[:2], expected=1)
    assert d08["shared_checks"] == d10["shared_checks"]
    assert d08["molecule"] != d10["molecule"]
    workflow_steps = set(d08["steps"].values()) | set(d10["steps"].values())
    assert not workflow_steps & ready()

    shared = d08["shared_checks"]
    tool("publish", shared["S06"],
         report(["S06"], "wrong-version", "bad.json", reference08), expected=1)
    assert status(shared["S06"]) == "open"
    tool("publish", shared["S06"], report(["S06"], "vqe-1", "vqe.json", reference08))
    assert ready() & workflow_steps == {d08["steps"]["simulate"], d10["steps"]["simulate"]}
    assert not tool(*map_args)["D08a"]["evidence"]
    tool("publish", shared["S04"], report(["S04"], "cal-1", "cal.json", reference10))
    assert ready() & workflow_steps == {d08["steps"]["simulate"], d10["steps"]["simulate"],
                                        d08["steps"]["acquire"], d10["steps"]["acquire"]}
    inputs = {"S06": "vqe-1", "S04": "cal-1"}
    for workflow_result, codes, version, reference in [
        (d08, scope[:2], "d08-1", reference08), (d10, scope[2:], "d10-1", reference10)
    ]:
        steps = workflow_result["steps"]
        close(steps["simulate"])
        assert steps["assemble"] not in ready()
        close(steps["acquire"])
        close(steps["assemble"])
        name = report(codes, version, f"{version}.json", reference, inputs, passed=False)
        tool("publish", steps["validate"], name, expected=1)
        name = report(codes, version, f"{version}.json", reference, inputs)
        tool("publish", steps["validate"], name)
        tool("publish", steps["validate"], name)
        assert status(workflow_result["molecule"]) == "closed"

    mapping = tool(*map_args)
    for code in scope:
        assert mapping[code]["evidence"][0]["status"] == "证据已登记"
        assert mapping[code]["work"][0]["inputs"] == inputs

    # Simulate an interruption after bd poured the Formula but before any external wiring.
    plan = {"work": "d08-r2", "spec": reference08, "simulation": "S06@vqe-2",
            "qubits": "S04@cal-1", "products": "D08a,D08b"}
    signature = hashlib.sha256(json.dumps(plan, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    variables = [part for name, value in [*plan.items(), ("signature", signature)]
                 for part in ("--var", f"{name}={value}")]
    interrupted = json.loads(bd("mol", "pour", "sci-qpu-comparison", *variables, "--json"))
    assert interrupted["id_mapping"]["sci-qpu-comparison.simulate"] not in ready()
    workflow("overlap-held", reference08, *scope[:2], expected=1)
    resumed = tool("pour", "--work", "d08-r2", "--spec", reference08, "--simulation", "S06@vqe-2",
                   "--qubits", "S04@cal-1", *scope[:2])
    assert not resumed["new"] and resumed["molecule"] == interrupted["new_epic_id"]
    assert resumed["shared_checks"]["S06"] != shared["S06"]
    assert resumed["shared_checks"]["S04"] == shared["S04"]
    assert resumed["steps"]["simulate"] not in ready()

    def create_task(title, fields):
        return json.loads(bd("create", title, "--description", "隔离测试。",
                             "--metadata", json.dumps(fields), "--json"))["id"]

    def publish_test_product(product, version, path, inputs=None, blocker=None):
        inputs = inputs or {}
        task = create_task(version, {"sci_work": version, "sci_spec": reference08,
                                     "sci_outputs": [product], "sci_inputs": inputs})
        if blocker:
            bd("dep", "add", task, blocker)
        name = f"{version}-report.json"
        write(name, {"spec": reference08, "passed": True, "inputs": inputs,
                     "outputs": {product: {"version": version, "files": [path]}},
                     "artifact_sha256": {path: hashlib.sha256((root / path).read_bytes()).hexdigest()}})
        tool("publish", task, name)
        return task

    def audit_result(*args, expected=0):
        return tool("audit", "--json", *args, expected=expected)

    # Overwriting the same path must not make the original publication unreadable
    # when an exact archived copy has been registered.
    tool("register", "D12")
    write("figure.json", {"variant": 1})
    old = publish_test_product("D12", "figure-1", "figure.json")
    (root / "old-figure.json").write_bytes((root / "figure.json").read_bytes())
    write("figure.json", {"variant": 2})
    overwritten = audit_result(expected=1)
    assert any(f["issue"] == old and f["kind"] == "evidence" and "哈希不符" in f["message"]
               for f in overwritten["findings"])
    bd("update", old, "--metadata", json.dumps(
        {"sci_archive_paths": {"figure.json": "old-figure.json"}}))
    assert audit_result()["ok"]
    assert tool(*map_args)["D12"]["evidence"][0]["archive_paths"] == {"figure.json": "old-figure.json"}
    new = publish_test_product("D12", "figure-2", "figure.json")

    # A correct publication is insufficient when the edge still selects the old version.
    tool("register", "D11")
    write("consumer.json", {"variant": 2})
    consumer = publish_test_product("D11", "consumer-2", "consumer.json", {"D12": "figure-2"}, old)
    paper = create_task("稿件", {"sci_paper_inputs": {"D12": "figure-2", "D11": "consumer-2"}})
    bd("dep", "add", paper, consumer)
    audit_args = ("--paper-task", paper)
    mismatched = audit_result(*audit_args, expected=1)
    assert {f["issue"] for f in mismatched["findings"] if f["kind"] == "input_dependency"} == {consumer, paper}
    for finding in mismatched["findings"]:
        assert finding["expected_issue"] == new and finding["linked"] == [{"issue": old, "version": "figure-1"}]
    bd("dep", "add", consumer, new)
    bd("dep", "remove", consumer, old)
    historical_paper = create_task("历史稿件", {"sci_paper_inputs": {"D12": "figure-1"},
                                             "sci_paper_sources": ["outline.md"]})
    bd("dep", "add", historical_paper, old)
    assert audit_result(*audit_args)["ok"]
    assert audit_result("--paper-task", historical_paper)["ok"]
    write("old-figure.json", {"variant": "damaged archive"})
    assert any(f["issue"] == old and not f["in_scope"] for f in audit_result(*audit_args)["findings"])
    assert not audit_result("--paper-task", historical_paper, expected=1)["ok"]

    write("d08-1.json", {"passed": False})
    assert tool(*map_args)["D08a"]["evidence"][0]["status"] == "证据待核对"
    assert not (root / "experiment-map.md").exists()
    print("通过：Formula 工作流、版本验收、同名覆盖与归档核验、依赖版本和稿件范围审计。")


if __name__ == "__main__":
    directory = Path(tempfile.mkdtemp(prefix="scientific-experiment-eval-")).resolve()
    print(f"隔离测试目录：{directory}", flush=True)
    test_workflow(directory)
