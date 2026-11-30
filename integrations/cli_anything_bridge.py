"""CLI-Anything read-only discovery bridge for Invisible Solutions.

Run this module directly or import CliAnythingTool in OpenJarvis.
No agent-triggered installs, arbitrary shell, or remote desktop access.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

APPS = ("blender", "gimp", "inkscape", "freecad", "libreoffice", "comfyui", "drawio", "kdenlive", "audacity", "qgis")
ACTIONS = ("status", "list", "search", "info", "help")

def execute(action, app=""):
    if action not in ACTIONS:
        return {"ok": False, "error": "Unsupported action"}
    if action in ("info", "help") and app not in APPS:
        return {"ok": False, "error": "Application not approved"}
    if action == "search" and not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 _-]{0,63}", app):
        return {"ok": False, "error": "Invalid search"}
    hub = shutil.which("cli-hub")
    if action == "status":
        return {"ok": True, "hub_installed": bool(hub), "adapters": {name: bool(shutil.which("cli-anything-" + name)) for name in APPS}}
    if action == "help":
        exe = shutil.which("cli-anything-" + app)
        argv = [exe, "--help"] if exe else None
    else:
        argv = [hub, action] + ([app] if action in ("search", "info") else []) if hub else None
    if not argv:
        return {"ok": False, "error": "Required CLI is not installed on this host"}
    # Limit inherited environment; do not pass API keys or cloud credentials.
    with tempfile.TemporaryDirectory(prefix="jarvis-cli-") as work:
        env = {"PATH": os.environ.get("PATH", ""), "HOME": work, "LANG": "C.UTF-8", "TMPDIR": work}
        try:
            with tempfile.TemporaryFile() as out:
                proc = subprocess.run(argv, cwd=work, env=env, stdin=subprocess.DEVNULL,
                    stdout=out, stderr=subprocess.STDOUT, timeout=20, check=False)
                out.seek(0)
                data = out.read(16001)
            return {"ok": proc.returncode == 0, "exit_code": proc.returncode,
                    "output": data[:16000].decode("utf-8", "replace"), "truncated": len(data) > 16000}
        except (OSError, subprocess.TimeoutExpired):
            return {"ok": False, "error": "CLI unavailable or timed out"}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=ACTIONS)
    parser.add_argument("app", nargs="?", default="")
    args = parser.parse_args()
    result = execute(args.action, args.app)
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["ok"] else 1

# Native OpenJarvis interface. CLI mode works without OpenJarvis installed.
try:
    from openjarvis.core.registry import ToolRegistry
    from openjarvis.tools._stubs import BaseTool, ToolSpec
    from openjarvis.core.types import ToolResult
except ImportError:
    pass
else:
    @ToolRegistry.register("cli_anything")
    class CliAnythingTool(BaseTool):
        tool_id = "cli_anything"

        @property
        def spec(self):
            return ToolSpec(name=self.tool_id,
                description="Discover CLI-Anything adapters, check installation and inspect command help. Read-only. Does not control desktop apps yet.",
                parameters={"type": "object", "properties": {
                    "action": {"type": "string", "enum": list(ACTIONS)},
                    "app": {"type": "string"}}, "required": ["action"], "additionalProperties": False},
                category="integration")

        def execute(self, **params):
            result = execute(params.get("action", ""), params.get("app", ""))
            return ToolResult(tool_name=self.tool_id, content=json.dumps(result), success=result["ok"])

if __name__ == "__main__":
    raise SystemExit(main())
