#!/usr/bin/env python3
"""Check PKULaw connectivity without printing credentials or editing config."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess


# Local CLI checks should finish quickly; actual network calls are performed by the MCP client.
TIMEOUT_SECONDS = 20


def run(command: list[str]) -> dict:
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SECONDS,
            encoding="utf-8",
            errors="replace",
        )
        return {
            "ok": result.returncode == 0,
            "returncode": result.returncode,
            "stdout": result.stdout.strip(),
            "stderr": result.stderr.strip(),
        }
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def detect_registered_clients() -> list[str]:
    clients: list[str] = []
    if shutil.which("codex"):
        result = run(["codex", "mcp", "list"])
        output = (result.get("stdout", "") + "\n" + result.get("stderr", "")).lower()
        if "pkulaw" in output and "enabled" in output:
            clients.append("codex")
    claude = shutil.which("claude.cmd") or shutil.which("claude")
    if claude:
        result = run([claude, "mcp", "list"])
        output = (result.get("stdout", "") + "\n" + result.get("stderr", "")).lower()
        if "pkulaw" in output:
            clients.append("claude-code")
    return clients


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args()

    authorization_present = bool(
        os.environ.get("PKULAW_MCP_AUTHORIZATION", "").strip()
        or os.environ.get("PKULAW_API_KEY", "").strip()
    )
    registered_clients = detect_registered_clients()
    cli = shutil.which("pkulaw-mcp")
    check_result = None
    tools_result = None

    if cli:
        check_result = run([cli, "check"])
        if check_result.get("ok"):
            tools_result = run([cli, "tools"])

    if check_result and check_result.get("ok") and tools_result and tools_result.get("ok"):
        status = "READY"
        message = "北大法宝 CLI 已完成连通和工具清单验证。"
    elif registered_clients:
        status = "CONFIGURED_UNVERIFIED"
        message = "检测到已启用的北大法宝 MCP 配置；仍需由客户端实际调用一个工具确认连通。"
    elif cli and not authorization_present:
        status = "NO_AUTH"
        message = "已安装北大法宝 CLI，但未检测到本地鉴权配置。请在本地完成官方初始化，不要在对话中粘贴 Token。"
    elif not cli:
        status = "NO_CLIENT"
        message = "未检测到北大法宝 CLI 或已启用的 MCP 配置。请按北大法宝当前官方文档配置。"
    else:
        status = "ERROR"
        message = "北大法宝连接未通过验证。"

    payload = {
        "status": status,
        "message": message,
        "authorization_environment_present": authorization_present,
        "registered_clients": registered_clients,
        "pkulaw_cli_installed": bool(cli),
        "check_ok": bool(check_result and check_result.get("ok")),
        "tools_ok": bool(tools_result and tools_result.get("ok")),
    }
    if args.as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(status)
        print(message)
    return 0 if status in {"READY", "CONFIGURED_UNVERIFIED"} else 1


if __name__ == "__main__":
    raise SystemExit(main())

