"""Search specialist agent – uses google_search to gather information."""

from google.adk.agents import LlmAgent
from google.adk.tools import google_search

from app import config
from app.agent_repo.research_team.prompts import SEARCH_AGENT_INSTRUCTION


search_agent = LlmAgent(
    name="search_agent",
    model=config.DEFAULT_LLM_MODEL,
    description="Specialist that gathers information from the web using Google Search.",
    instruction=SEARCH_AGENT_INSTRUCTION,
    tools=[google_search],
)
