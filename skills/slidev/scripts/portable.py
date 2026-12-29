"""Build offline Slidev deliverables. Run from the deck root via export_public.sh."""
import argparse
import base64
import fcntl
import hashlib
from html.parser import HTMLParser
import io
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
WORKSPACE = ROOT
CLI = WORKSPACE / "node_modules/@slidev/cli/bin/slidev.mjs"
CACHE = WORKSPACE / ".cache" / "portable" / ROOT.name
VITE = Path(__file__).resolve().with_name("portable-vite.ts")
TRASH = Path.home() / ".local/share/Trash/files"

# Slidev reads preferences before mounting. An opaque preview can provide storage
# scoped to the current file. Other sandboxed viewers use page-local memory.
STORAGE_FALLBACK = """\
try {
  void window.localStorage
} catch (error) {
  if (error.name !== 'SecurityError') throw error

  const preferences = new Map()
  let save = () => {}
  const token = new URLSearchParams(location.search).get('__t3_file_storage')
  if (token && window.parent !== window) {
    const channel = new MessageChannel()
    const type = 't3/file-preview/storage/v1'
    const target = document.referrer ? new URL(document.referrer).origin : '*'
    const saved = await new Promise(resolve => {
      const timer = setTimeout(() => resolve(null), 500)
      channel.port1.onmessage = ({ data }) => {
        clearTimeout(timer)
        resolve(data)
      }
      window.parent.postMessage({ type, token, operation: 'read' }, target, [channel.port2])
    })
    channel.port1.close()
    if (Array.isArray(saved)) {
      for (const [key, value] of saved) preferences.set(key, value)
      save = (operation, key, value) => {
        window.parent.postMessage({ type, token, operation, key, value }, target)
      }

      const positionKey = 'slidev-preview-position'
      const slideHash = /^#[/][1-9][0-9]*(?:[?]clicks=[0-9]+)?$/
      let lastPosition = preferences.get(positionKey)
      if (!location.hash && slideHash.test(lastPosition ?? '')) {
        history.replaceState(history.state, '', lastPosition)
      }

      function savePosition() {
        const position = location.hash
        if (!slideHash.test(position) || position === lastPosition) return
        lastPosition = position
        save('set', positionKey, position)
      }

      // Slidev changes pages and click steps through history; this does not emit hashchange.
      for (const method of ['pushState', 'replaceState']) {
        const changeHistory = history[method]
        history[method] = function (...args) {
          changeHistory.apply(this, args)
          savePosition()
        }
      }
      addEventListener('hashchange', savePosition)
    }
  }

  Object.defineProperty(window, 'localStorage', {
    configurable: true,
    value: {
      get length() { return preferences.size },
      key(index) { return Array.from(preferences.keys())[index] ?? null },
      getItem(key) { return preferences.get(String(key)) ?? null },
      setItem(key, value) {
        key = String(key)
        value = String(value)
        preferences.set(key, value)
        save('set', key, value)
      },
      removeItem(key) {
        key = String(key)
        preferences.delete(key)
        save('remove', key)
      },
      clear() {
        preferences.clear()
        save('clear')
      },
    },
  })
}
"""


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
            if path not in (ROOT/"scripts/portable.py", ROOT/"scripts/export_public.sh") and name != "components.d.ts":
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


PORTABLE_FONT_SPECS = (
    # (css family, weight, style, candidate paths, fc-match pattern, cjk_only)
    ("Noto Sans", "400", "normal",
     ("/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",),
     "Noto Sans:style=Regular", False),
    ("Noto Sans", "400", "italic",
     ("/usr/share/fonts/truetype/noto/NotoSans-Italic.ttf",),
     "Noto Sans:style=Italic", False),
    ("Noto Sans", "700", "normal",
     ("/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",),
     "Noto Sans:style=Bold", False),
    ("Noto Sans", "700", "italic",
     ("/usr/share/fonts/truetype/noto/NotoSans-BoldItalic.ttf",),
     "Noto Sans:style=Bold Italic", False),
    ("Noto Sans Mono", "400", "normal",
     ("/usr/share/fonts/truetype/noto/NotoSansMono-Regular.ttf",),
     "Noto Sans Mono:style=Regular", False),
    ("Noto Sans Mono", "700", "normal",
     ("/usr/share/fonts/truetype/noto/NotoSansMono-Bold.ttf",),
     "Noto Sans Mono:style=Bold", False),
    ("Noto Sans CJK SC", "400", "normal",
     ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",),
     "Noto Sans CJK SC:style=Regular", True),
    ("Noto Sans CJK SC", "500", "normal",
     ("/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc",),
     "Noto Sans CJK SC:style=Medium", True),
    ("Noto Sans CJK SC", "700", "normal",
     ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",),
     "Noto Sans CJK SC:style=Bold", True),
)

_FONT_FILE_EXTS = {".md", ".vue", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".css", ".html", ".svg"}
_COMMON_CJK_PUNCT = "，。、；：？！“”‘’（）【】《》—…·－～×÷±≠≤≥→←↔"


def _resolve_font_path(candidates, fc_pattern):
    for candidate in candidates:
        path = Path(candidate)
        if path.is_file():
            return path
    if shutil.which("fc-match"):
        try:
            out = subprocess.check_output(
                ["fc-match", "-f", "%{family}|%{file}\n", fc_pattern],
                text=True, errors="replace",
            ).strip()
            if "|" in out:
                family, file_str = out.split("|", 1)
                expected = fc_pattern.split(":", 1)[0].strip().lower()
                path = Path(file_str.strip())
                if expected in family.lower() and path.is_file():
                    return path
        except (OSError, subprocess.CalledProcessError):
            pass
    return None


def _find_cjk_sc_index(path, tt_collection_cls):
    if path.suffix.lower() != ".ttc":
        return None
    ttc = tt_collection_cls(path)
    for i, font in enumerate(ttc.fonts):
        name = font["name"].getDebugName(1) or ""
        if "CJK SC" in name and "Mono" not in name:
            return i
    raise ValueError(f"TTC 字体中未找到 Noto Sans CJK SC: {path}")


def _deck_is_zh(slides_path):
    if not slides_path.is_file():
        return False
    head = re.split(r"(?m)^---\s*$", slides_path.read_text(encoding="utf-8", errors="ignore"), maxsplit=2)
    return len(head) >= 3 and bool(re.search(r"""(?im)^lang:\s*['"]?zh-(?:CN|Hans)\b""", head[1]))


def _collect_deck_chars():
    files = set()
    for name in ("slides.md", "global-top.vue", "global-bottom.vue", "style.css"):
        path = ROOT / name
        if path.is_file():
            files.add(path)
    for folder in ("components", "layouts", "pages", "styles", "snippets"):
        dp = ROOT / folder
        if dp.is_dir():
            for path in dp.rglob("*"):
                if path.is_file() and path.suffix.lower() in _FONT_FILE_EXTS:
                    files.add(path)
    for path in ROOT.iterdir():
        if path.is_file() and path.suffix.lower() in {".ts", ".js", ".mjs"} and path.name != "vite.config.ts":
            files.add(path)
    slides_path = ROOT / "slides.md"
    if slides_path.is_file():
        for m in re.finditer(r"""(?m)^\s*src:\s*['"]?([^'"\r\n]+)['"]?\s*$""", slides_path.read_text(encoding="utf-8", errors="ignore")):
            inc = (ROOT / m.group(1).strip()).resolve()
            if inc.is_file() and inc.is_relative_to(ROOT.resolve()) and inc.suffix.lower() in _FONT_FILE_EXTS:
                files.add(inc)
    chars = {chr(i) for i in range(0x20, 0x7F)}
    chars.update(_COMMON_CJK_PUNCT)
    for path in sorted(files):
        text = path.read_text(encoding="utf-8", errors="ignore")
        for ch in text:
            if ord(ch) >= 0x20 and ch != "\x7f" and not ch.isspace():
                chars.add(ch)
    has_cjk = any("\u3000" <= ch <= "\u9fff" or "\uf900" <= ch <= "\ufaff" for ch in chars if ch not in _COMMON_CJK_PUNCT)
    if not has_cjk and not _deck_is_zh(slides_path):
        chars = {ch for ch in chars if ch not in _COMMON_CJK_PUNCT}
    return "".join(sorted(chars)), has_cjk or _deck_is_zh(slides_path)


def _subset_font_woff2(path, text, tt_font_cls, tt_collection_cls, subsetter_cls, options_cls, is_cjk):
    font_number = _find_cjk_sc_index(path, tt_collection_cls) if is_cjk else None
    font = tt_font_cls(path, fontNumber=font_number) if font_number is not None else tt_font_cls(path)
    opts = options_cls()
    opts.flavor = "woff2"
    sub = subsetter_cls(options=opts)
    sub.populate(text=text)
    sub.subset(font)
    buf = io.BytesIO()
    font.save(buf)
    return buf.getvalue()


def embed_fonts_css():
    mode = os.environ.get("SLIDEV_PORTABLE_FONTS", "auto").strip().lower()
    if mode in ("0", "false", "no", "off"):
        print("已跳过离线字体内嵌 (SLIDEV_PORTABLE_FONTS=0)。")
        return ""
    strict = mode in ("1", "true", "yes", "on", "required")
    try:
        import brotli  # noqa: F401
        from fontTools.subset import Options, Subsetter
        from fontTools.ttLib import TTCollection, TTFont
    except ImportError as exc:
        msg = f"未找到 fontTools/brotli，跳过离线字体子集内嵌 ({exc})。"
        if strict:
            raise RuntimeError(msg) from exc
        print(msg)
        return ""
    text, need_cjk = _collect_deck_chars()
    rules = []
    total_bytes = 0
    for family, weight, style, candidates, fc_pattern, cjk_only in PORTABLE_FONT_SPECS:
        if cjk_only and not need_cjk:
            continue
        path = _resolve_font_path(candidates, fc_pattern)
        if not path:
            msg = f"未找到字体 {family} ({weight} {style})，跳过。"
            if strict:
                raise FileNotFoundError(msg)
            print(msg)
            continue
        data = _subset_font_woff2(path, text, TTFont, TTCollection, Subsetter, Options, cjk_only)
        total_bytes += len(data)
        encoded = base64.b64encode(data).decode("ascii")
        rules.append(
            f"@font-face{{font-family:'{family}';font-style:{style};font-weight:{weight};"
            f"font-display:block;src:url(data:font/woff2;base64,{encoded}) format('woff2');}}"
        )
    if not rules:
        return ""
    if need_cjk:
        mono_stack = "'Noto Sans Mono','Noto Sans CJK SC',ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,'Liberation Mono','Courier New',monospace"
        rules.append(
            f":root{{--slidev-code-font-family:{mono_stack};}}"
            "html,body,#app,#page-root{font-family:'Noto Sans','Noto Sans CJK SC','Noto Sans SC',system-ui,-apple-system,sans-serif;}"
            f"code,kbd,samp,pre,.font-mono,.slidev-layout code,.slidev-layout pre{{font-family:{mono_stack};}}"
            ".font-serif{font-family:'KaTeX_Main','Noto Sans CJK SC',ui-serif,Georgia,Cambria,'Times New Roman',Times,serif;}"
        )
    else:
        mono_stack = "'Noto Sans Mono',ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,'Liberation Mono','Courier New',monospace"
        rules.append(
            f":root{{--slidev-code-font-family:{mono_stack};}}"
            "html,body,#app,#page-root{font-family:'Noto Sans',system-ui,-apple-system,sans-serif;}"
            f"code,kbd,samp,pre,.font-mono,.slidev-layout code,.slidev-layout pre{{font-family:{mono_stack};}}"
            ".font-serif{font-family:'KaTeX_Main',ui-serif,Georgia,Cambria,'Times New Roman',Times,serif;}"
        )
    print(f"已内嵌子集字体: {len(rules) - 1} 个 @font-face（{len(text)} 个字符），共 {total_bytes / 1024:.1f} KiB WOFF2", flush=True)
    return '<style id="portable-fonts">' + "".join(rules) + "</style>"


def standalone(site, target):
    """Inline the portable Vite build without relying on a local server or adjacent files."""
    html = (site/"index.html").read_text()
    html = re.sub(r'<link rel="preload" as="image"[^>]*>', '', html)
    for tag, pattern, extension in (
        ("style", r'<link rel="stylesheet"[^>]*href="\./(assets/[^"]+\.css)"[^>]*>', "css"),
        ("script", r'<script type="module"[^>]*src="\./(assets/[^"]+\.js)"[^>]*></script>', "js"),
    ):
        match = re.search(pattern, html)
        files = list((site/"assets").rglob("*." + extension))
        if not match or files != [site/match[1]]:
            raise ValueError(f"离线构建应只有一个 {extension} 入口，请检查 portable-vite.ts")
        content = files[0].read_text()
        if tag == "script":
            content = STORAGE_FALLBACK + content
        if tag == "style" and re.search(r"""url\(\s*['"]?(?!['"\s]|data:|#)""", content):
            raise ValueError("离线样式仍引用外部文件")
        content = re.sub(f"</{tag}", lambda m: r"<\/" + m[0][2:], content, flags=re.I)
        opening = '<script type="module">' if tag == "script" else '<style>'
        html = html[:match.start()] + opening + content + f"</{tag}>" + html[match.end():]
    font_style = embed_fonts_css()
    if font_style:
        if "</head>" not in html:
            raise ValueError("离线 HTML 缺少 </head> 标签")
        html = html.replace("</head>", font_style + "</head>", 1)
    html = html.replace('<div id="app"></div>', '<div id="app">正在加载演示。如未能打开，请用 Edge 或 Chrome 打开此文件。</div>')
    target.write_text(html, encoding="utf-8")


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
    html = OUT / (args.name + ".html")
    pdf = OUT / (args.name + ".pdf")
    state = CACHE / "state.json"
    try:
        prev = json.loads(state.read_text())
    except (OSError, ValueError):
        prev = {}
    version = subprocess.check_output([cli[0], "--version"], text=True).strip()
    fonts_mode = os.environ.get("SLIDEV_PORTABLE_FONTS", "auto").strip().lower()
    inputs = digest(sources()) + f":{cli[0]}:{version}:fonts={fonts_mode}" + digest([Path(__file__).resolve(), VITE])

    def fingerprint(path):
        return [inputs, digest([path]) if path.is_file() else None]

    requested = [html, pdf] if args.pdf else [html]
    updates = [p for p in requested if args.force or not p.is_file() or prev.get(p.name) != fingerprint(p)]
    if not updates:
        print("导出文件未变化，跳过。")
        return
    print("生成", ", ".join(p.name for p in updates), flush=True)
    stage = Path(tempfile.mkdtemp(prefix="build-", dir=CACHE))
    try:
        if html in updates:
            subprocess.run([*cli, "build", "--base", "./", "--router-mode", "hash",
                            "--out", stage/"site"], check=True, env=dict(os.environ, SLIDEV_PORTABLE="1"))
            audit(stage/"site")
            standalone(stage/"site", stage/html.name)
        if pdf in updates:
            cmd = [*cli, "export", "--with-clicks", "--output", stage/pdf.name]
            if os.access("/usr/bin/google-chrome", os.X_OK):
                cmd.extend(["--executable-path", "/usr/bin/google-chrome"])
            subprocess.run(cmd, check=True)
            if not (stage/pdf.name).read_bytes().startswith(b"%PDF-"):
                raise ValueError("PDF 无效")
            audit_pdf_fonts(stage/pdf.name)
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
        prev.update({p.name: fingerprint(p) for p in updates})
        state.write_text(json.dumps(prev, indent=2))
    finally:
        recycle(stage)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("name", nargs="?", default=ROOT.name)
    parser.add_argument("--pdf", action="store_true", help="额外导出带分步画面的 PDF")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    if not args.name or Path(args.name).name != args.name:
        parser.error("请使用文件名，不要包含路径")
    OUT.mkdir(exist_ok=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    with (CACHE/"export.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX|fcntl.LOCK_NB)
        export(args)
