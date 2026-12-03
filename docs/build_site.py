#!/usr/bin/env python3
"""Build a self-contained HTML viewer for the thesis proposal, architecture, and Checkpoint 1 report."""
from __future__ import annotations

import html
import re
from pathlib import Path
from urllib.parse import quote
import markdown

ROOT = Path(__file__).resolve().parents[1]
OUT_PATH = ROOT / "docs" / "site" / "index.html"

PAGES = [
    {
        "id": "proposal",
        "label": "論文企劃書",
        "badge": "研究企劃",
        "sub": "docs/THESIS_PROPOSAL.md · Checkpoint 2 通用易讀版",
        "path": ROOT / "docs" / "THESIS_PROPOSAL.md",
    },
    {
        "id": "architecture",
        "label": "系統架構設計",
        "badge": "系統架構",
        "sub": "docs/ARCHITECTURE.md · 通用控制流程與三階段實驗架構",
        "path": ROOT / "docs" / "ARCHITECTURE.md",
    },
    {
        "id": "checkpoint1",
        "label": "Checkpoint 1 實證",
        "badge": "Stage 1A 實測",
        "sub": "analysis/CHECKPOINT1_EXP1.md · 160 筆穩態與冷啟動統計判讀",
        "path": ROOT / "analysis" / "CHECKPOINT1_EXP1.md",
    },
    {
        "id": "checkpoint2",
        "label": "Checkpoint 2 實證",
        "badge": "Stage 2 實測",
        "sub": "analysis/CHECKPOINT2_STAGE2.md · Exp 2 歸因、Exp 3 互補失效與支柱三決策",
        "path": ROOT / "analysis" / "CHECKPOINT2_STAGE2.md",
    },
]

MERMAID_RE = re.compile(r"^```mermaid[ \t]*\n(.*?)^```[ \t]*$", re.MULTILINE | re.DOTALL)
FENCE_RE = re.compile(r"^```[^\n]*\n.*?^```[ \t]*$", re.MULTILINE | re.DOTALL)
INLINE_CODE_RE = re.compile(r"`[^`\n]+`")
BLOCK_MATH_RE = re.compile(r"\$\$(.+?)\$\$", re.DOTALL)
INLINE_MATH_RE = re.compile(r"(?<!\\)\$(?!\s)([^$\n]+?)(?<!\s)\$")


def resolve_links(md_text: str, source_dir: Path) -> str:
    """Resolve local relative and file:// links to /view?path=...; keep non-allowlisted paths as inline code."""
    allowed_prefixes = ("/home/c8763yee/dynamic-reclaim", "/home/c8763yee/graduate-project")

    def to_http_view(abs_path: str, frag: str) -> str:
        return f"/view?path={quote(abs_path, safe='/')}" + (f"#{frag}" if frag else "")

    def repl(match: re.Match[str]) -> str:
        prefix, label, target = match.group(1), match.group(2), match.group(3)
        if target.startswith(("http://", "https://", "#", "mailto:")):
            return match.group(0)
        path_part, _, frag = target.partition("#")
        if path_part.startswith("file://"):
            local_path = path_part[len("file://"):]
            if local_path.startswith(allowed_prefixes):
                return f"{prefix}[{label}]({to_http_view(local_path, frag)})"
            return f"{label} (`{local_path}`)"
        resolved = str((source_dir / path_part).resolve())
        if resolved.startswith(allowed_prefixes):
            return f"{prefix}[{label}]({to_http_view(resolved, frag)})"
        return f"{label} (`{target}`)"

    return re.sub(r"(!?)\[([^\]]+)\]\(([^)\s]+)\)", repl, md_text)


def extract_protected_blocks(md_text: str) -> tuple[str, dict[str, str]]:
    """Protect mermaid blocks and math expressions from Markdown parser mangling."""
    replacements: dict[str, str] = {}
    counter = 0

    def stash(html_fragment: str) -> str:
        nonlocal counter
        key = f"ZZPROTECTEDBLOCK{counter}ZZ"
        counter += 1
        replacements[key] = html_fragment
        return key

    # 1. Replace ```mermaid fences first.
    def repl_mermaid(m: re.Match[str]) -> str:
        src = m.group(1).strip()
        esc = html.escape(src, quote=True)
        return "\n" + stash(f'<div class="mermaid-wrap"><div class="mermaid" data-mermaid="{esc}">{esc}</div></div>') + "\n"

    text = MERMAID_RE.sub(repl_mermaid, md_text)

    # 2. Protect remaining code fences & inline code while extracting math.
    code_stash: dict[str, str] = {}
    code_idx = 0

    def stash_code(m: re.Match[str]) -> str:
        nonlocal code_idx
        key = f"ZZCODESTASH{code_idx}ZZ"
        code_idx += 1
        code_stash[key] = m.group(0)
        return key

    text = FENCE_RE.sub(stash_code, text)
    text = INLINE_CODE_RE.sub(stash_code, text)

    def repl_block_math(m: re.Match[str]) -> str:
        expr = html.escape(m.group(1).strip())
        return stash(f'<div class="math-block">$${expr}$$</div>')

    def repl_inline_math(m: re.Match[str]) -> str:
        expr = html.escape(m.group(1).strip())
        return stash(f'<span class="math-inline">${expr}$</span>')

    text = BLOCK_MATH_RE.sub(repl_block_math, text)
    text = INLINE_MATH_RE.sub(repl_inline_math, text)

    for k, v in code_stash.items():
        text = text.replace(k, v)

    return text, replacements


def render_page_html(page: dict) -> dict:
    raw_md = page["path"].read_text(encoding="utf-8")
    md_with_links = resolve_links(raw_md, page["path"].parent)
    prepared, protected = extract_protected_blocks(md_with_links)

    md_conv = markdown.Markdown(
        extensions=["tables", "fenced_code", "toc", "sane_lists"],
        extension_configs={"toc": {"permalink": "#", "toc_depth": "2-3"}},
    )
    rendered = md_conv.convert(prepared)

    for key, val in protected.items():
        rendered = rendered.replace(f"<p>{key}</p>", val)
        rendered = rendered.replace(key, val)

    # Wrap tables for mobile horizontal scrolling
    rendered = rendered.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")
    # Open local /view links in a new tab
    rendered = re.sub(r'<a href="(/view\?[^"]+)">', r'<a href="\1" target="_blank" rel="noopener noreferrer">', rendered)
    # Drop duplicate top H1 if panel header already titles it, or keep styled nicely
    toc_html = md_conv.toc if getattr(md_conv, "toc", "") else ""

    return {
        **page,
        "html": rendered,
        "toc": toc_html,
        "raw_escaped": html.escape(raw_md),
    }


def build_html(pages_data: list[dict]) -> str:
    tabs_html = "\n".join(
        f'      <button class="tab-btn" role="tab" data-tab="{p["id"]}" aria-selected="{"true" if i == 0 else "false"}" type="button">\n'
        f'        <span class="tab-dot"></span>{html.escape(p["label"])}\n'
        f"      </button>"
        for i, p in enumerate(pages_data)
    )

    panels_html = []
    for i, p in enumerate(pages_data):
        hidden_attr = "" if i == 0 else " hidden"
        toc_block = (
            f'      <details class="toc-box" open>\n'
            f'        <summary>目錄導覽</summary>\n'
            f'        {p["toc"]}\n'
            f'      </details>\n'
            if p["toc"]
            else ""
        )
        panels_html.append(
            f'    <section class="panel" id="panel-{p["id"]}" data-page="{p["id"]}" role="tabpanel"{hidden_attr}>\n'
            f'      <div class="panel-header">\n'
            f'        <span class="badge badge-{p["id"]}">{html.escape(p["badge"])}</span>\n'
            f'        <span class="panel-sub">{html.escape(p["sub"])}</span>\n'
            f'      </div>\n'
            f'{toc_block}'
            f'      <div class="rendered-md">\n{p["html"]}\n      </div>\n'
            f'      <pre class="raw-md" hidden><code>{p["raw_escaped"]}</code></pre>\n'
            f'    </section>'
        )

    panels_joined = "\n".join(panels_html)

    return f"""<!DOCTYPE html>
<html lang="zh-Hant-TW">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <meta name="color-scheme" content="light dark">
  <title>Linux MGLRU 研究企劃書與系統架構 — dynamic-reclaim</title>
  <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%233b5bdb'/%3E%3Ctext x='16' y='21' text-anchor='middle' font-size='15' font-family='monospace' fill='white'%3EM%3C/text%3E%3C/svg%3E">
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" crossorigin="anonymous">
  <style>
    :root {{
      --bg: #f6f8fb;
      --surface: #ffffff;
      --surface-2: #f1f4f9;
      --text: #1b2230;
      --text-muted: #596579;
      --border: #dfe4ec;
      --accent: #3b5bdb;
      --accent-soft: rgba(59, 91, 219, 0.10);
      --proposal: #3b5bdb;
      --proposal-soft: rgba(59, 91, 219, 0.12);
      --architecture: #0ca678;
      --architecture-soft: rgba(12, 166, 120, 0.12);
      --checkpoint1: #d97706;
      --checkpoint1-soft: rgba(217, 119, 6, 0.12);
      --checkpoint2: #7c3aed;
      --checkpoint2-soft: rgba(124, 58, 237, 0.12);
      --code-bg: #eef2f7;
      --blockquote-bg: #f3f6fc;
      --shadow: 0 2px 12px rgba(15, 23, 42, 0.06);
      --base-size: 16px;
    }}

    html[data-theme="dark"] {{
      --bg: #0e1117;
      --surface: #161b22;
      --surface-2: #1f2630;
      --text: #e6edf3;
      --text-muted: #9ba7b4;
      --border: #2c3543;
      --accent: #748ffc;
      --accent-soft: rgba(116, 143, 252, 0.14);
      --proposal: #748ffc;
      --proposal-soft: rgba(116, 143, 252, 0.16);
      --architecture: #38d9a9;
      --architecture-soft: rgba(56, 217, 169, 0.14);
      --checkpoint1: #fbbf24;
      --checkpoint1-soft: rgba(251, 191, 36, 0.14);
      --checkpoint2: #c084fc;
      --checkpoint2-soft: rgba(192, 132, 252, 0.14);
      --code-bg: #222a36;
      --blockquote-bg: #1a2232;
      --shadow: 0 2px 14px rgba(0, 0, 0, 0.35);
    }}

    * {{ box-sizing: border-box; }}
    html {{ font-size: var(--base-size); scroll-behavior: smooth; }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, "PingFang TC", "Noto Sans TC", "Microsoft JhengHei", sans-serif;
      line-height: 1.75;
      padding-bottom: 4.5rem;
    }}

    .topbar {{
      background: var(--surface);
      border-bottom: 1px solid var(--border);
      padding: 0.95rem 1.2rem;
    }}
    .topbar-inner {{
      max-width: 980px;
      margin: 0 auto;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 0.75rem;
    }}
    .title-block h1 {{ margin: 0; font-size: 1.22rem; line-height: 1.35; }}
    .meta-line {{ margin-top: 0.25rem; font-size: 0.8rem; color: var(--text-muted); display: flex; flex-wrap: wrap; gap: 0.5rem; }}

    .controls {{ display: flex; flex-wrap: wrap; align-items: center; gap: 0.4rem; }}
    .ctrl-btn {{
      appearance: none;
      border: 1px solid var(--border);
      background: var(--surface-2);
      color: var(--text);
      border-radius: 8px;
      padding: 0.38rem 0.68rem;
      font-size: 0.82rem;
      font-weight: 600;
      cursor: pointer;
      min-height: 36px;
    }}
    .ctrl-btn[aria-pressed="true"] {{
      background: var(--accent-soft);
      border-color: var(--accent);
      color: var(--accent);
    }}

    .tabs-wrap {{
      position: sticky;
      top: 0;
      z-index: 30;
      background: var(--surface);
      border-bottom: 1px solid var(--border);
      box-shadow: var(--shadow);
      padding: 0.48rem 1rem;
    }}
    .tabs {{
      max-width: 980px;
      margin: 0 auto;
      display: flex;
      gap: 0.48rem;
      overflow-x: auto;
      scrollbar-width: none;
    }}
    .tabs::-webkit-scrollbar {{ display: none; }}
    .tab-btn {{
      appearance: none;
      border: 1px solid var(--border);
      background: var(--surface-2);
      color: var(--text-muted);
      border-radius: 999px;
      padding: 0.42rem 0.9rem;
      font-size: 0.86rem;
      font-weight: 600;
      white-space: nowrap;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 0.42rem;
    }}
    .tab-dot {{ width: 8px; height: 8px; border-radius: 50%; background: currentColor; opacity: 0.8; }}
    .tab-btn[aria-selected="true"] {{ color: var(--text); background: var(--accent-soft); border-color: var(--accent); }}
    .tab-btn[data-tab="proposal"][aria-selected="true"] {{ color: var(--proposal); background: var(--proposal-soft); border-color: var(--proposal); }}
    .tab-btn[data-tab="architecture"][aria-selected="true"] {{ color: var(--architecture); background: var(--architecture-soft); border-color: var(--architecture); }}
    .tab-btn[data-tab="checkpoint1"][aria-selected="true"] {{ color: var(--checkpoint1); background: var(--checkpoint1-soft); border-color: var(--checkpoint1); }}
    .tab-btn[data-tab="checkpoint2"][aria-selected="true"] {{ color: var(--checkpoint2); background: var(--checkpoint2-soft); border-color: var(--checkpoint2); }}

    main {{ max-width: 980px; margin: 0 auto; padding: 1.15rem 1rem; }}
    .panel {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 1.4rem 1.6rem;
      margin-bottom: 1.25rem;
      box-shadow: var(--shadow);
    }}
    .panel[hidden] {{ display: none; }}
    .panel-header {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 0.5rem;
      padding-bottom: 0.75rem;
      margin-bottom: 1rem;
      border-bottom: 1px solid var(--border);
    }}
    .badge {{ font-size: 0.82rem; font-weight: 700; padding: 0.24rem 0.7rem; border-radius: 999px; }}
    .badge-proposal {{ color: var(--proposal); background: var(--proposal-soft); }}
    .badge-architecture {{ color: var(--architecture); background: var(--architecture-soft); }}
    .badge-checkpoint1 {{ color: var(--checkpoint1); background: var(--checkpoint1-soft); }}
    .badge-checkpoint2 {{ color: var(--checkpoint2); background: var(--checkpoint2-soft); }}
    .panel-sub {{ font-size: 0.78rem; color: var(--text-muted); font-family: ui-monospace, Menlo, Consolas, monospace; }}

    .toc-box {{
      background: var(--surface-2);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 0.65rem 1rem;
      margin-bottom: 1.2rem;
      font-size: 0.88rem;
    }}
    .toc-box summary {{ font-weight: 700; cursor: pointer; color: var(--text); }}
    .toc-box ul {{ margin: 0.45rem 0 0.2rem; padding-left: 1.25rem; }}
    .toc-box li {{ margin: 0.2rem 0; }}
    .toc-box a {{ text-decoration: none; }}

    .rendered-md h1 {{ font-size: 1.45rem; margin: 0.4rem 0 0.8rem; line-height: 1.35; }}
    .rendered-md h2 {{
      font-size: 1.18rem;
      margin: 1.6rem 0 0.65rem;
      padding-left: 0.6rem;
      border-left: 3px solid var(--accent);
    }}
    .panel[data-page="architecture"] .rendered-md h2 {{ border-left-color: var(--architecture); }}
    .panel[data-page="checkpoint1"] .rendered-md h2 {{ border-left-color: var(--checkpoint1); }}
    .panel[data-page="checkpoint2"] .rendered-md h2 {{ border-left-color: var(--checkpoint2); }}
    .rendered-md h3 {{ font-size: 1.03rem; margin: 1.2rem 0 0.45rem; }}
    .headerlink {{ opacity: 0; margin-left: 0.4rem; text-decoration: none; font-size: 0.85em; color: var(--text-muted); }}
    h1:hover .headerlink, h2:hover .headerlink, h3:hover .headerlink {{ opacity: 0.75; }}

    p {{ margin: 0.6rem 0; }}
    ul, ol {{ margin: 0.5rem 0 0.85rem; padding-left: 1.4rem; }}
    li {{ margin: 0.38rem 0; }}
    blockquote {{
      margin: 0.9rem 0;
      padding: 0.75rem 1rem;
      background: var(--blockquote-bg);
      border-left: 4px solid var(--accent);
      border-radius: 0 10px 10px 0;
    }}
    code {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 0.87em;
      background: var(--code-bg);
      padding: 0.12em 0.38em;
      border-radius: 5px;
    }}
    pre {{
      background: var(--code-bg);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 0.85rem 1rem;
      overflow-x: auto;
      line-height: 1.5;
    }}
    pre code {{ background: transparent; padding: 0; }}
    .raw-md {{ font-size: 0.84rem; white-space: pre-wrap; word-break: break-word; }}
    a {{ color: var(--accent); text-underline-offset: 2px; word-break: break-word; }}

    .table-wrap {{
      width: 100%;
      overflow-x: auto;
      margin: 0.85rem 0 1.1rem;
      border: 1px solid var(--border);
      border-radius: 10px;
      background: var(--surface);
    }}
    table {{ width: 100%; border-collapse: collapse; font-size: 0.88rem; line-height: 1.55; min-width: 520px; }}
    th, td {{ padding: 0.55rem 0.75rem; border-bottom: 1px solid var(--border); text-align: left; vertical-align: top; }}
    th {{ background: var(--surface-2); font-weight: 700; }}
    tr:last-child td {{ border-bottom: none; }}

    .mermaid-wrap {{
      background: var(--surface-2);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 1rem;
      margin: 1rem 0;
      overflow-x: auto;
      text-align: center;
    }}
    .mermaid {{ min-width: 320px; }}
    .math-block {{ margin: 0.9rem 0; overflow-x: auto; text-align: center; }}

    .back-top {{
      position: fixed;
      right: 1rem;
      bottom: 1rem;
      z-index: 40;
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text);
      border-radius: 999px;
      padding: 0.55rem 0.9rem;
      font-size: 0.84rem;
      font-weight: 600;
      box-shadow: var(--shadow);
      cursor: pointer;
      opacity: 0;
      pointer-events: none;
      transition: opacity 0.2s ease;
    }}
    .back-top.visible {{ opacity: 1; pointer-events: auto; }}

    @media (max-width: 640px) {{
      .panel {{ padding: 1rem 0.95rem; }}
    }}
    @media print {{
      .topbar .controls, .tabs-wrap, .back-top, .toc-box {{ display: none !important; }}
      .panel {{ display: block !important; box-shadow: none; border: none; padding: 0; page-break-after: always; }}
      body {{ background: #fff; color: #000; padding-bottom: 0; }}
    }}
  </style>
</head>
<body>
  <header class="topbar">
    <div class="topbar-inner">
      <div class="title-block">
        <h1>Linux MGLRU 碩士論文企劃書與系統架構設計</h1>
        <div class="meta-line">
          <span>專案：<code>dynamic-reclaim</code></span>
          <span>·</span>
          <span>2026-12-03 (Checkpoint 2 通用易讀版)</span>
        </div>
      </div>
      <div class="controls" aria-label="閱讀設定">
        <button class="ctrl-btn" id="rawToggle" type="button" aria-pressed="false" title="切換渲染檢視或原始 Markdown 語法">原始 MD</button>
        <button class="ctrl-btn" id="fontDec" type="button" title="縮小字體">A-</button>
        <button class="ctrl-btn" id="fontInc" type="button" title="放大字體">A+</button>
        <button class="ctrl-btn" id="themeToggle" type="button" title="切換深色／淺色模式">主題</button>
        <button class="ctrl-btn" id="printBtn" type="button" title="列印或存成 PDF">列印</button>
      </div>
    </div>
  </header>

  <nav class="tabs-wrap" aria-label="文件切換">
    <div class="tabs" role="tablist">
{tabs_html}
      <button class="tab-btn" role="tab" data-tab="all" aria-selected="false" type="button">
        <span class="tab-dot"></span>全部展開
      </button>
    </div>
  </nav>

  <main>
{panels_joined}
  </main>

  <button class="back-top" id="backTop" type="button" aria-label="回到頂部">↑ 頂部</button>

  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js" crossorigin="anonymous"></script>
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js" crossorigin="anonymous"></script>
  <script type="module">
    const tabs = Array.from(document.querySelectorAll('.tab-btn'));
    const panels = Array.from(document.querySelectorAll('main .panel'));
    const validTabs = new Set(['proposal', 'architecture', 'checkpoint1', 'checkpoint2', 'all']);

    function selectTab(name, scrollTop) {{
      const target = validTabs.has(name) ? name : 'proposal';
      tabs.forEach(btn => btn.setAttribute('aria-selected', String(btn.dataset.tab === target)));
      panels.forEach(p => {{
        p.hidden = !(target === 'all' || p.dataset.page === target);
      }});
      if (history.replaceState) history.replaceState(null, '', '#' + target);
      if (scrollTop) window.scrollTo({{ top: 0, behavior: 'smooth' }});
      requestAnimationFrame(() => renderMermaid(currentTheme()));
    }}

    // Raw Markdown vs Rendered view toggle
    const rawBtn = document.getElementById('rawToggle');
    let showRaw = false;
    rawBtn.addEventListener('click', () => {{
      showRaw = !showRaw;
      rawBtn.setAttribute('aria-pressed', String(showRaw));
      rawBtn.textContent = showRaw ? '渲染檢視' : '原始 MD';
      document.querySelectorAll('.rendered-md').forEach(el => {{ el.hidden = showRaw; }});
      document.querySelectorAll('.toc-box').forEach(el => {{ el.hidden = showRaw; }});
      document.querySelectorAll('.raw-md').forEach(el => {{ el.hidden = !showRaw; }});
      if (!showRaw) requestAnimationFrame(() => renderMermaid(currentTheme()));
    }});

    // Theme + Mermaid rendering (only render visible panels to avoid NaN SVG transform on display:none)
    const root = document.documentElement;
    const themeBtn = document.getElementById('themeToggle');
    let mermaidMod = null;

    function currentTheme() {{
      return root.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
    }}

    async function renderMermaid(theme) {{
      if (showRaw) return;
      if (!mermaidMod) {{
        try {{
          const m = await import('https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs');
          mermaidMod = m.default;
        }} catch (e) {{
          return;
        }}
      }}
      const visibleNodes = Array.from(document.querySelectorAll('.mermaid')).filter(n => {{
        const panel = n.closest('.panel');
        return panel && !panel.hidden;
      }});
      if (!visibleNodes.length) return;
      visibleNodes.forEach(n => {{
        n.removeAttribute('data-processed');
        n.textContent = n.dataset.mermaid || n.textContent;
      }});
      mermaidMod.initialize({{
        startOnLoad: false,
        theme: theme === 'dark' ? 'dark' : 'default',
        securityLevel: 'loose',
      }});
      try {{
        await mermaidMod.run({{ nodes: visibleNodes }});
      }} catch (e) {{
        console.error('Mermaid render error:', e);
      }}
    }}

    function applyTheme(theme) {{
      if (theme === 'dark' || theme === 'light') {{
        root.setAttribute('data-theme', theme);
        themeBtn.textContent = theme === 'dark' ? '淺色' : '深色';
        requestAnimationFrame(() => renderMermaid(theme));
      }}
    }}

    const savedTheme = localStorage.getItem('dr-docs-theme');
    const sysDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
    applyTheme(savedTheme || (sysDark ? 'dark' : 'light'));

    tabs.forEach(btn => btn.addEventListener('click', () => selectTab(btn.dataset.tab, true)));
    selectTab((location.hash || '#proposal').replace('#', ''), false);
    window.addEventListener('hashchange', () => selectTab((location.hash || '#proposal').replace('#', ''), false));

    themeBtn.addEventListener('click', () => {{
      const cur = root.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
      const next = cur === 'dark' ? 'light' : 'dark';
      localStorage.setItem('dr-docs-theme', next);
      applyTheme(next);
    }});

    // Font size
    let fontSize = parseInt(localStorage.getItem('dr-docs-font') || '16', 10);
    if (isNaN(fontSize) || fontSize < 14 || fontSize > 20) fontSize = 16;
    function applyFont(sz) {{
      fontSize = Math.min(20, Math.max(14, sz));
      root.style.setProperty('--base-size', fontSize + 'px');
      localStorage.setItem('dr-docs-font', String(fontSize));
    }}
    applyFont(fontSize);
    document.getElementById('fontDec').addEventListener('click', () => applyFont(fontSize - 1));
    document.getElementById('fontInc').addEventListener('click', () => applyFont(fontSize + 1));
    document.getElementById('printBtn').addEventListener('click', () => window.print());

    // KaTeX auto-render after defer scripts finish
    window.addEventListener('load', () => {{
      if (typeof window.renderMathInElement === 'function') {{
        window.renderMathInElement(document.body, {{
          delimiters: [
            {{ left: '$$', right: '$$', display: true }},
            {{ left: '$', right: '$', display: false }},
          ],
          throwOnError: false,
        }});
      }}
    }});

    // Back to top
    const backTop = document.getElementById('backTop');
    window.addEventListener('scroll', () => {{
      backTop.classList.toggle('visible', window.scrollY > 360);
    }}, {{ passive: true }});
    backTop.addEventListener('click', () => window.scrollTo({{ top: 0, behavior: 'smooth' }}));
  </script>
</body>
</html>
"""


def main() -> None:
    pages_data = [render_page_html(p) for p in PAGES]
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(build_html(pages_data), encoding="utf-8")
    print(f"Generated {OUT_PATH} ({OUT_PATH.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
