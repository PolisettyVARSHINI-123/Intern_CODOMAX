# Agno Playwright QA Agent

Give it website URLs and it generates:

1. **Manual test cases** (Markdown and CSV)
2. **Playwright test scripts** (Python, pytest-playwright)

It uses [Agno](https://docs.agno.com) with Google `gemini-3.5-flash-lite`.

## How it works

    URL -> Agno agent -> tool -> headless Chromium scans the page
                               -> Gemini writes the tests -> output/

| File | Purpose |
|---|---|
| `main.py` | Command line and chat mode |
| `agent.py` | Orchestrator agent |
| `tools.py` | The two tools |
| `scraper.py` | Page scanning with Playwright |
| `config.py` | Settings from `.env` |

## Setup

Requires Python 3.10 or newer and a
[Gemini API key](https://aistudio.google.com/apikey).

macOS / Linux:

```bash
cd agno-playwright-agent
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium      # on Linux add --with-deps
cp .env.example .env             # then put your key in .env
```

Windows (PowerShell):

```powershell
cd agno-playwright-agent
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
playwright install chromium
copy .env.example .env
```

## Usage

```bash
python main.py https://demo.playwright.dev/todomvc            # both
python main.py https://example.com --mode manual
python main.py https://example.com --mode script
python main.py https://a.com https://b.com                    # several sites
python main.py --chat
```

Chat example: `Create only a Playwright script for https://example.com`

## Output

    output/
      manual_<host>_<id>.md
      manual_<host>_<id>.csv    # has empty actual_result and status columns
      test_<host>_<id>.py

Running again for the same URL overwrites these files.

## Run the generated scripts

**Read a script before running it.** It is AI-written from website content.
The built-in check (syntax, allowed imports, test functions present) is not a
security sandbox.

```bash
pytest output/ --headed
pytest output/test_<host>_<id>.py --browser chromium --tracing retain-on-failure
playwright show-trace test-results/<folder>/trace.zip
```

Expect to fix some locators or assertions on the first run.

## Limits

- Scans one page per URL and does not crawl links.
- Does not log in, so pages behind authentication are not covered.
- Sites with CAPTCHA or bot protection may block the scan.
- Large pages are truncated (for example, the first 60 visible links).
- Page structure and text are sent to the Gemini API. Do not scan pages with
  private data unless your policy allows it.
- Only test sites you own or have permission to test.

## Troubleshooting

| Problem | Fix |
|---|---|
| `Executable doesn't exist` | `playwright install chromium` |
| `GOOGLE_API_KEY is not set` | Create `.env` from `.env.example` |
| 429 / quota errors | Wait, or check your quota in AI Studio |
| Model not found | Check `GEMINI_MODEL` and your key's model access |
| Scan timeout | Check the URL opens in a normal browser |
