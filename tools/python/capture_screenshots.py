"""Capture real UI screenshot for task5 (optional Playwright)."""
from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

from paths import FIGURES, ROOT

OUT = FIGURES / "task5_system_screenshot.png"
PORT = 5173
URL = f"http://127.0.0.1:{PORT}/app.html"


def capture_playwright() -> bool:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return False

    proc = subprocess.Popen(
        ["npx", "vite", "--host", "127.0.0.1", "--port", str(PORT), "--strictPort"],
        cwd=ROOT,
        shell=sys.platform == "win32",
    )
    try:
        time.sleep(3)
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1280, "height": 800})
            page.goto(URL, wait_until="networkidle", timeout=60000)
            time.sleep(2)
            FIGURES.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(OUT), full_page=False)
            browser.close()
        print(f"Playwright screenshot -> {OUT}")
        return True
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=8)
        except subprocess.TimeoutExpired:
            proc.kill()


def main() -> int:
    if capture_playwright():
        return 0
    print("Playwright not installed; keep matplotlib composite from generate_figures.py")
    print("  pip install playwright && playwright install chromium")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
