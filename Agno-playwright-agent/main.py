"""Command line entry point.

  python main.py https://example.com
  python main.py https://a.com https://b.com --mode script
  python main.py --chat
"""
import argparse
import os
import sys

import config  # noqa: F401  (loads .env)
from agent import build_agent

TASKS = {
    "manual": "manual test cases",
    "script": "a Playwright test script",
    "both": "both manual test cases and a Playwright test script",
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Playwright test cases from website URLs")
    parser.add_argument("urls", nargs="*", help="one or more website URLs")
    parser.add_argument("--mode", choices=TASKS, default="both")
    parser.add_argument("--chat", action="store_true", help="interactive chat mode")
    args = parser.parse_args()

    if not (os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")):
        sys.exit("GOOGLE_API_KEY is not set. Copy .env.example to .env and add your key.")
    if not args.chat and not args.urls:
        parser.error("give at least one URL, or use --chat")

    agent = build_agent()
    if args.chat:
        print("Type a request, or 'exit' to quit.")
        while True:
            try:
                message = input("\nYou: ").strip()
            except (EOFError, KeyboardInterrupt):
                break
            if message.lower() in {"exit", "quit"}:
                break
            if message:
                agent.print_response(message, stream=True)
    else:
        for url in args.urls:
            agent.print_response(f"Generate {TASKS[args.mode]} for {url}", stream=True)


if __name__ == "__main__":
    main()
