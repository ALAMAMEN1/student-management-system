#!/usr/bin/env python3
"""Small WebDriver client (no third-party dependency) used for documentation shots.

    python3 scripts/screenshot.py URL OUT.png --width 1440 --height 980 \
        --wait "table.data" --delay 0.4
"""
from __future__ import annotations

import argparse
import base64
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

DRIVER = "http://127.0.0.1:4444"


def request(method: str, path: str, payload: dict | None = None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(DRIVER + path, data=data, method=method,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as response:
        body = json.loads(response.read() or b"{}")
    if "value" in body and isinstance(body["value"], dict) and body["value"].get("error"):
        raise RuntimeError(body["value"])
    return body.get("value")


def wait_for(session: str, selector: str, timeout: float = 15.0) -> None:
    script = ("const el = document.querySelector(arguments[0]);"
              "return !!(el && el.getBoundingClientRect().height > 0);")
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            if request("POST", f"/session/{session}/execute/sync",
                       {"script": script, "args": [selector]}):
                return
        except Exception:
            pass
        time.sleep(0.2)
    raise TimeoutError(f"selector not found: {selector}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    parser.add_argument("output")
    parser.add_argument("--width", type=int, default=1440)
    parser.add_argument("--height", type=int, default=980)
    parser.add_argument("--wait", default="body")
    parser.add_argument("--delay", type=float, default=0.35)
    parser.add_argument("--scroll", type=int, default=0)
    parser.add_argument("--click", default=None, help="CSS selector to click before the shot")
    args = parser.parse_args()

    driver = subprocess.Popen(["geckodriver", "--port", "4444"],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:
                request("GET", "/status")
                break
            except Exception:
                time.sleep(0.2)
        session = request("POST", "/session", {
            "capabilities": {"alwaysMatch": {
                "browserName": "firefox",
                "moz:firefoxOptions": {"args": ["-headless"]},
            }}
        })["sessionId"]
        try:
            request("POST", f"/session/{session}/window/rect",
                    {"x": 0, "y": 0, "width": args.width, "height": args.height})
            request("POST", f"/session/{session}/url", {"url": args.url})
            wait_for(session, args.wait)
            if args.click:
                request("POST", f"/session/{session}/execute/sync", {
                    "script": "const el = document.querySelector(arguments[0]);"
                              "if (!el) throw new Error('missing ' + arguments[0]); el.click();",
                    "args": [args.click]})
                time.sleep(0.5)
                request("POST", f"/session/{session}/execute/sync", {
                    "script": "window.scrollTo(0, 0);", "args": []})
            if args.scroll:
                request("POST", f"/session/{session}/execute/sync", {
                    "script": "window.scrollTo(0, arguments[0]);", "args": [args.scroll]})
            time.sleep(args.delay)
            encoded = request("GET", f"/session/{session}/screenshot")
            Path(args.output).parent.mkdir(parents=True, exist_ok=True)
            Path(args.output).write_bytes(base64.b64decode(encoded))
            print(f"saved {args.output}")
        finally:
            try:
                request("DELETE", f"/session/{session}")
            except Exception:
                pass
    finally:
        driver.terminate()
        driver.wait(timeout=10)


if __name__ == "__main__":
    main()
