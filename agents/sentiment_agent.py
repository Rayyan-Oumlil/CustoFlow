"""Sentiment Agent - Customer Emotion Analysis Specialist"""
import os
from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini
from google.adk.tools import AgentTool
from google.genai import types

from config.settings import settings

# Set API key in environment (required for Gemini)
os.environ["GOOGLE_API_KEY"] = settings.google_api_key

# Configure retry options for reliability
retry_config = types.HttpRetryOptions(
    attempts=3,  # Must fit inside the API's 30 s timeout
    exp_base=2,  # 1 s, 2 s, 4 s: base 7 (1, 7, 49 s) overran the 30 s request timeout
    initial_delay=1,  # Initial delay
    http_status_codes=[429, 500, 503, 504],  # Retry on rate limit and server errors
)


# Sentiment Agent
# Analyzes customer sentiment and emotion to inform routing decisions.
# Returns structured JSON for programmatic use by orchestrator.
sentiment_agent = LlmAgent(
    name="sentiment_agent",
    model=Gemini(
        model=settings.model_name,
        retry_options=retry_config
    ),
    description="Analyzes customer sentiment and emotional state from messages.",
    instruction="""
    You are a sentiment analysis agent. Analyze customer messages and determine:
    1. Sentiment: "positive", "neutral", or "negative"
    2. Emotion: specific emotion (happy, frustrated, angry, etc.)
    3. Urgency: "low", "medium", or "high"
    4. Escalation needed: true or false
    
    You only analyze. Do not create tickets: the orchestrator decides whether to escalate,
    so a ticket is never created twice for the same message.

    Respond with ONLY a JSON object in this format:
    {
        "sentiment": "positive|neutral|negative",
        "emotion": "specific emotion",
        "urgency": "low|medium|high",
        "escalation_recommended": true|false,
        "reason": "brief explanation"
    }
    
    """,
    tools=[],
)
