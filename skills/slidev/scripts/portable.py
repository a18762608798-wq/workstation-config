"""Build offline Slidev deliverables. Run from the deck root via export_public.sh."""
import argparse
import fcntl
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from urllib.parse import unquote, urlsplit
import uuid

ROOT = Path.cwd()
OUT = ROOT / "exports"
BUNDLE = OUT / "offline-web"
CLI = ROOT / "node_modules/@slidev/cli/bin/slidev.mjs"
GO_SRC = ROOT / "scripts/launcher.go"
GO_PLATFORM_SRCS = {
    "windows": ROOT / "scripts/launcher_windows.go",
    "unix": ROOT / "scripts/launcher_unix.go",
}
GO_SRCS = [GO_SRC, *GO_PLATFORM_SRCS.values()]
TARGETS = {"Windows.exe": ("windows", "amd64"), "Linux-x64": ("linux", "amd64"),
           "macOS-Intel": ("darwin", "amd64"), "macOS-AppleSilicon": ("darwin", "arm64")}
TRASH = Path.home() / ".local/share/Trash/files"


def slidev_command():
    """Resolve the local CLI for a standalone deck. Workspace scripts take priority."""
    if not CLI.is_file() or not (ROOT / "slides.md").is_file():
        raise SystemExit("需要独立演示目录的 slides.md 和本地 @slidev/cli。工作区请使用项目已有的导出脚本。")
    runtime = os.environ.get("SLIDEV_RUNTIME")
    if not runtime:
        package = ROOT / "package.json"
        if not package.is_file():
            raise SystemExit("缺少 package.json，请确认独立演示根目录。")
        manager = json.loads(package.read_text()).get("packageManager", "").split("@")[0]
        locks = {"bun.lock": "bun", "bun.lockb": "bun", "pnpm-lock.yaml": "pnpm",
                 "package-lock.json": "npm", "npm-shrinkwrap.json": "npm", "yarn.lock": "yarn"}
        choices = {m for name, m in locks.items() if (ROOT / name).is_file()}
        if manager:
            choices.add(manager)
        if len(choices) != 1 or not choices <= {"bun", "npm", "pnpm", "yarn"}:
            raise SystemExit("无法确定运行时，请核对 packageManager 和锁文件或显式设置 SLIDEV_RUNTIME。")
        runtime = "bun" if "bun" in choices else "node"
    if runtime not in {"bun", "node"} and not Path(runtime).is_absolute():
        raise SystemExit("SLIDEV_RUNTIME 应为 bun、node 或运行时的绝对路径。")
    executable = shutil.which(runtime)
    if not executable:
        raise SystemExit(f"找不到运行时 {runtime}，请检查 SLIDEV_RUNTIME。")
    return [executable, CLI]


def recycle(path):
    if path.exists() or path.is_symlink():
        TRASH.mkdir(parents=True, exist_ok=True)
        subprocess.run(["mv", "-n", "--", path, TRASH / (path.name + "-" + uuid.uuid4().hex)], check=True)


def digest(paths):
    h = hashlib.sha256()
    for p in sorted(paths):
        h.update(os.fsencode(p.relative_to(ROOT)) + b"\0")
        h.update(hashlib.sha256(p.read_bytes()).digest())
    return h.hexdigest()


def sources():
    ignored = {"node_modules", ".git", ".agents", ".codex", "dist", "exports",
               ".cache", ".vite-inspect", ".remote-assets", "__pycache__"}
    for folder, dirs, names in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in ignored]
        for name in names:
            path = Path(folder) / name
            if path not in (*GO_SRCS, ROOT/"scripts/portable.py", ROOT/"scripts/export_public.sh") and name != "components.d.ts":
                yield path
    for name in (".pnpm/lock.yaml", "@slidev/cli/package.json"):
        path = ROOT / "node_modules" / name
        if path.is_file():
            yield path


class Audit(HTMLParser):
    def handle_starttag(self, tag, attrs):
        for key, url in attrs:
            if url and (key in ("src", "poster") or (tag == "link" and key == "href")):
                self.check(url)

    def check(self, url):
        u = urlsplit(url.strip())
        if u.scheme in ("data", "blob") or url.startswith("#"):
            return
        if u.scheme or u.netloc:
            raise ValueError(f"离线资源依赖外网或本机文件: {self.file.name} {url[:150]}")
        path = unquote(u.path)
        target = ((self.root / path.lstrip("/")) if path.startswith("/") else (self.file.parent / path)).resolve()
        if not target.is_relative_to(self.root) or not target.exists():
            raise ValueError(f"资源缺失或越界: {self.file.name} {path}")


def audit(site):
    if not (site / "index.html").is_file():
        raise ValueError("缺少 site/index.html")
    for file in site.rglob("*"):
        if file.is_symlink():
            raise ValueError(f"不能分发软链接: {file}")
        if file.suffix not in (".html", ".css"):
            continue
        text = file.read_text()
        parser = Audit()
        parser.root, parser.file = site.resolve(), file
        if file.suffix == ".html":
            # Slidev's default remote tab icon is optional.
            clean = text.replace('href="https://cdn.jsdelivr.net/gh/slidevjs/slidev/assets/favicon.png"', 'href="data:,"')
            if clean != text:
                file.write_text(clean)
            parser.feed(clean)
            parser.close()
        else:
            for url in re.findall(r"""url\(\s*["']?([^"')]+?)["']?\s*\)""", text):
                parser.check(url)


def launchers(dest, go):
    if not shutil.which(go):
        raise SystemExit("构建原生启动器需要 Go 1.25+，请设置 SLIDEV_GO 或将 go 加入 PATH。")
    for name, (system, arch) in TARGETS.items():
        env = dict(os.environ, GOOS=system, GOARCH=arch, CGO_ENABLED="0", GOTOOLCHAIN="local")
        platform_src = GO_PLATFORM_SRCS["windows" if system == "windows" else "unix"]
        subprocess.run([go, "build", "-trimpath", "-ldflags=-s -w", "-o", dest/name, GO_SRC, platform_src],
                       check=True, env=env)
    (dest/"start-linux-mac.sh").write_text("""#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
case "$(uname -s)-$(uname -m)" in
  Darwin-arm64) app=macOS-AppleSilicon ;;
  Darwin-x86_64) app=macOS-Intel ;;
  Linux-x86_64) app=Linux-x64 ;;
  *) app=unsupported ;;
esac
if [[ -x "./$app" ]] && "./$app" "$@"; then exit 0; fi
echo "Fallback: open http://127.0.0.1:4173/ after the server starts."
exec python3 -m http.server 4173 --bind 127.0.0.1 --directory site
""")
    (dest/"start-linux-mac.sh").chmod(0o755)
    (dest/"start-windows.bat").write_text(r"""@echo off
setlocal DisableDelayedExpansion
pushd "%~dp0" || exit /b 1
"Windows.exe"
if not errorlevel 1 exit /b 0
echo Fallback: open http://127.0.0.1:4173/ after the server starts.
py -3 -m http.server 4173 --bind 127.0.0.1 --directory site
if errorlevel 1 python -m http.server 4173 --bind 127.0.0.1 --directory site
if errorlevel 1 pause
popd
""".replace("\n","\r\n"))
    (dest/"README.txt").write_text("""离线演示使用说明
请整体复制 exports 目录，保留 site 和启动器的相对位置。
Windows x64 双击 Windows.exe。Linux x64 运行 ./Linux-x64。
Mac 按芯片选择 macOS-AppleSilicon 或 macOS-Intel，在终端中用 ./文件名 启动。
启动器会打开默认浏览器。若未打开，请复制窗口里的网址。放映期间保留窗口，结束时按 Ctrl+C。
按 f 全屏，方向键或空格翻页，o 查看总览。
若 U 盘丢失执行权限，可在允许的环境中运行 bash start-linux-mac.sh 或 start-windows.bat。
脚本优先运行原生程序，后备方案需要已安装 Python 3.7+，默认端口 4173。
程序未签名。若设备策略不允许启动，直接打开上一级的 PDF。不要双击 site/index.html。
""")


def signature(files):
    return digest(p for p in files if p.is_file())


def audit_pdf_fonts(pdf):
    head = re.split(r"(?m)^---\s*$", (ROOT/"slides.md").read_text(encoding="utf-8"), maxsplit=2)
    if len(head) < 3 or not re.search(r"""(?im)^lang:\s*['"]?zh-(?:CN|Hans)\b""", head[1]):
        return
    if not shutil.which("pdffonts"):
        print("未找到 pdffonts，跳过简体中文 PDF 字体检查。")
        return
    fonts = subprocess.check_output(["pdffonts", pdf], text=True, errors="replace")
    if re.search(r"CJKjp|SourceHan(?:Sans|Serif)JP", fonts, re.I):
        if not re.search(r"CJKsc|Noto(?:Sans|Serif)SC|SourceHan(?:Sans|Serif)SC|YaHei|PingFangSC|SimSun", fonts, re.I):
            raise ValueError("简体中文 PDF 检出日文字体，未识别到简体中文字体。请检查 Noto Sans CJK SC 和页面语言。")
        print("PDF 同时含日文和简体中文字体，请核对中文正文及标题字形。")


def export(args):
    cli = slidev_command()
    go = os.environ.get("SLIDEV_GO") or shutil.which("go") or str(Path.home()/".local/opt/slidev-go/usr/lib/go-1.26/bin/go")
    pdf = OUT / (args.name + ".pdf")
    state = OUT / ".portable.json"
    try:
        prev = json.loads(state.read_text())
    except (OSError, ValueError):
        prev = {}
    version = subprocess.check_output([cli[0], "--version"], text=True).strip()
    inputs = digest(sources()) + f":{cli[0]}:{version}"
    generator = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    go_key = digest(GO_SRCS) + generator
    tools = [BUNDLE/n for n in (*TARGETS, "start-linux-mac.sh", "start-windows.bat", "README.txt")]
    site = BUNDLE/"site"
    def fingerprints():
        return {"web": [inputs, generator, signature(site.rglob("*"))],
                "pdf": [inputs, signature([pdf])], "tools": [go_key, signature(tools)]}
    keys = fingerprints()
    dirty = {k for k in keys if args.force or prev.get(k) != keys[k]}
    if "pdf" not in dirty:
        audit_pdf_fonts(pdf)
    if not dirty:
        print("网页、PDF 和启动器均未变化，跳过导出。")
        return
    print("重新生成", sorted(dirty), flush=True)
    stage = Path(tempfile.mkdtemp(prefix=".portable-",dir=OUT))
    updates = []
    try:
        if "tools" in dirty:
            launchers(stage, go)
            updates.extend(tools)
        if "web" in dirty:
            subprocess.run([*cli, "build", "--base", "./", "--router-mode", "hash",
                            "--out", stage/"site"], check=True)
            audit(stage/"site")
            updates.append(site)
        if "pdf" in dirty:
            cmd = [*cli, "export","--with-clicks","--output",stage/pdf.name]
            if os.access("/usr/bin/google-chrome",os.X_OK):
                cmd.extend(["--executable-path","/usr/bin/google-chrome"])
            subprocess.run(cmd,check=True)
            if not (stage/pdf.name).read_bytes().startswith(b"%PDF-"):
                raise ValueError("PDF 无效")
            audit_pdf_fonts(stage/pdf.name)
            updates.append(pdf)
        BUNDLE.mkdir(exist_ok=True)
        previous = stage/"previous"
        previous.mkdir()
        changed = []
        try:
            for target in updates:
                if target.exists():
                    target.rename(previous/target.name)
                changed.append(target)
                (stage/target.name).rename(target)
        except BaseException:
            for target in reversed(changed):
                if target.exists():
                    target.rename(stage/target.name)
                old = previous/target.name
                if old.exists():
                    old.rename(target)
            raise
        state.write_text(json.dumps(fingerprints(),indent=2))
    finally:
        recycle(stage)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("name", nargs="?", default=ROOT.name)
    parser.add_argument("--force",action="store_true")
    args = parser.parse_args()
    if not args.name or Path(args.name).name != args.name:
        parser.error("请使用文件名，不要包含路径")
    OUT.mkdir(exist_ok=True)
    with (OUT/".portable.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX|fcntl.LOCK_NB)
        export(args)
