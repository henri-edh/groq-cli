# Contributing to groq-cli

Thanks for your interest in contributing!

## Setup

```bash
git clone https://github.com/your-username/groq-cli.git
cd groq-cli
uv sync
```

Create a `.env` file with your Groq API key:

```bash
GROQ_API_KEY="gsk_your_key_here"
```

## Project Structure

```
groq-cli/
├── cli.py              # Main application (single file)
├── pyproject.toml      # Dependencies & metadata
├── .env                # API key (git-ignored, create manually)
├── README.md           # Project documentation
├── CHANGELOG.md        # Version history
└── CONTRIBUTING.md     # This file
```

## Code Style

- Type hints on all function signatures
- Docstrings for public functions
- Max line length: 100 characters
- Single-file architecture — keep dependencies minimal

## Pull Request Process

1. Fork the repo and create a feature branch
2. Make your changes in `cli.py`
3. Ensure `uv run python cli.py "test query"` works
4. Update `CHANGELOG.md` under `[Unreleased]`
5. Open a PR with a clear description

## Adding Features

The app follows a simple pipeline:

```
User query → web_search() → fetch_web_content() → generate() → print
```

When adding features, try to keep the single-file architecture. If a new dependency is needed, add it to `pyproject.toml` and explain why in the PR.

### Dependency Policy

- **Prefer stdlib** over third-party packages
- **Prefer lightweight** over framework-heavy
- **New deps must** have an active maintainer and be installable via `uv sync`

## Testing

Manual test commands:

```bash
# Basic query
python cli.py "what is 2+2"

# Search-dependent query
python cli.py "latest Python release"

# Command mode
python cli.py !! "list python files in current directory"

# Model override
python cli.py --model llama-3.1-8b-instant "quick fact"

# Debug mode
python cli.py --debug "test"
```
