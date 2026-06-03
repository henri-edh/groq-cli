#!/usr/bin/env python3
"""
groq-cli — A command-line AI assistant powered by Groq.

Usage:
    groq-cli "your question here"        # Ask a question (web search + LLM)
    groq-cli !! "list all files"         # Generate & execute a shell command
    groq-cli run "find large files"      # Same as !!
    groq-cli                             # Interactive prompt
    groq-cli --model <id> "query"        # Use a specific model
    groq-cli --debug "query"             # Verbose output

Environment:
    GROQ_API_KEY    Groq API key (required)
    GROQ_MODEL      Default model (default: llama-3.3-70b-versatile)
"""

import os
import sys
import subprocess
from datetime import datetime

from dotenv import load_dotenv
from groq import Groq

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

DEFAULT_MODEL = os.environ.get("GROQ_MODEL", "llama-3.3-70b-versatile")
COMMAND_MODEL = "llama-3.1-8b-instant"  # faster/cheaper for commands
MAX_RESULTS = 5
FETCH_URL_LIMIT = 3

# ---------------------------------------------------------------------------
# Environment & arguments
# ---------------------------------------------------------------------------

def load_env() -> None:
    """Load .env and verify GROQ_API_KEY is set."""
    load_dotenv()
    if not os.environ.get("GROQ_API_KEY"):
        print("Error: GROQ_API_KEY not found. Set it in .env or environment.")
        sys.exit(1)


def parse_args() -> tuple[str | None, str | None, bool]:
    """Parse CLI args. Returns (query, model_override, debug)."""
    args = sys.argv[1:]
    model: str | None = None
    debug = False
    query_parts: list[str] = []

    i = 0
    while i < len(args):
        if args[i] == "--model" and i + 1 < len(args):
            model = args[i + 1]
            i += 2
        elif args[i] == "--debug":
            debug = True
            i += 1
        else:
            query_parts.append(args[i])
            i += 1

    query = " ".join(query_parts).strip() if query_parts else None
    return query, model, debug


def get_query() -> str:
    """Get query from args or interactive prompt."""
    query, _, _ = parse_args()
    if not query:
        query = input("Enter your query: ").strip()
    return query


def debug_print(msg: str) -> None:
    """Print debug message if --debug was passed."""
    _, _, debug = parse_args()
    if debug:
        print(f"DEBUG: {msg}")

# ---------------------------------------------------------------------------
# Groq LLM
# ---------------------------------------------------------------------------

def generate(
    client: Groq,
    prompt: str,
    *,
    model: str = DEFAULT_MODEL,
    max_tokens: int = 4096,
    temperature: float = 0.0,
    system: str | None = None,
) -> str:
    """Call Groq chat completions and return the response text."""
    messages: list[dict] = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    response = client.chat.completions.create(
        messages=messages,
        model=model,
        max_completion_tokens=max_tokens,
        temperature=temperature,
    )
    return response.choices[0].message.content


# ---------------------------------------------------------------------------
# Web search (DuckDuckGo)
# ---------------------------------------------------------------------------

def web_search(query: str, max_results: int = MAX_RESULTS) -> list[dict]:
    """Search DuckDuckGo and return list of {title, url, description}."""
    try:
        from ddgs import DDGS
    except ImportError:
        debug_print("ddgs not installed, falling back to Google scraping")
        return _web_search_fallback(query, max_results)

    debug_print(f"Searching DuckDuckGo for: {query}")
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
        return [
            {"title": r["title"], "url": r["href"], "description": r["body"]}
            for r in results
        ]
    except Exception as e:
        debug_print(f"DuckDuckGo search failed: {e}, trying fallback")
        return _web_search_fallback(query, max_results)


def _web_search_fallback(query: str, max_results: int) -> list[dict]:
    """Fallback: scrape Google search results."""
    import requests
    from bs4 import BeautifulSoup
    from urllib.parse import quote_plus

    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    try:
        url = f"https://www.google.com/search?q={quote_plus(query)}&num={max_results * 2}"
        resp = requests.get(url, headers=headers, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        results = []
        for g in soup.find_all("div", class_="g"):
            anchor = g.find("a")
            title_el = g.find("h3")
            desc_el = g.find("div", class_=["VwiC3b", "yXK7lf"])
            if anchor and anchor.get("href", "").startswith("https://"):
                results.append({
                    "title": title_el.text if title_el else "No title",
                    "url": anchor["href"],
                    "description": desc_el.get_text(strip=True) if desc_el else "",
                })
            if len(results) >= max_results:
                break
        return results
    except Exception as e:
        debug_print(f"Fallback search failed: {e}")
        return []


# ---------------------------------------------------------------------------
# Web content fetching
# ---------------------------------------------------------------------------

def fetch_web_content(url: str, max_chars: int = 2000) -> str:
    """Fetch and extract text content from a URL."""
    import requests
    try:
        from bs4 import BeautifulSoup
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                          "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        resp = requests.get(url, headers=headers, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()
        text = soup.get_text(separator="\n", strip=True)
        return text[:max_chars]
    except Exception as e:
        debug_print(f"Error fetching {url}: {e}")
        return ""


# ---------------------------------------------------------------------------
# Query handling
# ---------------------------------------------------------------------------

def handle_run_command(client: Groq, query: str) -> None:
    """Generate and (optionally) execute a shell command via Groq."""
    if query.startswith("!!"):
        command_query = query[2:].strip()
    else:
        command_query = query[4:].strip()

    platform = sys.platform
    prompt = (
        f"Generate a {'macOS/Linux' if platform != 'win32' else 'Windows'} "
        f"command line command to {command_query}. "
        "Respond with ONLY the command, no explanation, no markdown formatting."
    )

    debug_print(f"Generating command for: {command_query}")
    command = generate(client, prompt, model=COMMAND_MODEL, max_tokens=100, temperature=0.0)
    command = command.strip().strip("`").strip()

    print(f"\n💻 {os.getcwd()}> {command}")

    # Ask before executing
    try:
        confirm = input("Execute? [Y/n]: ").strip().lower()
        if confirm in ("", "y", "yes"):
            subprocess.run(command, shell=True, check=True)
        else:
            print("Skipped.")
    except subprocess.CalledProcessError as e:
        print(f"Command failed: {e}")
    except (EOFError, KeyboardInterrupt):
        print("\nSkipped.")


def handle_query(client: Groq, query: str, model: str) -> None:
    """Search the web and generate an LLM response."""
    debug_print(f"Handling query: {query}")

    # 1. Web search
    search_results = web_search(query)

    if not search_results:
        debug_print("No search results — generating from knowledge only.")
        response = generate(
            client,
            f"Please provide a response to the query: '{query}'. "
            "If you don't have specific information, state that clearly.",
            model=model,
            max_tokens=4096,
        )
        print(f"\n{response}")
        return

    debug_print(f"Found {len(search_results)} search results")

    # 2. Build search context
    context = "\n".join(
        f"- {r['title']}\n  {r['url']}\n  {r['description']}"
        for r in search_results
    )

    # 3. Fetch top result pages
    content_parts = []
    for result in search_results[:FETCH_URL_LIMIT]:
        debug_print(f"Fetching: {result['url']}")
        text = fetch_web_content(result["url"])
        if text:
            content_parts.append(f"### {result['title']}\n{result['url']}\n{text}")

    all_content = "\n\n".join(content_parts) if content_parts else "(no page content retrieved)"

    # 4. Generate final response
    today = datetime.now().strftime("%Y-%m-%d")
    prompt = (
        f'Answer the query: "{query}"\n\n'
        f"Today's date: {today}\n\n"
        f"Search results:\n{context}\n\n"
        f"Web page content:\n{all_content}\n\n"
        "Provide a detailed, informative response. Cite sources where possible. "
        "If information is limited, state that clearly."
    )

    debug_print("Generating response via Groq...")
    response = generate(client, prompt, model=model, max_tokens=4096)

    # Truncate overly long responses
    if len(response) > 10000:
        response = response[:10000] + "\n\n[Response truncated at 10K characters]"

    print(f"\n{response}")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    load_env()

    query, model_override, _ = parse_args()
    model = model_override or DEFAULT_MODEL

    if not query:
        query = input("Enter your query: ").strip()
        if not query:
            print("No query provided.")
            sys.exit(0)

    client = Groq()

    try:
        if query.lower().startswith("run ") or query.startswith("!!"):
            handle_run_command(client, query)
        else:
            handle_query(client, query, model)
    except KeyboardInterrupt:
        print("\nCancelled.")
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
