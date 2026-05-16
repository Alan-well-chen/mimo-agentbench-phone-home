from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict

from .base import SimpleTool
from mimo_agentbench.models import ToolResult


class CodeRunPythonTool(SimpleTool):
    """Run Python code in a temporary local process.

    This is an MVP sandbox. For production:
    - run in an isolated container
    - apply CPU/memory/network limits
    - block file system writes
    - add security policy
    """

    def __init__(self) -> None:
        super().__init__(
            name="code.run_python",
            description="Run Python code with a simple timeout. Args: code."
        )

    def run(self, args: Dict[str, Any], state: Dict[str, Any]) -> ToolResult:
        code = str(args.get("code", ""))
        if not code:
            return self.fail("Missing code")

        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "main.py"
            path.write_text(code, encoding="utf-8")
            try:
                proc = subprocess.run(
                    [sys.executable, str(path)],
                    capture_output=True,
                    text=True,
                    timeout=5,
                    cwd=td,
                )
            except subprocess.TimeoutExpired:
                return self.fail("Code execution timed out", {"code": code})

        output = {
            "code": code,
            "stdout": proc.stdout,
            "stderr": proc.stderr,
            "returncode": proc.returncode,
            "test_passed": proc.returncode == 0,
        }
        state.setdefault("code", {}).setdefault("runs", []).append(output)
        ok = proc.returncode == 0
        if ok:
            return self.ok(output)
        return self.fail("Python process returned non-zero exit code", output)
