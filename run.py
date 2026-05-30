#!/usr/bin/env python3
"""
JingjuViz 唯一启动入口。

用法:
  python run.py

环境变量:
  JINGJUVIZ_PORT  默认 5173
"""
from __future__ import annotations

import os
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = ROOT / "tools" / "python"

if str(PY) not in sys.path:
    sys.path.insert(0, str(PY))

HOST = "127.0.0.1"
PORT = int(os.environ.get("JINGJUVIZ_PORT", "5173"))
URL = f"http://{HOST}:{PORT}/"


def _pids_on_port(port: int) -> list[int]:
    """返回正在监听指定 TCP 端口的进程 PID 列表。"""
    pids: list[int] = []
    needle = f":{port}"

    if sys.platform == "win32":
        proc = subprocess.run(
            ["netstat", "-ano"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        for line in proc.stdout.splitlines():
            if needle not in line or "LISTENING" not in line.upper():
                continue
            parts = line.split()
            if len(parts) < 5:
                continue
            try:
                pid = int(parts[-1])
            except ValueError:
                continue
            if pid > 0:
                pids.append(pid)
    else:
        proc = subprocess.run(
            ["lsof", "-nP", f"-iTCP:{port}", "-sTCP:LISTEN", "-t"],
            capture_output=True,
            text=True,
            check=False,
        )
        for line in proc.stdout.splitlines():
            line = line.strip()
            if line.isdigit():
                pids.append(int(line))

    seen: set[int] = set()
    unique: list[int] = []
    for pid in pids:
        if pid not in seen:
            seen.add(pid)
            unique.append(pid)
    return unique


def free_port(port: int) -> int:
    """结束占用端口的进程，返回成功结束的数量。"""
    my_pid = os.getpid()
    killed = 0
    for pid in _pids_on_port(port):
        if pid == my_pid:
            continue
        if sys.platform == "win32":
            r = subprocess.run(
                ["taskkill", "/F", "/PID", str(pid)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
        else:
            r = subprocess.run(["kill", "-9", str(pid)], capture_output=True, check=False)
        if r.returncode == 0:
            killed += 1
            print(f"[JingjuViz] 已释放端口 {port}（结束 PID {pid}）")
        else:
            err = (r.stderr or r.stdout or "").strip()
            print(f"[JingjuViz] 无法结束 PID {pid}: {err or 'unknown'}")
    if killed:
        time.sleep(0.4)
    return killed


def run_py(script: str, *args: str) -> None:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(PY) + os.pathsep + env.get("PYTHONPATH", "")
    subprocess.run(
        [sys.executable, str(PY / script), *args],
        cwd=ROOT,
        env=env,
        check=True,
    )


def start_vite() -> subprocess.Popen:
    return subprocess.Popen(
        ["npx", "vite", "--host", HOST, "--port", str(PORT), "--strictPort"],
        cwd=ROOT,
        shell=sys.platform == "win32",
    )


def main() -> int:
    os.chdir(ROOT)
    print("[JingjuViz] ChinaVis 2026 赛道1-I")
    print(f"[JingjuViz] 检查端口 {PORT} …")
    n = free_port(PORT)
    if n == 0:
        print(f"[JingjuViz] 端口 {PORT} 空闲")

    from paths import PLAYS_JSONL, DASHBOARD_JSON, ZIP_DIR

    if not ZIP_DIR.is_dir():
        print(f"ERROR: 缺少数据集目录 {ZIP_DIR}")
        return 1

    if not PLAYS_JSONL.is_file():
        print("Building catalog + parsing PDFs (first run, may take a while)…")
        run_py("build_catalog.py")
        run_py("parse_pdfs.py", "--resume")

    if not DASHBOARD_JSON.is_file():
        run_py("precompute.py")

    fig_dir = ROOT / "docs" / "figures"
    if not any(fig_dir.glob("task*.png")):
        run_py("generate_figures.py")
        run_py("export_report.py")

    if not (ROOT / "node_modules").is_dir():
        print("npm install…")
        subprocess.run(["npm", "install"], cwd=ROOT, shell=sys.platform == "win32", check=True)

    print(f"[JingjuViz] 启动开发服务 {URL}")
    proc = start_vite()
    webbrowser.open(URL)
    try:
        return proc.wait()
    except KeyboardInterrupt:
        print("\n[JingjuViz] 正在关闭…")
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
        free_port(PORT)
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
