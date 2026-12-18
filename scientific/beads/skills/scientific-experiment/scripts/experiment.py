#!/usr/bin/env python3
"""Manage a project's experiment graph through the Beads CLI."""

import argparse
from collections import defaultdict
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys


FORMULA = "sci-qpu-comparison"
ASSET = Path(__file__).resolve().parents[1] / "assets" / f"{FORMULA}.formula.toml"
ROLES = ("wire", "simulate", "acquire", "assemble", "validate")
PRODUCT = re.compile(r"[DS]\d{2,}[a-z]?")
ISSUE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*")
VERSION = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*")
COMMIT = re.compile(r"[a-v0-9]{32}")
OUTLINE_ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+\[(" + PRODUCT.pattern + r")\](?!\()")


class ExperimentError(Exception):
    pass


def require(condition, message):
    if not condition:
        raise ExperimentError(message)


def metadata(record):
    return record.get("metadata") or {}


def dump(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


class Project:
    def __init__(self, root):
        self.root = root
        self.directory = root / ".beads"
        require(self.directory.is_dir(), "目标项目没有本地 .beads，请先核对项目路径与初始化方式。")
        context = self.bd("context", read=True, as_json=True)
        require(Path(context.get("beads_dir", "")).resolve() == self.directory.resolve(),
                "bd 解析到其他数据库，请检查仓库、worktree 或环境变量。")

    def bd(self, *args, read=False, as_json=False, input_text=None):
        command = ["bd", "-C", str(self.root)]
        if read:
            command.append("--readonly")
        command.extend(args)
        if as_json:
            command.append("--json")
        result = subprocess.run(command, input=input_text, capture_output=True, text=True,
                                env=dict(os.environ, BD_DISABLE_METRICS="1", BD_NO_PUSH="1"))
        require(result.returncode == 0, result.stderr.strip() or result.stdout.strip()
                or f"bd {' '.join(args[:2])} 执行失败。")
        return json.loads(result.stdout) if as_json else result.stdout

    def rows(self, *filters):
        return self.bd("list", "--all", "--limit", "0", *filters, read=True, as_json=True)

    def show(self, issue_id, *flags):
        require(ISSUE_ID.fullmatch(issue_id), f"无效的 Beads ID：{issue_id}")
        rows = self.bd("show", f"--id={issue_id}", *flags, read=True, as_json=True)
        require(len(rows) == 1 and rows[0]["id"] == issue_id,
                f"请使用完整且唯一的 Beads ID：{issue_id}")
        return rows[0]

    @contextmanager
    def write(self):
        with (self.directory / "scientific-experiment.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            yield

    def file(self, value):
        require(isinstance(value, str) and value.strip() and not Path(value).is_absolute(),
                f"需要项目相对文件路径：{value!r}")
        path = (self.root / value).resolve()
        require(path.is_relative_to(self.root) and path.is_file(),
                f"找不到项目内文件：{value}")
        return path


def inventory(root, filename):
    path = (root / filename).resolve()
    require(path.is_relative_to(root), f"大纲必须在项目内：{filename}")
    entries = {}
    fenced = None
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        fence = re.match(r"^\s*(\x60{3,}|~{3,})(.*)$", line)
        if fence:
            token = fence[1]
            if fenced is None:
                fenced = token
            elif token[0] == fenced[0] and len(token) >= len(fenced) and not fence[2].strip():
                fenced = None
            continue
        match = OUTLINE_ITEM.match(line) if fenced is None else None
        if match:
            code = match[1]
            require(code not in entries, f"大纲重复定义 {code}：第 {entries.get(code)}、{line_number} 行。")
            entries[code] = line_number
    parents = {code[:-1] for code in entries if code[-1].islower()}
    return [{"product": code, "kind": "group" if code in parents else "product",
             "source": f"{path.relative_to(root)}#L{line_number}"}
            for code, line_number in entries.items()]


def products(rows):
    result = {}
    for row in rows:
        code = metadata(row).get("sci_product")
        if row.get("issue_type") != "product" or code is None:
            continue
        require(isinstance(code, str) and PRODUCT.fullmatch(code), f"无效数据产品编号：{row['id']}")
        require(code not in result, f"产品 {code} 出现多条 Bead，请先核对归属。")
        result[code] = row
    return result


def prefix(project):
    return project.bd("config", "get", "issue_prefix", read=True, as_json=True)["value"]


def register(project, args):
    items = {}
    if args.outline:
        require(not args.title and not args.source and not args.view_of,
                "从大纲登记请使用大纲位置。单独登记派生产品可指定来源和 view-of。")
        items = {row["product"]: row for row in inventory(project.root, args.outline)}
    else:
        require(len(args.products) == 1, "手动登记每次接受一个编号。")
    codes = list(dict.fromkeys(args.products))
    existing = products(project.rows())
    for code in codes:
        require(PRODUCT.fullmatch(code), f"无效产品编号：{code}")
        if args.outline:
            require(code in items and items[code]["kind"] == "product", f"{code} 不是大纲中的独立产品条目。")
    if args.view_of:
        require(args.view_of in existing and args.view_of != codes[0], "view-of 应指向已登记的其他产品。")
        ancestor = args.view_of
        seen = set(codes)
        while ancestor:
            require(ancestor in existing and ancestor not in seen, "已有派生关系缺失或存在循环。")
            seen.add(ancestor)
            ancestor = metadata(existing[ancestor]).get("sci_view_of")

    current = project.bd("config", "get", "types.custom", read=True, as_json=True)["value"]
    types = [name.strip() for name in (current or "").split(",") if name.strip()]
    if "product" not in types:
        project.bd("config", "set", "types.custom", ",".join([*types, "product"]))
    result = {}
    for code in codes:
        if code in existing:
            row = existing[code]
            require(not args.view_of or metadata(row).get("sci_view_of") == args.view_of,
                    f"{code} 已登记且来源视图不同，请先核对原定义。")
            result[code] = row["id"]
            continue
        fields = {"sci_product": code}
        if source := args.source or items.get(code, {}).get("source"):
            fields["sci_source"] = source
        if args.view_of:
            fields["sci_view_of"] = args.view_of
        record = project.bd("create", args.title or f"{code} 实验数据产品",
                            "--id", f"{prefix(project)}-product-{code.lower()}",
                            "--type", "product", "--status", "pinned",
                            "--description", f"实验数据产品 {code}。其科学定义见关联规范。",
                            "--metadata", dump(fields), as_json=True)
        result[code] = record["id"]
    return result


def baseline(project, ref):
    require(isinstance(ref, str) and "@" in ref, "请提供已确认的规范版本，格式为 SPEC_ID@DOLT_COMMIT。")
    issue_id, commit = ref.split("@", 1)
    require(COMMIT.fullmatch(commit), "规范版本须为完整 Dolt commit，见 bd history。")
    row = project.show(issue_id, "--as-of", commit)
    require(row.get("issue_type") == "spec" and row.get("status") == "spec_confirmed",
            f"此版本没有已确认的规范：{ref}")
    return issue_id


def edges(project, expected, repair):
    """Apply only missing edges on a held graph and verify them before release."""
    missing, current = [], {}
    for dependent, target, kind in expected:
        if dependent not in current:
            row = project.show(dependent, "--brief-deps")
            current[dependent] = {(dep["id"], dep["dependency_type"])
                                  for dep in row.get("dependencies", [])}
        if (target, kind) not in current[dependent]:
            missing.append({"from": dependent, "to": target, "type": kind})
    if missing and repair:
        project.bd("dep", "add", "--file", "-",
                   input_text="".join(dump(edge) + "\n" for edge in missing))
        edges(project, expected, repair=False)
    elif missing:
        raise ExperimentError(f"依赖缺失，请先核对工作图：{dump(missing)}")


def file_sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def publication_files(project, record, unchecked_files=None):
    """Verify the receipt and original or archived files against the report."""
    fields = metadata(record)
    receipt = fields["sci_publication"]
    report = project.file(receipt["report"])
    raw = report.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == receipt["report_sha256"],
            f"{record['id']} 的验证报告已改变。")
    evidence = json.loads(raw)
    require(evidence.get("passed") is True and all(
        evidence.get(key) == receipt[key] for key in ("spec", "inputs", "outputs")),
        f"{record['id']} 的报告与发布记录不一致。")
    checksums = {}
    for key in ("artifact_sha256", "original_evidence_sha256", "evidence_logs", "source_reports"):
        for path, expected in evidence.get(key, {}).items():
            require(checksums.get(path, expected) == expected,
                    f"{record['id']} 的文件哈希记录冲突：{path}")
            checksums[path] = expected
    archive = fields.get("sci_archive_paths", {})
    paths = {path for item in receipt["outputs"].values() for path in item["files"]}
    for path in sorted(paths | checksums.keys()):
        expected = checksums.get(path)
        saved = archive.get(path, path)
        require(saved == path or expected is not None,
                f"{record['id']} 的归档路径缺少原报告哈希：{path}")
        stored = project.file(saved)
        if expected is not None:
            require(file_sha256(stored) == expected,
                    f"{record['id']} 的文件哈希不符：{saved}")
        elif unchecked_files is not None:
            unchecked_files.add(path)
    return receipt


def published_input(project, rows, product, version):
    candidates = []
    for row in rows:
        receipt = metadata(row).get("sci_publication", {})
        if row["status"] == "closed" and receipt.get("outputs", {}).get(product, {}).get("version") == version:
            candidates.append(row)
    require(len(candidates) <= 1, f"{product}@{version} 有多个发布来源。")
    if not candidates:
        return None
    publication_files(project, candidates[0])
    return candidates[0]["id"]


def input_task(project, known, product, version):
    require(product in known and VERSION.fullmatch(version), f"需要已登记的产品和固定版本：{product}@{version}")
    rows = project.rows()
    matches = [row for row in rows
               if metadata(row).get("sci_accepts") == {"product": product, "version": version}]
    require(len(matches) <= 1, f"{product}@{version} 有多个验收任务，请先处理重复记录。")
    if matches:
        task = matches[0]
        require(task.get("issue_type") == "task", f"{task['id']} 不是验收任务。")
        if task["status"] == "closed":
            require("sci_publication" in metadata(task), f"验收任务 {task['id']} 已关闭，但缺少发布证据。")
            receipt = publication_files(project, task)
            require(receipt["outputs"].get(product, {}).get("version") == version,
                    f"验收任务 {task['id']} 的版本证据不匹配。")
    else:
        existing = published_input(project, rows, product, version)
        if existing:
            return existing
        task = project.bd("create", f"验收 {product}@{version}", "--type", "task",
                          "--description", "核对指定版本的实际数据及验证报告，然后用 publish 登记证据。",
                          "--deps", f"validates:{known[product]['id']}",
                          "--metadata", dump({"sci_accepts": {"product": product, "version": version},
                                              "sci_outputs": [product]}), as_json=True)
    return task["id"]


def install_formula(project):
    directory = project.directory / "formulas"
    directory.mkdir(exist_ok=True)
    destination = directory / ASSET.name
    payload = ASSET.read_bytes()
    if destination.exists():
        require(destination.read_bytes() == payload, f"项目中的 Formula 与 skill 版本不同：{destination}")
    else:
        with destination.open("xb") as stream:
            stream.write(payload)


def resume(project, work, signature):
    matches = []
    for row in project.rows("--label", "sci-qpu-wire"):
        first, *_ = row.get("description", "").split("\n")
        if first.startswith(f"sci-work {work} "):
            matches.append((row, first))
    require(len(matches) <= 1, f"{work} 对应多个 Molecule，请先处理重复记录。")
    if not matches:
        return None
    row, first = matches[0]
    require(first == f"sci-work {work} {signature}", f"{work} 已绑定另一份计划，请为新一轮选择新键。")
    root = project.show(row["id"])["parent"]
    steps = {}
    for child in project.bd("children", root, read=True, as_json=True):
        for name in ROLES:
            if f"sci-qpu-{name}" in (child.get("labels") or []):
                require(name not in steps, f"{root} 包含重复步骤 {name}。")
                steps[name] = child["id"]
    require(set(ROLES) == steps.keys(), f"{root} 的步骤不完整：{', '.join(steps)}")
    return root, steps


def data_ref(value):
    product, sep, version = value.partition("@")
    require(sep and PRODUCT.fullmatch(product) and VERSION.fullmatch(version),
            f"数据输入应使用 PRODUCT@VERSION：{value}")
    return product, version


def update_metadata(project, issue_id, fields):
    return project.bd("update", issue_id, "--metadata", dump(fields), as_json=True)


def active_outputs(rows, spec):
    outputs = set()
    for row in rows:
        if row["status"] == "closed":
            continue
        fields = metadata(row)
        if fields.get("sci_spec") == spec:
            outputs.update(fields.get("sci_outputs", []))
        if "sci-qpu-wire" in (row.get("labels") or []):
            lines = row.get("description", "").splitlines()
            if len(lines) >= 3 and lines[1] == f"sci-spec {spec}" and lines[2].startswith("sci-outputs "):
                outputs.update(lines[2].removeprefix("sci-outputs ").split(","))
    return outputs


def pour(project, args):
    require(re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", args.work), "工作键须使用小写字母、数字或短横线。")
    product_ids = sorted(set(args.products))
    simulation, sim_version = data_ref(args.simulation)
    qubits, qubit_version = data_ref(args.qubits)
    require(simulation != qubits and not set(product_ids) & {simulation, qubits}, "输入与输出需要独立的数据产品。")
    rows = project.rows()
    known = products(rows)
    require(all(code in known for code in [*product_ids, simulation, qubits]), "请先登记全部输入和输出数据产品。")
    spec_id = baseline(project, args.spec)
    plan = {"work": args.work, "spec": args.spec, "simulation": args.simulation,
            "qubits": args.qubits, "products": ",".join(product_ids)}
    signature = hashlib.sha256(dump(plan).encode()).hexdigest()
    prior = resume(project, args.work, signature)
    if not prior:
        require(not active_outputs(rows, args.spec) & set(product_ids),
                "同一规范版本已有覆盖所选产品的活跃工作。")
    sim_check = input_task(project, known, simulation, sim_version)
    qubit_check = input_task(project, known, qubits, qubit_version)
    if prior:
        root, steps = prior
    else:
        install_formula(project)
        result = project.bd("mol", "pour", FORMULA,
                            *(value for key, item in [*plan.items(), ("signature", signature)]
                              for value in ("--var", f"{key}={item}")), as_json=True)
        root = result["new_epic_id"]
        steps = {name: result["id_mapping"][f"{FORMULA}.{name}"] for name in ROLES}

    wire = project.show(steps["wire"])
    expected = [
        (steps["simulate"], steps["wire"], "blocks"),
        (steps["acquire"], steps["wire"], "blocks"),
        (steps["assemble"], steps["simulate"], "blocks"),
        (steps["assemble"], steps["acquire"], "blocks"),
        (steps["validate"], steps["assemble"], "blocks"),
        (steps["simulate"], sim_check, "blocks"),
        (steps["acquire"], sim_check, "blocks"),
        (steps["acquire"], qubit_check, "blocks"),
        (steps["validate"], spec_id, "validates"),
        *((steps["validate"], known[code]["id"], "related") for code in product_ids),
    ]
    held = wire["status"] != "closed"
    edges(project, expected, repair=held)
    fields = {"sci_work": args.work, "sci_spec": args.spec, "sci_outputs": product_ids,
              "sci_inputs": {simulation: sim_version, qubits: qubit_version}}
    validation = project.show(steps["validate"])
    if held:
        update_metadata(project, validation["id"], fields)
        stored = metadata(project.show(validation["id"]))
        require(all(stored.get(key) == value
                    for key, value in fields.items()), "工作绑定写入后核对失败。")
        project.bd("close", wire["id"], "--reason", "已核对规范版本和所有共享前置依赖。")
    else:
        require(all(metadata(validation).get(key) == value for key, value in fields.items()),
                f"已放行工作 {args.work} 的数据产品绑定不一致。")
    return {"molecule": root, "steps": steps, "new": prior is None,
            "shared_checks": {simulation: sim_check, qubits: qubit_check}}


def publish(project, args):
    task = project.show(args.issue)
    fields = metadata(task)
    acceptance = fields.get("sci_accepts")
    require(task.get("issue_type") == "task" and (acceptance or fields.get("sci_work")),
            f"{args.issue} 不是本工作流的验收任务。")
    report_path = project.file(args.report)
    raw = report_path.read_bytes()
    report = json.loads(raw)
    require(isinstance(report, dict) and report.get("passed") is True, "报告必须明确记录 passed 为 true。")
    version_ref = report.get("spec")
    baseline(project, version_ref)
    inputs = report.get("inputs")
    outputs = report.get("outputs")
    require(isinstance(inputs, dict) and isinstance(outputs, dict)
            and outputs.keys() == set(fields.get("sci_outputs", [])), "报告中的输入或输出产品与验收任务不匹配。")
    if not acceptance:
        require(version_ref == fields["sci_spec"] and inputs == fields["sci_inputs"],
                "报告必须对应工作使用的规范版本与全部输入版本。")

    rows = project.rows()
    known = products(rows)
    for code, version in inputs.items():
        require(code in known and isinstance(version, str) and VERSION.fullmatch(version),
                f"输入 {code} 缺少有效的已登记产品版本。")
        require(published_input(project, rows, code, version),
                f"缺少 {code}@{version} 的已验收证据。")
    for code, item in outputs.items():
        require(code in known and isinstance(item, dict) and isinstance(item.get("version"), str)
                and VERSION.fullmatch(item["version"]), f"输出 {code} 缺少有效的产品版本。")
        if acceptance:
            require(item["version"] == acceptance["version"], "报告未覆盖该共享输入的指定版本。")
        require(isinstance(item.get("files"), list) and item["files"], f"输出 {code} 缺少产物文件。")
        for filename in item["files"]:
            project.file(filename)
        for row in rows:
            existing = metadata(row).get("sci_publication", {}).get("outputs", {}).get(code, {})
            require(row["id"] == args.issue or existing.get("version") != item["version"],
                    f"{code}@{item['version']} 已在 {row['id']} 登记。")
    open_blockers = [dep["id"] for dep in task.get("dependencies", [])
                     if dep["dependency_type"] == "blocks" and dep["status"] != "closed"]
    require(not open_blockers, f"验收任务仍在等待：{', '.join(open_blockers)}")
    receipt = {"spec": version_ref, "inputs": inputs, "outputs": outputs,
               "report": str(report_path.relative_to(project.root)),
               "report_sha256": hashlib.sha256(raw).hexdigest()}
    existing = fields.get("sci_publication")
    require(not existing or existing == receipt, "此任务已绑定其他证据，另开新一轮再发布。")
    require(task["status"] != "closed" or existing == receipt, "已关闭任务缺少本次证据，请核对任务状态。")
    if not existing:
        update_metadata(project, task["id"], {"sci_publication": receipt})
    if task["status"] != "closed":
        project.bd("close", task["id"], "--reason", f"已登记验证报告 {receipt['report']}")
    return {"issue": task["id"], "status": "closed", "outputs": outputs}


def map_data(project, args):
    rows = project.rows()
    known = products(rows)
    mapped = {code: {"bead": row["id"], "source": metadata(row).get("sci_source"),
                     "view_of": metadata(row).get("sci_view_of"), "work": [], "evidence": []}
              for code, row in known.items()}
    for row in rows:
        fields = metadata(row)
        for code in fields.get("sci_outputs", []):
            if code not in mapped:
                continue
            kind = "输入验收" if fields.get("sci_accepts") else "生产与验收"
            mapped[code]["work"].append(
                {"id": row["id"], "status": row["status"], "kind": kind,
                 "key": fields.get("sci_work"), "inputs": fields.get("sci_inputs", {}),
                 "spec": fields.get("sci_spec")})
            receipt = fields.get("sci_publication")
            if not receipt or code not in receipt["outputs"]:
                continue
            evidence = {"issue": row["id"], "version": receipt["outputs"][code]["version"],
                        "spec": receipt["spec"], "report": receipt["report"], "status": "待关闭"}
            if fields.get("sci_archive_paths"):
                evidence["archive_paths"] = fields["sci_archive_paths"]
            if row["status"] == "closed":
                try:
                    publication_files(project, row)
                    evidence["status"] = "证据已登记"
                except ExperimentError as error:
                    evidence.update(status="证据待核对", detail=str(error))
            mapped[code]["evidence"].append(evidence)

    for item in inventory(project.root, args.outline) if args.outline else []:
        if item["kind"] == "product":
            mapped.setdefault(item["product"], {"bead": None, "source": item["source"],
                                                 "view_of": None, "work": [], "evidence": []})
    return dict(sorted(mapped.items()))


def render_map(data):
    lines = ["# 实验映射", "",
             "| 产品 | Bead / 来源 | 工作及输入 | 版本证据 |",
             "|---|---|---|---|"]
    for code, row in data.items():
        link = row["bead"] or "未登记"
        if row["view_of"]:
            link += f"（{row['view_of']} 的视图）"
        if row["source"]:
            link += f"，{row['source']}"
        work = []
        for item in row["work"]:
            inputs = ", ".join(f"{key}@{value}" for key, value in sorted(item["inputs"].items()))
            summary = f"{item['id']}（{item['kind']}，{item['status']}）"
            work.append(f"{summary} ← {inputs}" if inputs else summary)
        evidence = [f"{item['version']}（{item['status']}，{item['report']}）"
                    for item in row["evidence"]]
        cells = [code, link, "；".join(work) or "未关联", "；".join(evidence) or "未登记证据"]
        lines.append("| " + " | ".join(cell.replace("|", r"\|").replace("\n", " ") for cell in cells) + " |")
    return "\n".join(lines)


def blocking_ancestors(rows, issue):
    """Resolve native blocks edges, including paths through workflow steps."""
    visited = {issue}
    pending = [issue]
    while pending:
        current = pending.pop()
        for edge in rows.get(current, {}).get("dependencies") or []:
            parent = edge.get("depends_on_id")
            if edge.get("type") == "blocks" and parent not in visited:
                visited.add(parent)
                pending.append(parent)
    return visited - {issue}


def audit(project, paper_task):
    rows = {row["id"]: row for row in project.rows()}
    publications = {issue: receipt for issue, row in rows.items()
                    if (receipt := metadata(row).get("sci_publication"))}
    pins = {issue: report["inputs"] for issue, report in publications.items()}
    sources = defaultdict(list)
    for issue, report in publications.items():
        for product, output in report["outputs"].items():
            sources[(product, output["version"])].append(issue)

    in_scope = set(publications)
    if paper_task:
        require(paper_task in rows, f"找不到稿件任务：{paper_task}")
        paper = metadata(rows[paper_task])
        pins[paper_task] = paper.get("sci_paper_inputs") or {}
        require(isinstance(pins[paper_task], dict) and pins[paper_task],
                f"{paper_task} 缺少稿件版本绑定 sci_paper_inputs。")
        # Follow the intended versions even if the native edges are wrong.
        in_scope = {paper_task}
        pending = [paper_task]
        while pending:
            for binding in pins[pending.pop()].items():
                for upstream in sources.get(binding, []):
                    if upstream not in in_scope:
                        in_scope.add(upstream)
                        pending.append(upstream)

    findings, no_checksum = [], {}

    def finding(issue, kind, message, **fields):
        findings.append({"issue": issue, "kind": kind, "message": message,
                         "in_scope": issue in in_scope, **fields})

    for issue in sorted(publications):
        unchecked = set()
        try:
            require(rows[issue]["status"] == "closed", f"验收任务 {issue} 尚未关闭。")
            publication_files(project, rows[issue], unchecked)
        except (ExperimentError, OSError, ValueError, TypeError, KeyError, AttributeError) as error:
            finding(issue, "evidence", str(error))
        fields = metadata(rows[issue])
        if "sci_inputs" in fields and fields["sci_inputs"] != pins[issue]:
            finding(issue, "input_metadata", "任务的 sci_inputs 与已发布报告不一致。",
                    expected=pins[issue], recorded=fields["sci_inputs"])
        if unchecked:
            no_checksum[issue] = sorted(unchecked)

    for issue, inputs in sorted(pins.items()):
        if not inputs:
            continue
        reachable = blocking_ancestors(rows, issue)
        for product, version in sorted(inputs.items()):
            candidates = sorted(sources.get((product, version), []))
            if len(candidates) != 1:
                finding(issue, "input_publication", f"{product}@{version} 没有唯一的发布记录。",
                        product=product, version=version, candidates=candidates)
            elif candidates[0] not in reachable:
                linked = [{"issue": parent, "version": output["version"]}
                          for parent in sorted(reachable & publications.keys())
                          if (output := publications[parent]["outputs"].get(product))]
                finding(issue, "input_dependency",
                        f"{product}@{version} 应依赖的验收 {candidates[0]} 无法通过 blocks 到达。",
                        product=product, version=version, expected_issue=candidates[0], linked=linked)

    paper_sources = paper.get("sci_paper_sources") if paper_task else None
    if isinstance(paper_sources, list):
        # Older manuscript records list sections separately from product pins.
        for section in paper_sources:
            try:
                project.file(section)
            except ExperimentError as error:
                finding(paper_task, "paper_source", str(error), section=section)
    elif isinstance(paper_sources, dict):
        source_products = set()
        for group, source in sorted(paper_sources.items()):
            artifact = source.get("artifact")
            acceptance = source.get("acceptance")
            for product in group.split("/"):
                version = pins[paper_task].get(product)
                if (product in source_products or version != source.get("version") or
                        sources.get((product, version)) != [acceptance]):
                    finding(paper_task, "paper_source", f"{product} 的稿件来源与版本绑定不一致。",
                            product=product, version=version, source=source)
                elif artifact is not None and artifact not in publications[acceptance]["outputs"][product]["files"]:
                    finding(paper_task, "paper_source", f"{product} 的稿件文件未列入绑定版本的产物清单。",
                            product=product, version=version, source=source)
                source_products.add(product)
            if source.get("sha256"):
                try:
                    require(file_sha256(project.file(artifact)) == source["sha256"],
                            f"{group} 的稿件来源文件哈希不符：{artifact}")
                except (ExperimentError, OSError) as error:
                    finding(paper_task, "paper_source", str(error), source=source)
        for product in sorted(pins[paper_task].keys() - source_products):
            finding(paper_task, "paper_source", f"{product} 缺少稿件来源条目。", product=product)
    elif paper_task and "sci_paper_sources" in paper:
        finding(paper_task, "paper_source", "sci_paper_sources 应为章节路径列表或产品来源映射。")

    return {"ok": not any(item["in_scope"] for item in findings), "paper_task": paper_task,
            "publications_checked": len(publications), "bindings_checked": sum(map(len, pins.values())),
            "findings": findings, "files_without_checksums": no_checksum}


def render_audit(result):
    lines = [f"已核对 {result['publications_checked']} 条发布、{result['bindings_checked']} 项版本绑定。"]
    for item in result["findings"]:
        label = "待处理" if item["in_scope"] else "范围外提醒"
        lines.append(f"- {label} {item['issue']}：{item['message']}")
        if item.get("linked"):
            versions = "、".join(f"{link['issue']}@{link['version']}" for link in item["linked"])
            lines.append(f"  已连到同产品的版本：{versions}")
    if result["files_without_checksums"]:
        lines.append("部分既有报告未提供产物哈希，相关路径只做存在性校验。")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True, help="科研项目根目录")
    commands = parser.add_subparsers(dest="command", required=True)
    outline_parser = commands.add_parser("outline", help="只读列出大纲中声明的产品")
    outline_parser.add_argument("outline")
    reg = commands.add_parser("register", help="登记确定要跟踪的数据产品")
    reg.add_argument("products", nargs="+")
    reg.add_argument("--outline")
    reg.add_argument("--title")
    reg.add_argument("--source")
    reg.add_argument("--view-of")
    workflow = commands.add_parser("pour", help="生成或恢复一轮模拟机与真机数据对照")
    workflow.add_argument("--work", required=True)
    workflow.add_argument("--spec", required=True)
    workflow.add_argument("--simulation", required=True)
    workflow.add_argument("--qubits", required=True)
    workflow.add_argument("products", nargs="+")
    pub = commands.add_parser("publish", help="登记已完成的验证报告并关闭验收任务")
    pub.add_argument("issue")
    pub.add_argument("report")
    mapping = commands.add_parser("map", help="从项目库按需查看实验映射")
    mapping.add_argument("--outline", help="补充尚未登记的大纲需求")
    mapping.add_argument("--json", action="store_true")
    audit_parser = commands.add_parser("audit", help="只读核对发布证据、输入版本和 blocks 依赖")
    audit_parser.add_argument("--paper-task", help="按指定稿件任务的绑定确定本次验收范围")
    audit_parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        root = args.project.resolve(strict=True)
        if args.command == "outline":
            output = inventory(root, args.outline)
        else:
            project = Project(root)
            if args.command == "map":
                output = map_data(project, args)
                if not args.json:
                    print(render_map(output))
                    return 0
            elif args.command == "audit":
                output = audit(project, args.paper_task)
                print(json.dumps(output, ensure_ascii=False, indent=2) if args.json else render_audit(output))
                return 0 if output["ok"] else 1
            else:
                operation = {"register": register, "pour": pour, "publish": publish}[args.command]
                with project.write():
                    output = operation(project, args)
        print(json.dumps(output, ensure_ascii=False, indent=2))
        return 0
    except (ExperimentError, OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        print(f"错误：{error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
