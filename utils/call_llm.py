import os
import logging
import json
import argparse
import hashlib
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
import requests
from dotenv import load_dotenv
from datetime import datetime

# Also load configuration when this module is run directly from any directory.
load_dotenv(Path(__file__).resolve().parents[1] / ".env")

# Configure logging
log_directory = os.getenv("LOG_DIR", "logs")
os.makedirs(log_directory, exist_ok=True)
log_file = os.path.join(
    log_directory, f"llm_calls_{datetime.now().strftime('%Y%m%d')}.log"
)

# Set up logger
logger = logging.getLogger("llm_logger")
logger.setLevel(logging.INFO)
logger.propagate = False  # Prevent propagation to root logger
file_handler = logging.FileHandler(log_file, encoding='utf-8')
file_handler.setFormatter(
    logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
)
logger.addHandler(file_handler)

# Simple cache configuration
cache_file = "llm_cache.json"


def load_cache():
    try:
        with open(cache_file, 'r') as f:
            return json.load(f)
    except:
        logger.warning(f"Failed to load cache.")
    return {}


def save_cache(cache):
    try:
        with open(cache_file, 'w') as f:
            json.dump(cache, f)
    except:
        logger.warning(f"Failed to save cache")


def get_llm_provider():
    provider = os.getenv("LLM_PROVIDER", "").strip().upper()
    if not provider and (os.getenv("GEMINI_PROJECT_ID") or os.getenv("GEMINI_API_KEY")):
        provider = "GEMINI"
    # if necessary, add ANTHROPIC/OPENAI
    return provider


def _provider_argument(value: str) -> str:
    provider = value.strip().upper()
    if not re.fullmatch(r"[A-Z][A-Z0-9_]{0,31}", provider):
        raise argparse.ArgumentTypeError("provider must contain letters, digits or underscores")
    return provider


def _model_argument(value: str) -> str:
    model = value.strip()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:/@\[\]-]{0,255}", model):
        raise argparse.ArgumentTypeError("invalid model name")
    return model


def add_llm_arguments(parser):
    parser.add_argument("--provider", type=_provider_argument,
                        help="LLM provider (e.g. CODEX, CLAUDE, GEMINI, OLLAMA); overrides LLM_PROVIDER")
    parser.add_argument("--model", type=_model_argument,
                        help="Model name for the selected provider; overrides its *_MODEL environment variable")


def apply_llm_arguments(args, parser):
    provider = args.provider or get_llm_provider()
    if args.model and not provider:
        parser.error("--model requires --provider or a configured LLM_PROVIDER")
    if args.provider:
        os.environ["LLM_PROVIDER"] = args.provider
    if args.model:
        os.environ[f"{provider}_MODEL"] = args.model


def get_llm_model():
    provider = get_llm_provider()
    model = os.getenv(f"{provider}_MODEL", "").strip()
    if not model and provider == "GEMINI":
        model = "gemini-2.5-pro-exp-03-25"
    return model


def get_llm_effort():
    provider = get_llm_provider()
    effort = os.getenv(f"{provider}_EFFORT", "").strip().lower()
    if effort and effort not in {"none", "minimal", "low", "medium", "high", "xhigh", "max"}:
        raise ValueError("LLM effort must be a supported level such as low, medium or high")
    return effort


def _call_llm_provider(prompt: str) -> str:
    """
    Call an LLM provider based on environment variables.
    Environment variables:
    - LLM_PROVIDER: "OLLAMA" or "XAI"
    - <provider>_MODEL: Model name (e.g., OLLAMA_MODEL, XAI_MODEL)
    - <provider>_BASE_URL: Base URL without endpoint (e.g., OLLAMA_BASE_URL, XAI_BASE_URL)
    - <provider>_API_KEY: API key (e.g., OLLAMA_API_KEY, XAI_API_KEY; optional for providers that don't require it)
    The endpoint /v1/chat/completions will be appended to the base URL.
    """
    # Read the provider from environment variable
    provider = get_llm_provider()
    if not provider:
        raise ValueError("LLM_PROVIDER environment variable is required")

    # Construct the names of the other environment variables
    model_var = f"{provider}_MODEL"
    base_url_var = f"{provider}_BASE_URL"
    api_key_var = f"{provider}_API_KEY"

    # Read the provider-specific variables
    model = os.environ.get(model_var)
    base_url = os.environ.get(base_url_var)
    api_key = os.environ.get(api_key_var, "")  # API key is optional, default to empty string

    # Validate required variables
    if not model:
        raise ValueError(f"{model_var} environment variable is required")
    if not base_url:
        raise ValueError(f"{base_url_var} environment variable is required")

    # Append the endpoint to the base URL
    url = f"{base_url.rstrip('/')}/v1/chat/completions"

    # Configure headers and payload based on provider
    headers = {
        "Content-Type": "application/json",
    }
    if api_key:  # Only add Authorization header if API key is provided
        headers["Authorization"] = f"Bearer {api_key}"

    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.7,
    }

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=(10, 600))
        response.raise_for_status()
        response_json = response.json()
        return response_json["choices"][0]["message"]["content"]
    except requests.exceptions.HTTPError:
        raise RuntimeError(f"{provider} API returned an HTTP error. Check credentials and model access.") from None
    except requests.exceptions.ConnectionError:
        raise Exception(f"Failed to connect to {provider} API. Check your network connection.")
    except requests.exceptions.Timeout:
        raise Exception(f"Request to {provider} API timed out.")
    except requests.exceptions.RequestException:
        raise RuntimeError(f"Request to {provider} failed. Check the API configuration.") from None
    except ValueError:
        raise Exception(f"Failed to parse response as JSON from {provider}. The server might have returned an invalid response.")

def _find_bundled_codex_cli():
    """Look only in local application folders, never in the analyzed repository."""
    layouts = (
        "ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex",
        "Codex.app/Contents/Resources/codex",
    )
    for root in (Path("/Applications"), Path.home() / "Applications"):
        for layout in layouts:
            # Include one category folder, e.g. /Applications/BestTools/.
            candidates = [root / layout, *sorted(root.glob(f"*/{layout}"))]
            for candidate in candidates:
                if candidate.is_file() and os.access(candidate, os.X_OK):
                    return str(candidate.resolve())
    return None


def _find_codex_cli() -> str:
    """Honor an explicit executable setting before PATH and installed apps."""
    configured = os.getenv("CODEX_CLI")
    if configured is not None:
        executable = shutil.which(configured.strip())
        if not executable:
            raise ValueError("CODEX_CLI is not an executable. Set it to the full Codex CLI path.")
        return str(Path(executable).resolve())
    executable = shutil.which("codex") or _find_bundled_codex_cli()
    if not executable:
        raise ValueError(
            "Codex CLI not found in PATH or installed apps. Set CODEX_CLI in .env "
            "to its full executable path, or install the official CLI and run `codex login`."
        )
    return str(Path(executable).resolve())


def _call_llm_codex(prompt: str) -> str:
    """Use the official Codex CLI's existing login, without reading its credentials.

    Prompts may contain untrusted repository content. Pass them over stdin, run
    outside the repository with read-only permissions, and disable integrations.
    Captured CLI diagnostics are deliberately excluded from logs and exceptions.
    """
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("Codex requires a non-empty text prompt")
    if len(prompt) > 8_000_000:
        raise ValueError("Codex prompt is too large; analyze fewer or smaller files")
    executable = _find_codex_cli()
    model = os.getenv("CODEX_MODEL", "").strip()
    if model and not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}", model):
        raise ValueError("CODEX_MODEL contains an invalid model name")
    try:
        timeout = int(os.getenv("CODEX_TIMEOUT", "600"))
    except ValueError:
        raise ValueError("CODEX_TIMEOUT must be an integer from 1 to 3600") from None
    if not 1 <= timeout <= 3600:
        raise ValueError("CODEX_TIMEOUT must be an integer from 1 to 3600")
    effort = get_llm_effort()
    if effort and effort not in {"none", "minimal", "low", "medium", "high", "xhigh"}:
        raise ValueError("CODEX_EFFORT must be none, minimal, low, medium, high or xhigh")

    with tempfile.TemporaryDirectory(prefix="pocketflow-codex-") as directory:
        output = Path(directory) / "response.txt"
        command = [
            executable, "exec", "--ignore-user-config", "--ephemeral",
            "--sandbox", "read-only", "--skip-git-repo-check", "--color", "never",
            "-c", 'approval_policy="never"',
            "-c", "features.shell_tool=false",
            "-c", "features.apps=false",
            "-c", "features.hooks=false",
            "-c", "features.multi_agent=false",
            "-c", "features.remote_plugin=false",
            "-c", 'web_search="disabled"',
            "--output-last-message", str(output),
        ]
        if model:
            command.extend(["--model", model])
        if effort:
            command.extend(["-c", f'model_reasoning_effort="{effort}"'])
        command.append("-")
        try:
            subprocess.run(
                command, input=prompt, text=True, encoding="utf-8",
                cwd=directory, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                timeout=timeout, check=True,
            )
        except subprocess.TimeoutExpired:
            raise RuntimeError("Codex timed out. Try fewer files or increase CODEX_TIMEOUT.") from None
        except subprocess.CalledProcessError:
            raise RuntimeError(
                "Codex failed. Check `codex login status`, workspace access, model "
                "availability and network connectivity. CLI diagnostics were hidden "
                "to avoid exposing repository content or credentials."
            ) from None
        except OSError:
            raise RuntimeError("Could not start Codex CLI. Check CODEX_CLI and permissions.") from None
        try:
            response = output.read_text(encoding="utf-8").strip()
        except OSError:
            raise RuntimeError("Codex did not produce a readable response") from None
        if not response:
            raise RuntimeError("Codex returned an empty response")
        return response


def call_llm(prompt: str, use_cache: bool = True) -> str:
    provider = get_llm_provider()
    # Do not reuse a different provider/model's answer after switching models.
    # Hash the namespace and prompt so new cache keys do not contain source text.
    cache_key = hashlib.sha256(json.dumps(
        [provider, get_llm_model(), get_llm_effort(), os.getenv(f"{provider}_BASE_URL", ""), prompt],
        ensure_ascii=False,
    ).encode("utf-8")).hexdigest()
    # Check cache if enabled
    if use_cache:
        # Load cache from disk
        cache = load_cache()
        # Return from cache if exists
        if cache_key in cache:
            return cache[cache_key]

    if provider == "CODEX":
        response_text = _call_llm_codex(prompt)
    elif provider == "CLAUDE":
        if __package__:
            from .call_claude import call_claude
        else:
            from call_claude import call_claude

        response_text = call_claude(prompt)
    elif provider == "GEMINI":
        response_text = _call_llm_gemini(prompt)
    else:  # generic method using a URL that is OpenAI compatible API (Ollama, ...)
        response_text = _call_llm_provider(prompt)

    logger.info("LLM call completed")

    # Update cache if enabled
    if use_cache:
        # Load cache again to avoid overwrites
        cache = load_cache()
        # Add to cache and save
        cache[cache_key] = response_text
        save_cache(cache)

    return response_text


def _call_llm_gemini(prompt: str) -> str:
    from google import genai

    if os.getenv("GEMINI_PROJECT_ID"):
        client = genai.Client(
            vertexai=True,
            project=os.getenv("GEMINI_PROJECT_ID"),
            location=os.getenv("GEMINI_LOCATION", "us-central1")
        )
    elif os.getenv("GEMINI_API_KEY"):
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    else:
        raise ValueError("Either GEMINI_PROJECT_ID or GEMINI_API_KEY must be set in the environment")
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-pro-exp-03-25")
    response = client.models.generate_content(
        model=model,
        contents=[prompt]
    )
    return response.text

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Test the configured LLM with a greeting")
    add_llm_arguments(parser)
    apply_llm_arguments(parser.parse_args(), parser)
    test_prompt = "Hello, how are you?"

    # First call - should hit the API
    print(f"Making call... provider={get_llm_provider()}, model={get_llm_model() or '(CLI default)'}, effort={get_llm_effort() or '(CLI default)'}")
    response1 = call_llm(test_prompt, use_cache=False)
    print(f"Response: {response1}")
