"""
AI agent glue code using LangChain + Google Gemini (Vertex AI).

Why this agent exists
- Provide a controlled AI interface that can reason about user queries
  and call small, audited tools to access application data.
- Prevent the LLM from accessing the database directly by only exposing
  functionality via tools implemented in the service layer.

Why the tool exists
- The `search_flights_tool` wraps the existing `get_flights` service so the
  LLM can request flight data without touching the DB or internal code.

How tool-calling works (internally)
- LangChain's agent uses a reasoning loop (Zero-Shot ReAct style) where the
  LLM may decide to call a registered tool. The tool is called with the
  extracted arguments and the returned result is fed back to the LLM which
  then composes the final response.

Notes:
- Requires environment variable GOOGLE_API_KEY to be set with a valid key
  (the code assumes LangChain's VertexAI client can accept an api_key).
- Keep the implementation minimal for future extension (add more tools).

Dependencies (add to your requirements):
- langchain
- google-cloud-aiplatform (if required by LangChain Vertex wrapper)
- pydantic
- fastapi

"""
from typing import Any
import os
import logging

from langchain.agents import initialize_agent, AgentType

# Try to import VertexAI (Gemini) model wrapper from LangChain.
# Different LangChain versions offer different wrappers; this code
# attempts to use VertexAI with model_name set to 'gemini-2.5-flash'.
try:
    from langchain.llms import VertexAI
except Exception:
    VertexAI = None

# Import the search tool (decorated with @tool in app.services)
# The tool implementation MUST use the service layer to access DB.
try:
    from app.services.search_flights_tool import search_flights_tool
except Exception as e:
    search_flights_tool = None
    logging.exception("Could not import search_flights_tool: %s", e)

# Single-agent singleton
_agent = None


def _create_llm() -> Any:
    """Create the LLM client (Gemini 2.5 Flash via VertexAI wrapper).

    The implementation uses the GOOGLE_API_KEY environment variable.
    In production you may want to authenticate using service accounts and
    the google.application_credentials mechanism. Keep this function
    isolated so it's easy to swap providers later.
    """
    api_key = os.getenv("GOOGLE_API_KEY")
    if VertexAI is None:
        raise RuntimeError("VertexAI LLM not available in this LangChain installation")

    if not api_key:
        # VertexAI/Google normally requires different auth, but user requested
        # GOOGLE_API_KEY. Fail fast with clear message if not set.
        raise RuntimeError("GOOGLE_API_KEY environment variable is required")

    # Create the LLM configured for concise, deterministic responses.
    llm = VertexAI(model_name="gemini-2.5-flash", temperature=0.0, api_key=api_key)
    return llm


def get_agent():
    """Initialize and return a LangChain agent with registered tools.

    The agent uses ZERO_SHOT_REACT_DESCRIPTION which allows the model to
    decide when to call tools. Tools are limited to safe wrappers that
    access the service layer only.
    """
    global _agent
    if _agent is not None:
        return _agent

    if search_flights_tool is None:
        raise RuntimeError("search_flights_tool not available; ensure app.services.search_flights_tool exists")

    # Prepare tools list. The function decorated with @tool from LangChain
    # should be a valid tool object or callable; we pass it directly so
    # the agent can call it when needed.
    tools = [search_flights_tool]

    # Initialize LLM
    llm = _create_llm()

    # Create the agent. AgentType.ZERO_SHOT_REACT_DESCRIPTION instructs
    # the model to use the tool descriptions to decide if/when to call them.
    _agent = initialize_agent(
        tools=tools,
        llm=llm,
        agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
        verbose=False,
    )

    return _agent


def run_agent(user_message: str) -> str:
    """Run the agent on a user message and return the final textual response.

    The agent may call registered tools (for example, search_flights_tool)
    to retrieve structured data. Those tool results are then incorporated
    into the final response returned here.
    """
    agent = get_agent()
    # The agent.run call executes the LLM planning loop and returns the final
    # textual answer. It is synchronous here for simplicity.
    return agent.run(user_message)
