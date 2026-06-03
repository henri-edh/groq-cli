# Changelog

## [0.2.0] — 2025-06-02

### Removed
- **`pocketgroq`** — Replaced with direct `groq.Groq()` client calls
- **Entire LangChain ecosystem** — 49 packages removed (`langchain`, `langchain-core`, `langchain-community`, `langchain-classic`, `langchain-text-splitters`, `langchain-groq`, `langgraph`, `ollama`, `faiss`, `numpy`, `sqlalchemy`, `pydantic-settings`, etc.)
- **`_pocketgroq_fix.py`** — Monkey-patch hack no longer needed
- **`groqcli.py`** — Duplicate merged into `cli.py`
- **`main.py`** — Circular import resolved
- **`blog-write.py`** — Broken example, removed
- **Google HTML scraping** — Replaced with DuckDuckGo API (`ddgs`)
- **`dotenv` package** — Redundant (already had `python-dotenv`)

### Added
- DuckDuckGo search via `ddgs` package (free, stable API)
- Google search fallback when `ddgs` unavailable
- `--model` flag for model override at runtime
- `--debug` flag for verbose pipeline output
- Confirmation prompt before command execution
- Cross-platform command generation (macOS/Linux/Windows)
- `[project.scripts]` entry point in `pyproject.toml`

### Changed
- Consolidated 4 source files into 1 clean `cli.py` (~250 lines)
- Dependencies reduced from 71 → 30 packages
- Updated to `groq>=1.4.0` SDK
- Python requirement: `>=3.13`

### Fixed
- Circular import between `cli.py` and `main.py`
- Decommissioned model `llama3-70b-8192` → `llama-3.3-70b-versatile`
- `USER_AGENT` warning suppression
- `LangChainDeprecationWarning` noise

## [0.1.0] — 2024-09-13

### Added
- Initial release
- Web search via Google scraping (`pocketgroq.WebTool`)
- LLM generation via `pocketgroq.GroqProvider`
- Shell command generation with `!!` and `run ` prefix
- `.env` configuration
- Windows `.bat` and Unix `.sh` launcher scripts
