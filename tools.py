import os
import subprocess
from pathlib import Path

MAX_READ_CHARS = 8000
MAX_CMD_CHARS = 4000


def read_file(path: str) -> str:
    try:
        content = Path(path).read_text(encoding="utf-8", errors="replace")
        if len(content) > MAX_READ_CHARS:
            content = content[:MAX_READ_CHARS] + f"\n... (truncated, {len(content)} total chars)"
        return content
    except Exception as e:
        return f"Error reading {path}: {e}"


def write_file(path: str, content: str) -> str:
    try:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        return f"File written: {path}"
    except Exception as e:
        return f"Error writing {path}: {e}"


def run_command(command: str) -> str:
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30,
        )
        output = result.stdout + result.stderr
        if len(output) > MAX_CMD_CHARS:
            output = output[:MAX_CMD_CHARS] + f"\n... (truncated)"
        if not output:
            output = f"(exit code {result.returncode}, no output)"
        return output
    except subprocess.TimeoutExpired:
        return "Error: command timed out after 30 seconds"
    except Exception as e:
        return f"Error running command: {e}"


def list_files(path: str = ".") -> str:
    try:
        entries = sorted(Path(path).iterdir(), key=lambda p: (p.is_file(), p.name))
        lines = []
        for e in entries:
            prefix = "  " if e.is_file() else "  [dir] "
            lines.append(f"{prefix}{e.name}")
        return f"{path}/\n" + "\n".join(lines) if lines else f"{path}/ (empty)"
    except Exception as e:
        return f"Error listing {path}: {e}"


TOOL_MAP = {
    "read_file": lambda inp: read_file(inp["path"]),
    "write_file": lambda inp: write_file(inp["path"], inp["content"]),
    "run_command": lambda inp: run_command(inp["command"]),
    "list_files": lambda inp: list_files(inp.get("path", ".")),
}


def dispatch(name: str, inputs: dict) -> str:
    fn = TOOL_MAP.get(name)
    if fn is None:
        return f"Unknown tool: {name}"
    return fn(inputs)
