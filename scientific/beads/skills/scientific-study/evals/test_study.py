"""Validate both study branches and real Beads dependency resolution with synthetic evidence."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


SKILLS = Path(__file__).resolve().parents[2]
FORMULA = "sci-research-study"
FORMULA_PATH = SKILLS / "scientific-study" / "assets" / f"{FORMULA}.formula.toml"
EXPERIMENT = SKILLS / "scientific-experiment" / "scripts" / "experiment.py"


def check(root):
    env = dict(os.environ, BD_DISABLE_METRICS="1", BD_NO_PUSH="1")

    def run(*args, expected=0):
        result = subprocess.run(args, cwd=root, env=env, capture_output=True, text=True)
        assert result.returncode == expected, (args, result.stdout, result.stderr)
        return result.stdout

    def bd(*args, **kwargs):
        return run("bd", *args, **kwargs)

    def issue(item_id):
        return json.loads(bd("--readonly", "show", item_id, "--json"))[0]

    def experiment(*args):
        return json.loads(run(sys.executable, str(EXPERIMENT), "--project", str(root), *args))

    def ready():
        return {item["id"] for item in json.loads(bd("--readonly", "ready", "--limit", "0", "--json"))}

    def close(item_id):
        assert item_id in ready()
        bd("close", item_id, "--reason", "隔离测试中推进工作项")

    def start(name, paper=None):
        options = [] if paper is None else ["--var", f"paper={paper}"]
        result = json.loads(bd("mol", "pour", FORMULA, "--var", f"study={name}", *options, "--json"))
        root_id = result["new_epic_id"]
        steps = {key.removeprefix(f"{FORMULA}."): value
                 for key, value in result["id_mapping"].items() if key.startswith(f"{FORMULA}.")}
        return root_id, steps

    run("git", "init", "--initial-branch=main")
    run("git", "config", "user.name", "Scientific Study Tests")
    run("git", "config", "user.email", "study-test@localhost")
    bd("init", "--non-interactive", "--skip-agents", "--skip-hooks", "--prefix", "study")
    bd("config", "set", "types.custom", "spec")
    bd("config", "set", "status.custom", "spec_confirmed:frozen")
    installed = root / ".beads" / "formulas"
    installed.mkdir(exist_ok=True)
    shutil.copyfile(FORMULA_PATH, installed / FORMULA_PATH.name)
    outline = root / "paper-outline.md"
    outline.write_text("# 合成论文大纲\n\n- [D11] 论文图\n- [D12] 待登记的论文表\n", encoding="utf-8")

    spec_body = "只用合成产物测试工作依赖。"
    spec_id = json.loads(bd("create", "合成规范", "--type", "spec", "--status", "spec_confirmed",
                            "--description", spec_body, "--json"))["id"]
    commit = json.loads(bd("--readonly", "history", spec_id, "--json"))[0]["CommitHash"]
    spec = f"{spec_id}@{commit}"

    def producer(code):
        experiment("register", code)
        return json.loads(bd("create", f"验收 {code}", "--type", "task",
                             "--metadata", json.dumps({"sci_work": f"validate-{code}",
                                                        "sci_outputs": [code], "sci_spec": spec,
                                                        "sci_inputs": {}}), "--json"))["id"]

    def publish(code, version, item_id):
        artifact = f"{code}.json"
        (root / artifact).write_text('{"synthetic": true}\n', encoding="utf-8")
        report = f"{code}-validation.json"
        (root / report).write_text(json.dumps({"passed": True, "spec": spec, "inputs": {},
                                              "outputs": {code: {"version": version, "files": [artifact]}}}),
                                   encoding="utf-8")
        experiment("publish", item_id, report)

    paper_data, internal_data = producer("D11"), producer("S01")
    only_root, only = start("仅实验")
    paper_root, paper = start("实验和稿件", "true")
    explicit_root, explicit = start("显式仅实验", "false")
    bd("mol", "pour", FORMULA, "--var", "study=非法模式", "--var", "paper=maybe",
       "--json", expected=1)
    assert set(only) == set(explicit) == {"plan", "experiment-evidence"}
    assert set(paper) == {"plan", "experiment-evidence", "paper-prepare", "paper-results", "paper-review"}

    for steps in (only, explicit, paper):
        bd("dep", "add", steps["experiment-evidence"], internal_data)
    bd("dep", "add", paper["experiment-evidence"], paper_data)
    bd("dep", "add", paper["paper-results"], paper_data)
    paper_inputs = {"D11": "v1"}
    bd("update", paper["paper-results"], "--metadata", json.dumps({"sci_paper_inputs": paper_inputs}))
    for steps in (only, explicit, paper):
        close(steps["plan"])

    assert paper["paper-prepare"] in ready()
    close(paper["paper-prepare"])
    assert paper["paper-results"] not in ready()
    publish("D11", "v1", paper_data)
    assert json.loads(bd("--readonly", "show", paper_data, "--json"))[0]["status"] == "closed"
    pinned_inputs = issue(paper["paper-results"])["metadata"]["sci_paper_inputs"]
    assert pinned_inputs == paper_inputs
    mapping = experiment("map", "--outline", outline.name, "--json")
    assert mapping["D12"]["bead"] is None and not mapping["D12"]["evidence"]
    evidence, = [entry for entry in mapping["D11"]["evidence"] if entry["version"] == pinned_inputs["D11"]]
    assert evidence["issue"] == paper_data and evidence["status"] == "证据已登记"
    report = json.loads((root / evidence["report"]).read_text(encoding="utf-8"))
    assert report["outputs"]["D11"] == {"version": "v1", "files": ["D11.json"]}
    assert (root / "D11.json").is_file()

    bd("update", spec_id, "--description", "后来更新的规范正文。")
    assert issue(spec_id)["description"] != spec_body
    published_spec_id, published_commit = evidence["spec"].split("@", 1)
    historical, = json.loads(bd("-C", str(root), "--readonly", "show", published_spec_id,
                                "--as-of", published_commit, "--json"))
    assert historical["description"] == spec_body and historical["status"] == "spec_confirmed"

    assert paper["paper-results"] in ready() and paper["experiment-evidence"] not in ready()
    assert paper["paper-review"] not in ready()
    close(paper["paper-results"])
    close(paper["paper-review"])
    assert issue(paper_root)["status"] == "open"

    publish("S01", "v1", internal_data)
    for steps, root_id in ((only, only_root), (explicit, explicit_root), (paper, paper_root)):
        close(steps["experiment-evidence"])
        assert issue(root_id)["status"] == "closed"
    print("通过：仅实验分支、可选论文分支、产品验收联动、稿件证据和历史规范读取。")


if __name__ == "__main__":
    project = Path(tempfile.mkdtemp(prefix="scientific-study-eval-")).resolve()
    print(f"隔离项目：{project}", flush=True)
    check(project)
