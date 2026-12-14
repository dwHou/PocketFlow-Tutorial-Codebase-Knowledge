"""Call the official Claude Code CLI using its existing local authentication."""

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


def find_claude_cli() -> str:
    configured = os.getenv("CLAUDE_CLI")
    if configured is not None:
        executable = shutil.which(configured.strip())
        if not executable:
            raise ValueError("CLAUDE_CLI must point to an executable Claude Code CLI")
        return str(Path(executable).resolve())
    executable = shutil.which("claude")
    if executable:
        return str(Path(executable).resolve())
    for candidate in (
        Path.home() / ".local/bin/claude",
        Path("/opt/homebrew/bin/claude"),
        Path("/usr/local/bin/claude"),
    ):
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate.resolve())
    raise ValueError(
        "Claude Code CLI not found. Install the official CLI or set CLAUDE_CLI "
        "to its full executable path in .env."
    )


def call_claude(prompt: str) -> str:
    """Treat repository text as untrusted input, with no tools or shell access.

    Credentials remain managed by the CLI. User/project settings, hooks and MCP
    integrations are excluded; managed organizational policies still apply.
    """
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("Claude requires a non-empty text prompt")
    if len(prompt) > 8_000_000:
        raise ValueError("Claude prompt is too large; analyze fewer or smaller files")
    executable = find_claude_cli()
    model = os.getenv("CLAUDE_MODEL", "").strip()
    if model and not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}", model):
        raise ValueError("CLAUDE_MODEL contains an invalid model name")
    effort = os.getenv("CLAUDE_EFFORT", "").strip().lower()
    if effort and effort not in {"low", "medium", "high", "xhigh", "max"}:
        raise ValueError("CLAUDE_EFFORT must be low, medium, high, xhigh or max")
    try:
        timeout = int(os.getenv("CLAUDE_TIMEOUT", "600"))
    except ValueError:
        raise ValueError("CLAUDE_TIMEOUT must be an integer from 1 to 3600") from None
    if not 1 <= timeout <= 3600:
        raise ValueError("CLAUDE_TIMEOUT must be an integer from 1 to 3600")
    command = [
        executable, "--print", "--output-format", "json",
        "--tools", "", "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}',
        "--setting-sources", "", "--disable-slash-commands", "--no-chrome",
        "--no-session-persistence",
    ]
    if model:
        command.extend(["--model", model])
    environment = os.environ.copy()
    if effort:
        command.extend(["--effort", effort])
        # Claude's official variable outranks --effort, so keep both consistent.
        environment["CLAUDE_CODE_EFFORT_LEVEL"] = effort
    with tempfile.TemporaryDirectory(prefix="pocketflow-claude-") as directory:
        try:
            result = subprocess.run(
                command, input=prompt, text=True, encoding="utf-8", cwd=directory,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                timeout=timeout, check=True, env=environment,
            )
        except subprocess.TimeoutExpired:
            raise RuntimeError("Claude timed out. Try fewer files or increase CLAUDE_TIMEOUT.") from None
        except subprocess.CalledProcessError:
            raise RuntimeError(
                "Claude Code failed. Open the CLI and check company login, "
                "workspace access, model availability and network connectivity. "
                "Raw diagnostics were hidden to protect source content and credentials."
            ) from None
        except OSError:
            raise RuntimeError("Could not start Claude Code. Check CLAUDE_CLI and permissions.") from None
    if len(result.stdout) > 8_000_000:
        raise RuntimeError("Claude returned an oversized response")
    try:
        payload = json.loads(result.stdout)
    except (ValueError, TypeError):
        raise RuntimeError("Claude Code returned an invalid JSON response") from None
    if (
        not isinstance(payload, dict)
        or payload.get("type") != "result"
        or payload.get("subtype") != "success"
        or payload.get("is_error", False) is not False
    ):
        raise RuntimeError("Claude Code did not complete successfully. Check CLI login and usage limits.")
    response = payload.get("result")
    if not isinstance(response, str) or not response.strip():
        raise RuntimeError("Claude Code returned an empty response")
    return response.strip()
