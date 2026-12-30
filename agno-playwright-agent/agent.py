"""The orchestrator agent that decides which tool to call."""
from agno.agent import Agent
from agno.db.in_memory import InMemoryDb
from agno.models.google import Gemini

from config import MODEL_ID
from tools import PlaywrightQATools


def build_agent() -> Agent:
    return Agent(
        name="Playwright QA Agent",
        model=Gemini(id=MODEL_ID),
        tools=[PlaywrightQATools()],
        instructions=[
            "You create QA assets for websites using your tools.",
            "For manual test cases call generate_manual_testcases.",
            "For automation scripts call generate_playwright_script.",
            "If the user asks for both or does not say which, call both, once per URL.",
            "If no URL is given, ask for one.",
            "Report the saved file paths and any errors exactly as the tools return them.",
        ],
        db=InMemoryDb(),  # lets follow-up chat messages refer to earlier ones
        add_history_to_context=True,
        num_history_runs=5,
        markdown=True,
        telemetry=False,
    )
