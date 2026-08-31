#!/usr/bin/env python3
"""Real-time Night Sprint progress dashboard (terminal or browser)."""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
TZ = ZoneInfo("Asia/Shanghai")
NIGHT_LOG = ROOT / "results" / "night1_run.log"
NIGHT2_LOG = ROOT / "results" / "night2_run.log"
LEDGER = ROOT / "results" / "token_ledger.json"
ENHANCE_CKPT = ROOT / "data" / "enhanced_partial" / "checkpoint.jsonl"

STEPS = [
    ("step1", "Step1 数据增强 (≤12)", r"Step1|enhance"),
    ("step2", "Step2 GLM-5.2 dev", r"Step2|dev"),
    ("step3", "Step3 GLM-5.2 test", r"Step3|test"),
    ("done", "完成", r"Night1 done|Night2 done"),
]


def _read_tail(path: Path, n: int = 40) -> list[str]:
    if not path.exists():
        return []
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    return lines[-n:]


def _count_jsonl(path: Path) -> int:
    if not path.exists():
        return 0
    return sum(1 for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip())


def _eval_progress(split: str, model: str) -> tuple[int, int, float | None]:
    """Return (done, total, avg_overall)."""
    total = _count_jsonl(ROOT / "data" / "dev" / "tasks.jsonl") if split == "dev" else _count_jsonl(
        ROOT / "data" / "test" / "tasks.jsonl"
    )
    if split == "dev":
        total = 27
    else:
        total = 9
    model_dir = model.replace("/", "_")
    results = ROOT / "results" / split / model_dir / "results.json"
    traces = ROOT / "results" / split / model_dir / "traces.jsonl"
    done = _count_jsonl(traces)
    avg = None
    if results.exists():
        try:
            data = json.loads(results.read_text(encoding="utf-8"))
            if data:
                avg = sum(r["scores"]["overall"] for r in data) / len(data)
                done = len(data)
        except json.JSONDecodeError:
            pass
    return done, total, avg


def _detect_phase(log_lines: list[str]) -> str:
    text = "\n".join(log_lines)
    if "Night1 done" in text or "Night2 done" in text:
        return "done"
    if "Step3" in text or "split test" in text:
        return "step3"
    if "Step2" in text or "split dev" in text:
        return "step2"
    if "Step1" in text or "enhance" in text.lower():
        return "step1"
    return "idle"


def _current_line(log_lines: list[str]) -> str:
    for ln in reversed(log_lines):
        s = ln.strip()
        if s and not s.startswith("Time now") and not s.startswith("Nightly") and not s.startswith("Budget"):
            if s.startswith("Used:") or s.startswith("Remaining:") or s.startswith("API calls:"):
                continue
            if s.startswith("Ledger:"):
                continue
            return s
    return "等待日志…"


def _processes() -> list[str]:
    try:
        out = subprocess.check_output(
            ["pgrep", "-fl", "run_night|enhance_abstracts|run_eval"],
            text=True,
            stderr=subprocess.DEVNULL,
        )
        return [ln.strip() for ln in out.splitlines() if ln.strip()]
    except subprocess.CalledProcessError:
        return []


def collect_status() -> dict:
    log1 = _read_tail(NIGHT_LOG, 60)
    log2 = _read_tail(NIGHT2_LOG, 20)
    active_log = log1 if log1 else log2
    phase = _detect_phase(active_log)

    ledger = {}
    if LEDGER.exists():
        ledger = json.loads(LEDGER.read_text(encoding="utf-8"))

    enhanced = _count_jsonl(ENHANCE_CKPT)
    dev_done, dev_total, dev_avg = _eval_progress("dev", "GLM-5.2")
    test_done, test_total, test_avg = _eval_progress("test", "GLM-5.2")

    now = datetime.now(TZ)
    window_end = ledger.get("window_end", "")
    eta_note = ""
    if window_end:
        try:
            end = datetime.fromisoformat(window_end)
            left_h = (end - now).total_seconds() / 3600
            eta_note = f"窗口剩余约 {max(0, left_h):.1f}h"
        except ValueError:
            pass

    return {
        "updated_at": now.strftime("%Y-%m-%d %H:%M:%S"),
        "phase": phase,
        "current_line": _current_line(active_log),
        "enhanced_done": enhanced,
        "enhanced_target": 12,
        "dev": {"done": dev_done, "total": dev_total, "avg": dev_avg},
        "test": {"done": test_done, "total": test_total, "avg": test_avg},
        "token": {
            "used": ledger.get("used", 0),
            "budget": ledger.get("budget", 100_000_000),
            "remaining": ledger.get("remaining", 0),
            "pct": ledger.get("usage_pct", 0),
            "calls": ledger.get("calls", 0),
        },
        "window": {
            "start": ledger.get("window_start", ""),
            "end": window_end,
            "eta": eta_note,
        },
        "processes": _processes(),
        "log_tail": active_log[-12:],
    }


def _bar(done: int, total: int, width: int = 30) -> str:
    if total <= 0:
        return "[" + " " * width + "]"
    filled = int(width * done / total)
    return "[" + "#" * filled + "-" * (width - filled) + f"] {done}/{total}"


def render_terminal(st: dict) -> str:
    lines = [
        "",
        "╔══════════════════════════════════════════════════════════════╗",
        "║        ResearchHarness-Bench · Night Sprint 进度             ║",
        "╚══════════════════════════════════════════════════════════════╝",
        f"  刷新: {st['updated_at']} (GMT+8)    {st['window'].get('eta', '')}",
        "",
        "  流水线",
        "  ─────────────────────────────────────────────────────────────",
    ]
    phase_order = ["step1", "step2", "step3", "done"]
    cur_idx = phase_order.index(st["phase"]) if st["phase"] in phase_order else -1
    for i, (key, label, _) in enumerate(STEPS):
        mark = "▶" if key == st["phase"] else ("✓" if cur_idx > i else " ")
        lines.append(f"  [{mark}] {label}")

    lines += [
        "",
        f"  当前: {st['current_line']}",
        "",
        f"  增强  {_bar(st['enhanced_done'], st['enhanced_target'])}",
        f"  dev   {_bar(st['dev']['done'], st['dev']['total'])}"
        + (f"  avg={st['dev']['avg']:.3f}" if st['dev']['avg'] is not None else ""),
        f"  test  {_bar(st['test']['done'], st['test']['total'])}"
        + (f"  avg={st['test']['avg']:.3f}" if st['test']['avg'] is not None else ""),
        "",
        "  Token",
        f"    已用 {st['token']['used']:,} / {st['token']['budget']:,}  "
        f"({st['token']['pct']:.2f}%)  剩余 {st['token']['remaining']:,}",
        "",
        "  进程",
    ]
    if st["processes"]:
        for p in st["processes"][:4]:
            lines.append(f"    · {p[:70]}")
    else:
        lines.append("    (无活跃进程)")
    lines += ["", "  最近日志", "  ─────────────────────────────────────────────────────────────"]
    for ln in st["log_tail"]:
        lines.append(f"  {ln[:72]}")
    lines.append("")
    lines.append("  Ctrl+C 退出 · 浏览器: python scripts/watch_progress.py --web")
    return "\n".join(lines)


HTML_PAGE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"/>
<meta http-equiv="refresh" content="3"/>
<title>RHB Night Progress</title>
<style>
  * { box-sizing: border-box; }
  body { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; background: #0d1117; color: #c9d1d9; margin: 0; padding: 24px; }
  h1 { font-size: 1.1rem; color: #58a6ff; margin: 0 0 8px; }
  .meta { color: #8b949e; font-size: 0.85rem; margin-bottom: 20px; }
  .card { background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 16px; margin-bottom: 16px; }
  .phase { display: flex; gap: 8px; flex-wrap: wrap; margin: 12px 0; }
  .phase span { padding: 4px 10px; border-radius: 4px; border: 1px solid #30363d; font-size: 0.8rem; }
  .phase span.active { background: #1f6feb; border-color: #1f6feb; color: #fff; }
  .phase span.done { background: #238636; border-color: #238636; color: #fff; }
  .bar { height: 10px; background: #21262d; border-radius: 4px; overflow: hidden; margin: 6px 0; }
  .bar > i { display: block; height: 100%; background: linear-gradient(90deg,#238636,#3fb950); }
  .row { margin: 10px 0; }
  .log { font-size: 0.75rem; color: #8b949e; white-space: pre-wrap; max-height: 200px; overflow-y: auto; }
  .current { color: #f0883e; font-weight: bold; }
</style>
</head>
<body>
<h1>ResearchHarness-Bench · Night Sprint</h1>
<div class="meta" id="meta">加载中…</div>
<div class="card">
  <div class="phase" id="phases"></div>
  <div class="current" id="current"></div>
</div>
<div class="card" id="bars"></div>
<div class="card" id="token"></div>
<div class="card"><div class="log" id="log"></div></div>
<script>
async function tick() {
  const r = await fetch('/api/status');
  const s = await r.json();
  document.getElementById('meta').textContent =
    `刷新 ${s.updated_at} GMT+8 · ${s.window.eta || ''}`;
  const order = ['step1','step2','step3','done'];
  const labels = {step1:'增强≤12', step2:'GLM-5.2 dev', step3:'GLM-5.2 test', done:'完成'};
  const idx = order.indexOf(s.phase);
  document.getElementById('phases').innerHTML = order.map((k,i) => {
    let cls = '';
    if (k === s.phase) cls = 'active';
    else if (idx > i) cls = 'done';
    return `<span class="${cls}">${labels[k]}</span>`;
  }).join('');
  document.getElementById('current').textContent = '当前: ' + s.current_line;
  function bar(label, done, total, extra='') {
    const pct = total ? Math.round(100*done/total) : 0;
    return `<div class="row"><div>${label} ${done}/${total} ${extra}</div>
      <div class="bar"><i style="width:${pct}%"></i></div></div>`;
  }
  const devExtra = s.dev.avg != null ? `avg=${s.dev.avg.toFixed(3)}` : '';
  const testExtra = s.test.avg != null ? `avg=${s.test.avg.toFixed(3)}` : '';
  document.getElementById('bars').innerHTML =
    bar('增强', s.enhanced_done, s.enhanced_target) +
    bar('dev', s.dev.done, s.dev.total, devExtra) +
    bar('test', s.test.done, s.test.total, testExtra);
  document.getElementById('token').innerHTML =
    `Token: ${s.token.used.toLocaleString()} / ${s.token.budget.toLocaleString()} ` +
    `(${(s.token.pct||0).toFixed(2)}%) · 剩余 ${s.token.remaining.toLocaleString()} · calls ${s.token.calls}`;
  document.getElementById('log').textContent = (s.log_tail || []).join('\\n');
}
tick(); setInterval(tick, 3000);
</script>
</body>
</html>"""


def run_web(port: int) -> None:
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt: str, *args) -> None:  # noqa: ARG002
            pass

        def do_GET(self) -> None:  # noqa: N802
            if self.path.startswith("/api/status"):
                body = json.dumps(collect_status(), ensure_ascii=False).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(body)
                return
            body = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(body)

    print(f"Progress dashboard: http://127.0.0.1:{port}/", flush=True)
    print("Press Ctrl+C to stop server.", flush=True)
    HTTPServer(("127.0.0.1", port), Handler).serve_forever()


def run_terminal(interval: float) -> None:
    try:
        while True:
            st = collect_status()
            if sys.stdout.isatty():
                os.system("clear" if os.name != "nt" else "cls")
            print(render_terminal(st), flush=True)
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\n已停止监控。")


def run_snapshot(path: Path, interval: float) -> None:
    try:
        while True:
            st = collect_status()
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(render_terminal(st) + "\n", encoding="utf-8")
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\n已停止监控。")


def main() -> None:
    parser = argparse.ArgumentParser(description="RHB Night Sprint live progress")
    parser.add_argument("--web", action="store_true", help="Browser dashboard on :8765")
    parser.add_argument("--snapshot", default="", help="Write terminal view to file (for tail -f)")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--interval", type=float, default=3.0)
    args = parser.parse_args()
    if args.web:
        run_web(args.port)
    elif args.snapshot:
        run_snapshot(Path(args.snapshot), args.interval)
    else:
        run_terminal(args.interval)


if __name__ == "__main__":
    main()
