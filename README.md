# groq-cli

> A fast, lightweight CLI AI assistant powered by [Groq](https://groq.com) with built-in web search.

Ask questions from the terminal — groq-cli searches the web, fetches relevant pages, and generates comprehensive answers using Groq's ultra-fast inference API.

## Features

- **Web search + LLM synthesis** — Searches DuckDuckGo, fetches top pages, generates cited answers
- **Shell command generation** — `!! list all python files` generates and executes commands
- **Streaming responses** — See answers as they're generated
- **Zero bloat** — 30 packages total (down from 71), no LangChain dependency
- **OpenAI SDK compatible** — Uses `groq.Groq()` client directly, drop-in replaceable with OpenAI
- **Cross-platform** — macOS, Linux, and Windows

## Quick Start

### Prerequisites

- Python 3.13+
- [uv](https://docs.astral.sh/uv/) (recommended) or pip
- A [Groq API key](https://console.groq.com/keys) (free tier available)

### Install

```bash
git clone https://github.com/your-username/groq-cli.git
cd groq-cli

# Create venv and install
uv sync
```

### Configure

Create a `.env` file (or set environment variables):

```bash
GROQ_API_KEY="gsk_your_key_here"
# Optional: override the default model
GROQ_MODEL="llama-3.3-70b-versatile"
```

### Run

```bash
# Direct invocation
uv run python cli.py "What is the capital of France?"

# Or activate the venv first
source .venv/bin/activate
python cli.py "latest SpaceX launch"
```

## Usage

### Ask questions (web search + LLM)

```bash
python cli.py "who won the super bowl 2024"
python cli.py "what's new in Python 3.13"
python cli.py "best restaurants in Tokyo"
```

The app will:
1. Search DuckDuckGo for your query
2. Fetch content from the top 3 results
3. Generate a detailed, cited response using Groq

### Generate shell commands

Prefix your query with `!!` or `run `:

```bash
python cli.py !! "find all pdf files modified this week"
python cli.py run "create a tarball of the src directory"
```

You'll be prompted to confirm before execution.

### Interactive mode

```bash
python cli.py
# Enter your query: what is dark matter?
```

### Options

```bash
python cli.py --model llama-3.1-8b-instant "quick fact about Mars"
python cli.py --debug "debug the search pipeline"
```

| Flag | Description |
|---|---|
| `--model <id>` | Override the default model |
| `--debug` | Show verbose search/debug output |

## Configuration

| Env Variable | Default | Description |
|---|---|---|
| `GROQ_API_KEY` | *(required)* | Your Groq API key |
| `GROQ_MODEL` | `llama-3.3-70b-versatile` | Default model for queries |

### Available Models

| Model ID | Speed | Best for |
|---|---|---|
| `llama-3.3-70b-versatile` | 280 t/s | General purpose, best quality |
| `llama-3.1-8b-instant` | 560 t/s | Commands, fast responses |
| `openai/gpt-oss-120b` | 500 t/s | Reasoning-heavy tasks |
| `openai/gpt-oss-20b` | 1000 t/s | Fastest, simpler tasks |

See [Groq Models](https://console.groq.com/docs/models) for the full list.

## Architecture

```
cli.py                    # Single-file application (~250 lines)
├── generate()            # Groq chat completions wrapper
├── web_search()          # DuckDuckGo search (ddgs) + Google fallback
├── fetch_web_content()   # Page content extraction (requests + bs4)
├── handle_query()        # Search → fetch → generate pipeline
└── handle_run_command()  # Shell command generation + execution
```

### Dependencies

| Package | Purpose |
|---|---|
| `groq` | Official Groq Python SDK (OpenAI-compatible) |
| `ddgs` | DuckDuckGo instant answers + search |
| `beautifulsoup4` | HTML parsing for page content extraction |
| `requests` | HTTP client for page fetching |
| `python-dotenv` | `.env` file loading |

## Migration from v0.1

v0.2 removed the `pocketgroq` dependency and the entire LangChain ecosystem:

- **49 packages removed** — `langchain`, `langchain-core`, `langchain-community`, `ollama`, `faiss`, `numpy`, `sqlalchemy`, etc.
- **`pocketgroq` replaced** — Direct `groq.Groq()` client instead of `GroqProvider` wrapper
- **Google scraping replaced** — DuckDuckGo API via `ddgs` (with Google fallback)
- **No more import hacks** — `_pocketgroq_fix.py` deleted

## FAQ

**Q: Why DuckDuckGo instead of Google?**
DuckDuckGo provides a free, stable API. Google scraping breaks frequently and requires complex HTML parsing.

**Q: Can I use OpenAI instead of Groq?**
Yes — the Groq SDK is OpenAI-compatible. Change the client and base URL:

```python
from openai import OpenAI
client = OpenAI(base_url="https://api.openai.com/v1", api_key="...")
```

**Q: How do I contribute?**
See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT
