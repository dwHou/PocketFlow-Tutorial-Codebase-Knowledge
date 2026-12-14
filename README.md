<h1 align="center">Turns Codebase into Easy Tutorial with AI</h1>

![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
 <a href="https://discord.gg/hUHHE9Sa6T">
    <img src="https://img.shields.io/discord/1346833819172601907?logo=discord&style=flat">
</a>
> *Ever stared at a new codebase written by others feeling completely lost? This tutorial shows you how to build an AI agent that analyzes GitHub repositories and creates beginner-friendly tutorials explaining exactly how the code works.*

<p align="center">
  <img
    src="./assets/banner.png" width="800"
  />
</p>

This is a tutorial project of [Pocket Flow](https://github.com/The-Pocket/PocketFlow), a 100-line LLM framework. It crawls GitHub repositories and builds a knowledge base from the code. It analyzes entire codebases to identify core abstractions and how they interact, and transforms complex code into beginner-friendly tutorials with clear visualizations.


- Check out the [book "Crack Any Codebase with AI"](https://www.manning.com/books/crack-any-codebase-with-ai) for more! 
 
- Check out the [YouTube Development Tutorial](https://youtu.be/AFY67zOpbSo) for more!

- Check out the [Substack Post Tutorial](https://zacharyhuang.substack.com/p/ai-codebase-knowledge-builder-full) for more!

&nbsp;&nbsp;**🔸 🎉 Reached Hacker News Front Page** (April 2025) with >900 up‑votes:  [Discussion »](https://news.ycombinator.com/item?id=43739456)



## ⭐ Example Results for Popular GitHub Repositories!

<p align="center">
    <img
      src="./assets/example.png" width="600"
    />
</p>

🤯 All these tutorials are generated **entirely by AI** by crawling the GitHub repo!

- [AutoGen Core](https://the-pocket.github.io/PocketFlow-Tutorial-Codebase-Knowledge/AutoGen%20Core) - Build AI teams that talk, think, and solve problems together like coworkers!

- [Browser Use](https://the-pocket.github.io/PocketFlow-Tutorial-Codebase-Knowledge/Browser%20Use) - Let AI surf the web for you, clicking buttons and filling forms like a digital assistant!

- [Celery](https://the-pocket.github.io/PocketFlow-Tutorial-Codebase-Knowledge/Celery) - Supercharge your app with background tasks that run while you sleep!

- [Click](https://the-pocket.github.io/PocketFlow-Tutorial-Codebase-Knowledge/Click) - Turn Python functions into slick command-line tools with just a decorator!

- [Codex](https://the-pocket.github.io/PocketFlow-Tutorial-Codebase-Knowledge/Codex) - Turn plain English into working code with this AI terminal wizard!

- [Crawl4AI](https://the-pocket.github.io/PocketFlow-Tutorial-Codebase-Knowledge/Crawl4AI) - Train your AI to extract exactly what matters from any website!

- [CrewAI](https://the-pocket.github.io/PocketFlow-Tutorial-Codebase-Knowledge/CrewAI) - Assemble a dream team of AI specialists to tackle impossible problems!

- [DSPy](https://the-pocket.github.io/PocketFlow-Tutorial-Codebase-Knowledge/DSPy) - Build LLM apps like Lego blocks that optimize themselves!

- [FastAPI](https://the-pocket.github.io/PocketFlow-Tutorial-Codebase-Knowledge/FastAPI) - Create APIs at lightning speed with automatic docs that clients will love!

- [Flask](https://the-pocket.github.io/PocketFlow-Tutorial-Codebase-Knowledge/Flask) - Craft web apps with minimal code that scales from prototype to production!

- [Google A2A](https://the-pocket.github.io/PocketFlow-Tutorial-Codebase-Knowledge/Google%20A2A) - The universal language that lets AI agents collaborate across borders!

- [LangGraph](https://the-pocket.github.io/PocketFlow-Tutorial-Codebase-Knowledge/LangGraph) - Design AI agents as flowcharts where each step remembers what happened before!

- [LevelDB](https://the-pocket.github.io/PocketFlow-Tutorial-Codebase-Knowledge/LevelDB) - Store data at warp speed with Google's engine that powers blockchains!

- [MCP Python SDK](https://the-pocket.github.io/PocketFlow-Tutorial-Codebase-Knowledge/MCP%20Python%20SDK) - Build powerful apps that communicate through an elegant protocol without sweating the details!

- [NumPy Core](https://the-pocket.github.io/PocketFlow-Tutorial-Codebase-Knowledge/NumPy%20Core) - Master the engine behind data science that makes Python as fast as C!

- [OpenManus](https://the-pocket.github.io/PocketFlow-Tutorial-Codebase-Knowledge/OpenManus) - Build AI agents with digital brains that think, learn, and use tools just like humans do!

- [PocketFlow](https://the-pocket.github.io/PocketFlow-Tutorial-Codebase-Knowledge/PocketFlow) - 100-line LLM framework. Let Agents build Agents!

- [Pydantic Core](https://the-pocket.github.io/PocketFlow-Tutorial-Codebase-Knowledge/Pydantic%20Core) - Validate data at rocket speed with just Python type hints!

- [Requests](https://the-pocket.github.io/PocketFlow-Tutorial-Codebase-Knowledge/Requests) - Talk to the internet in Python with code so simple it feels like cheating!

- [SmolaAgents](https://the-pocket.github.io/PocketFlow-Tutorial-Codebase-Knowledge/SmolaAgents) - Build tiny AI agents that punch way above their weight class!

- Showcase Your AI-Generated Tutorials in [Discussions](https://github.com/The-Pocket/PocketFlow-Tutorial-Codebase-Knowledge/discussions)!

## 🚀 Getting Started

1. Clone this repository
   ```bash
   git clone https://github.com/The-Pocket/PocketFlow-Tutorial-Codebase-Knowledge
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Configure the LLM in a `.env` file at the project root. Both `main.py` and `python utils/call_llm.py` load this file automatically; existing shell environment variables take precedence. See [`.env.sample`](./.env.sample) for alternatives.

   **Use your existing Codex login without an API key:** install the official [Codex CLI](https://developers.openai.com/codex/cli), run `codex login` with your ChatGPT/company account, and set:
   ```dotenv
   LLM_PROVIDER=CODEX
   CODEX_TIMEOUT=600
   CODEX_MODEL=gpt-6.1-sol
   CODEX_EFFORT=high
   ```
   The script first uses `CODEX_CLI` if set, then searches `PATH`, then the bundled CLI in ChatGPT/Codex apps under `/Applications` or `~/Applications` (including one category subfolder). If your terminal reports `codex: command not found`, you can still run this Python script using the bundled CLI. For another installation location, set `CODEX_CLI=/absolute/path/to/codex` in `.env`. To log in manually, run that full executable path followed by `login`.

   This uses official `codex exec`, subject to your workspace permissions and Codex usage limits. It does not turn the login into an OpenAI API key. Use a recent CLI supporting `--ignore-user-config` and `--ephemeral` (tested with `codex-cli 0.174.0-alpha.17`). Each call runs in a temporary directory with a read-only sandbox, disabled shell/apps/hooks/plugins/multi-agent tools, and no user configuration or project MCP servers. The CLI still uses its existing authentication and managed policies. Custom models/providers in your user config are not inherited; set `CODEX_MODEL` if needed. No login tokens are copied into this project.

   **Use your company Claude Code login without an API key:** log in to the official [Claude Code CLI](https://code.claude.com/docs/en/authentication) with your company account. On older versions, start `claude` and use `/login`; newer versions also provide `claude auth login`. Set:
   ```dotenv
   LLM_PROVIDER=CLAUDE
   CLAUDE_MODEL=claude-sonnet-5-5
   CLAUDE_EFFORT=high
   CLAUDE_TIMEOUT=600
   ```
   This calls `claude --print` using the CLI's existing authentication. For Sonnet 5.5 effort control, use the official Claude Code `2.1.346` (older versions can ignore effort for this model). You can install this pinned version locally with `npm install --prefix .tools/claude-code --save-exact --no-audit --no-fund --registry=https://registry.npmjs.org @anthropic-ai/claude-code@2.1.346`, then set `CLAUDE_CLI` to the absolute path of `.tools/claude-code/node_modules/.bin/claude`. This installation is ignored by Git and uses the existing Claude login. Select a full model ID your workspace supports. The script searches `PATH`, `~/.local/bin`, `/opt/homebrew/bin`, and `/usr/local/bin`; set `CLAUDE_CLI` for another location. Each request runs in a private temporary directory, with built-in tools, MCP integrations, slash commands, Chrome integration and session persistence disabled. User/project settings are excluded to avoid running their hooks; managed policies still apply. The CLI manages credentials, and no login token is copied into this project. Existing API/provider environment variables still follow Claude Code's authentication precedence, so leave them unset when using the company subscription login.

   `CLAUDE_EFFORT` accepts `low`, `medium`, `high`, `xhigh`, or `max` (model availability applies); it is passed through `--effort` and the child process's `CLAUDE_CODE_EFFORT_LEVEL`. `CODEX_EFFORT` is passed as `model_reasoning_effort` and accepts `none`, `minimal`, `low`, `medium`, `high`, or `xhigh`. These settings apply only to the selected provider. Startup output shows the requested model and effort. Managed organization limits can still constrain them.

   **Other providers:** Gemini can use `GEMINI_API_KEY` or Vertex AI credentials with `GEMINI_PROJECT_ID`. An OpenAI-compatible service uses `LLM_PROVIDER=XAI` (or another provider name), `XAI_MODEL`, `XAI_BASE_URL`, and optionally `XAI_API_KEY`. Set the base URL without `/v1/chat/completions`; the code appends that endpoint. For local Ollama, use `LLM_PROVIDER=OLLAMA`, `OLLAMA_BASE_URL=http://localhost:11434`, and `OLLAMA_MODEL` matching an installed model; no API key is required.

   Prompts and responses are not written to the application log. The existing LLM cache still stores source content and generated text locally in `llm_cache.json`; use `--no-cache` when you do not want that local cache. Codex's `--ephemeral` option avoids persistent CLI session files; workspace service retention policies still apply.
   Verify your selected provider by running:
   ```bash
   python utils/call_llm.py
   ```
   Both entry points accept `--provider` and `--model`. Priority is command-line arguments, then shell environment variables, then `.env`, then the provider/CLI default. Overrides apply only to the current process; they do not edit `.env`. For CLI providers, omitting a model also skips user configuration, so use an explicit model for repeatable runs:
   ```bash
   python utils/call_llm.py --provider CLAUDE --model claude-sonnet-5-5
   python utils/call_llm.py --provider CODEX --model gpt-6.1-sol
   python main.py --dir /path/to/codebase --provider CLAUDE --model claude-sonnet-5-5 --language Chinese
   ```
   Cache entries are separated by provider, model, effort, and API base URL. Legacy cache keys are not reused. Cache responses can still contain source code and generated content; `--no-cache` disables their persistence.

5. Generate a complete codebase tutorial by running the main script:
    ```bash
    # Analyze a GitHub repository
    python main.py --repo https://github.com/username/repo --include "*.py" "*.js" --exclude "tests/*" --max-size 50000

    # Or, analyze a local directory
    python main.py --dir /path/to/your/codebase --include "*.py" --exclude "*test*"

    # Or, generate a tutorial in Chinese
    python main.py --repo https://github.com/username/repo --language "Chinese"
    ```

    - `--repo` or `--dir` - Specify either a GitHub repo URL or a local directory path (required, mutually exclusive)
    - `-n, --name` - Project name (optional, derived from URL/directory if omitted)
    - `-t, --token` - GitHub token (or set GITHUB_TOKEN environment variable)
    - `-o, --output` - Output directory (default: ./output)
    - `-i, --include` - Files to include (e.g., "`*.py`" "`*.js`")
    - `-e, --exclude` - Files to exclude (e.g., "`tests/*`" "`docs/*`")
    - `-s, --max-size` - Maximum file size in bytes (default: 100KB)
    - `--language` - Language for the generated tutorial (default: "english")
    - `--max-abstractions` - Maximum number of abstractions to identify (default: 10)
    - `--provider` - Override the LLM provider for this run (e.g. `CODEX`, `CLAUDE`, `GEMINI`, `OLLAMA`)
    - `--model` - Override the selected provider's model for this run
    - `--no-cache` - Disable LLM response caching (default: caching enabled)

The application will crawl the repository, analyze the codebase structure, generate tutorial content in the specified language, and save the output in the specified directory (default: ./output).


<details>
 
<summary> 🐳 <b>Running with Docker</b> </summary>

To run this project in a Docker container, you'll need to pass your API keys as environment variables. 

1. Build the Docker image
   ```bash
   docker build -t pocketflow-app .
   ```

2. Run the container

   You'll need to provide your `GEMINI_API_KEY` for the LLM to function. If you're analyzing private GitHub repositories or want to avoid rate limits, also provide your `GITHUB_TOKEN`.
   
   Mount a local directory to `/app/output` inside the container to access the generated tutorials on your host machine.
   
   **Example for analyzing a public GitHub repository:**
   
   ```bash
   docker run -it --rm \
     -e GEMINI_API_KEY="YOUR_GEMINI_API_KEY_HERE" \
     -v "$(pwd)/output_tutorials":/app/output \
     pocketflow-app --repo https://github.com/username/repo
   ```
   
   **Example for analyzing a local directory:**
   
   ```bash
   docker run -it --rm \
     -e GEMINI_API_KEY="YOUR_GEMINI_API_KEY_HERE" \
     -v "/path/to/your/local_codebase":/app/code_to_analyze \
     -v "$(pwd)/output_tutorials":/app/output \
     pocketflow-app --dir /app/code_to_analyze
   ```
</details>

## 💡 Development Tutorial

- I built using [**Agentic Coding**](https://zacharyhuang.substack.com/p/agentic-coding-the-most-fun-way-to), the fastest development paradigm, where humans simply [design](docs/design.md) and agents [code](flow.py).

- The secret weapon is [Pocket Flow](https://github.com/The-Pocket/PocketFlow), a 100-line LLM framework that lets Agents (e.g., Cursor AI) build for you

- Check out the Step-by-step YouTube development tutorial:

<br>
<div align="center">
  <a href="https://youtu.be/AFY67zOpbSo" target="_blank">
    <img src="./assets/youtube_thumbnail.png" width="500" alt="Pocket Flow Codebase Tutorial" style="cursor: pointer;">
  </a>
</div>
<br>



