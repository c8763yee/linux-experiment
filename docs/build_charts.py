#!/usr/bin/env python3
"""Generate theme-aware SVG performance comparison charts from Exp 1–Exp 6 CSVs."""
from __future__ import annotations

import csv
import html
import math
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CHARTS_DIR = ROOT / "docs" / "site" / "charts"

PALETTE = {
    "classic_lru": "#334155",
    "base": "#64748b",
    "0006": "#d97706",
    "0006_p3": "#0284c7",
    "split_0006": "#7c3aed",
    "split_0006_p3": "#059669",
    "alert": "#e11d48",
}

SVG_STYLE = """
  <style>
    .chart-svg {
      --c-bg: #ffffff;
      --c-surface: #f8fafc;
      --c-text: #1b2230;
      --c-muted: #596579;
      --c-grid: #e2e8f0;
      --c-axis: #94a3b8;
      --c-border: #dfe4ec;
      --c-badge-bg: #fff1f2;
      --c-badge-fg: #be123c;
      font-family: -apple-system, BlinkMacSystemFont, "PingFang TC", "Noto Sans TC", "Microsoft JhengHei", sans-serif;
    }
    @media (prefers-color-scheme: dark) {
      .chart-svg {
        --c-bg: #161b22;
        --c-surface: #1f2630;
        --c-text: #e6edf3;
        --c-muted: #9ba7b4;
        --c-grid: #2c3543;
        --c-axis: #64748b;
        --c-border: #303a49;
        --c-badge-bg: #3b121f;
        --c-badge-fg: #fda4af;
      }
    }
    .c-bg { fill: var(--c-bg); }
    .c-panel { fill: var(--c-surface); stroke: var(--c-border); stroke-width: 1; }
    .c-title { fill: var(--c-text); font-size: 15px; font-weight: 700; }
    .c-sub { fill: var(--c-muted); font-size: 11.5px; }
    .c-panel-title { fill: var(--c-text); font-size: 12.5px; font-weight: 700; }
    .c-axis-lbl { fill: var(--c-muted); font-size: 10.5px; }
    .c-tick { fill: var(--c-muted); font-size: 10px; font-variant-numeric: tabular-nums; }
    .c-val { fill: var(--c-text); font-size: 9.5px; font-weight: 700; font-variant-numeric: tabular-nums; }
    .c-val-muted { fill: var(--c-muted); font-size: 9px; font-variant-numeric: tabular-nums; }
    .c-grid { stroke: var(--c-grid); stroke-width: 1; }
    .c-axis { stroke: var(--c-axis); stroke-width: 1.2; }
    .c-whisker { stroke: var(--c-text); stroke-width: 1.25; stroke-opacity: 0.72; }
    .c-ref { stroke: #0f766e; stroke-width: 1.4; stroke-dasharray: 5 4; }
    .c-ref-warn { stroke: #e11d48; stroke-width: 1.4; stroke-dasharray: 5 4; }
    .c-ref-lbl { fill: #0f766e; font-size: 10px; font-weight: 700; }
    .c-ref-warn-lbl { fill: #e11d48; font-size: 10px; font-weight: 700; }
    .c-note { fill: var(--c-muted); font-size: 10.5px; }
    .c-badge-rect { fill: var(--c-badge-bg); stroke: #e11d48; stroke-width: 0.9; }
    .c-badge-txt { fill: var(--c-badge-fg); font-size: 9.5px; font-weight: 700; }
  </style>
"""


def esc(text: object) -> str:
    return html.escape(str(text), quote=True)


def load_ok_rows(rel_path: str) -> list[dict[str, str]]:
    path = ROOT / rel_path
    with path.open(encoding="utf-8") as f:
        return [r for r in csv.DictReader(f) if r.get("status", "ok") == "ok"]


def stats_summary(vals: list[float]) -> tuple[float, float, float]:
    """Return (median, min, max)."""
    return statistics.median(vals), min(vals), max(vals)


def fmt_rate(val: float) -> str:
    if val >= 10_000_000:
        return f"{val / 1e6:.1f}M"
    if val >= 1_000_000:
        return f"{val / 1e6:.2f}M"
    if val >= 10_000:
        return f"{val / 1e3:.1f}k"
    if val >= 1_000:
        return f"{val / 1e3:.2f}k"
    return f"{val:.0f}"


def fmt_pct(val: float) -> str:
    if val >= 1000:
        return f"{val:,.0f}%"
    if val >= 100:
        return f"{val:.0f}%"
    if val >= 10:
        return f"{val:.1f}%"
    return f"{val:.1f}%"


def log_y(val: float, y_min_exp: float, y_max_exp: float, top: float, bottom: float) -> float:
    lo = 10.0 ** y_min_exp
    hi = 10.0 ** y_max_exp
    clamped = max(lo, min(hi, val))
    frac = (math.log10(clamped) - y_min_exp) / (y_max_exp - y_min_exp)
    return bottom - frac * (bottom - top)


def lin_y(val: float, y_min: float, y_max: float, top: float, bottom: float) -> float:
    clamped = max(y_min, min(y_max, val))
    frac = (clamped - y_min) / (y_max - y_min)
    return bottom - frac * (bottom - top)


def render_whisker(cx: float, y_lo: float, y_hi: float, cap_w: float = 4.0) -> str:
    top_y = min(y_lo, y_hi)
    bot_y = max(y_lo, y_hi)
    if bot_y - top_y < 1.5:
        return ""
    return (
        f'<line class="c-whisker" x1="{cx:.1f}" y1="{top_y:.1f}" x2="{cx:.1f}" y2="{bot_y:.1f}"/>'
        f'<line class="c-whisker" x1="{cx - cap_w:.1f}" y1="{top_y:.1f}" x2="{cx + cap_w:.1f}" y2="{top_y:.1f}"/>'
        f'<line class="c-whisker" x1="{cx - cap_w:.1f}" y1="{bot_y:.1f}" x2="{cx + cap_w:.1f}" y2="{bot_y:.1f}"/>'
    )


def render_legend(items: list[tuple[str, str]], x: float, y: float, step: float = 148.0) -> str:
    parts = []
    cur_x = x
    for label, color in items:
        parts.append(
            f'<rect x="{cur_x:.1f}" y="{y - 9:.1f}" width="11" height="11" rx="2.5" fill="{color}"/>'
            f'<text class="c-axis-lbl" x="{cur_x + 15:.1f}" y="{y:.1f}">{esc(label)}</text>'
        )
        cur_x += step
    return "".join(parts)


def wrap_svg(width: int, height: int, title: str, body: str) -> str:
    return (
        f'<svg class="chart-svg" xmlns="http://www.w3.org/2000/svg" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{esc(title)}">\n'
        f"  <title>{esc(title)}</title>\n"
        f"{SVG_STYLE}\n"
        f'  <rect class="c-bg" x="0" y="0" width="{width}" height="{height}" rx="10"/>\n'
        f"{body}\n"
        f"</svg>\n"
    )


def build_exp1_chart() -> dict:
    """Exp 1: Cold-start (prewarm=0s) vs 30s Steady State across 6.17 & 7.4 on bare metal."""
    rows_617 = load_ok_rows("results/exp1_steady/bm_v617/runs.csv")
    rows_74 = load_ok_rows("results/exp1_steady/bm_v74/runs.csv")
    rows_oracle = load_ok_rows("results/exp3_oracle/bm_stage2/runs.csv")

    oracle_vals = [
        float(r["anon_accesses_s"])
        for r in rows_oracle
        if r["mode"] == "oracle_64m" and float(r["ratio_r"]) == 1.25 and int(r["swappiness"]) == 60
    ]
    oracle_med = statistics.median(oracle_vals)

    groups: dict[tuple[str, str], list[float]] = defaultdict(list)
    for r in rows_617 + rows_74:
        if r["observer"] == "stock" and int(r["swappiness"]) == 60:
            groups[(r["kernel_label"], r["prewarm_s"])].append(float(r["anon_accesses_s"]))

    kernels = [
        ("6.17-base", "Linux 6.17 原版", "n=10"),
        ("6.17-0006", "6.17 感測修復", "n=10"),
        ("7.4-base", "7.4-rc3 原版", "n=10"),
        ("7.4-fg", "7.4-rc3 細粒度", "n=10"),
    ]
    kernel_display = {k_id: k_lbl for k_id, k_lbl, _ in kernels}
    w, h = 880, 388
    pl, pt, pr, pb = 78, 84, 848, 305
    y_min_e, y_max_e = 4.0, 8.0  # 10k .. 100M

    els: list[str] = [
        f'<text class="c-title" x="28" y="30">{esc("Exp 1｜冷啟動（未預熱 0s）與 30 秒穩態實體機對比（sw=60 純量測組，對數尺度）")}</text>',
        f'<text class="c-sub" x="28" y="49">{esc("實體 NVMe 下 6.17 原版於 sw=60 呈雙穩態（8/10 存活 34.8M /s），感測修復（8/10 崩潰 51.9k /s，降 671×）與 7.4-rc3 細粒度（49.7k /s）仍陷飢餓")}</text>',
        render_legend([
            ("冷啟動（未預熱 0s）", PALETTE["0006"]),
            ("30 秒穩態（預熱 3s）", PALETTE["alert"]),
        ], 28, 70, step=205),
        f'<rect class="c-panel" x="{pl}" y="{pt}" width="{pr - pl}" height="{pb - pt}" rx="4"/>',
    ]

    for exp in range(4, 9):
        y = log_y(10.0 ** exp, y_min_e, y_max_e, pt, pb)
        lbl = {4: "10k", 5: "100k", 6: "1M", 7: "10M", 8: "100M"}[exp]
        els.append(f'<line class="c-grid" x1="{pl}" y1="{y:.1f}" x2="{pr}" y2="{y:.1f}"/>')
        els.append(f'<text class="c-tick" x="{pl - 8}" y="{y + 3.5:.1f}" text-anchor="end">{lbl}</text>')

    oy = log_y(oracle_med, y_min_e, y_max_e, pt, pb)
    els.append(f'<line class="c-ref" x1="{pl}" y1="{oy:.1f}" x2="{pr}" y2="{oy:.1f}"/>')
    els.append(f'<text class="c-ref-lbl" x="{pr - 6}" y="{oy - 5:.1f}" text-anchor="end">Oracle ({fmt_rate(oracle_med)} /s)</text>')
    els.append(f'<text class="c-axis-lbl" transform="rotate(-90 22 {(pt + pb) / 2:.1f})" x="22" y="{(pt + pb) / 2:.1f}" text-anchor="middle">匿名工作集吞吐量 (accesses/s, log10, ↑ higher is better)</text>')

    slot_w = (pr - pl) / len(kernels)
    bar_w = 42.0
    gap = 12.0
    summary_lines = ["Exp 1 實體機 (sw=60 無期間 stat 幹擾對照組):"]
    for idx, (k_id, k_lbl, n_lbl) in enumerate(kernels):
        gx = pl + (idx + 0.5) * slot_w
        els.append(f'<text class="c-axis-lbl" x="{gx:.1f}" y="{pb + 18}" text-anchor="middle">{esc(k_lbl)}</text>')
        els.append(f'<text class="c-val-muted" x="{gx:.1f}" y="{pb + 32}" text-anchor="middle">{esc(n_lbl)}</text>')
        for j, (pw, color) in enumerate([("0.0", PALETTE["0006"]), ("3.0", PALETTE["alert"])]):
            med, lo, hi = stats_summary(groups[(k_id, pw)])
            summary_lines.append(f"  {kernel_display[k_id]} prewarm={pw}s: med={med:.1f} min={lo:.1f} max={hi:.1f}")
            cx = gx + (j - 0.5) * (bar_w + gap)
            bx = cx - bar_w / 2
            by = log_y(med, y_min_e, y_max_e, pt, pb)
            bh = max(1.0, pb - by)
            els.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" rx="3" fill="{color}" fill-opacity="0.88"/>')
            y_lo = log_y(lo, y_min_e, y_max_e, pt, pb)
            y_hi = log_y(hi, y_min_e, y_max_e, pt, pb)
            els.append(render_whisker(cx, y_lo, y_hi))
            lbl_y = min(y_hi, by) - 5.0
            els.append(f'<text class="c-val" x="{cx:.1f}" y="{max(pt + 11, lbl_y):.1f}" text-anchor="middle">{fmt_rate(med)}</text>')

    els.append(f'<text class="c-note" x="28" y="362">資料來源：results/exp1_steady/bm_v617/runs.csv、bm_v74/runs.csv（sw=60 stock，各 n=10）；誤差線為 min–max 完整區間。</text>')
    els.append(f'<text class="c-note" x="28" y="378">補充實測：sw=100 穩態下 6.17 原版僅 4/10 存活、感測修復 0/10 全崩（47.4k /s）；7.4 原版 pw=3 開 flush-50ms 則 10/10 崩至 42.6k /s（降 46×）。</text>')
    return {
        "id": "exp1_coldstart_vs_steady",
        "title": "Exp 1｜冷啟動與 30 秒穩態實體機對比",
        "caption": "在實體機 sw=60 純量測下，6.17 原版靠雙穩態維持 8/10 存活（34.8M /s），一旦補上檔案重讀感測修復（8/10 崩至 51.9k /s，降 671×）或換上 7.4-rc3 細粒度回饋（49.7k /s），熱匿名仍於 30 秒穩態顯著飢餓。",
        "caveat": "誤差線代表各組完整 min–max 實測區間（實體機 8 核 nosmt + NVMe swapfile，每組 n=10）；Oracle 參考線取自實體機 Exp 3 r=1.25 @ sw=60（47.7M /s）。",
        "pages": ["charts", "outline", "proposal", "checkpoint1", "checkpoint6"],
        "svg": wrap_svg(w, h, "Exp 1 冷啟動與 30 秒穩態實體機對比", "\n".join(els)),
        "raw_summary": "\n".join(summary_lines),
    }


def build_exp2_chart() -> dict:
    """Exp 2: Bare-metal bidirectional 3-arm causal shielding across (sw, rs)."""
    rows_s2 = load_ok_rows("results/exp2_pid_diag/bm_stage2/runs.csv")
    rows_ai = load_ok_rows("results/exp2_pid_diag/bm_anon_ignore/runs.csv")
    groups: dict[tuple[int, int, str], list[float]] = defaultdict(list)
    for r in rows_s2:
        arm = "pi_file" if r["pid_ignore_file_type_ctrl"] == "1" else "both"
        groups[(int(r["swappiness"]), int(r["recheck_shadow"]), arm)].append(float(r["anon_accesses_s"]))
    for r in rows_ai:
        if r["pid_ignore_anon_type_ctrl"] == "1":
            groups[(int(r["swappiness"]), int(r["recheck_shadow"]), "pi_anon")].append(float(r["anon_accesses_s"]))

    combos = [(sw, rs) for sw in (30, 60, 100, 150) for rs in (0, 1)]
    w, h = 920, 400
    pl, pt, pr, pb = 76, 86, 892, 320
    y_min_e, y_max_e = 4.0, 8.0

    els: list[str] = [
        f'<text class="c-title" x="28" y="30">{esc("Exp 2｜實體機雙向三臂訊號封鎖因果驗證（診斷儀表核心，120 筆，n=5／柱，對數尺度）")}</text>',
        f'<text class="c-sub" x="28" y="49">{esc("實體機 100% 重現對稱因果：封鎖檔案訊號使 8/8 組全數恢復 44.6M–46.0M /s（pswpin 降 96.6%）；反向封鎖匿名訊號使 8/8 組全面崩至 41.9k–44.1k /s")}</text>',
        render_legend([
            ("原始雙向回饋", PALETTE["base"]),
            ("封鎖檔案訊號（僅留匿名）", PALETTE["0006_p3"]),
            ("封鎖匿名訊號（僅留檔案）", PALETTE["alert"]),
        ], 28, 71, step=240),
        f'<rect class="c-panel" x="{pl}" y="{pt}" width="{pr - pl}" height="{pb - pt}" rx="4"/>',
    ]

    for exp in range(4, 9):
        y = log_y(10.0 ** exp, y_min_e, y_max_e, pt, pb)
        lbl = {4: "10k", 5: "100k", 6: "1M", 7: "10M", 8: "100M"}[exp]
        els.append(f'<line class="c-grid" x1="{pl}" y1="{y:.1f}" x2="{pr}" y2="{y:.1f}"/>')
        els.append(f'<text class="c-tick" x="{pl - 8}" y="{y + 3.5:.1f}" text-anchor="end">{lbl}</text>')
    els.append(f'<text class="c-axis-lbl" transform="rotate(-90 22 {(pt + pb) / 2:.1f})" x="22" y="{(pt + pb) / 2:.1f}" text-anchor="middle">匿名工作集吞吐量 (accesses/s, log10, ↑ higher is better)</text>')

    slot_w = (pr - pl) / len(combos)
    bar_w = 21.0
    gap = 4.0
    arm_display = {
        "both": "原始雙向回饋",
        "pi_file": "封鎖檔案訊號",
        "pi_anon": "封鎖匿名訊號",
    }
    summary_lines = ["Exp 2 實體機 (120 runs, n=5/cell):"]
    for idx, (sw, rs) in enumerate(combos):
        rs_lbl = "含修復" if rs == 1 else "原感測"
        gx = pl + (idx + 0.5) * slot_w
        els.append(f'<text class="c-axis-lbl" x="{gx:.1f}" y="{pb + 18}" text-anchor="middle">sw={sw}</text>')
        els.append(f'<text class="c-val-muted" x="{gx:.1f}" y="{pb + 31}" text-anchor="middle">{rs_lbl}</text>')
        for j, (arm, color) in enumerate([("both", PALETTE["base"]), ("pi_file", PALETTE["0006_p3"]), ("pi_anon", PALETTE["alert"])]):
            med, lo, hi = stats_summary(groups[(sw, rs, arm)])
            summary_lines.append(f"  sw={sw} {rs_lbl} {arm_display[arm]}: med={med:.1f} min={lo:.1f} max={hi:.1f}")
            cx = gx + (j - 1) * (bar_w + gap)
            bx = cx - bar_w / 2
            by = log_y(med, y_min_e, y_max_e, pt, pb)
            bh = max(1.0, pb - by)
            els.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" rx="2.5" fill="{color}" fill-opacity="0.88"/>')
            # Stagger value labels slightly vertically on dense bars so arms never collide
            y_off = -4.0
            if j == 0 and med > 1e6:
                lbl_y = max(pt + 11, by - 5.0)
            else:
                lbl_y = max(pt + 11, by + y_off)
            if j == 1:
                lbl_y = pt + 14 if by < pt + 22 else by - 5.0
            els.append(f'<text class="c-val" x="{cx:.1f}" y="{lbl_y:.1f}" text-anchor="middle">{fmt_rate(med)}</text>')

    els.append(f'<text class="c-note" x="28" y="382">資料來源：results/exp2_pid_diag/bm_stage2/runs.csv（80 筆）與 bm_anon_ignore/runs.csv（40 筆）。各柱顯示實體機中位數（n=5）。</text>')
    return {
        "id": "exp2_symmetric_causality",
        "title": "Exp 2｜實體機雙向三臂訊號封鎖因果驗證",
        "caption": "正向封鎖檔案重讀訊號後，8/8 組測試設定於實體機立即恢復 44.6M–46.0M /s（最高 1,013×，pswpin 降 96.6%）；反向封鎖匿名重讀訊號則連原本撐在高模態的 sw=30/60 組別也全數崩至 41.9k–44.1k /s。",
        "caveat": "使用實體機診斷儀表核心實測。正式否證閘門判定類型選擇具雙向因果效應，但拒絕將「比例控制器對容量斷崖失明」視為唯一普遍機制。",
        "pages": ["charts", "proposal", "checkpoint2", "checkpoint6"],
        "svg": wrap_svg(w, h, "Exp 2 實體機雙向三臂訊號封鎖因果驗證", "\n".join(els)),
        "raw_summary": "\n".join(summary_lines),
    }


def build_exp3_chart() -> dict:
    """Exp 3: Bare-metal complementary failure across file ratios r in [0.9, 2.0] at sw=60."""
    rows = [r for r in load_ok_rows("results/exp3_oracle/bm_stage2/runs.csv") if int(r["swappiness"]) == 60]
    g: dict[tuple[str, float], list[tuple[float, float]]] = defaultdict(list)
    for r in rows:
        g[(r["mode"], float(r["ratio_r"]))].append((float(r["anon_accesses_s"]), float(r["file_mib_s"])))

    ratios = [0.9, 1.05, 1.25, 1.5, 2.0]
    modes = [("default", "原版 MGLRU", PALETTE["base"]), ("0006", "感測對帳修復", PALETTE["0006"]), ("split_0006", "檔案放置分流", PALETTE["split_0006"])]
    anon_pct: dict[tuple[str, float], float] = {}
    file_pct: dict[tuple[str, float], float] = {}
    summary_lines = ["Exp 3 實體機 (sw=60, % of Oracle):"]
    for rv in ratios:
        oa = statistics.median(v[0] for v in g[("oracle_64m", rv)])
        of = statistics.median(v[1] for v in g[("oracle_64m", rv)])
        for m, lbl, _ in modes:
            a = statistics.median(v[0] for v in g[(m, rv)]) / oa * 100.0
            f_ = statistics.median(v[1] for v in g[(m, rv)]) / of * 100.0
            anon_pct[(m, rv)] = a
            file_pct[(m, rv)] = f_
            summary_lines.append(f"  r={rv} {lbl}: anon={a:.2f}% file={f_:.2f}%")

    w, h = 920, 405
    pl1, pr1 = 64, 444
    pl2, pr2 = 514, 894
    pt, pb = 92, 326

    els: list[str] = [
        f'<text class="c-title" x="28" y="30">{esc("Exp 3｜實體機跨檔案倍率 r ∈ [0.9, 2.0] 之「互補性失效」（相對 Oracle %，sw=60）")}</text>',
        f'<text class="c-sub" x="28" y="49">{esc("沒有現成單一策略能通過全掃描雙 90% 門檻：原版與感測修復在 r ≤ 1.25 殺死匿名（0.09%–0.23%）；檔案分流在 r ≥ 1.5 翻船（36.9% / 0.21%）")}</text>',
        render_legend([(lbl, col) for _, lbl, col in modes], 28, 72, step=165),
        f'<rect class="c-panel" x="{pl1}" y="{pt}" width="{pr1 - pl1}" height="{pb - pt}" rx="4"/>',
        f'<rect class="c-panel" x="{pl2}" y="{pt}" width="{pr2 - pl2}" height="{pb - pt}" rx="4"/>',
        f'<text class="c-panel-title" x="{(pl1 + pr1) / 2:.1f}" y="{pt - 10}" text-anchor="middle">匿名工作集吞吐（% of Oracle，↑ higher is better）</text>',
        f'<text class="c-panel-title" x="{(pl2 + pr2) / 2:.1f}" y="{pt - 10}" text-anchor="middle">檔案循序吞吐（% of Oracle，↑ higher is better）</text>',
    ]

    # Left panel: 0..120%
    for tick in (0, 30, 60, 90, 120):
        y = lin_y(tick, 0, 120, pt, pb)
        els.append(f'<line class="c-grid" x1="{pl1}" y1="{y:.1f}" x2="{pr1}" y2="{y:.1f}"/>')
        els.append(f'<text class="c-tick" x="{pl1 - 6}" y="{y + 3.5:.1f}" text-anchor="end">{tick}%</text>')
    y90_1 = lin_y(90, 0, 120, pt, pb)
    els.append(f'<line class="c-ref" x1="{pl1}" y1="{y90_1:.1f}" x2="{pr1}" y2="{y90_1:.1f}"/>')
    els.append(f'<text class="c-ref-lbl" x="{pl1 + 6}" y="{y90_1 - 4:.1f}">90% 達標線</text>')

    # Right panel: 0..235%
    for tick in (0, 50, 100, 150, 200):
        y = lin_y(tick, 0, 235, pt, pb)
        els.append(f'<line class="c-grid" x1="{pl2}" y1="{y:.1f}" x2="{pr2}" y2="{y:.1f}"/>')
        els.append(f'<text class="c-tick" x="{pl2 - 6}" y="{y + 3.5:.1f}" text-anchor="end">{tick}%</text>')
    y90_2 = lin_y(90, 0, 235, pt, pb)
    els.append(f'<line class="c-ref" x1="{pl2}" y1="{y90_2:.1f}" x2="{pr2}" y2="{y90_2:.1f}"/>')
    els.append(f'<text class="c-ref-lbl" x="{pr2 - 6}" y="{y90_2 - 4:.1f}" text-anchor="end">90% 達標線</text>')

    slot1 = (pr1 - pl1) / len(ratios)
    slot2 = (pr2 - pl2) / len(ratios)
    bw = 19.0
    gap = 3.0
    for idx, rv in enumerate(ratios):
        r_lbl = f"r={rv}"
        gx1 = pl1 + (idx + 0.5) * slot1
        gx2 = pl2 + (idx + 0.5) * slot2
        els.append(f'<text class="c-axis-lbl" x="{gx1:.1f}" y="{pb + 18}" text-anchor="middle">{r_lbl}</text>')
        els.append(f'<text class="c-axis-lbl" x="{gx2:.1f}" y="{pb + 18}" text-anchor="middle">{r_lbl}</text>')
        for j, (m, _, col) in enumerate(modes):
            cx1 = gx1 + (j - 1) * (bw + gap)
            val1 = anon_pct[(m, rv)]
            y1 = lin_y(val1, 0, 120, pt, pb)
            bh1 = max(1.0, pb - y1)
            els.append(f'<rect x="{cx1 - bw / 2:.1f}" y="{y1:.1f}" width="{bw:.1f}" height="{bh1:.1f}" rx="2" fill="{col}" fill-opacity="0.88"/>')
            els.append(f'<text class="c-val" x="{cx1:.1f}" y="{max(pt + 10, y1 - 4):.1f}" text-anchor="middle">{val1:.0f}%</text>')

            cx2 = gx2 + (j - 1) * (bw + gap)
            val2 = file_pct[(m, rv)]
            capped = min(val2, 222.0)
            y2 = lin_y(capped, 0, 235, pt, pb)
            bh2 = max(1.0, pb - y2)
            els.append(f'<rect x="{cx2 - bw / 2:.1f}" y="{y2:.1f}" width="{bw:.1f}" height="{bh2:.1f}" rx="2" fill="{col}" fill-opacity="0.88"/>')
            if val2 > 235:
                els.append(f'<text class="c-badge-txt" x="{cx2:.1f}" y="{y2 - 4:.1f}" text-anchor="middle">~{val2 / 1000:.0f}k%</text>')
            else:
                els.append(f'<text class="c-val" x="{cx2:.1f}" y="{max(pt + 10, y2 - 4):.1f}" text-anchor="middle">{val2:.0f}%</text>')

    els.append(f'<text class="c-note" x="28" y="384">資料來源：results/exp3_oracle/bm_stage2/runs.csv（n=5／格）。註：r=0.9 時原版與感測修復皆踢出匿名頁留住整檔（17,377% / 17,335%），匿名僅 0.23% 不及格。</text>')
    return {
        "id": "exp3_complementary_failure",
        "title": "Exp 3｜實體機跨檔案倍率之互補性失效",
        "caption": "在實體機上原版 MGLRU 與感測修復在 r ≤ 1.25 皆徹底犧牲熱匿名工作集（0.09%–0.23% Oracle）；檔案放置分流雖在 r ≤ 1.25 雙贏（103.8%–106.7% 匿名、131%–230% 檔案），卻於 r ≥ 1.50 使匿名墜落至 36.9% / 0.21%。",
        "caveat": "兩軸皆以雙指標 ≥90% Oracle 為目標（↑ higher is better）。右圖在 r=0.9 對超出 235% 的原版（17,377%）與感測對帳修復（17,335%）以截斷標註處理，以便其餘 r=1.05–2.0 的 85%–230% 差異清楚可讀。",
        "pages": ["charts", "outline", "proposal", "checkpoint2", "checkpoint6"],
        "svg": wrap_svg(w, h, "Exp 3 實體機跨檔案倍率互補性失效", "\n".join(els)),
        "raw_summary": "\n".join(summary_lines),
    }


def build_exp4_stage3_chart() -> dict:
    """Exp 4 Stage 3 bare-metal frozen 6.17-p3v5b (175 runs): 2x2 ablation across r (sw=60) and sw (r=1.25)."""
    rows4 = load_ok_rows("results/exp4_pillar3/bm_stage3_v5b/runs.csv")
    rows3 = load_ok_rows("results/exp3_oracle/bm_stage2/runs.csv")
    g: dict[tuple[str, float, int], list[tuple[float, float]]] = defaultdict(list)
    for r in rows3:
        if r["mode"] == "oracle_64m":
            g[(r["mode"], float(r["ratio_r"]), int(r["swappiness"]))].append((float(r["anon_accesses_s"]), float(r["file_mib_s"])))
    for r in rows4:
        g[(r["mode"], float(r["ratio_r"]), int(r["swappiness"]))].append((float(r["anon_accesses_s"]), float(r["file_mib_s"])))

    modes = [
        ("0006", "感測對帳修復", PALETTE["0006"]),
        ("0006_p3", "控制保護", PALETTE["0006_p3"]),
        ("split_0006", "檔案放置分流", PALETTE["split_0006"]),
        ("split_0006_p3", "正交雙機制（分流＋控制）", PALETTE["split_0006_p3"]),
    ]

    w, h = 920, 412
    pl1, pr1 = 62, 512
    pl2, pr2 = 570, 896
    pt, pb = 94, 332

    els: list[str] = [
        f'<text class="c-title" x="28" y="30">{esc("Exp 4｜實體機凍結版 2×2 正交消融（6.17-p3v5b Stage 3，175 筆）：全倍率與全 sw 達標")}</text>',
        f'<text class="c-sub" x="28" y="49">{esc("凍結版於實體機徹底解決 v3 弱點：正交雙機制 8/8 格全達 96.0%–106.4% Oracle（r=2.0 躍升至 96.0%）；控制保護 8/8 格亦達 91.6%–98.5%")}</text>',
        render_legend([(lbl, col) for _, lbl, col in modes], 28, 72, step=182),
        f'<rect class="c-panel" x="{pl1}" y="{pt}" width="{pr1 - pl1}" height="{pb - pt}" rx="4"/>',
        f'<rect class="c-panel" x="{pl2}" y="{pt}" width="{pr2 - pl2}" height="{pb - pt}" rx="4"/>',
        f'<text class="c-panel-title" x="{(pl1 + pr1) / 2:.1f}" y="{pt - 10}" text-anchor="middle">sw=60 跨檔案倍率（匿名 % of Oracle，↑ higher is better）</text>',
        f'<text class="c-panel-title" x="{(pl2 + pr2) / 2:.1f}" y="{pt - 10}" text-anchor="middle">r=1.25 跨 swappiness（匿名 % of Oracle，↑ higher is better）</text>',
    ]

    for pl, pr, is_left in [(pl1, pr1, True), (pl2, pr2, False)]:
        for tick in (0, 25, 50, 75, 100):
            y = lin_y(tick, 0, 118, pt, pb)
            els.append(f'<line class="c-grid" x1="{pl}" y1="{y:.1f}" x2="{pr}" y2="{y:.1f}"/>')
            if is_left or tick in (0, 50, 100):
                els.append(f'<text class="c-tick" x="{pl - 6}" y="{y + 3.5:.1f}" text-anchor="end">{tick}%</text>')
        y90 = lin_y(90, 0, 118, pt, pb)
        els.append(f'<line class="c-ref" x1="{pl}" y1="{y90:.1f}" x2="{pr}" y2="{y90:.1f}"/>')
        if is_left:
            els.append(f'<text class="c-ref-lbl" x="{pl + 6}" y="{y90 - 4:.1f}">90% 達標線</text>')

    ratios = [0.9, 1.05, 1.25, 1.5, 2.0]
    slot1 = (pr1 - pl1) / len(ratios)
    bw1 = 15.5
    gap1 = 2.5
    summary_lines = ["Exp 4 Stage 3 實體機凍結版 6.17-p3v5b (175 runs, anon % of Oracle):"]
    for idx, rv in enumerate(ratios):
        oa = statistics.median(v[0] for v in g[("oracle_64m", rv, 60)])
        gx = pl1 + (idx + 0.5) * slot1
        els.append(f'<text class="c-axis-lbl" x="{gx:.1f}" y="{pb + 18}" text-anchor="middle">r={rv}</text>')
        for j, (m, lbl, col) in enumerate(modes):
            val = statistics.median(v[0] for v in g[(m, rv, 60)]) / oa * 100.0
            summary_lines.append(f"  sw=60 r={rv} {lbl}: anon={val:.2f}%")
            cx = gx + (j - 1.5) * (bw1 + gap1)
            y = lin_y(val, 0, 118, pt, pb)
            els.append(f'<rect x="{cx - bw1 / 2:.1f}" y="{y:.1f}" width="{bw1:.1f}" height="{max(1.0, pb - y):.1f}" rx="2" fill="{col}" fill-opacity="0.88"/>')
            els.append(f'<text class="c-val" x="{cx:.1f}" y="{max(pt + 10, y - 4):.1f}" text-anchor="middle">{val:.0f}</text>')

    sws = [30, 60, 100, 150]
    slot2 = (pr2 - pl2) / len(sws)
    bw2 = 14.0
    gap2 = 2.2
    for idx, sw in enumerate(sws):
        oa = statistics.median(v[0] for v in g[("oracle_64m", 1.25, sw)])
        gx = pl2 + (idx + 0.5) * slot2
        els.append(f'<text class="c-axis-lbl" x="{gx:.1f}" y="{pb + 18}" text-anchor="middle">sw={sw}</text>')
        for j, (m, lbl, col) in enumerate(modes):
            val = statistics.median(v[0] for v in g[(m, 1.25, sw)]) / oa * 100.0
            summary_lines.append(f"  r=1.25 sw={sw} {lbl}: anon={val:.2f}%")
            cx = gx + (j - 1.5) * (bw2 + gap2)
            y = lin_y(val, 0, 118, pt, pb)
            els.append(f'<rect x="{cx - bw2 / 2:.1f}" y="{y:.1f}" width="{bw2:.1f}" height="{max(1.0, pb - y):.1f}" rx="2" fill="{col}" fill-opacity="0.88"/>')
            els.append(f'<text class="c-val" x="{cx:.1f}" y="{max(pt + 10, y - 4):.1f}" text-anchor="middle">{val:.0f}</text>')

    els.append(f'<text class="c-note" x="28" y="388">資料來源：results/exp4_pillar3/bm_stage3_v5b/runs.csv（175 筆 ok，n=5／格）。正交雙機制 8/8 格達 96.0%–106.4% Oracle（r=2.0 檔案 89.4%），低／中倍率 pswpin 再降 78%–99%。</text>')
    return {
        "id": "exp4_stage3_ablation",
        "title": "Exp 4｜實體機凍結版 2×2 正交消融（Stage 3）",
        "caption": "凍結版 6.17-p3v5b 於實體機補齊完整 175 筆 Stage 3 矩陣：正交雙機制 8/8 格全達 96.0%–106.4% Oracle 匿名（含 r=2.0 躍升至 96.0% 與 sw=150 達 102.2%），同步消弭純檔案分流在 r=1.50（24.4%）、r=2.00（0.21%）與 sw=150（0.28%）的三個崩潰點。",
        "caveat": "雙軸指標皆為 ↑ higher is better。相較 KVM 第 3 版消融核心，凍結版在實體 NVMe 上使單開控制保護亦全數達 91.6%–98.5% Oracle；疊加檔案分流後則額外大幅減少 pswpin（最低降至 376 次）。",
        "pages": ["charts", "outline", "design0008", "checkpoint3", "checkpoint6"],
        "svg": wrap_svg(w, h, "Exp 4 實體機凍結版 2x2 正交消融 Stage 3", "\n".join(els)),
        "raw_summary": "\n".join(summary_lines),
    }


def build_exp4_evolution_chart() -> dict:
    """Exp 4 evolution v3 -> v4 -> v5 -> v5b on 160m & r=1.25."""
    def load_anon(path: str, case_filter: str | None = None) -> dict[tuple[str, int], list[float]]:
        g: dict[tuple[str, int], list[float]] = defaultdict(list)
        for r in load_ok_rows(path):
            if case_filter and r.get("case") != case_filter:
                continue
            g[(r["mode"], int(r["swappiness"]))].append(float(r["anon_accesses_s"]))
        return g

    d_160m = {
        "v3": load_anon("results/exp4_pillar3/regress_v3/runs.csv", "large_hot_anon_160m"),
        "v4": load_anon("results/exp4_pillar3/v4_eval_160m/runs.csv"),
        "v5": load_anon("results/exp4_pillar3/v5_eval_160m/runs.csv"),
        "v5b": load_anon("results/exp4_pillar3/v5b_eval_160m/runs.csv"),
    }
    d_r125 = {
        "v4": load_anon("results/exp4_pillar3/v4_eval_r125/runs.csv"),
        "v5": load_anon("results/exp4_pillar3/v5_eval_r125/runs.csv"),
        "v5b": load_anon("results/exp4_pillar3/v5b_eval_r125/runs.csv"),
    }

    w, h = 920, 405
    pl1, pr1 = 72, 434
    pl2, pr2 = 504, 896
    pt, pb = 92, 328
    y_min_e, y_max_e = 4.0, 8.0

    els: list[str] = [
        f'<text class="c-title" x="28" y="30">{esc("Exp 4｜機制演進（v3 → v4 → v5 → 凍結版）：160 MiB 大熱集突破與 r=1.25 針對性驗證")}</text>',
        f'<text class="c-sub" x="28" y="49">{esc("v5 加入兩階段保護與雙重不變數消除 160 MiB 鎖死（跳升 ~800×），凍結版補上 seqcount 與記憶體屏障修正後維持零崩潰（42/42 通過，不含 r=2.0）")}</text>',
        render_legend([
            ("僅控制層保護", PALETTE["0006_p3"]),
            ("正交雙機制（分流＋控制）", PALETTE["split_0006_p3"]),
        ], 28, 72, step=215),
        f'<rect class="c-panel" x="{pl1}" y="{pt}" width="{pr1 - pl1}" height="{pb - pt}" rx="4"/>',
        f'<rect class="c-panel" x="{pl2}" y="{pt}" width="{pr2 - pl2}" height="{pb - pt}" rx="4"/>',
        f'<text class="c-panel-title" x="{(pl1 + pr1) / 2:.1f}" y="{pt - 10}" text-anchor="middle">160 MiB 大熱集護欄（對數，↑ higher is better）</text>',
        f'<text class="c-panel-title" x="{(pl2 + pr2) / 2:.1f}" y="{pt - 10}" text-anchor="middle">r=1.25 針對性驗證（0–50 M/s，↑ higher is better）</text>',
    ]

    for exp in range(4, 9):
        y = log_y(10.0 ** exp, y_min_e, y_max_e, pt, pb)
        lbl = {4: "10k", 5: "100k", 6: "1M", 7: "10M", 8: "100M"}[exp]
        els.append(f'<line class="c-grid" x1="{pl1}" y1="{y:.1f}" x2="{pr1}" y2="{y:.1f}"/>')
        els.append(f'<text class="c-tick" x="{pl1 - 6}" y="{y + 3.5:.1f}" text-anchor="end">{lbl}</text>')

    for tick in (0, 10, 20, 30, 40, 50):
        y = lin_y(tick, 0, 50, pt, pb)
        els.append(f'<line class="c-grid" x1="{pl2}" y1="{y:.1f}" x2="{pr2}" y2="{y:.1f}"/>')
        els.append(f'<text class="c-tick" x="{pl2 - 6}" y="{y + 3.5:.1f}" text-anchor="end">{tick}M</text>')

    ver_display = {"v3": "v3", "v4": "v4", "v5": "v5", "v5b": "凍結版"}
    mode_display = {"0006_p3": "僅控制層保護", "split_0006_p3": "正交雙機制"}
    vers1 = ["v3", "v4", "v5", "v5b"]
    slot1 = (pr1 - pl1) / len(vers1)
    bw1 = 26.0
    gap1 = 6.0
    summary_lines = ["Exp 4 機制演進 (v3 -> v4 -> v5 -> 凍結版):"]
    for idx, ver in enumerate(vers1):
        gx = pl1 + (idx + 0.5) * slot1
        els.append(f'<text class="c-axis-lbl" x="{gx:.1f}" y="{pb + 18}" text-anchor="middle">{ver_display[ver]}</text>')
        for j, (m, col) in enumerate([("0006_p3", PALETTE["0006_p3"]), ("split_0006_p3", PALETTE["split_0006_p3"])]):
            med, lo, hi = stats_summary(d_160m[ver][(m, 60)])
            summary_lines.append(f"  160m {ver_display[ver]} {mode_display[m]}: med={med:.1f} min={lo:.1f} max={hi:.1f}")
            cx = gx + (j - 0.5) * (bw1 + gap1)
            by = log_y(med, y_min_e, y_max_e, pt, pb)
            els.append(f'<rect x="{cx - bw1 / 2:.1f}" y="{by:.1f}" width="{bw1:.1f}" height="{max(1.0, pb - by):.1f}" rx="2.5" fill="{col}" fill-opacity="0.88"/>')
            y_lo = log_y(lo, y_min_e, y_max_e, pt, pb)
            y_hi = log_y(hi, y_min_e, y_max_e, pt, pb)
            els.append(render_whisker(cx, y_lo, y_hi))
            lbl_y = max(pt + 11, min(y_hi, by) - 5.0)
            els.append(f'<text class="c-val" x="{cx:.1f}" y="{lbl_y:.1f}" text-anchor="middle">{fmt_rate(med)}</text>')

    r125_groups = [("v4", 60), ("v5", 60), ("v5b", 60), ("v4", 150), ("v5", 150), ("v5b", 150)]
    slot2 = (pr2 - pl2) / len(r125_groups)
    bw2 = 20.0
    gap2 = 4.0
    for idx, (ver, sw) in enumerate(r125_groups):
        gx = pl2 + (idx + 0.5) * slot2
        els.append(f'<text class="c-axis-lbl" x="{gx:.1f}" y="{pb + 17}" text-anchor="middle">{ver_display[ver]}</text>')
        els.append(f'<text class="c-val-muted" x="{gx:.1f}" y="{pb + 30}" text-anchor="middle">sw={sw}</text>')
        for j, (m, col) in enumerate([("0006_p3", PALETTE["0006_p3"]), ("split_0006_p3", PALETTE["split_0006_p3"])]):
            med, lo, hi = stats_summary(d_r125[ver][(m, sw)])
            summary_lines.append(f"  r1.25 sw={sw} {ver_display[ver]} {mode_display[m]}: med={med / 1e6:.2f}M min={lo / 1e6:.2f}M max={hi / 1e6:.2f}M")
            cx = gx + (j - 0.5) * (bw2 + gap2)
            by = lin_y(med / 1e6, 0, 50, pt, pb)
            els.append(f'<rect x="{cx - bw2 / 2:.1f}" y="{by:.1f}" width="{bw2:.1f}" height="{max(1.0, pb - by):.1f}" rx="2.5" fill="{col}" fill-opacity="0.88"/>')
            y_lo = lin_y(lo / 1e6, 0, 50, pt, pb)
            y_hi = lin_y(hi / 1e6, 0, 50, pt, pb)
            els.append(render_whisker(cx, y_lo, y_hi, cap_w=3.0))
            lbl_y = max(pt + 11, min(y_hi, by) - 4.0)
            els.append(f'<text class="c-val" x="{cx:.1f}" y="{lbl_y:.1f}" text-anchor="middle">{med / 1e6:.1f}M</text>')

    els.append(f'<text class="c-note" x="28" y="386">資料來源：results/exp4_pillar3/{{regress_v3,v4_eval_*,v5_eval_*,v5b_eval_*}}/runs.csv（KVM）；凍結版另已完成實體機 bm_stage3_v5b (175 筆) 與 bm_regress_v5b (18/18 PASS)。</text>')
    return {
        "id": "exp4_v3_to_v5b_evolution",
        "title": "Exp 4｜機制演進（v3 → v4 → v5 → 凍結版）",
        "caption": "針對大熱工作集（160 MiB / 256 MiB），v3 與 v4 因動態配額誤判而鎖死在 0.03–0.57M /s；v5 改為兩階段保護後跳升至 27.3–28.6M /s，凍結版補上 seqcount 與記憶體屏障修補後維持 25.0–25.2M /s，後續並於實體機通過完整 175 筆 Stage 3 與 72 筆回歸套件。",
        "caveat": "此圖呈現 KVM 演進（右側為線性 M/s；凍結版針對性 KVM 驗證共 42 筆）。實體機凍結版完整 175 筆矩陣請見 Exp 4 實體機凍結版 Stage 3 圖表。",
        "pages": ["charts", "outline", "design0008", "checkpoint3"],
        "svg": wrap_svg(w, h, "Exp 4 機制演進 v3 至凍結版", "\n".join(els)),
        "raw_summary": "\n".join(summary_lines),
    }


def build_exp5_chart() -> dict:
    """Exp 5: Bare-metal llama.cpp 6+1+1 isolated 6-arm benchmark (bm_mixed_clean_v1)."""
    rows = load_ok_rows("results/exp5_llamacpp/bm_mixed_clean_v1/runs.csv")
    g: dict[tuple[str, str], list[tuple[float, float | None, float, float]]] = defaultdict(list)
    for r in rows:
        anon = float(r["anon_accesses_s"]) if r["anon_accesses_s"] not in ("", None) else None
        g[(r["workload"], r["mode"])].append((float(r["llama_tg_ts"]), anon, float(r["pgmajfault"]), float(r["pswpin"])))

    modes = [
        ("classic_lru", "傳統 LRU", PALETTE["classic_lru"]),
        ("base", "原版", PALETTE["base"]),
        ("0006", "感測修復", PALETTE["0006"]),
        ("0006_p3", "控制保護", PALETTE["0006_p3"]),
        ("split_0006", "檔案分流", PALETTE["split_0006"]),
        ("split_0006_p3", "正交雙機制", PALETTE["split_0006_p3"]),
    ]

    w, h = 920, 415
    pl1, pr1 = 62, 434
    pl2, pr2 = 504, 896
    pt, pb = 94, 326

    els: list[str] = [
        f'<text class="c-title" x="28" y="30">{esc("Exp 5｜真實世界 llama.cpp 實測（實體機 6+1+1 隔離 6 臂對照，60 筆，n=5／組）")}</text>',
        f'<text class="c-sub" x="28" y="49">{esc("正交雙機制於單獨（1.575 t/s，2.68×）與混載（1.459 t/s＋21.74M/s，2.12×／30.2×）雙雙領先，並消除檔案分流尾端抖動")}</text>',
        render_legend([(lbl, col) for _, lbl, col in modes], 28, 72, step=142),
        f'<rect class="c-panel" x="{pl1}" y="{pt}" width="{pr1 - pl1}" height="{pb - pt}" rx="4"/>',
        f'<rect class="c-panel" x="{pl2}" y="{pt}" width="{pr2 - pl2}" height="{pb - pt}" rx="4"/>',
        f'<text class="c-panel-title" x="{(pl1 + pr1) / 2:.1f}" y="{pt - 10}" text-anchor="middle">單獨推論速率（tok/s，↑ higher is better）</text>',
        f'<text class="c-panel-title" x="{(pl2 + pr2) / 2:.1f}" y="{pt - 10}" text-anchor="middle">混載匿名熱集與推論（M/s＋tg，↑ higher is better）</text>',
    ]

    for tick in (0.0, 0.5, 1.0, 1.5, 2.0):
        y = lin_y(tick, 0.0, 2.0, pt, pb)
        els.append(f'<line class="c-grid" x1="{pl1}" y1="{y:.1f}" x2="{pr1}" y2="{y:.1f}"/>')
        els.append(f'<text class="c-tick" x="{pl1 - 6}" y="{y + 3.5:.1f}" text-anchor="end">{tick:.1f}</text>')

    for tick in (0, 10, 20, 30):
        y = lin_y(tick, 0, 30, pt, pb)
        els.append(f'<line class="c-grid" x1="{pl2}" y1="{y:.1f}" x2="{pr2}" y2="{y:.1f}"/>')
        els.append(f'<text class="c-tick" x="{pl2 - 6}" y="{y + 3.5:.1f}" text-anchor="end">{tick}M</text>')

    slot1 = (pr1 - pl1) / len(modes)
    slot2 = (pr2 - pl2) / len(modes)
    bw = 36.0
    summary_lines = ["Exp 5 實體機 6+1+1 隔離實測 (60 runs, n=5/arm):"]
    for idx, (m, lbl, col) in enumerate(modes):
        solo_tgs = [v[0] for v in g[("llama_solo", m)]]
        solo_maj = statistics.median(v[2] for v in g[("llama_solo", m)])
        med_tg, lo_tg, hi_tg = stats_summary(solo_tgs)
        summary_lines.append(f"  單獨推論 {lbl}: tg_med={med_tg:.3f} (min={lo_tg:.3f}, max={hi_tg:.3f}) majflt={solo_maj:.0f}")
        cx1 = pl1 + (idx + 0.5) * slot1
        by1 = lin_y(med_tg, 0.0, 2.0, pt, pb)
        els.append(f'<rect x="{cx1 - bw / 2:.1f}" y="{by1:.1f}" width="{bw:.1f}" height="{max(1.0, pb - by1):.1f}" rx="3" fill="{col}" fill-opacity="0.88"/>')
        y_lo1 = lin_y(lo_tg, 0.0, 2.0, pt, pb)
        y_hi1 = lin_y(hi_tg, 0.0, 2.0, pt, pb)
        els.append(render_whisker(cx1, y_lo1, y_hi1))
        els.append(f'<text class="c-val" x="{cx1:.1f}" y="{max(pt + 11, min(y_hi1, by1) - 5):.1f}" text-anchor="middle">{med_tg:.2f}</text>')
        els.append(f'<text class="c-axis-lbl" x="{cx1:.1f}" y="{pb + 17}" text-anchor="middle">{esc(lbl)}</text>')
        els.append(f'<text class="c-val-muted" x="{cx1:.1f}" y="{pb + 30}" text-anchor="middle">maj:{solo_maj / 1e6:.2f}M</text>')

        mix_anons = [v[1] for v in g[("llama_mixed_anon", m)] if v[1] is not None]
        mix_tgs = [v[0] for v in g[("llama_mixed_anon", m)]]
        mix_swp = statistics.median(v[3] for v in g[("llama_mixed_anon", m)])
        med_a, lo_a, hi_a = stats_summary(mix_anons)
        med_mtg = statistics.median(mix_tgs)
        summary_lines.append(f"  混載干擾 {lbl}: anon_med={med_a / 1e6:.2f}M (min={lo_a / 1e6:.2f}M, max={hi_a / 1e6:.2f}M) tg={med_mtg:.3f} pswpin={mix_swp:.0f}")
        cx2 = pl2 + (idx + 0.5) * slot2
        by2 = lin_y(med_a / 1e6, 0, 30, pt, pb)
        els.append(f'<rect x="{cx2 - bw / 2:.1f}" y="{by2:.1f}" width="{bw:.1f}" height="{max(1.0, pb - by2):.1f}" rx="3" fill="{col}" fill-opacity="0.88"/>')
        y_lo2 = lin_y(lo_a / 1e6, 0, 30, pt, pb)
        y_hi2 = lin_y(hi_a / 1e6, 0, 30, pt, pb)
        els.append(render_whisker(cx2, y_lo2, y_hi2))
        els.append(f'<text class="c-val" x="{cx2:.1f}" y="{max(pt + 11, min(y_hi2, by2) - 5):.1f}" text-anchor="middle">{med_a / 1e6:.1f}M</text>')
        els.append(f'<text class="c-axis-lbl" x="{cx2:.1f}" y="{pb + 17}" text-anchor="middle">{esc(lbl)}</text>')
        els.append(f'<text class="c-val-muted" x="{cx2:.1f}" y="{pb + 30}" text-anchor="middle">tg:{med_mtg:.2f}</text>')

    els.append(f'<text class="c-note" x="28" y="382">資料來源：results/exp5_llamacpp/bm_mixed_clean_v1/runs.csv（60 筆 ok，0 OOM）與 bm_mixed_clean_pure_bip_v1（10 筆純分流補測）。下排：maj／pswpin ↓ lower is better，tg ↑ higher is better。</text>')
    els.append(f'<text class="c-note" x="28" y="398">重點對照：純檔案分流（6.17-0006）於混載亦保住 21.81M/s 與 1.19 t/s（pswpin 9.2k），但老化僅進 5 步；凍結版檔案分流老化 37 步、正交雙機制再穩守 20.9–22.6M/s ＋ 1.46 t/s。</text>')
    return {
        "id": "exp5_llamacpp_summary",
        "title": "Exp 5｜真實世界 llama.cpp 實測（實體機 6+1+1 隔離 6 臂對照）",
        "caption": "正交雙機制在單獨推論達 1.575 tok/s（原版 MGLRU 2.68×、傳統 LRU 3.77×），在混載下同步達成 1.459 tok/s 與 21.74 M/s（2.12× 與 30.2×，pswpin 降 98.7%），並消除檔案分流開啟老化解鎖後的匿名尾端抖動；後續 6.17-0006 純檔案分流對照（10 筆）亦確認 21.81 M/s 與 9.2k pswpin。",
        "caveat": "主柱（tok/s、M/s）與下排 tg（推論速率）皆為 ↑ higher is better；下排 maj（主要缺頁）與 pswpin（換入次數）皆為 ↓ lower is better。實體機 8 核心（nosmt）6+1+1 隔離；6.17-0006 純分流補測係跨日獨立執行（詳細跨日溫度／時脈校正見 Checkpoint 6）。",
        "pages": ["charts", "outline", "checkpoint4", "checkpoint6"],
        "svg": wrap_svg(w, h, "Exp 5 真實世界 llama.cpp 實測", "\n".join(els)),
        "raw_summary": "\n".join(summary_lines),
    }


def build_lru_friendly_chart() -> dict:
    """LRU-friendly workload regression suite (90 bare-metal runs): % file ops delta & mixed hot anon."""
    rows = load_ok_rows("results/exp4_pillar3/bm_lru_friendly_v1/runs.csv")
    g: dict[tuple[str, str], list[tuple[float, float | None, float]]] = defaultdict(list)
    for r in rows:
        anon = float(r["anon_accesses_s"]) if r["anon_accesses_s"] not in ("", None) else None
        g[(r["case"], r["mode"])].append((float(r["file_ops_s"]), anon, float(r["cg_read_mib"])))

    cases = [
        ("zipf_file_solo_mmap", "Zipf mmap"),
        ("zipf_file_solo_pread", "Zipf pread"),
        ("file_phase_shift_lru", "相變切換"),
        ("zipf_file_plus_hot_anon", "Zipf+熱匿名"),
        ("zipf_file_plus_idle_anon", "Zipf+閒置"),
    ]
    left_modes = [
        ("classic_lru", "傳統 LRU", PALETTE["classic_lru"]),
        ("0006_p3", "控制保護", PALETTE["0006_p3"]),
        ("split_0006", "檔案分流", PALETTE["split_0006"]),
        ("split_0006_p3", "正交雙機制", PALETTE["split_0006_p3"]),
    ]
    right_modes = [
        ("classic_lru", "傳統 LRU", PALETTE["classic_lru"]),
        ("base", "原版", PALETTE["base"]),
        ("0006", "感測修復", PALETTE["0006"]),
        ("0006_p3", "控制保護", PALETTE["0006_p3"]),
        ("split_0006", "檔案分流", PALETTE["split_0006"]),
        ("split_0006_p3", "正交雙機制", PALETTE["split_0006_p3"]),
    ]

    w, h = 920, 425
    pl1, pr1 = 58, 496
    pl2, pr2 = 556, 896
    pt, pb = 94, 326

    els: list[str] = [
        f'<text class="c-title" x="28" y="30">{esc("Exp 4｜實體機 LRU-Friendly 工作負載回歸評估（90 筆，n=3／組）")}</text>',
        f'<text class="c-sub" x="28" y="49">{esc("控制保護於純檔案／閒置匿名全程零回歸（-0.8%..+1.5%）；正交雙機制於 mmap（+56.7%）與雙熱集混載大勝（+40% 檔速＋49.6M 匿名），pread 為 -9.0%")}</text>',
        render_legend([(lbl, col) for _, lbl, col in right_modes], 28, 72, step=142),
        f'<rect class="c-panel" x="{pl1}" y="{pt}" width="{pr1 - pl1}" height="{pb - pt}" rx="4"/>',
        f'<rect class="c-panel" x="{pl2}" y="{pt}" width="{pr2 - pl2}" height="{pb - pt}" rx="4"/>',
        f'<text class="c-panel-title" x="{(pl1 + pr1) / 2:.1f}" y="{pt - 10}" text-anchor="middle">檔案吞吐相對原版變化（%，↑ higher is better）</text>',
        f'<text class="c-panel-title" x="{(pl2 + pr2) / 2:.1f}" y="{pt - 10}" text-anchor="middle">雙熱集混載匿名與檔速（M/s·k/s，↑ higher is better）</text>',
    ]

    # Left panel: diverging -60% .. +65%
    for tick in (-50, -25, 0, 25, 50):
        y = lin_y(tick, -60.0, 65.0, pt, pb)
        cls = "c-axis" if tick == 0 else "c-grid"
        els.append(f'<line class="{cls}" x1="{pl1}" y1="{y:.1f}" x2="{pr1}" y2="{y:.1f}"/>')
        els.append(f'<text class="c-tick" x="{pl1 - 6}" y="{y + 3.5:.1f}" text-anchor="end">{tick:+d}%</text>')

    y_zero = lin_y(0.0, -60.0, 65.0, pt, pb)
    slot1 = (pr1 - pl1) / len(cases)
    bw1 = 16.0
    gap1 = 3.0
    summary_lines = ["Exp 4 實體機 LRU-friendly 回歸評估 (90 runs, n=3/cell):"]
    for idx, (cid, clbl) in enumerate(cases):
        base_ops = statistics.median(v[0] for v in g[(cid, "base")])
        gx = pl1 + (idx + 0.5) * slot1
        els.append(f'<text class="c-axis-lbl" x="{gx:.1f}" y="{pb + 18}" text-anchor="middle">{esc(clbl)}</text>')
        for j, (m, mlbl, col) in enumerate(left_modes):
            med_ops = statistics.median(v[0] for v in g[(cid, m)])
            pct = (med_ops / base_ops - 1.0) * 100.0
            summary_lines.append(f"  {clbl} {mlbl}: ops={med_ops:.1f} ({pct:+.1f}% vs 原版)")
            cx = gx + (j - 1.5) * (bw1 + gap1)
            bx = cx - bw1 / 2
            y_val = lin_y(pct, -60.0, 65.0, pt, pb)
            if pct >= 0:
                ry = y_val
                rh = max(1.0, y_zero - y_val)
                lbl_y = max(pt + 11, y_val - 4.0)
            else:
                ry = y_zero
                rh = max(1.0, y_val - y_zero)
                lbl_y = min(pb - 3.0, y_val + 10.0)
            els.append(f'<rect x="{bx:.1f}" y="{ry:.1f}" width="{bw1:.1f}" height="{rh:.1f}" rx="2" fill="{col}" fill-opacity="0.88"/>')
            els.append(f'<text class="c-val" x="{cx:.1f}" y="{lbl_y:.1f}" text-anchor="middle">{pct:+.0f}</text>')

    # Right panel: zipf_file_plus_hot_anon anon M/s (0..55 M/s) + file ops sublabel
    for tick in (0, 15, 30, 45):
        y = lin_y(tick, 0.0, 55.0, pt, pb)
        els.append(f'<line class="c-grid" x1="{pl2}" y1="{y:.1f}" x2="{pr2}" y2="{y:.1f}"/>')
        els.append(f'<text class="c-tick" x="{pl2 - 6}" y="{y + 3.5:.1f}" text-anchor="end">{tick}M</text>')

    slot2 = (pr2 - pl2) / len(right_modes)
    bw2 = 34.0
    for idx, (m, mlbl, col) in enumerate(right_modes):
        anons = [v[1] for v in g[("zipf_file_plus_hot_anon", m)] if v[1] is not None]
        fops = [v[0] for v in g[("zipf_file_plus_hot_anon", m)]]
        med_a, lo_a, hi_a = stats_summary(anons)
        med_f = statistics.median(fops)
        summary_lines.append(f"  雙熱集混載 {mlbl}: anon={med_a / 1e6:.2f}M (min={lo_a / 1e6:.2f}M, max={hi_a / 1e6:.2f}M), file_ops={med_f:.0f}")
        cx = pl2 + (idx + 0.5) * slot2
        by = lin_y(med_a / 1e6, 0.0, 55.0, pt, pb)
        els.append(f'<rect x="{cx - bw2 / 2:.1f}" y="{by:.1f}" width="{bw2:.1f}" height="{max(1.0, pb - by):.1f}" rx="2.5" fill="{col}" fill-opacity="0.88"/>')
        y_lo = lin_y(lo_a / 1e6, 0.0, 55.0, pt, pb)
        y_hi = lin_y(hi_a / 1e6, 0.0, 55.0, pt, pb)
        els.append(render_whisker(cx, y_lo, y_hi, cap_w=3.5))
        els.append(f'<text class="c-val" x="{cx:.1f}" y="{max(pt + 11, min(y_hi, by) - 5.0):.1f}" text-anchor="middle">{med_a / 1e6:.1f}M</text>')
        els.append(f'<text class="c-axis-lbl" x="{cx:.1f}" y="{pb + 17}" text-anchor="middle">{esc(mlbl)}</text>')
        els.append(f'<text class="c-val-muted" x="{cx:.1f}" y="{pb + 30}" text-anchor="middle">{med_f / 1e3:.0f}k/s</text>')

    els.append(f'<text class="c-note" x="28" y="384">資料來源：results/exp4_pillar3/bm_lru_friendly_v1/runs.csv（90 筆 ok，0 OOM，256 MiB memcg，sw=60，3 種子）。</text>')
    els.append(f'<text class="c-note" x="28" y="401">結論：控制保護全程零回歸；正交雙機制在 pread 現 -9.0% 局部成本，於雙熱集混載同時提升檔案 +40.0% 並將熱匿名保於 49.6 M/s（559× vs 感測修復，pswpin 僅 272）。</text>')
    return {
        "id": "exp4_lru_friendly_regression",
        "title": "Exp 4｜實體機 LRU-Friendly 工作負載回歸評估（90 筆）",
        "caption": "在實體 NVMe 的 5 類 LRU-friendly 工作負載下，控制保護於純檔案與閒置匿名情境零回歸（-0.8%..+1.5%）；正交雙機制僅在純 pread Zipf 出現 -9.0% 局部成本，但在 mmap Zipf 提升 +56.7%、相變尾端讀 0.00 MiB，並在雙熱集混載同時拉升檔案 +40.0% 與熱匿名 49.6 M/s（559× vs 感測修復，pswpin 僅 272）。",
        "caveat": "右圖下排數字（k/s）為該組中位數檔案存取速率（↑ higher is better），誤差線為 3 顆種子完整 min–max 區間；雙熱集混載中感測修復雖得 120.6k file ops/s，但匿名被殺至 88.7 k/s（pswpin 214k）。",
        "pages": ["charts", "outline", "checkpoint4", "checkpoint6"],
        "svg": wrap_svg(w, h, "Exp 4 實體機 LRU-Friendly 工作負載回歸評估", "\n".join(els)),
        "raw_summary": "\n".join(summary_lines),
    }


def build_exp6_chart() -> dict:
    """Exp 6: Bare-metal Redis + YCSB LevelDB 6-arm benchmark (72 runs)."""
    rows = load_ok_rows("results/exp6_ycsb_redis/bm_ycsb_redis_v1/runs.csv")
    g: dict[tuple[str, str], list[tuple[float, float | None, float]]] = defaultdict(list)
    for r in rows:
        fscan = float(r["filescan_mbs"]) if r["filescan_mbs"] not in ("", None) else None
        anon_mib = float(r["anon_bytes_after"]) / 1048576.0
        g[(r["workload"], r["mode"])].append((float(r["total_ops_s"]), fscan, anon_mib))

    modes = [
        ("classic_lru", "傳統 LRU", PALETTE["classic_lru"]),
        ("base", "原版", PALETTE["base"]),
        ("0006", "感測修復", PALETTE["0006"]),
        ("0006_p3", "控制保護", PALETTE["0006_p3"]),
        ("split_0006", "檔案分流", PALETTE["split_0006"]),
        ("split_0006_p3", "正交雙機制", PALETTE["split_0006_p3"]),
    ]
    right_workloads = [
        ("redis_zipf_solo", "Redis 純匿名", "base"),
        ("ycsb_c_solo", "LevelDB GET*", "0006"),
        ("ycsb_get_scan", "LevelDB 混掃*", "0006"),
    ]
    right_modes = [
        ("0006_p3", "控制保護", PALETTE["0006_p3"]),
        ("split_0006", "檔案分流", PALETTE["split_0006"]),
        ("split_0006_p3", "正交雙機制", PALETTE["split_0006_p3"]),
    ]

    w, h = 920, 425
    pl1, pr1 = 64, 466
    pl2, pr2 = 528, 896
    pt, pb = 94, 330

    els: list[str] = [
        f'<text class="c-title" x="28" y="30">{esc("Exp 6｜實體機非 LLM 應用評估（Redis ＋ YCSB LevelDB，72 筆，n=3／組）")}</text>',
        f'<text class="c-sub" x="28" y="49">{esc("混載掃描中控制保護與正交雙機制將 Redis 救回 158.4k／154.5k ops/s（4.81×／4.69×）並提升掃描 +28%；純匿名與 LevelDB 控制保護零回歸")}</text>',
        render_legend([(lbl, col) for _, lbl, col in modes], 28, 72, step=142),
        f'<rect class="c-panel" x="{pl1}" y="{pt}" width="{pr1 - pl1}" height="{pb - pt}" rx="4"/>',
        f'<rect class="c-panel" x="{pl2}" y="{pt}" width="{pr2 - pl2}" height="{pb - pt}" rx="4"/>',
        f'<text class="c-panel-title" x="{(pl1 + pr1) / 2:.1f}" y="{pt - 10}" text-anchor="middle">Redis＋4 GiB 掃描（ops/s，↑ higher is better）</text>',
        f'<text class="c-panel-title" x="{(pl2 + pr2) / 2:.1f}" y="{pt - 10}" text-anchor="middle">無掃描／LevelDB 吞吐變化（%，↑ higher is better）</text>',
    ]

    for tick in (0, 50, 100, 150, 200):
        y = lin_y(tick, 0.0, 200.0, pt, pb)
        els.append(f'<line class="c-grid" x1="{pl1}" y1="{y:.1f}" x2="{pr1}" y2="{y:.1f}"/>')
        els.append(f'<text class="c-tick" x="{pl1 - 6}" y="{y + 3.5:.1f}" text-anchor="end">{tick}k</text>')

    slot1 = (pr1 - pl1) / len(modes)
    bw1 = 36.0
    summary_lines = ["Exp 6 實體機 Redis + YCSB LevelDB (72 runs, n=3/cell):"]
    for idx, (m, lbl, col) in enumerate(modes):
        rs = g[("redis_plus_filescan", m)]
        ops = [v[0] / 1e3 for v in rs]
        fscan = statistics.median(v[1] for v in rs if v[1] is not None)
        anon_m = statistics.median(v[2] for v in rs)
        med_o, lo_o, hi_o = stats_summary(ops)
        summary_lines.append(f"  redis_plus_filescan {lbl}: ops={med_o:.1f}k [{lo_o:.1f}..{hi_o:.1f}] fscan={fscan:.1f}MB/s anon={anon_m:.0f}M")
        cx = pl1 + (idx + 0.5) * slot1
        by = lin_y(med_o, 0.0, 200.0, pt, pb)
        els.append(f'<rect x="{cx - bw1 / 2:.1f}" y="{by:.1f}" width="{bw1:.1f}" height="{max(1.0, pb - by):.1f}" rx="3" fill="{col}" fill-opacity="0.88"/>')
        els.append(render_whisker(cx, lin_y(lo_o, 0.0, 200.0, pt, pb), lin_y(hi_o, 0.0, 200.0, pt, pb)))
        els.append(f'<text class="c-val" x="{cx:.1f}" y="{max(pt + 11, min(lin_y(hi_o, 0.0, 200.0, pt, pb), by) - 5):.1f}" text-anchor="middle">{med_o:.1f}k</text>')
        els.append(f'<text class="c-axis-lbl" x="{cx:.1f}" y="{pb + 16}" text-anchor="middle">{esc(lbl)}</text>')
        els.append(f'<text class="c-val-muted" x="{cx:.1f}" y="{pb + 29}" text-anchor="middle">{anon_m:.0f}M·{fscan / 1000:.2f}G/s</text>')

    for tick in (-10, -5, 0, 5, 10):
        y = lin_y(tick, -12.0, 12.0, pt, pb)
        cls = "c-axis" if tick == 0 else "c-grid"
        els.append(f'<line class="{cls}" x1="{pl2}" y1="{y:.1f}" x2="{pr2}" y2="{y:.1f}"/>')
        els.append(f'<text class="c-tick" x="{pl2 - 6}" y="{y + 3.5:.1f}" text-anchor="end">{tick:+d}%</text>')

    y_zero = lin_y(0.0, -12.0, 12.0, pt, pb)
    slot2 = (pr2 - pl2) / len(right_workloads)
    bw2 = 24.0
    gap2 = 4.0
    for idx, (wid, wlbl, ref_mode) in enumerate(right_workloads):
        ref_med = statistics.median(v[0] for v in g[(wid, ref_mode)])
        gx = pl2 + (idx + 0.5) * slot2
        els.append(f'<text class="c-axis-lbl" x="{gx:.1f}" y="{pb + 16}" text-anchor="middle">{esc(wlbl)}</text>')
        els.append(f'<text class="c-val-muted" x="{gx:.1f}" y="{pb + 29}" text-anchor="middle">vs {esc("原版" if ref_mode == "base" else "感測修復")}</text>')
        for j, (m, mlbl, col) in enumerate(right_modes):
            med_v = statistics.median(v[0] for v in g[(wid, m)])
            pct = (med_v / ref_med - 1.0) * 100.0
            summary_lines.append(f"  {wlbl} {mlbl}: ops={med_v:.1f} ({pct:+.1f}% vs {ref_mode})")
            cx = gx + (j - 1.0) * (bw2 + gap2)
            y_val = lin_y(pct, -12.0, 12.0, pt, pb)
            if pct >= 0:
                ry, rh = y_val, max(1.0, y_zero - y_val)
                lbl_y = max(pt + 11, y_val - 4.0)
            else:
                ry, rh = y_zero, max(1.0, y_val - y_zero)
                lbl_y = min(pb - 4.0, y_val + 10.0)
            els.append(f'<rect x="{cx - bw2 / 2:.1f}" y="{ry:.1f}" width="{bw2:.1f}" height="{rh:.1f}" rx="2.5" fill="{col}" fill-opacity="0.88"/>')
            els.append(f'<text class="c-val" x="{cx:.1f}" y="{lbl_y:.1f}" text-anchor="middle">{pct:+.1f}%</text>')

    els.append(f'<text class="c-note" x="28" y="388">資料來源：results/exp6_ycsb_redis/bm_ycsb_redis_v1/runs.csv（72 筆 ok，0 OOM，8 核 nosmt 實體機，8 GiB NVMe swapfile，zswap=N）。</text>')
    els.append(f'<text class="c-note" x="28" y="405">*LevelDB（ycsb_c_solo / ycsb_get_scan）因 6.17-base 首輪 r1 處於冷碟高速窗口（1,089–1,140 MB/s），故 6.17-p3v5b 以同開機穩態感測修復（810–919 MB/s）為對照基準。</text>')
    return {
        "id": "exp6_ycsb_redis",
        "title": "Exp 6｜實體機非 LLM 應用評估（Redis ＋ YCSB LevelDB，72 筆）",
        "caption": "在 2 GiB Redis 混載 4 GiB 循序掃描時，控制保護與正交雙機制同步把 Redis 吞吐救回 4.81×／4.69×、p99 由 365.6 us 壓低至 89.7／107.0 us、掃描速率反升 +28%，且正交雙機制將換出峰值壓低 45%；純匿名與 LevelDB 控制保護全程零退步，檔案分流於 pread LevelDB 有 -3.0%..−4.4% 小幅成本。",
        "caveat": "左圖柱高與下排常駐匿名 MiB／掃描 GB/s 皆為 ↑ higher is better；對應報告中之 p99 延遲、pswpin 與 swap.peak 則為 ↓ lower is better。傳統 LRU 在純單次掃描表現優秀（171.3k），但在循環 LLM（Exp 5）與雙熱集混載表現顯著落後。",
        "pages": ["charts", "outline", "checkpoint5"],
        "svg": wrap_svg(w, h, "Exp 6 實體機 Redis 與 YCSB LevelDB 實測", "\n".join(els)),
        "raw_summary": "\n".join(summary_lines),
    }


def generate_all_charts(charts_dir: Path = DEFAULT_CHARTS_DIR) -> list[dict]:
    charts = [
        build_exp1_chart(),
        build_exp2_chart(),
        build_exp3_chart(),
        build_exp4_stage3_chart(),
        build_exp4_evolution_chart(),
        build_exp5_chart(),
        build_lru_friendly_chart(),
        build_exp6_chart(),
    ]
    charts_dir.mkdir(parents=True, exist_ok=True)
    expected_svgs = {f"{c['id']}.svg" for c in charts}
    for stale in charts_dir.glob("*.svg"):
        if stale.name not in expected_svgs:
            stale.unlink()
    for c in charts:
        out_path = charts_dir / f"{c['id']}.svg"
        out_path.write_text(c["svg"], encoding="utf-8")
    return charts


def main() -> None:
    charts = generate_all_charts(DEFAULT_CHARTS_DIR)
    for c in charts:
        p = DEFAULT_CHARTS_DIR / f"{c['id']}.svg"
        print(f"Generated {p} ({p.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
